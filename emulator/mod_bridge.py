"""
SmashRL - ModBridge v2
========================
TOUTE la donnée de jeu (P1, P2, projectiles, stage) vient du mod Rust.
Python ne fait plus AUCUNE lecture individuelle d'adresse mémoire.

connect() scanne avec retry pendant que le jeu charge (le mod peut
mettre quelques secondes à s'initialiser après le lancement de
Ryujinx). Une fois l'adresse trouvée, elle est mémorisée — chaque
read() suivant est un unique read_bytes(addr, SIZE), un memcpy sous
la milliseconde, peu importe la taille de la struct. Aucun re-scan
n'a lieu après la connexion initiale.

C'est la seule utilisation de pymem dans tout le projet : obtenir un
handle vers le process Ryujinx et copier des octets à une adresse fixe
déjà connue. Ce n'est pas un scan répété ni une lecture par offsets
dérivés — c'est l'opération la plus rapide possible avec ce canal.
"""

import ctypes
import time
import pymem
from typing import Optional
from ai.move_sheet import fix_special_slot
from utils.logger import get_logger

logger = get_logger(__name__)

MAGIC_BYTES     = b'\x42\x52\x4D\x53'   # 0x534D5242 little-endian
PROTOCOL_VERSION = 19  # v19 (2026-12-21) = frame data live : 6 champs de 4 B en fin de
                        # _FighterData (actionable, motion_end_frame, motion_rate,
                        # cancel_frame, hitstun_left, shieldstun_left ; 976 B,
                        # RLBridgeData 2776 B). Voir types.rs (bloc v19).
                        # v18 (2026-12-21) = lockstep : 5 u32 en fin de RLBridgeData
                        # (lockstep_enabled/release/waiting/timeout_ms/timeouts,
                        # 2728 B avec alignement) — voir smash_rl_bridge/src/lockstep.rs.
                        # v17 (2026-12-20) = inputs du joueur dans _FighterData (pad_buttons,
                        # pad_pressed, pad_stick_x/y, pad_sub_x/y, pad_cmd_cat1 ; 952 B,
                        # RLBridgeData 2704 B) — conversion de replays (record_replay.py).
                        # v16 (2026-12-20) = hitbox des projectiles : ProjectileData
                        # += n_hitboxes + hitboxes[2] (128 B), RLBridgeState 2640 B.
                        # v15 (2026-12-20) = MAX_HURTBOXES 16 -> 20 (Ridley/Min Min : 20 capsules).
                        # v14 (2026-12-20) = hurt_scale (f32, remplace _pad_hurt) ; rayons
                        # de hurtbox déjà multipliés par l'échelle de leur os (Bowser x0.81).
                        # v13 (2026-12-20) = hurtbox : FighterData.hurtboxes[16] (capsules
                        # MONDE depuis vl.prc, table générée par extract_hurtboxes.py) + n_hurtboxes.
                        # v12 (2026-12-20) = vraies hitbox : FighterData.hitboxes[8]
                        # (capsule en coordonnées MONDE, rayon, dégâts, angle, KBG/FKB/BKB),
                        # hit_status (HitModule : 0 normal, 1 invincible, 2 intangible),
                        # n_hitboxes, hip_x/hip_y. Validé en jeu via diag_hitbox.py.
                        # v11 = ajout de motion_frame (FighterData) — frame courante
                        # dans l'animation active (MotionModule::frame, f32, type
                        # de retour CONFIRMÉ par la doc officielle). Combiné à
                        # current_move_slot + les champs numériques de frame_data
                        # (startup/activeframes/totalframes dans characters.yaml),
                        # permet de savoir en temps réel si un coup est en
                        # startup/actif/en lag — le "vrai" usage de frame_data,
                        # pas juste des traits binaires. Voir character_knowledge.py
                        # (move_timing_features()), phase 3.C round 4 (2026-08-13).
                        # v10 = ajout de current_move_slot (FighterData) — décodage
                        # VÉRIFIÉ de motion_kind_hash vers un slot de coup universel
                        # (jab/tilts/smashes/aerials/grab/throws/specials/final),
                        # table confirmée contre de vrais dumps motion_list.bin
                        # (WuBoytH/SSBU-Dumped-Motion-Lists). Voir
                        # character_knowledge.py (MOVE_SLOT_NAMES) pour le
                        # décodage index->nom côté Python — DOIT rester
                        # synchronisé avec reader.rs (2026-08-09).
                        # v9 = ajout de motion_kind_hash (FighterData) — hash40 brut
                        # de l'animation/coup en cours (MotionModule::motion_kind),
                        # NON DÉCODÉ (pas de table hash->nom fournie tant que ce
                        # n'est pas confirmé empiriquement, voir diag_motion_kind.py
                        # et le commentaire détaillé dans types.rs). Première brique
                        # du chantier "l'IA sait quel coup est actif" (2026-08-09).
                        # v8 = ajout de kind (ProjectileData) — distingue un vrai
                        # projectile en vol d'un objet rattaché en permanence au
                        # perso (ex: arc de Link, vel=(0,0), confirmé le 2026-07-23).
                        # v7 = ajout de diag_bo_kinds (RLBridgeState) — DIAGNOSTIC
                        # TEMPORAIRE (2026-07-23, round 3) : sv_battle_object::kind(id)
                        # par objet trouvé, pour comparer directement aux constantes
                        # ITEM_KIND_* plutôt que deviner par corrélation manuelle.
                        # v6 = ajout de diag_bo_count/diag_bo_ids (RLBridgeState)
                        # — champs DIAGNOSTIC TEMPORAIRES (2026-07-23) pour
                        # trouver empiriquement la plage d'IDs de battle
                        # objects utilisée par le moteur pour les projectiles
                        # (println! confirmé non fonctionnel pour un plugin
                        # Skyline — le résultat du scan doit transiter par
                        # RL_BRIDGE comme le reste). À retirer une fois la
                        # plage confirmée en jeu.
                        # v5 = ajout de is_helpless (remplace _pad) — bump
                        # obligatoire à chaque changement de forme de
                        # RLBridgeState/FighterData — v3->v4 le 2026-07-14
                        # (character_kind), v2->v3 le 2026-07-01
                        # (death_count/prev_status)
MAX_PROJECTILES = 5
MAX_PROJECTILE_HITBOXES = 2   # v16 — idem MAX_PROJECTILE_HITBOXES (types.rs)

# v12 — DOIT rester synchronisé avec MAX_HITBOXES (types.rs).
MAX_HITBOXES = 8
MAX_HURTBOXES = 20   # v15 (16 en v13/v14) — idem MAX_HURTBOXES (types.rs)

# DIAGNOSTIC TEMPORAIRE (2026-07-23) — voir DIAG_BO_MAX côté Rust
# (types.rs). DOIT rester synchronisé.
DIAG_BO_MAX = 16

# Signature complète (magic + version) cherchée en un bloc de 8 octets,
# plutôt que magic seul (4 octets) — réduit fortement les faux positifs
# coïncidentaux, et permet à connect() de ne plus avoir à valider la
# version après coup (déjà garanti par la recherche elle-même).
SIGNATURE = MAGIC_BYTES + PROTOCOL_VERSION.to_bytes(4, byteorder="little")


# ------------------------------------------------------------------ #
#  Structures ctypes — miroir EXACT de types.rs                       #
# ------------------------------------------------------------------ #

class _HitboxData(ctypes.Structure):
    # Miroir de HitboxData (types.rs, v12). Coordonnées MONDE.
    _fields_ = [
        ("active", ctypes.c_int32),
        ("x1", ctypes.c_float), ("y1", ctypes.c_float),
        ("x2", ctypes.c_float), ("y2", ctypes.c_float),
        ("size", ctypes.c_float), ("power", ctypes.c_float),
        ("angle", ctypes.c_int32), ("kbg", ctypes.c_int32),
        ("fkb", ctypes.c_int32), ("bkb", ctypes.c_int32),
    ]


class _HurtboxData(ctypes.Structure):
    # Miroir de HurtboxData (types.rs, v13). Capsule en coordonnées MONDE.
    _fields_ = [
        ("x1", ctypes.c_float), ("y1", ctypes.c_float),
        ("x2", ctypes.c_float), ("y2", ctypes.c_float),
        ("size", ctypes.c_float),
    ]


class _FighterData(ctypes.Structure):
    _fields_ = [
        ("pos_x", ctypes.c_float), ("pos_y", ctypes.c_float),
        ("vel_x", ctypes.c_float), ("vel_y", ctypes.c_float),
        ("prev_vel_x", ctypes.c_float), ("prev_vel_y", ctypes.c_float),
        ("damage", ctypes.c_float),
        # stocks retiré : le mod ne peut pas le lire directement (voir
        # BUILD.md). death_count est incrémenté par le mod à chaque
        # mort détectée ; ModBridge/SmashEnv calcule stocks_restants =
        # max_stocks - death_count côté Python.
        ("death_count", ctypes.c_int32),
        ("prev_status", ctypes.c_int32),  # interne au mod, ignoré côté Python
        ("status", ctypes.c_int32), ("facing", ctypes.c_float),
        # ID réel du personnage (FIGHTER_KIND_*), lu directement du
        # moteur — plus fiable qu'une valeur YAML qui peut devenir
        # fausse si le joueur change de perso sans mettre à jour la
        # config. -1 = jamais lu / erreur.
        ("character_kind", ctypes.c_int32),
        ("on_ground", ctypes.c_int32), ("in_air", ctypes.c_int32),
        ("on_ledge", ctypes.c_int32), ("fastfalling", ctypes.c_int32),
        ("landing", ctypes.c_int32), ("can_act", ctypes.c_int32),
        ("jumps_left", ctypes.c_int32), ("air_dodge_used", ctypes.c_int32),
        ("is_attacking", ctypes.c_int32), ("hitbox_active", ctypes.c_int32),
        ("in_endlag", ctypes.c_int32),
        ("shield_active", ctypes.c_int32), ("shield_health", ctypes.c_float),
        ("invincible", ctypes.c_int32),
        ("in_hitstun", ctypes.c_int32), ("hitstun_frames", ctypes.c_int32),
        ("resource_1", ctypes.c_float), ("resource_2", ctypes.c_float),
        ("resource_3", ctypes.c_float),
        # FIGHTER_STATUS_KIND_FALL_SPECIAL (status=16) confirmé empiriquement
        # le 2026-07-20 — remplace l'ancien champ _pad réservé. Voir
        # smash_env.py pour son utilisation (détection recovery/helpless).
        ("is_helpless", ctypes.c_int32),
        # AJOUTÉ v9 (2026-08-09) : hash40 BRUT du coup/animation en cours.
        # DÉCODÉ maintenant via current_move_slot ci-dessous (v10).
        ("motion_kind_hash", ctypes.c_uint64),
        # AJOUTÉ v10 (2026-08-09, round 2) : index dans MOVE_SLOT_NAMES
        # (character_knowledge.py) — -1 = pas de correspondance connue.
        # Table VÉRIFIÉE contre de vrais dumps motion_list.bin, voir
        # reader.rs (MOVE_SLOT_CANDIDATES) pour le détail complet.
        ("current_move_slot", ctypes.c_int32),
        # AJOUTÉ v11 (2026-08-13, round 4) : frame courante dans
        # l'animation active. Type CONFIRMÉ f32 par la doc officielle
        # (contrairement à motion_kind() dont le type était incertain).
        ("motion_frame", ctypes.c_float),
        # AJOUTÉ v12 (2026-12-20) : voir types.rs (bloc v12).
        ("hit_status", ctypes.c_int32),
        ("n_hitboxes", ctypes.c_int32),
        ("hip_x", ctypes.c_float), ("hip_y", ctypes.c_float),
        ("hitboxes", _HitboxData * MAX_HITBOXES),
        # AJOUTÉ v13 (2026-12-20) : hurtbox (voir types.rs, bloc v13).
        ("n_hurtboxes", ctypes.c_int32),
        ("hurt_scale", ctypes.c_float),   # v14 : échelle monde des os (Mario 1.0, Bowser ~0.81)
        ("hurtboxes", _HurtboxData * MAX_HURTBOXES),
        # AJOUTÉ v17 (2026-12-20) : inputs du joueur (ControlModule), voir
        # types.rs (bloc v17). Bits de pad_buttons = CONTROL_PAD_BUTTON_*.
        ("pad_buttons", ctypes.c_uint32),
        ("pad_pressed", ctypes.c_uint32),
        ("pad_stick_x", ctypes.c_float), ("pad_stick_y", ctypes.c_float),
        ("pad_sub_x", ctypes.c_float), ("pad_sub_y", ctypes.c_float),
        ("pad_cmd_cat1", ctypes.c_int32),
        ("_pad_input", ctypes.c_int32),
        # AJOUTÉ v19 (2026-12-21) : frame data LIVE du coup en cours, voir
        # types.rs (bloc v19) et smash_env.py (_frame_data_features()).
        ("actionable", ctypes.c_int32),        # test du Training Modpack
        ("motion_end_frame", ctypes.c_float),  # MotionModule::end_frame
        ("motion_rate", ctypes.c_float),       # MotionModule::rate
        ("cancel_frame", ctypes.c_float),      # get_cancel_frame (0 = aucune)
        ("hitstun_left", ctypes.c_float),      # DAMAGE_REACTION_FRAME
        ("shieldstun_left", ctypes.c_float),   # GUARD_DAMAGE STIFF_FRAME (0 hors shieldstun)
    ]


class _ProjectileData(ctypes.Structure):
    _fields_ = [
        ("active", ctypes.c_int32), ("owner", ctypes.c_int32),
        ("pos_x", ctypes.c_float), ("pos_y", ctypes.c_float),
        ("vel_x", ctypes.c_float), ("vel_y", ctypes.c_float),
        ("category", ctypes.c_int32), ("lifetime", ctypes.c_int32),
        ("kind", ctypes.c_int32),
        # v16 : hitbox du projectile (coordonnées monde, comme FighterData)
        ("n_hitboxes", ctypes.c_int32),
        ("hitboxes", _HitboxData * MAX_PROJECTILE_HITBOXES),
    ]


class RLBridgeData(ctypes.Structure):
    _fields_ = [
        ("magic", ctypes.c_uint32), ("version", ctypes.c_uint32),
        ("frame", ctypes.c_uint32), ("match_active", ctypes.c_int32),
        ("stage_id", ctypes.c_int32),
        ("p1", _FighterData), ("p2", _FighterData),
        ("projectile_count", ctypes.c_int32),
        ("projectiles", _ProjectileData * MAX_PROJECTILES),
        # --- DIAGNOSTIC TEMPORAIRE (2026-07-23, voir diag_scan_projectiles.py) ---
        ("diag_bo_count", ctypes.c_int32),
        ("diag_bo_ids", ctypes.c_int32 * DIAG_BO_MAX),
        ("diag_bo_kinds", ctypes.c_int32 * DIAG_BO_MAX),
        # --- LOCKSTEP (v18, 2026-12-21) — voir lockstep.rs ---
        ("lockstep_enabled", ctypes.c_uint32),     # écrit par Python
        ("lockstep_release", ctypes.c_uint32),     # écrit par Python
        ("lockstep_waiting", ctypes.c_uint32),     # écrit par le mod (0xFFFFFFFF = pas bloqué)
        ("lockstep_timeout_ms", ctypes.c_uint32),  # écrit par Python
        ("lockstep_timeouts", ctypes.c_uint32),    # écrit par le mod
    ]


_OFF_LS_ENABLED = RLBridgeData.lockstep_enabled.offset
_OFF_LS_RELEASE = RLBridgeData.lockstep_release.offset
_OFF_LS_WAITING = RLBridgeData.lockstep_waiting.offset
_OFF_LS_TIMEOUT = RLBridgeData.lockstep_timeout_ms.offset


# ------------------------------------------------------------------ #
#  COMPATIBILITÉ mod v18 (2026-12-21)                                  #
# ------------------------------------------------------------------ #
# Ce Python (v19) accepte aussi un .nro v18 encore déployé : relancer
# l'entraînement AVANT d'avoir recompilé/déployé le mod v19 ne casse rien.
# La lecture v18 (2728 o) est recopiée dans un RLBridgeData v19 ; les 6
# champs de frame data absents restent neutres (actionable = can_act,
# motion_rate = 1, le reste à 0 -> features frame data quasi nulles).
# Les offsets lockstep v18 sont utilisés pour les écritures.
LEGACY_PROTOCOL_VERSION = 18
_N_FRAME_DATA_FIELDS = 6
_FighterDataV18 = type("_FighterDataV18", (ctypes.Structure,),
                       {"_fields_": _FighterData._fields_[:-_N_FRAME_DATA_FIELDS]})
RLBridgeDataV18 = type("RLBridgeDataV18", (ctypes.Structure,), {"_fields_": [
    (n, _FighterDataV18 if n in ("p1", "p2") else t) for n, t in RLBridgeData._fields_]})
assert ctypes.sizeof(_FighterDataV18) == 952 and ctypes.sizeof(RLBridgeDataV18) == 2728

_LAYOUTS = {
    PROTOCOL_VERSION: dict(
        size=ctypes.sizeof(RLBridgeData),
        ls_enabled=_OFF_LS_ENABLED, ls_release=_OFF_LS_RELEASE,
        ls_waiting=_OFF_LS_WAITING, ls_timeout=_OFF_LS_TIMEOUT),
    LEGACY_PROTOCOL_VERSION: dict(
        size=ctypes.sizeof(RLBridgeDataV18),
        ls_enabled=RLBridgeDataV18.lockstep_enabled.offset,
        ls_release=RLBridgeDataV18.lockstep_release.offset,
        ls_waiting=RLBridgeDataV18.lockstep_waiting.offset,
        ls_timeout=RLBridgeDataV18.lockstep_timeout_ms.offset),
}
_SIGNATURES = [(v, MAGIC_BYTES + v.to_bytes(4, byteorder="little"))
               for v in (PROTOCOL_VERSION, LEGACY_PROTOCOL_VERSION)]

_FD_SIZE_V18 = ctypes.sizeof(_FighterDataV18)
_TAIL_V18 = RLBridgeDataV18.projectile_count.offset
_TAIL_V19 = RLBridgeData.projectile_count.offset


def _from_v18(raw: bytes) -> RLBridgeData:
    """Lecture d'un mod v18 -> RLBridgeData v19 (frame data neutre)."""
    out = RLBridgeData()
    base = ctypes.addressof(out)
    p1_old, p2_old = RLBridgeDataV18.p1.offset, RLBridgeDataV18.p2.offset
    ctypes.memmove(base, raw[:p1_old], p1_old)
    ctypes.memmove(base + RLBridgeData.p1.offset, raw[p1_old:p1_old + _FD_SIZE_V18], _FD_SIZE_V18)
    ctypes.memmove(base + RLBridgeData.p2.offset, raw[p2_old:p2_old + _FD_SIZE_V18], _FD_SIZE_V18)
    tail = raw[_TAIL_V18:]
    ctypes.memmove(base + _TAIL_V19, tail, len(tail))
    for f in (out.p1, out.p2):
        f.actionable = f.can_act
        f.motion_rate = 1.0
    return out


# ------------------------------------------------------------------ #
#  HITSTUN MANQUANT (2026-12-22)                                       #
# ------------------------------------------------------------------ #
# is_hitstun_status() du mod (reader.rs) oublie quatre status : un coup
# FAIBLE qui touche ou soulève sans culbute met la cible en DAMAGE_AIR,
# lu "in_hitstun=0, can_act=1" alors qu'elle ne peut rien faire. C'est
# l'état des combos à bas % (projection bas, nair, up air). Mesuré sur 4
# enregistrements de Mehdi : 1224 frames en 0x48, in_hitstun=0 sur 100 %.
# Valeurs vérifiées dans skyline-smash@258a566 src/lua_const.rs.
# Corrigé ici plutôt que dans le mod : aucune recompilation.
# `actionable` (v19) évite de bloquer l'IA si le status dure plus
# longtemps que le hitstun. Avec un mod v18, actionable = can_act = 1
# dans ces status : comportement inchangé.
_MISSING_HITSTUN_STATUSES = frozenset({
    0x48,   # DAMAGE_AIR
    0x4C,   # DAMAGE_FLY_REFLECT_LR (rebond sur un mur)
    0x4D,   # DAMAGE_FLY_REFLECT_U  (plafond)
    0x4E,   # DAMAGE_FLY_REFLECT_D  (sol)
})


def _fix_missing_hitstun(f) -> None:
    if f.status in _MISSING_HITSTUN_STATUSES and not f.actionable:
        f.in_hitstun = 1
        f.can_act = 0


class _MBI(ctypes.Structure):
    _fields_ = [
        ("BaseAddress", ctypes.c_ulonglong), ("AllocationBase", ctypes.c_ulonglong),
        ("AllocationProtect", ctypes.c_ulong), ("RegionSize", ctypes.c_ulonglong),
        ("State", ctypes.c_ulong), ("Protect", ctypes.c_ulong), ("Type", ctypes.c_ulong),
    ]

MEM_COMMIT = 0x1000
# PAGE_READONLY(0x02) et PAGE_EXECUTE_READ(0x20) exclus : RL_BRIDGE.frame
# s'incrémente à chaque frame, donc sa mémoire est FORCÉMENT writable.
WRITABLE   = {0x04, 0x40}  # PAGE_READWRITE, PAGE_EXECUTE_READWRITE

# ANCIEN FILTRE ABANDONNÉ (bug identifié via diag_search_large_only.py) :
# on excluait les régions >= 100 Mo en supposant qu'un plugin Skyline
# vivait forcément dans une petite allocation séparée. FAUX : la vraie
# structure active vit dans le même genre de gros bloc de RAM Switch
# émulée que les données du jeu (positions, dégâts) — exactement là où
# ce filtre cherchait à NE PAS regarder. Sans ce filtre, chaque scan
# tombait sur une copie figée non pertinente dans une petite région et
# s'arrêtait là, sans jamais atteindre la vraie donnée.
#
# NOUVELLE STRATÉGIE : ne plus filtrer par taille du tout. À la place,
# chaque correspondance magic+version est VALIDÉE avant d'être acceptée
# (le champ frame doit changer entre deux lectures rapprochées). Une
# correspondance figée est ignorée et le scan continue au-delà,
# jusqu'à trouver une copie vraiment active.
LIVENESS_CHECK_DELAY = 0.05  # secondes entre les deux lectures de frame


def _is_live(pm: pymem.Pymem, addr: int, version: int = PROTOCOL_VERSION) -> bool:
    """
    Vérifie qu'une correspondance magic+version correspond à une
    structure VRAIMENT active (frame change), pas une copie figée
    (fichier .nro mappé statiquement, ou reliquat d'une session
    précédente). frame est à l'offset 8 (après magic:u32 + version:u32).
    """
    try:
        f1 = int.from_bytes(pm.read_bytes(addr + 8, 4), byteorder="little")
        time.sleep(LIVENESS_CHECK_DELAY)
        f2 = int.from_bytes(pm.read_bytes(addr + 8, 4), byteorder="little")
        if f1 != f2:
            return True
        # v18 : jeu figé PAR LE LOCKSTEP (Python précédent arrêté pendant
        # que le jeu l'attendait) — vivant, juste en pause.
        lay = _LAYOUTS[version]
        enabled = int.from_bytes(pm.read_bytes(addr + lay["ls_enabled"], 4), byteorder="little")
        waiting = int.from_bytes(pm.read_bytes(addr + lay["ls_waiting"], 4), byteorder="little")
        return enabled == 1 and waiting == f2
    except Exception:
        return False


class ModBridge:
    """Unique source de vérité pour l'état du jeu. Pas de fallback pymem."""

    STRUCT_SIZE = ctypes.sizeof(RLBridgeData)

    def __init__(self):
        self._pm: Optional[pymem.Pymem] = None
        self._address: int = 0
        self._connected: bool = False
        self._version: int = PROTOCOL_VERSION
        self._found_version: int = PROTOCOL_VERSION
        self._layout = _LAYOUTS[PROTOCOL_VERSION]

    def _decode(self, raw: bytes) -> RLBridgeData:
        if self._version == PROTOCOL_VERSION:
            out = RLBridgeData.from_buffer_copy(raw)
        else:
            out = _from_v18(raw)
        _fix_missing_hitstun(out.p1)
        _fix_missing_hitstun(out.p2)
        # Spéciaux aériens absents de la table du mod (2026-12-25).
        fix_special_slot(out.p1)
        fix_special_slot(out.p2)
        return out

    def connect(self, pm: pymem.Pymem, timeout_s: float = 300.0, retry_interval_s: float = 2.0) -> bool:
        """
        Scanne pour trouver le mod, avec retry pendant que le jeu charge.

        Le mod écrit ses magic bytes dès l'exécution de son main() —
        c'est-à-dire dès que Ryujinx a fini de charger et d'exécuter le
        .nro, PAS quand un match commence. Mais entre "Ryujinx vient de
        démarrer" et "le .nro a fini de s'initialiser", il y a un délai
        (chargement du jeu, init Skyline). Un scan trop précoce peut
        donc échouer simplement par timing — d'où la boucle de retry
        plutôt qu'un scan unique qui abandonnerait trop tôt.

        Chaque tentative de _scan() a elle-même un budget de temps
        (max 90s) : Ryujinx peut contenir plusieurs Go de grosses
        régions à parcourir (RAM Switch émulée), donc UNE tentative
        peut légitimement prendre du temps — mais on la borne pour que
        le retry reste possible plutôt que de bloquer indéfiniment.

        Une fois connecté, plus AUCUN scan n'est refait — read() est un
        simple memcpy à une adresse déjà connue.
        """
        self._pm = pm
        self._connected = False

        logger.info(f"🔍 Recherche du mod smash_rl_bridge (jusqu'à {timeout_s:.0f}s)...")
        start = time.time()
        attempt = 0
        PER_ATTEMPT_BUDGET = 90.0

        while time.time() - start < timeout_s:
            attempt += 1
            attempt_deadline = min(time.time() + PER_ATTEMPT_BUDGET, start + timeout_s)
            addr = self._scan(deadline=attempt_deadline)
            if addr != 0:
                break
            elapsed = time.time() - start
            logger.info(f"   Tentative {attempt} — pas encore trouvé ({elapsed:.0f}s écoulées), le jeu charge peut-être encore...")
            time.sleep(retry_interval_s)
        else:
            logger.error(
                "❌ Mod introuvable après tous les essais.\n"
                "   • Le .nro est-il dans mods/contents/<TitleID>/romfs/skyline/plugins/ ?\n"
                "   • Les mods sont-ils activés dans Ryujinx (clic droit → Manage Mods) ?\n"
                "   • Regarde le FICHIER de log Ryujinx (File > Open Logs Folder), pas\n"
                "     que la fenêtre console — cherche 'SmashRL' ou 'smash_rl_bridge' dedans.\n"
                "   • Le .nro garde normalement le préfixe 'lib' (convention cdylib de\n"
                "     Rust) — c'est attendu, PAS une erreur à corriger.\n"
                "   • Vérifie la date de dernière modification du .nro déployé : correspond-elle\n"
                "     bien au dernier 'cargo skyline build' (pas un ancien .nro resté en place) ?"
            )
            return False

        try:
            self._version = self._found_version
            self._layout = _LAYOUTS[self._version]
            raw  = pm.read_bytes(addr, self._layout["size"])
            data = self._decode(raw)
        except Exception as e:
            logger.error(f"Lecture initiale échouée : {e}")
            return False

        # Pas besoin de revalider data.version ici : _scan() ne renvoie
        # que des adresses où la signature magic+version=PROTOCOL_VERSION
        # a déjà été trouvée ET validée comme vivante (frame qui change).

        self._address   = addr
        self._connected = True
        # Un Python précédent a pu laisser le jeu en pause (lockstep) :
        # on repart en jeu libre, step() réactivera si configuré.
        self.set_lockstep(False)
        logger.info(f"✅ Mod connecté à 0x{addr:016X} — v{self._version}, struct={self._layout['size']}o")
        if self._version != PROTOCOL_VERSION:
            logger.warning(
                f"⚠️  Mod v{self._version} détecté (Python attend v{PROTOCOL_VERSION}) : "
                "tout marche, mais la frame data live reste neutre tant que le .nro "
                "v19 n'est pas recompilé et déployé (frame_data_v19/LISEZMOI.md).")
        return True

    def is_connected(self) -> bool:
        return self._connected

    def read(self) -> Optional[RLBridgeData]:
        """Un seul memcpy. Appelé chaque step() — doit rester rapide."""
        if not self._connected or self._pm is None:
            return None
        try:
            raw = self._pm.read_bytes(self._address, self._layout["size"])
            return self._decode(raw)
        except Exception as e:
            logger.debug(f"Lecture échouée : {e}")
            self._connected = False
            return None

    # ------------------------------------------------------------ #
    #  LOCKSTEP (v18, 2026-12-21) — voir lockstep.rs                 #
    # ------------------------------------------------------------ #
    def _write_u32(self, offset: int, value: int) -> bool:
        if not self._connected or self._pm is None:
            return False
        try:
            self._pm.write_bytes(self._address + offset,
                                 int(value & 0xFFFFFFFF).to_bytes(4, "little"), 4)
            return True
        except Exception as e:
            logger.debug(f"Écriture lockstep échouée : {e}")
            return False

    def set_lockstep(self, enabled: bool, timeout_ms: int = 60_000) -> None:
        """Active/désactive le lockstep. Désactivé = jeu libre (v17)."""
        if enabled:
            self._write_u32(self._layout["ls_timeout"], timeout_ms)
        self._write_u32(self._layout["ls_enabled"], 1 if enabled else 0)

    def pause(self, timeout_ms: int = 60_000, wait_s: float = 0.3) -> bool:
        """Fige le jeu à la frame suivante, sans passer en mode lockstep
        (2026-12-21) : même mécanisme du mod (v18+), mais la frame
        autorisée reste la frame actuelle. resume() relance le jeu ;
        sans resume(), le mod le relance seul après timeout_ms.
        Retourne True si le mod confirme qu'il est bloqué."""
        state = self.read()
        if state is None:
            return False
        # release AVANT enabled : une vieille valeur de release plus
        # grande que frame laisserait passer des frames.
        self._write_u32(self._layout["ls_release"], int(state.frame))
        self.set_lockstep(True, timeout_ms)
        deadline = time.time() + wait_s
        while time.time() < deadline:
            state = self.read()
            if state is not None and state.lockstep_waiting == state.frame:
                return True
            time.sleep(0.001)
        return False

    def resume(self) -> None:
        """Relance le jeu après pause()."""
        self.set_lockstep(False)

    def lockstep_advance(self, target_frame: int, timeout_s: float = 0.5,
                         poll_interval_s: float = 0.0005,
                         timeout_ms: int = 60_000) -> Optional[RLBridgeData]:
        """Autorise le jeu jusqu'à `target_frame` puis attend qu'il y soit
        BLOQUÉ (frame >= target et lockstep_waiting == frame : P1 et P2
        complets). Active le lockstep s'il ne l'est pas (début, ou après
        un timeout du mod). Hors match (hook arrêté), rend la dernière
        lecture après timeout_s, comme wait_for_frame_advance()."""
        self._write_u32(self._layout["ls_release"], target_frame)
        state = self.read()
        if state is not None and state.lockstep_enabled == 0:
            self.set_lockstep(True, timeout_ms)
        start = time.time()
        last_state = state
        while time.time() - start < timeout_s:
            state = self.read()
            if state is not None:
                last_state = state
                if state.frame >= target_frame and (
                    state.lockstep_waiting == state.frame or state.lockstep_enabled == 0
                ):
                    return state
            time.sleep(poll_interval_s)
        return last_state

    def wait_for_frame_advance(self, since_frame: int, timeout_s: float = 0.5,
                                poll_interval_s: float = 0.001) -> Optional[RLBridgeData]:
        """
        Poll read() jusqu'à ce que state.frame ait dépassé since_frame,
        ou jusqu'au timeout (backlog point 11 — sync step() sur
        state.frame plutôt que sur le sleep() en temps réel).

        Pourquoi : PRESS_DURATION (input_sender.py) dort un temps FIXE
        en secondes (1/60s), en pariant que ça correspond à exactement
        une frame moteur. Rien ne garantit ce pari : charge machine
        variable, latence PostMessage, ou toute dérive entre l'horloge
        Python et la boucle interne de Ryujinx peuvent faire qu'un
        step() corresponde à 0, 1, ou 2 frames moteur réellement
        écoulées. Pour les mécaniques frame-perfect (distinguer un
        short-hop d'un full-hop, par exemple), cette dérive est le genre
        d'imprécision qui casse tout. Note : ceci est INDÉPENDANT du
        sujet FPS/vitesse déjà abandonné dans ce projet — on ne cherche
        pas ici à faire tourner le jeu plus vite, seulement à savoir
        AVEC CERTITUDE qu'au moins une frame moteur s'est écoulée avant
        de considérer le step() terminé.

        Si le timeout est atteint sans qu'aucune frame n'ait avancé
        (mod déconnecté, jeu figé...), retourne quand même la dernière
        lecture disponible plutôt que None — un state légèrement obsolète
        reste préférable à une step() qui plante purement et simplement.

        Args:
            since_frame     : valeur de state.frame AVANT l'action envoyée
            timeout_s        : budget max avant d'abandonner l'attente
            poll_interval_s  : délai entre deux lectures (memcpy, donc pas cher)

        Returns:
            Le premier RLBridgeData dont frame > since_frame, ou la
            dernière lecture obtenue si le timeout est atteint, ou None
            si aucune lecture n'a jamais réussi.
        """
        start = time.time()
        last_state: Optional[RLBridgeData] = None
        while time.time() - start < timeout_s:
            state = self.read()
            if state is not None:
                last_state = state
                if state.frame > since_frame:
                    return state
            time.sleep(poll_interval_s)

        if last_state is not None:
            logger.debug(
                f"wait_for_frame_advance : timeout après {timeout_s:.2f}s — "
                f"frame bloqué à {last_state.frame} (attendu > {since_frame})"
            )
        return last_state

    def _scan_pass(self, deadline: float, size_predicate, label: str) -> int:
        """
        Une passe de scan, filtrée par size_predicate(region_size) -> bool.
        Cherche la signature complète (magic+version, 8 octets), valide
        la vivacité de chaque correspondance (frame doit changer entre
        deux lectures à 50ms d'écart) avant de l'accepter.
        """
        BIG_CHUNK = 0x1000000  # 16 Mo — lecture opportuniste, déborde la région
        handle = self._pm.process_handle
        mbi    = _MBI()
        addr   = 0
        regions_checked  = 0
        calls_made       = 0
        candidates_tried = 0
        bytes_scanned    = 0
        t0 = time.time()

        def check_chunk(chunk: bytes, base: int):
            # v19 d'abord, puis v18 (compatibilité, voir _from_v18).
            nonlocal candidates_tried
            for version, sig in _SIGNATURES:
                start = 0
                while True:
                    idx = chunk.find(sig, start)
                    if idx < 0:
                        break
                    candidate_addr = base + idx
                    candidates_tried += 1
                    if _is_live(self._pm, candidate_addr, version):
                        logger.info(
                            f"   🎯 [{label}] Candidat vivant v{version} trouvé à 0x{candidate_addr:016X} "
                            f"(après {candidates_tried} candidat(s) testé(s))"
                        )
                        self._found_version = version
                        return candidate_addr
                    start = idx + 1
            return None

        while addr < 0x7FFF_FFFF_FFFF:
            if time.time() > deadline:
                logger.info(
                    f"   ⏱️  [{label}] Interrompu (délai) — {regions_checked} région(s), "
                    f"{calls_made} appel(s), {candidates_tried} candidat(s) testé(s), "
                    f"{bytes_scanned/1e6:.0f} Mo lus en {time.time()-t0:.0f}s"
                )
                return 0

            if not ctypes.windll.kernel32.VirtualQueryEx(
                handle, ctypes.c_ulonglong(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)
            ):
                break

            if (mbi.State == MEM_COMMIT and mbi.Protect in WRITABLE
                    and size_predicate(mbi.RegionSize)):
                regions_checked += 1
                if regions_checked % 500 == 0:
                    logger.info(
                        f"   ...[{label}] {regions_checked} région(s), {calls_made} "
                        f"appel(s), {candidates_tried} candidat(s) testé(s), "
                        f"{bytes_scanned/1e6:.0f} Mo lus ({time.time()-t0:.0f}s écoulées)"
                    )

                try:
                    chunk = self._pm.read_bytes(mbi.BaseAddress, BIG_CHUNK)
                    calls_made += 1
                    bytes_scanned += len(chunk)
                    found = check_chunk(chunk, mbi.BaseAddress)
                    if found is not None:
                        return found
                    nxt = mbi.BaseAddress + BIG_CHUNK - 8
                    addr = nxt if nxt > addr else addr + 0x1000
                    continue
                except Exception:
                    try:
                        chunk = self._pm.read_bytes(mbi.BaseAddress, mbi.RegionSize)
                        calls_made += 1
                        bytes_scanned += len(chunk)
                        found = check_chunk(chunk, mbi.BaseAddress)
                        if found is not None:
                            return found
                    except Exception:
                        pass

            nxt = mbi.BaseAddress + mbi.RegionSize
            addr = nxt if nxt > addr else addr + 0x1000

        logger.info(
            f"   [{label}] Terminé sans résultat vivant — {regions_checked} région(s), "
            f"{calls_made} appel(s), {candidates_tried} candidat(s) figé(s) ignoré(s), "
            f"{bytes_scanned/1e6:.0f} Mo lus en {time.time()-t0:.0f}s"
        )
        return 0

    def _scan(self, deadline: float = None) -> int:
        """
        Cherche la signature complète (magic+version) en DEUX PASSES,
        dans cet ordre précis, basé sur des preuves empiriques :

        1. GROSSES régions (>= 100 Mo) d'abord. Confirmé via
           diag_search_large_only.py : c'est là que vit la copie
           vraiment active, dans le même genre de bloc que la RAM
           Switch émulée utilisée par le jeu lui-même.

        2. Le reste (< 100 Mo) en repli seulement si la passe 1 échoue.
           Ces petites régions contiennent surtout des copies figées
           (fichier .nro mappé statiquement, jamais exécuté) qui
           faisaient perdre du temps quand elles étaient scannées en
           premier lors d'un parcours par adresse sans priorité.

        deadline (timestamp absolu) borne l'ensemble des deux passes.
        """
        if deadline is None:
            deadline = time.time() + 90.0

        # Budget : la moitié du temps restant pour les grosses régions
        # (là où on a la preuve que ça marche), le reste en repli.
        now = time.time()
        remaining = max(deadline - now, 1.0)
        pass1_deadline = now + remaining * 0.7

        addr = self._scan_pass(
            pass1_deadline,
            size_predicate=lambda size: size >= 100_000_000,
            label="grosses régions"
        )
        if addr != 0:
            return addr

        return self._scan_pass(
            deadline,
            size_predicate=lambda size: size < 100_000_000,
            label="petites régions"
        )
