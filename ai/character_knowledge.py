"""
SmashRL - Character Knowledge
==============================
Centralise tout ce que l'IA "sait" sur le personnage qu'elle contrôle :
  - ses caractéristiques physiques (vitesse, gravité, sauts...) depuis
    characters.yaml, vérifiées via ultimateframedata.com/stats
  - ses données de frame par attaque (frame_data) — schéma prêt,
    pas encore peuplé pour la plupart des personnages
  - ses combos connus (séquences d'actions avec timing) — schéma prêt,
    dépend de frame_data pour être fiable

Analogie C# : une classe CharacterProfile construite une fois au
démarrage (dans SmashEnv.__init__) puis passée par référence partout où
c'est utile — pas un singleton global, un objet normal qu'on injecte.

CHANGEMENT IMPORTANT (voir chat) : le personnage actif n'est plus
supposé depuis une valeur YAML statique (qui peut devenir fausse si le
joueur change de perso sans mettre à jour la config) — il est
maintenant détecté en direct via state.p1.character_kind, fourni par
le mod à chaque frame. load_active_character() reste utilisable comme
repli manuel, mais SmashEnv doit préférer
load_character_profile_by_kind() une fois la table de correspondance
FIGHTER_KIND_* -> clé YAML complétée (voir CHARACTER_KIND_MAP,
actuellement incomplète — en attente d'un grep confirmé du chat).
"""

from __future__ import annotations

import re
import yaml
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from utils.logger import get_logger

logger = get_logger(__name__)

DEFAULT_CHARACTERS_FILE = "config/characters.yaml"


# ------------------------------------------------------------------ #
#  Table de correspondance FIGHTER_KIND_* -> clé characters.yaml      #
# ------------------------------------------------------------------ #
#
# ⚠️ INCOMPLÈTE PAR DESIGN. Remplir un ID ici sans l'avoir vérifié par
# grep dans lua_const.rs serait exactement l'erreur qui nous a coûté
# beaucoup de temps ailleurs dans ce projet (constantes devinées qui
# compilent mais lisent la mauvaise donnée). Chaque entrée doit venir
# d'un grep confirmé, pas de la mémoire générale sur le jeu.
#
# Commande à lancer dans le dossier du crate skyline-smash :
#   Get-ChildItem -Path . -Filter *.rs -Recurse |
#     Select-String -Pattern "FIGHTER_KIND_" |
#     Select-String -Pattern "pub const"
#
# Format : { valeur_entière_FIGHTER_KIND : "clé_dans_characters.yaml" }
#
# Peuplée le 2026-07-14 depuis le grep confirmé de Mehdi sur
# lua_const.rs (skyline-smash-f820da3599566683). Les VALEURS entières
# sont garanties exactes (lues directement dans le source du crate).
# Les CLÉS (noms de personnages) sont dérivées des codenames internes
# du jeu — publiquement documentés par la communauté de modding SSBU
# pour la quasi-totalité du roster, mais PAS mesurées empiriquement
# dans CE projet. Deux niveaux de confiance ci-dessous.
#
# Entrées exclues du grep (bornes techniques / ennemis WoL non
# jouables en combat normal, pas des clés characters.yaml valides) :
# FIGHTER_KIND_ALL, _BASE_APPEND_HEAD/NUM/TAIL, _BASE_HEAD/NUM/TAIL,
# _NONE, _OTHER_HEAD/NUM/TAIL, _TABLE_EX_START/TERM, _TERM, _RANDOM,
# _MIIENEMYF/G/S.
CHARACTER_KIND_MAP: Dict[int, str] = {
    # --- Confiance haute : codenames internes sans ambiguïté ---------
    0x0:  "mario",
    0x1:  "donkey_kong",
    0x2:  "link",
    0x3:  "samus",
    0x4:  "samus_dark",          # SAMUSD — Dark Samus
    0x5:  "yoshi",
    0x6:  "kirby",
    0x7:  "fox",
    0x8:  "pikachu",
    0x9:  "luigi",
    0xA:  "ness",
    0xB:  "captain_falcon",      # CAPTAIN
    0xC:  "jigglypuff",          # PURIN (nom japonais)
    0xD:  "peach",
    0xE:  "daisy",
    0xF:  "bowser",              # KOOPA
    0x10: "sheik",
    0x11: "zelda",
    0x12: "dr_mario",            # MARIOD
    0x13: "pichu",
    0x14: "falco",
    0x15: "marth",
    0x16: "lucina",
    0x17: "young_link",          # YOUNGLINK
    0x18: "ganondorf",           # GANON
    0x19: "mewtwo",
    0x1A: "roy",
    0x1B: "chrom",
    0x1C: "mr_game_and_watch",   # GAMEWATCH
    0x1D: "meta_knight",
    0x1E: "pit",
    0x1F: "dark_pit",            # PITB
    0x20: "zero_suit_samus",     # SZEROSUIT
    0x21: "wario",
    0x22: "snake",
    0x23: "ike",
    0x24: "squirtle",            # PZENIGAME (variante Pokémon Trainer)
    0x25: "ivysaur",             # PFUSHIGISOU (variante Pokémon Trainer)
    0x26: "charizard",           # PLIZARDON (variante Pokémon Trainer)
    0x27: "diddy_kong",          # DIDDY
    0x28: "lucas",
    0x29: "sonic",
    0x2A: "king_dedede",         # DEDEDE
    0x2B: "olimar",              # PIKMIN
    0x2C: "lucario",
    0x2D: "rob",                 # ROBOT
    0x2E: "toon_link",           # TOONLINK
    0x2F: "wolf",
    0x30: "villager",            # MURABITO (nom japonais)
    0x31: "mega_man",            # ROCKMAN (nom japonais)
    0x32: "wii_fit_trainer",     # WIIFIT
    0x33: "rosalina",            # ROSETTA (nom japonais, Rosalina & Luma)
    0x34: "little_mac",          # LITTLEMAC
    0x35: "greninja",            # GEKKOUGA (nom japonais)
    0x36: "palutena",
    0x37: "pac_man",             # PACMAN
    0x38: "robin",               # REFLET (nom japonais)
    0x39: "shulk",
    0x3A: "bowser_jr",           # KOOPAJR
    0x3B: "duck_hunt",           # DUCKHUNT
    0x3C: "ryu",
    0x3D: "ken",
    0x3E: "cloud",
    0x3F: "corrin",              # KAMUI (nom japonais)
    0x40: "bayonetta",
    0x41: "inkling",
    0x42: "ridley",
    0x43: "simon",               # Simon Belmont
    0x44: "richter",             # Richter Belmont
    0x45: "king_k_rool",         # KROOL
    0x46: "isabelle",            # SHIZUE (nom japonais)
    0x47: "incineroar",          # GAOGAEN (nom japonais)
    0x48: "mii_brawler",         # MIIFIGHTER
    0x49: "mii_swordfighter",    # MIISWORDSMAN
    0x4A: "mii_gunner",          # MIIGUNNER
    0x4B: "popo",                # Ice Climbers (perso principal)
    0x4C: "nana",                # Ice Climbers (partenaire)
    0x51: "piranha_plant",       # PACKUN (nom japonais)
    0x53: "hero",                # BRAVE — Dragon Quest Hero
    0x57: "min_min",             # TANTAN — ARMS, codename "ramen" confirmé publiquement

    # Confirmés EMPIRIQUEMENT par Mehdi via diag_live_mod.py le 2026-07-16
    # (perso sélectionné en jeu -> valeur character_kind lue en direct,
    # pas une hypothèse commentée) — les 9 hypothèses de la section
    # "confiance basse" ci-dessous se sont toutes vérifiées EXACTEMENT
    # dans l'ordre pressenti.
    0x54: "banjo_kazooie",       # BUDDY   — confirmé en jeu
    0x55: "terry",                # DOLLY   — confirmé en jeu
    0x56: "byleth",               # MASTER  — confirmé en jeu
    0x58: "steve",                # PICKEL  — confirmé en jeu
    0x59: "sephiroth",            # EDGE    — confirmé en jeu
    0x5A: "pyra",                  # EFLAME  — confirmé en jeu
    0x5B: "mythra",                # ELIGHT  — confirmé en jeu
    0x5C: "kazuya",                # DEMON   — confirmé en jeu
    0x5D: "sora",                  # TRAIL   — confirmé en jeu

    # --- Confiance moyenne : forte présomption chronologique, mais
    #     PAS de nom officiel confirmé dans une source technique ------
    0x52: "joker",                # JACK — position chronologique (juste après
                                   # Piranha Plant, juste avant Hero) concorde
                                   # avec la sortie réelle de Joker (avril 2019)

    # --- Confiance basse / INCONNU : ne pas utiliser sans vérification
    #     en jeu via diag_live_mod.py (sélectionner le perso, lire
    #     character_kind affiché, comparer à la valeur ci-dessous) -----
    # 0x4D: "???",  # KOOPAG  — probablement Giga Bowser (transformation
    #                Final Smash, pas un perso sélectionnable normalement
    #                en VS — à confirmer avant d'exclure définitivement)
    # 0x6E: "???",  # ICE_CLIMBER — entrée distincte de popo(0x4B)/nana(0x4C),
    #                rôle exact incertain (peut-être l'entrée "duo" utilisée
    #                par le moteur plutôt que les deux persos séparément)
    # 0x6F: "???",  # ZENIGAME   — doublon possible de PZENIGAME (0x24, Squirtle)
    # 0x70: "???",  # FUSHIGISOU — doublon possible de PFUSHIGISOU (0x25, Ivysaur)
    # 0x71: "???",  # LIZARDON   — doublon possible de PLIZARDON (0x26, Charizard)
    # 0x72: "???",  # PTRAINER   — probablement le dresseur Pokémon lui-même
    #                (distinct des 3 Pokémon), rôle exact à confirmer
    # 0x73: "???",  # FLAME   — rôle inconnu, cluster proche de EFLAME/ELIGHT
    # 0x74: "???",  # LIGHT   — rôle inconnu, cluster proche de EFLAME/ELIGHT
    # 0x75: "???",  # ELEMENT — rôle inconnu, cluster proche de EFLAME/ELIGHT
}


# ------------------------------------------------------------------ #
#  Décodage current_move_slot -> nom de slot -> connaissances scrapées #
# ------------------------------------------------------------------ #
#
# MIROIR EXACT de MOVE_SLOT_NAMES dans reader.rs (Rust) — l'ORDRE doit
# rester identique des deux côtés, sinon current_move_slot=8 par
# exemple ne pointerait plus vers le même coup côté Python que côté
# Rust. Si l'un des deux fichiers change, l'AUTRE doit être mis à jour
# dans la même modification (même règle que PROTOCOL_VERSION).
MOVE_SLOT_NAMES: List[str] = [
    "neutral_attack", "forward_tilt", "up_tilt", "down_tilt", "dash_attack",
    "forward_smash", "up_smash", "down_smash",
    "neutral_aerial", "forward_aerial", "back_aerial", "up_aerial", "down_aerial",
    "grab", "pummel",
    "forward_throw", "back_throw", "up_throw", "down_throw",
    "neutral_special", "side_special", "up_special", "down_special",
    "final_smash",
]


def move_slot_name(slot_index: int) -> Optional[str]:
    """current_move_slot (int, depuis le mod) -> nom de slot (str), ou
    None si -1 (pas de correspondance) ou index hors limites."""
    if 0 <= slot_index < len(MOVE_SLOT_NAMES):
        return MOVE_SLOT_NAMES[slot_index]
    return None


def current_move_knowledge(profile: "CharacterProfile", slot_index: int) -> dict:
    """
    Relie current_move_slot (lu en direct depuis le mod) aux
    connaissances déjà scrapées pour CE personnage — traits (phase 1,
    extract_character_traits.py) et wiki_notes (phase 2,
    ssbwiki_scraper.py), maintenant portées directement par
    CharacterProfile (profile.traits / profile.wiki_notes). Ne consulte
    PAS frame_data ici : cette fonction répond à "quels traits/notes
    ont ce SLOT universel", frame_data reste indexé par nom de coup
    spécifique au perso (ex: "up_b_falcon_dive"), pas par slot —
    jointure différente, pas encore faite (voir backlog).

    Returns:
        {
          "slot": str | None,
          "traits": List[str],       # ex: ["invulnerable", "multi_hit"]
          "wiki_notes": str | None,  # note stratégique courte (anglais, ssbwiki.com)
        }
        Toutes les valeurs vides/None si slot_index == -1 ou si rien
        n'est scrapé pour ce slot précis.
    """
    slot = move_slot_name(slot_index)
    result = {"slot": slot, "traits": [], "wiki_notes": None}
    if slot is None:
        return result

    # traits (phase 1) est indexé par "section.move_key" (ex:
    # "special_attacks.up_b_falcon_dive"), pas par slot universel — on
    # cherche une entrée dont le move_key COMMENCE par le slot standard
    # côté nommage ultimateframedata le plus proche. Correspondance
    # approximative documentée : ultimateframedata et les slots
    # universels ne partagent pas un vocabulaire identique (ex:
    # "up_b_falcon_dive" vs "up_special"), donc ceci reste une
    # heuristique best-effort, pas une jointure garantie exacte.
    for trait_name, move_keys in profile.traits.items():
        for move_key in move_keys:
            if _slot_matches_move_key(slot, move_key):
                result["traits"].append(trait_name)
                break

    # wiki_notes (phase 2) EST indexé par slot universel directement —
    # jointure exacte, pas heuristique.
    entry = profile.wiki_notes.get(slot)
    if entry:
        result["wiki_notes"] = entry.get("wiki_notes")

    return result


# Correspondance approximative slot universel -> fragments de noms
# ultimateframedata attendus dans move_key (voir current_move_knowledge
# ci-dessus). Volontairement permissive (sous-chaîne, pas égalité) —
# ultimateframedata utilise des noms variables par perso pour les
# spéciaux notamment (ex: "up_b_falcon_dive", "up_b_super_jump_punch").
_SLOT_TO_MOVE_KEY_HINTS: Dict[str, List[str]] = {
    "neutral_attack": ["jab", "neutral_attack", "attack_11"],
    "forward_tilt": ["ftilt", "forward_tilt", "f_tilt"],
    "up_tilt": ["utilt", "up_tilt", "u_tilt"],
    "down_tilt": ["dtilt", "down_tilt", "d_tilt"],
    "dash_attack": ["dash_attack"],
    "forward_smash": ["fsmash", "forward_smash", "f_smash"],
    "up_smash": ["usmash", "up_smash", "u_smash"],
    "down_smash": ["dsmash", "down_smash", "d_smash"],
    "neutral_aerial": ["nair", "neutral_air"],
    "forward_aerial": ["fair", "forward_air"],
    "back_aerial": ["bair", "back_air"],
    "up_aerial": ["uair", "up_air"],
    "down_aerial": ["dair", "down_air"],
    "grab": ["grab"],
    "pummel": ["pummel"],
    "forward_throw": ["fthrow", "forward_throw"],
    "back_throw": ["bthrow", "back_throw"],
    "up_throw": ["uthrow", "up_throw"],
    "down_throw": ["dthrow", "down_throw"],
    "neutral_special": ["neutral_b", "special_n"],
    "side_special": ["side_b", "special_s"],
    "up_special": ["up_b", "special_hi"],
    "down_special": ["down_b", "special_lw"],
    "final_smash": ["final_smash"],
}


def _slot_matches_move_key(slot: str, move_key: str) -> bool:
    """move_key est de la forme 'section.nom_du_coup' (ex:
    'special_attacks.up_b_falcon_dive') — on ne regarde que le nom du
    coup, et on teste si un des indices connus pour ce slot y apparaît."""
    move_name = move_key.split(".", 1)[-1].lower()
    hints = _SLOT_TO_MOVE_KEY_HINTS.get(slot, [])
    return any(hint in move_name for hint in hints)


# ------------------------------------------------------------------ #
#  Encodage observation : traits du coup en cours -> vecteur binaire  #
# ------------------------------------------------------------------ #
#
# MIROIR EXACT de la taxonomie définie dans extract_character_traits.py
# (TRAIT_NAMES = sorted({t for _, t in NOTE_KEYWORD_TRAITS} |
# {"command_grab"})) — l'ORDRE alphabétique doit rester identique des
# deux côtés, sinon l'index d'un trait dans le vecteur d'observation ne
# correspondrait plus au même trait entre deux exécutions/générations
# de characters.yaml. Si extract_character_traits.py gagne un nouveau
# type de trait un jour, CETTE liste doit être mise à jour en même
# temps (même règle que MOVE_SLOT_NAMES/PROTOCOL_VERSION).
TRAIT_NAMES: List[str] = [
    "command_grab", "counter", "intangible", "invulnerable",
    "meteor_spike", "multi_hit", "reflect", "super_armor", "windbox",
]
N_MOVE_TRAIT_FEATURES = len(TRAIT_NAMES)


def move_trait_features(profile: "CharacterProfile", slot_index: int) -> List[float]:
    """
    Vecteur binaire de taille N_MOVE_TRAIT_FEATURES (9) : 1.0 si le
    coup actuellement actif (slot_index, depuis current_move_slot côté
    mod) a CE trait, 0.0 sinon. Tout à 0.0 si slot_index == -1 (pas
    d'attaque en cours) ou si rien n'est scrapé pour ce perso/ce slot.

    Utilisé par smash_env.py pour donner au réseau un signal DIRECT
    ("l'adversaire est actuellement invulnérable/a de l'armure/peut
    contrer...") plutôt que de lui faire deviner ça indirectement à
    partir du one-hot d'identité + du numéro de frame — referme la
    boucle scraping (phases 1-2) -> détection temps réel (phase 3.B)
    -> observation (phase 3.C, cette fonction).
    """
    knowledge = current_move_knowledge(profile, slot_index)
    active_traits = set(knowledge["traits"])
    return [1.0 if t in active_traits else 0.0 for t in TRAIT_NAMES]


# ------------------------------------------------------------------ #
#  Timing précis en frames — le "vrai" frame_data (phase 3.C round 4) #
# ------------------------------------------------------------------ #
#
# Contrairement à move_trait_features() (traits binaires oui/non),
# cette section exploite les CHIFFRES bruts de frame_data (startup,
# activeframes, totalframes) combinés à motion_frame (frame courante
# dans l'animation, lue en direct côté mod) pour savoir EXACTEMENT où
# un joueur en est dans l'exécution de son coup — startup, fenêtre
# active, ou lag de récupération.
#
# PARSING VALIDÉ EMPIRIQUEMENT (2026-08-13) contre les 3594 entrées
# frame_data réelles du roster complet : 100%/99.9%/99.8% de réussite
# sur startup/totalframes/activeframes QUAND le champ existe. Les
# champs sont du texte semi-structuré pensé pour un lecteur humain, pas
# des entiers propres — ex: "5/7/9/11/13/23" (multi-hit), "6—7(8—10)"
# (fenêtre secondaire entre parenthèses), "2 (+19)" (offset de charge),
# "21—**" (fin inconnue). Le parseur ci-dessous prend le PREMIER nombre
# trouvé (= premier hit / valeur de base), ignore le reste — approximation
# volontaire, documentée, pas une tentative de tout capturer. Les rares
# échecs restants (ex: "lul", "(No Hitbox)", "??" — annotations littérales
# d'ultimateframedata sur des cas particuliers) retombent proprement sur
# None, jamais une valeur inventée.

_FIRST_INT_RE = re.compile(r"\d+")
_FIRST_RANGE_RE = re.compile(r"(\d+)\s*[—\-]\s*(\d+|\*+)")


def _parse_first_int(val) -> Optional[int]:
    """Extrait le premier entier d'un champ frame_data (déjà un int
    propre, ou une string à parser). None si rien d'exploitable."""
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return int(val)
    m = _FIRST_INT_RE.search(str(val))
    return int(m.group()) if m else None


def _parse_active_range(val) -> Optional[tuple]:
    """Extrait (start, end) de la PREMIÈRE fenêtre active trouvée dans
    un champ activeframes. end=None si marqué '**' (fin inconnue,
    typiquement une charge qui dure jusqu'au relâchement du bouton) —
    dans ce cas, move_timing_features() retombe sur totalframes comme
    borne. None si rien d'exploitable (ex: 'lul', '(No Hitbox)')."""
    if val is None:
        return None
    s = str(val)
    m = _FIRST_RANGE_RE.search(s)
    if m:
        start = int(m.group(1))
        end = int(m.group(2)) if m.group(2).isdigit() else None
        return (start, end)
    m = _FIRST_INT_RE.search(s)
    if m:
        n = int(m.group())
        return (n, n)
    return None


def _find_frame_data_entry(profile: "CharacterProfile", slot: str, air: Optional[bool] = None) -> Optional[dict]:
    """
    Trouve la PREMIÈRE entrée frame_data dont le move_key correspond au
    slot universel donné (même heuristique de correspondance que
    move_trait_features, voir _slot_matches_move_key) — approximation
    documentée : pour un slot qui a plusieurs coups possibles (ex: les
    3 hits d'un jab), ne retourne QUE le premier match rencontré dans
    l'ordre du dict, pas une distinction fine entre eux.

    air (2026-12-25) : True/False pendant un spécial -> préfère l'entrée
    aérienne/au sol quand le perso a les deux (Falcon : "down_b_falcon_kick"
    et "down_b_air_falcon_kick_air"). None = premier match, comme avant.
    """
    fallback = None
    for section, moves in profile.frame_data.items():
        if not isinstance(moves, dict):
            continue
        for move_key, move_data in moves.items():
            if _slot_matches_move_key(slot, f"{section}.{move_key}"):
                if air is None or ("_air" in move_key) == air:
                    return move_data
                fallback = fallback or move_data
    return fallback


# Bornes de normalisation — un cap large pour couvrir les charges
# longues (F.L.U.D.D. complet ≈ 100+ frames) sans que les coups
# normaux (5-40 frames typique) soient tous écrasés près de zéro.
_MAX_TIMING_FRAMES = 120.0


def move_timing_features(profile: "CharacterProfile", slot_index: int, motion_frame: float,
                         air: Optional[bool] = None) -> List[float]:
    """
    Vecteur de 4 features décrivant OÙ le joueur en est dans le coup
    actuellement actif, à partir des VRAIS chiffres de frame_data :

        [0] in_startup   : 1.0 si avant le début de la fenêtre active
        [1] in_active     : 1.0 si dans la fenêtre active (hitbox potentiellement live)
        [2] in_recovery   : 1.0 si après la fenêtre active mais coup pas fini (punissable)
        [3] frames_left   : (totalframes - motion_frame) normalisé, clippé [0,1] —
                             signal continu "combien de temps avant de pouvoir agir",
                             utile même hors des 3 fenêtres discrètes ci-dessus.

    Tout à 0.0 si : slot_index == -1, aucune entrée frame_data trouvée
    pour ce slot, ou les champs numériques n'ont pas pu être parsés
    (jamais une valeur inventée — cohérent avec le principe du projet
    de préférer neutre à faux).
    """
    zero = [0.0, 0.0, 0.0, 0.0]

    slot = move_slot_name(slot_index)
    if slot is None:
        return zero

    entry = _find_frame_data_entry(profile, slot, air)
    if entry is None:
        return zero

    total = _parse_first_int(entry.get("totalframes"))
    if total is None or total <= 0:
        return zero  # sans durée totale, aucune des 4 features n'est fiable

    active = _parse_active_range(entry.get("activeframes"))
    if active is None:
        # Pas de fenêtre active connue pour ce coup (ex: throws, dodges,
        # ou champ manquant) — on peut quand même donner frames_left,
        # qui ne dépend que de totalframes.
        frames_left = max(0.0, total - motion_frame) / _MAX_TIMING_FRAMES
        return [0.0, 0.0, 0.0, min(frames_left, 1.0)]

    active_start, active_end = active
    if active_end is None:
        active_end = total  # '**' = dure jusqu'à la fin connue (charge/relâchement)

    in_startup = 1.0 if motion_frame < active_start else 0.0
    in_active = 1.0 if active_start <= motion_frame <= active_end else 0.0
    in_recovery = 1.0 if active_end < motion_frame <= total else 0.0
    frames_left = min(max(0.0, total - motion_frame) / _MAX_TIMING_FRAMES, 1.0)

    return [in_startup, in_active, in_recovery, frames_left]


N_MOVE_TIMING_FEATURES = 4


# ------------------------------------------------------------------ #
#  Encodage one-hot de l'identité du personnage (backlog point 5)     #
#  dans l'observation (voir smash_env.py — backlog point 5).          #
# ------------------------------------------------------------------ #
#
# Les valeurs entières ci-dessous sont TOUTES confirmées par le grep de
# juillet 2026 sur lua_const.rs — y compris celles dont le NOM reste
# incertain (section "Confiance basse" du dict ci-dessus). Dupliquées
# ici en dur (pas de parsing des commentaires) pour rester une source
# de vérité simple et explicite.
#
# Pourquoi séparer ça de CHARACTER_KIND_MAP plutôt que d'attendre que
# toutes les entrées soient nommées : la TAILLE du vecteur one-hot ne
# doit jamais changer quand une entrée passe de "incertaine" à
# "confirmée" (seul le nom associé au slot change) — sinon chaque
# vérification en jeu forcerait un nouveau changement d'OBS_SIZE et
# donc un nouveau vidage de checkpoints, ce qui serait absurde pour un
# simple renommage.
UNVERIFIED_FIGHTER_KIND_IDS = (
    0x4D,                                  # KOOPAG
    0x6E, 0x6F, 0x70, 0x71, 0x72,          # ICE_CLIMBER, ZENIGAME, FUSHIGISOU, LIZARDON, PTRAINER
    0x73, 0x74, 0x75,                      # FLAME, LIGHT, ELEMENT
)

# Union triée de toutes les valeurs FIGHTER_KIND confirmées par grep
# (nommées ou non). Sert de base FIXE et STABLE pour l'index one-hot.
ALL_CONFIRMED_FIGHTER_KIND_IDS = tuple(sorted(
    set(CHARACTER_KIND_MAP.keys()) | set(UNVERIFIED_FIGHTER_KIND_IDS)
))

# +1 = slot "inconnu", utilisé pour character_kind == -1 (jamais lu,
# valeur par défaut de FighterData côté Rust) ou toute valeur future
# non encore grep-confirmée (nouveau DLC pas encore recensé).
N_CHARACTER_SLOTS = len(ALL_CONFIRMED_FIGHTER_KIND_IDS) + 1


# ------------------------------------------------------------------ #
#  OBS_SIZE — SOURCE UNIQUE (2026-08-14)                              #
# ------------------------------------------------------------------ #
#
# BUG VÉCU (2026-08-14) : network.py maintenait sa PROPRE copie codée
# en dur d'OBS_SIZE (139 + 2*100 + 2*11 + 2*5 = 371), avec un simple
# commentaire "⚠️ DOIT rester synchronisé avec smash_env.py" comme
# seule protection. Cette copie n'a jamais été mise à jour pendant les
# 3 derniers ajouts de features (traits, timing) → crash au premier
# entraînement après coup ("mat1 and mat2 shapes cannot be multiplied
# (1x397 and 371x512)"). Un commentaire d'avertissement ne suffit pas
# (même leçon déjà apprise une fois avec RL_BRIDGE.version dans lib.rs
# vs PROTOCOL_VERSION dans mod_bridge.py) — la seule protection fiable
# est une SEULE définition, importée partout ailleurs.
#
# character_knowledge.py est le bon endroit pour ça : aucune dépendance
# lourde (pas de pymem/gymnasium, voir les imports en tête de fichier),
# donc network.py peut l'importer sans tirer la chaîne de dépendances
# de smash_env.py — ce qui était la raison d'être de la duplication à
# l'origine (raison valable, mauvaise solution).
#
# BUG D'ORDRE CORRIGÉ (2026-08-14) : ce bloc était initialement placé
# AVANT la définition de N_CHARACTER_SLOTS (juste après
# N_MOVE_TIMING_FEATURES) → NameError au chargement du module. Déplacé
# ici, après N_CHARACTER_SLOTS, pour que toutes les constantes utilisées
# dans la formule existent déjà au moment où OBS_SIZE est calculé.
N_PHYSICS_FEATURES = 11

# Backlog point 2 (2026-07-27) : shield_rate, ledge_rate, aggression_rate,
# hit_land_rate, avg_dmg_per_hit — voir smash_env.py (_update_habit_stats()/
# _habit_features()).
N_HABIT_FEATURES = 5

OBS_SIZE_V11 = 139 + 2 * N_CHARACTER_SLOTS + 2 * N_PHYSICS_FEATURES + 2 * N_HABIT_FEATURES \
    + 2 * N_MOVE_TRAIT_FEATURES + 2 * N_MOVE_TIMING_FEATURES

# ------------------------------------------------------------------ #
#  Hitbox (protocole v12, 2026-12-20)                                 #
# ------------------------------------------------------------------ #
# Bloc AJOUTÉ À LA FIN du vecteur d'obs (après méta), pour que les 397
# premières colonnes gardent exactement le même sens qu'avant : c'est
# ce qui permet de GREFFER un ancien checkpoint (utils/checkpoint.py)
# au lieu de repartir de zéro. Ne jamais insérer ce bloc ailleurs.
# Par joueur : N_HITBOX_SLOTS hitbox (les plus proches du corps adverse)
# x N_HITBOX_SLOT_FEATURES, + N_HITBOX_SUMMARY_FEATURES. Détail dans
# smash_env.py (_hitbox_features()).
N_HITBOX_SLOTS = 4
N_HITBOX_SLOT_FEATURES = 8      # actif, dx, dy, rayon, dégâts, cos, sin, knockback
N_HITBOX_SUMMARY_FEATURES = 4   # intangible, invincible, nb hitbox, écart mini
N_HITBOX_FEATURES = N_HITBOX_SLOTS * N_HITBOX_SLOT_FEATURES + N_HITBOX_SUMMARY_FEATURES

# Hurtbox (protocole v13, 2026-12-20) : par joueur, boîte englobante de
# ses hurtbox relative à sa position (4) + "hurtbox connues" (1). Ajouté
# APRÈS le bloc hitbox, toujours en fin de vecteur (greffe).
N_HURTBOX_FEATURES = 5

# Hitbox des projectiles (protocole v16, 2026-12-20) : par slot projectile
# (5) : a une hitbox, écart à P1, écart à P2, dégâts max.
N_PROJECTILE_HITBOX_FEATURES = 4
N_PROJECTILE_SLOTS = 5

# Hitbox À VENIR (2026-12-20) : tirées du dump ACMD (config/acmd_hitboxes.json,
# généré par extract_acmd_hitboxes.py), par joueur : coup connu, frames avant
# la prochaine hitbox, ses dégâts, son rayon, position connue, portée avant,
# hauteur, frames avant la fin de la fenêtre active en cours.
N_UPCOMING_HITBOX_FEATURES = 8

# Frame data LIVE du coup en cours (protocole v19, 2026-12-21) : par joueur,
# peut agir maintenant, frames avant de pouvoir agir, avantage de frames live
# (adversaire - soi), avantage sur bouclier du coup en cours, coup punissable
# sur bouclier, avantage bouclier connu. Détail : smash_env.py
# (_frame_data_features()). Ajouté APRÈS les hitbox à venir (greffe).
N_FRAME_DATA_FEATURES = 6

OBS_SIZE_V15 = OBS_SIZE_V11 + 2 * N_HITBOX_FEATURES + 2 * N_HURTBOX_FEATURES   # 479
OBS_SIZE_V16 = OBS_SIZE_V15 + N_PROJECTILE_SLOTS * N_PROJECTILE_HITBOX_FEATURES \
    + 2 * N_UPCOMING_HITBOX_FEATURES                                             # 515
OBS_SIZE_V19 = OBS_SIZE_V16 + 2 * N_FRAME_DATA_FEATURES                          # 527

# Fiche du coup en cours (2026-12-25), par joueur : quel coup (one-hot des 24
# slots), temps 1/2/3, phase, version aérienne, déplacement, suite possible,
# projectile, téléportation. Détail : ai/move_sheet.py. En fin de vecteur (greffe).
N_MOVE_SHEET_FEATURES = len(MOVE_SLOT_NAMES) + 11
OBS_SIZE = OBS_SIZE_V19 + 2 * N_MOVE_SHEET_FEATURES                              # 597
# 139 = 44 (P1: 41+3 plateforme) + 44 (P2) + 41 (projectiles) + 10 (méta)
# + one-hot identité personnage (N_CHARACTER_SLOTS) x2 joueurs
# + 11 features physics x2 joueurs (2026-07-20)
# + 5 features d'habitudes x2 joueurs (2026-07-27)
# + 9 features de traits du coup EN COURS x2 joueurs (2026-08-13, phase 3.C)
# + 4 features de timing précis x2 joueurs (2026-08-13, phase 3.C round 4)
# Détail complet de chaque bloc : voir smash_env.py (_build_obs()), qui
# importe cette constante plutôt que de la redéfinir.
# + hitbox v12 : 2 x N_HITBOX_FEATURES (36) = 72, EN FIN de vecteur (2026-12-20)
# + hurtbox v13 : 2 x N_HURTBOX_FEATURES (5) = 10, après les hitbox (2026-12-20)
# ⚠️ OBS_SIZE change -> anciens checkpoints : greffés automatiquement par
# utils/checkpoint.py SI le changement est un ajout en fin de vecteur
# (colonnes nouvelles à zéro). Sinon -> supprimer models\*.pt.


def character_index_from_kind(character_kind: int) -> int:
    """
    Retourne l'index dans ALL_CONFIRMED_FIGHTER_KIND_IDS pour ce
    character_kind, ou le dernier index (slot "inconnu") si la valeur
    n'est pas reconnue. Index STABLE tant que
    ALL_CONFIRMED_FIGHTER_KIND_IDS ne change pas de longueur — voir
    smash_env.py pour l'encodage one-hot qui en dépend.
    """
    try:
        return ALL_CONFIRMED_FIGHTER_KIND_IDS.index(character_kind)
    except ValueError:
        return len(ALL_CONFIRMED_FIGHTER_KIND_IDS)  # slot "inconnu"


def character_key_from_kind(character_kind: int) -> Optional[str]:
    """
    Traduit un character_kind brut (lu depuis le mod) vers une clé
    characters.yaml. Retourne None si la table n'a pas encore cette
    entrée (fonctionnement dégradé : SmashEnv doit alors retomber sur
    load_active_character() avec la valeur YAML comme repli).
    """
    return CHARACTER_KIND_MAP.get(character_kind)


# ------------------------------------------------------------------ #
#  Structures de données pour les combos                              #
# ------------------------------------------------------------------ #
#
# REDESIGN (2026-08-14) : ComboStep référençait auparavant un
# `action_id`, index dans une liste ACTIONS de input_sender.py qui a
# depuis disparu (passage à l'espace d'actions hybride bouton+stick
# continu, voir BUTTON_NAMES dans input_sender.py). Les 32 combos
# existants dans characters.yaml étaient donc TOUS cassés — pas juste
# des indices décalés, la structure de données qu'ils référençaient
# n'existe plus du tout.
#
# Plutôt que de recoller un système basé sur bouton+stick (fragile :
# quel bouton+stick précis produit quel coup dépend du personnage, du
# contexte, du timing — c'est justement le problème que current_move_slot
# résout déjà), ComboStep référence maintenant un SLOT DE COUP UNIVERSEL
# (une clé de MOVE_SLOT_NAMES, ex: "neutral_attack", "down_throw",
# "up_aerial") — le même vocabulaire déjà validé en jeu pour la
# détection temps réel (phase 3.B/3.C). Un combo devient alors une
# séquence de TRANSITIONS de current_move_slot attendues, avec des
# fenêtres de timing — détectable par le même mécanisme déjà en place,
# pas un nouveau système de reconnaissance d'inputs à construire.

@dataclass
class ComboStep:
    """
    Un seul élément d'une séquence de combo.

    move_slot      : slot de coup universel attendu à cette étape — DOIT
                      être une clé de MOVE_SLOT_NAMES (ex: "neutral_attack",
                      "down_throw", "up_aerial", "up_special"). Validé au
                      chargement (voir ComboStep.from_dict) — une clé
                      inconnue lève une erreur explicite plutôt que de
                      silencieusement ne jamais matcher en jeu.
    wait_frames    : nombre de frames MAX depuis la fin de l'étape
                      précédente pour que cette étape compte encore comme
                      un enchaînement valide (0 pour la première étape).
    tolerance_frames : marge acceptée en plus de wait_frames.
    """
    move_slot: str
    wait_frames: int = 0
    tolerance_frames: int = 0

    @classmethod
    def from_dict(cls, data: dict) -> "ComboStep":
        move_slot = data.get("move_slot")
        if move_slot is None:
            raise ValueError(
                f"ComboStep sans 'move_slot' — ancien format 'action_id' "
                f"détecté ? Ce format n'est plus supporté depuis le "
                f"redesign du 2026-08-14 (voir historique). Reçu: {data!r}"
            )
        if move_slot not in MOVE_SLOT_NAMES:
            raise ValueError(
                f"ComboStep.move_slot={move_slot!r} inconnu — doit être "
                f"une clé de MOVE_SLOT_NAMES: {MOVE_SLOT_NAMES}"
            )
        return cls(
            move_slot=move_slot,
            wait_frames=int(data.get("wait_frames", 0)),
            tolerance_frames=int(data.get("tolerance_frames", data.get("tolerance", 0))),
        )


@dataclass
class ComboDefinition:
    """Un combo complet : un nom lisible + sa séquence de ComboStep."""
    name: str
    sequence: List[ComboStep] = field(default_factory=list)
    source: str = "manuel"
    description: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "ComboDefinition":
        return cls(
            name=data.get("name", "combo_sans_nom"),
            sequence=[ComboStep.from_dict(s) for s in data.get("sequence", [])],
            source=data.get("source", "manuel"),
            description=data.get("description", ""),
        )

    def total_duration_frames(self) -> int:
        return sum(step.wait_frames for step in self.sequence)



# ------------------------------------------------------------------ #
#  Stats physiques — vérifiées via ultimateframedata.com/stats        #
# ------------------------------------------------------------------ #

@dataclass
class CharacterPhysics:
    """
    Limites physiques du personnage. Toutes les valeurs par défaut
    sont à 0.0 — un personnage sans bloc "physics" dans characters.yaml
    obtient un profil "neutre" plutôt qu'un plantage, mais l'IA n'aura
    alors aucune information physique utile pour ce personnage.
    """
    walk_speed: float = 0.0
    dash_initial_speed: float = 0.0
    run_speed: float = 0.0
    dash_frames: int = 0
    pivot_frames: int = 0

    air_speed: float = 0.0
    air_acceleration_base: float = 0.0
    air_acceleration_additional: float = 0.0
    air_acceleration_max: float = 0.0

    gravity: float = 0.0
    fall_speed: float = 0.0
    fast_fall_speed: float = 0.0

    short_hop_height: float = 0.0
    full_hop_height: float = 0.0
    air_jump_height: float = 0.0
    short_hop_duration_frames: int = 0
    full_hop_duration_frames: int = 0
    short_hop_fastfall_duration_frames: int = 0
    full_hop_fastfall_duration_frames: int = 0

    landing_lag_hard: int = 0
    landing_lag_soft: int = 0

    # [frames_avant_activation, frames_intangible, frames_total]
    roll_forward: List[int] = field(default_factory=lambda: [0, 0, 0])
    roll_backward: List[int] = field(default_factory=lambda: [0, 0, 0])
    spot_dodge: List[int] = field(default_factory=lambda: [0, 0, 0])
    air_dodge: List[int] = field(default_factory=lambda: [0, 0, 0])

    @classmethod
    def from_dict(cls, data: dict) -> "CharacterPhysics":
        # BUG CORRIGÉ (2026-08-15) : {k: v for k, v in data.items() if k
        # in known_fields} laissait passer v=None tel quel si la clé
        # était PRÉSENTE dans le YAML avec une valeur null (différent
        # d'une clé ABSENTE, seul cas où le défaut du dataclass
        # s'appliquait) — confirmé sur cloud (6 champs null),
        # nana/popo/terry (1 chacun) dans characters.yaml, causant un
        # TypeError ("unsupported operand type(s) for /: 'NoneType' and
        # 'float'") dans _physics_features() dès qu'un de ces persos
        # était résolu. Fix : exclut aussi les valeurs None du filtre,
        # pour que le défaut neutre du dataclass (0.0) s'applique bien
        # dans les deux cas (clé absente OU valeur null).
        known_fields = cls.__dataclass_fields__.keys()
        filtered = {k: v for k, v in data.items() if k in known_fields and v is not None}
        return cls(**filtered)


# ------------------------------------------------------------------ #
#  Profil complet d'un personnage                                     #
# ------------------------------------------------------------------ #

@dataclass
class CharacterProfile:
    """
    Profil complet d'un personnage : stats physiques + frame data +
    combos connus. Construit une fois à l'initialisation de SmashEnv.
    """
    key: str                       # clé YAML (ex: "mario")
    name: str = ""
    char_id: int = 0
    weight: int = 0
    jump_count: int = 2
    physics: CharacterPhysics = field(default_factory=CharacterPhysics)
    frame_data: dict = field(default_factory=dict)   # pas encore peuplé, voir characters.yaml
    combos: List[ComboDefinition] = field(default_factory=list)
    # AJOUTÉ (2026-08-13) : traits (phase 1, extract_character_traits.py)
    # et wiki_notes (phase 2, ssbwiki_scraper.py) — voir
    # current_move_knowledge() plus haut dans ce fichier pour comment
    # ces deux champs sont consultés en temps réel via current_move_slot.
    traits: dict = field(default_factory=dict)        # {trait_name: [move_key, ...]}
    wiki_notes: dict = field(default_factory=dict)     # {slot_universel: {"move_name":..., "wiki_notes":...}}

    def get_combo(self, name: str) -> Optional[ComboDefinition]:
        for combo in self.combos:
            if combo.name == name:
                return combo
        return None

    def __repr__(self) -> str:
        return (
            f"CharacterProfile(key={self.key!r}, name={self.name!r}, "
            f"combos={len(self.combos)}, frame_data_moves={len(self.frame_data)})"
        )


# ------------------------------------------------------------------ #
#  Chargement depuis characters.yaml                                  #
# ------------------------------------------------------------------ #

def load_character_profile(
    character_key: str,
    characters_file: str = DEFAULT_CHARACTERS_FILE,
) -> CharacterProfile:
    """
    Charge le profil d'UN personnage depuis characters.yaml.

    Si le perso ou le fichier est introuvable, retourne un profil
    minimal (physics neutre, pas de combo) plutôt que de planter —
    l'entraînement doit pouvoir démarrer même sans données complètes.
    """
    path = Path(characters_file)

    if not path.exists():
        logger.warning(
            f"Fichier personnages introuvable : {characters_file} — "
            f"profil minimal pour '{character_key}'."
        )
        return CharacterProfile(key=character_key, name=character_key.capitalize())

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    except Exception as e:
        logger.error(f"Erreur de lecture de {characters_file} : {e}")
        return CharacterProfile(key=character_key, name=character_key.capitalize())

    char_data = data.get(character_key)
    if char_data is None:
        logger.warning(
            f"Personnage '{character_key}' absent de {characters_file} — "
            f"profil minimal."
        )
        return CharacterProfile(key=character_key, name=character_key.capitalize())

    # BUG CORRIGÉ (2026-08-15) : un SEUL combo mal formé (ancien format
    # 'action_id', pas encore converti pour ce perso) faisait planter
    # TOUT le chargement du personnage — donc le jeu entier, même si les
    # combos ne sont qu'un bonus optionnel de reward, pas une donnée
    # requise pour jouer. Confirmé par Mehdi : crash immédiat au reset()
    # dès qu'un perso avec un vieux combo non converti était sélectionné.
    # Corrigé en ignorant (avec avertissement explicite) un combo
    # individuel qui échoue à charger, plutôt que de propager l'erreur —
    # les AUTRES combos valides du même perso restent chargés, et le
    # perso reste jouable même si TOUS ses combos sont invalides (auquel
    # cas character.combos est juste une liste vide, déjà géré partout
    # ailleurs comme cas normal).
    combos_raw = char_data.get("combos", [])
    combos: List[ComboDefinition] = []
    for c in combos_raw:
        try:
            combos.append(ComboDefinition.from_dict(c))
        except ValueError as e:
            logger.warning(
                f"'{character_key}' : combo ignoré (format invalide) — {e}"
            )

    physics_raw = char_data.get("physics", {})
    physics = CharacterPhysics.from_dict(physics_raw)

    profile = CharacterProfile(
        key=character_key,
        name=char_data.get("name", character_key.capitalize()),
        char_id=char_data.get("id", 0),
        weight=char_data.get("weight", 0),
        jump_count=char_data.get("jump_count", 2),
        physics=physics,
        frame_data=char_data.get("frame_data", {}),
        combos=combos,
        traits=char_data.get("traits", {}),
        wiki_notes=char_data.get("wiki_notes", {}),
    )

    has_physics = physics_raw != {}
    logger.info(
        f"Profil personnage chargé : {profile.name} "
        f"(poids={profile.weight}, sauts={profile.jump_count}, "
        f"physics={'✅' if has_physics else '❌ absent'}, "
        f"frame_data={len(profile.frame_data)} coup(s), "
        f"combos={len(combos)})"
    )
    if not has_physics:
        logger.info(
            f"  Pas de stats physiques pour '{character_key}' — voir "
            f"ultimateframedata.com/stats pour compléter characters.yaml."
        )

    return profile


def load_active_character(config: dict) -> CharacterProfile:
    """
    Repli MANUEL : lit config["game"]["character"] et charge son profil.

    À utiliser uniquement si character_key_from_kind() ne peut pas
    encore résoudre le character_kind lu depuis le mod (table
    CHARACTER_KIND_MAP incomplète). Une fois cette table complétée,
    SmashEnv devrait préférer la détection automatique — voir le
    docstring en haut de ce fichier.
    """
    game_cfg = config.get("game", {})
    character_key = game_cfg.get("character", "mario")
    return load_character_profile(character_key)
