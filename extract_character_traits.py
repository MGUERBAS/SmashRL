"""
SmashRL - Extraction de traits de combat
==========================================
Phase 1 du chantier "connaissances de combat par personnage" (wiki
scraping backlog). Ne scrape RIEN de nouveau : parse les champs `notes`
déjà présents dans characters.yaml (scrapés depuis ultimateframedata.com
par scrape_ultimate_frame_data.py) pour en extraire des TRAITS
structurés et exploitables, plutôt que de la prose libre.

Pourquoi cette étape avant le scraping wiki (smashbros.com/Smashtuces) :
une bonne partie des "spécificités de personnage" qu'on veut capturer
(armure, invincibilité, contre-attaque, réflecteur...) est déjà présente
dans les `notes` de frame_data, juste sous forme de texte libre non
exploitable tel quel par le réseau. Extraire ces traits ici évite de
scraper une deuxième source pour une info qu'on a déjà, et clarifie ce
qui reste VRAIMENT à aller chercher côté wiki (identité de jeu, conseils
stratégiques — ça, ultimateframedata ne l'a pas).

TAXONOMIE DE TRAITS (détectée par mot-clé dans les notes, PAS par
inférence heuristique sur les nombres — même principe de rigueur que le
reste du projet : un trait n'est retenu que si le texte le nomme
explicitement) :

    super_armor    : "armor" (couvre "Super armor", "damage-based armor")
    invulnerable   : "invulnerable"
    intangible     : "intangible" (distinct d'invulnerable — l'un annule
                     les dégâts ET le knockback selon le jeu, l'autre
                     s'applique différemment aux items/projectiles ;
                     gardés séparés plutôt que fusionnés arbitrairement)
    counter        : "counter" (move qui contre-attaque sur riposte)
    reflect        : "reflect"
    windbox        : "windbox"
    command_grab   : move de la section special_attacks dont le nom/clé
                     contient "grab" ou "catch" (ex: Flame Choke, Flying
                     Slam) — distinct des grabs_throws normaux, qui sont
                     déjà dans leur propre section.
    meteor_spike   : "meteor" ou "spike" dans le nom ou les notes.
    multi_hit      : "rehit" dans les notes (indique une hitbox qui peut
                     retoucher la même cible plusieurs fois).

Un trait de perso = "au moins un coup de ce perso a ce trait". Le détail
par coup (quel move exactement) reste dans frame_data.notes, consultable
si besoin — traits est un résumé agrégé, pas un remplacement.

Utilisation :
    py -3.13 tools/extract_character_traits.py
    py -3.13 tools/extract_character_traits.py --apply
    py -3.13 tools/extract_character_traits.py --in config/characters.yaml --out config/characters.yaml

Par défaut : DRY-RUN, affiche ce qui serait ajouté sans toucher au
fichier. --apply écrit réellement.
"""

import argparse
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple

import yaml

# ------------------------------------------------------------------ #
#  Taxonomie — mot-clé (regex, insensible à la casse) -> nom de trait  #
# ------------------------------------------------------------------ #
# Ordre volontaire : plus spécifique avant plus général quand il y a
# un risque de chevauchement (aucun cas de chevauchement réel identifié
# ici, mais gardé dans un ordre lisible par famille défensive/offensive).

NOTE_KEYWORD_TRAITS: List[Tuple[str, str]] = [
    (r"\bsuper armor\b", "super_armor"),
    (r"\barmor\b", "super_armor"),           # "damage-based armor", "10% Armor" etc.
    (r"\binvulnerable\b", "invulnerable"),
    (r"\bintangib", "intangible"),           # couvre "intangible"/"intangibility"
    (r"\bcounter", "counter"),
    (r"\breflect", "reflect"),
    (r"\bwindbox\b", "windbox"),
    (r"\bmeteor\b", "meteor_spike"),
    (r"\bspike\b", "meteor_spike"),
    (r"\brehit", "multi_hit"),
]

# Détection command_grab : par NOM de move (pas par notes), dans les
# special_attacks uniquement — un move de grabs_throws est déjà, par
# définition de section, un grab standard (pas besoin de le retagger).
COMMAND_GRAB_NAME_PATTERN = re.compile(r"\b(grab|catch|choke)\b", re.IGNORECASE)

# Sections EXCLUES de la détection de traits : dodges_rolls décrit un
# mécanisme UNIVERSEL du jeu (roulades/esquives intangibles à certaines
# frames pour TOUS les personnages, timings différents mais mécanique
# identique) — pas une spécificité de CE perso. L'inclure ferait
# ressortir "intangible" pour la quasi-totalité du roster sans que ce
# soit un signal distinctif, à l'opposé du but recherché (identifier ce
# qui rend un perso différent des autres).
EXCLUDED_SECTIONS = {"dodges_rolls"}

TRAIT_NAMES = sorted({t for _, t in NOTE_KEYWORD_TRAITS} | {"command_grab"})


def _extract_move_traits(move_data: dict, section: str) -> Set[str]:
    """Retourne l'ensemble des traits détectés pour UN coup (move_data =
    dict de champs comme dans frame_data.<section>.<move_key>)."""
    traits: Set[str] = set()

    notes = str(move_data.get("notes", ""))
    name = str(move_data.get("name", ""))

    haystack = notes  # les mots-clés défensifs se cherchent dans notes
    for pattern, trait in NOTE_KEYWORD_TRAITS:
        if re.search(pattern, haystack, re.IGNORECASE):
            traits.add(trait)

    # meteor_spike peut aussi apparaître dans le NOM du coup (ex: "Meteor
    # Smash" n'existe pas littéralement dans ce jeu, mais par prudence on
    # vérifie les deux champs plutôt qu'un seul).
    if re.search(r"\bmeteor\b", name, re.IGNORECASE) or re.search(r"\bspike\b", name, re.IGNORECASE):
        traits.add("meteor_spike")

    if section == "special_attacks" and COMMAND_GRAB_NAME_PATTERN.search(name):
        traits.add("command_grab")

    return traits


def extract_character_traits(char_data: dict) -> Dict[str, List[str]]:
    """
    Retourne {trait_name: [move_key, move_key, ...]} pour UN personnage —
    la liste des coups où CE trait a été détecté, pas juste un booléen,
    pour que ce soit vérifiable/traçable (même logique que le reste du
    projet : jamais une affirmation sans la source qui la justifie).
    """
    frame_data = char_data.get("frame_data", {})
    result: Dict[str, List[str]] = {}

    for section, moves in frame_data.items():
        if section in EXCLUDED_SECTIONS:
            continue
        if not isinstance(moves, dict):
            continue
        for move_key, move_data in moves.items():
            if not isinstance(move_data, dict):
                continue
            traits = _extract_move_traits(move_data, section)
            for trait in traits:
                result.setdefault(trait, []).append(f"{section}.{move_key}")

    return result


def process_all(data: dict) -> Tuple[dict, List[str]]:
    """Applique extract_character_traits() à tout le roster. Retourne
    (dict fusionné, changelog)."""
    merged = dict(data)
    changelog = []

    for char_key, char_data in data.items():
        if not isinstance(char_data, dict):
            continue
        traits = extract_character_traits(char_data)
        if not traits:
            continue

        entry = merged.setdefault(char_key, dict(char_data))
        old_traits = entry.get("traits", {})
        if old_traits != traits:
            entry["traits"] = traits
            n_traits = len(traits)
            n_moves = sum(len(v) for v in traits.values())
            changelog.append(
                f"{char_key}.traits : {n_traits} type(s) sur {n_moves} coup(s) "
                f"({', '.join(sorted(traits.keys()))})"
            )

    return merged, changelog


def main():
    parser = argparse.ArgumentParser(
        description="Extrait des traits de combat structurés depuis les notes de frame_data déjà présentes"
    )
    parser.add_argument("--in", dest="in_path", default="config/characters.yaml")
    parser.add_argument("--out", dest="out_path", default=None,
                         help="Défaut : même fichier que --in")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    in_path = Path(args.in_path)
    out_path = Path(args.out_path) if args.out_path else in_path

    if not in_path.exists():
        print(f"❌ {in_path} introuvable.")
        return

    raw = in_path.read_text(encoding="utf-8")
    lines = raw.splitlines(keepends=True)
    header_lines = []
    body_start = 0
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            body_start = i
            break
        header_lines.append(line)
    else:
        body_start = len(lines)
    header = "".join(header_lines)
    body_text = "".join(lines[body_start:])
    data = yaml.safe_load(body_text) or {}

    print(f"🔍 Analyse de {len(data)} personnage(s)...")
    merged, changelog = process_all(data)

    print(f"\n📋 {len(changelog)} personnage(s) avec au moins un trait détecté :")
    for line in changelog:
        print(f"   • {line}")

    # Statistiques globales par type de trait
    trait_counts: Dict[str, int] = {}
    for char_data in merged.values():
        if not isinstance(char_data, dict):
            continue
        for trait in char_data.get("traits", {}):
            trait_counts[trait] = trait_counts.get(trait, 0) + 1

    print(f"\n📊 Répartition par trait (nb de persos concernés) :")
    for trait in TRAIT_NAMES:
        print(f"   {trait:16s} : {trait_counts.get(trait, 0)} perso(s)")

    if not args.apply:
        print(f"\n💡 DRY-RUN — rien n'a été écrit. Relance avec --apply pour écrire dans {out_path}.")
        return

    body = yaml.safe_dump(merged, default_flow_style=False, allow_unicode=True, sort_keys=True)
    out_path.write_text(header + "\n" + body, encoding="utf-8")
    print(f"\n✅ {out_path} mis à jour.")


if __name__ == "__main__":
    main()
