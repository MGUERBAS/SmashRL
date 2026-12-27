"""
SmashRL - Fiche du coup en cours (2026-12-25)
=============================================
Dit à l'IA QUEL coup est en cours, pour les deux joueurs. Avant, elle ne
recevait que status/500, les traits et le timing du coup : les trois
temps du side-B de Cloud ne se distinguaient que par leurs hitbox.

Corrige aussi les spéciaux AÉRIENS : MOVE_SLOT_CANDIDATES (reader.rs) ne
contient aucun nom "special_air_*", donc current_move_slot valait -1
pendant tout spécial en l'air. fix_special_slot() retrouve le slot depuis
motion_kind_hash, sans recompiler le mod.

Les noms d'animation viennent de config/special_motions.json (dump
WuBoytH/SSBU-Dumped-Motion-Lists), les types de config/special_types.yaml.
hash40(nom) = (longueur << 32) | crc32(nom), vérifié en jeu le 2026-08-12.
Fichier absent -> fiche réduite au slot du mod, aucun crash.
"""

from __future__ import annotations

import json
import re
import zlib
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional

import yaml

from ai.character_knowledge import (
    MOVE_SLOT_NAMES, N_MOVE_SHEET_FEATURES, character_key_from_kind,
)
from utils.logger import get_logger

logger = get_logger(__name__)

_CONFIG = Path(__file__).resolve().parent.parent / "config"
MOTIONS_FILE = _CONFIG / "special_motions.json"
TYPES_FILE = _CONFIG / "special_types.yaml"

# Terry et Kazuya : special_f / special_b = side-B avant / arrière.
_DIR_TO_SLOT = {
    "n": "neutral_special", "s": "side_special", "f": "side_special",
    "b": "side_special", "hi": "up_special", "lw": "down_special",
}
_SLOT_TO_LETTER = {
    MOVE_SLOT_NAMES.index("neutral_special"): "n",
    MOVE_SLOT_NAMES.index("side_special"): "s",
    MOVE_SLOT_NAMES.index("up_special"): "u",
    MOVE_SLOT_NAMES.index("down_special"): "d",
}
_NAME_RE = re.compile(r"special_(air_)?(n|s|f|b|hi|lw)(?:_?(\d+))?(?:_(.+))?$")


class SpecialMotion(NamedTuple):
    slot: int        # index dans MOVE_SLOT_NAMES
    step: int        # numéro dans le nom (special_s2 -> 2), 0 si aucun
    phase: int       # 0 = coup lui-même, 1 = départ, 2 = tenue/boucle, 3 = fin
    air: bool        # version aérienne
    moves: bool      # l'animation déplace le perso


def hash40(name: str) -> int:
    return (len(name) << 32) | (zlib.crc32(name.encode()) & 0xFFFFFFFF)


def parse_motion(name: str, moves: bool = False) -> Optional[SpecialMotion]:
    m = _NAME_RE.match(name)
    if m is None:
        return None
    air, direction, step, rest = m.groups()
    words = set((rest or "").split("_"))
    if words & {"start"}:
        phase = 1
    elif words & {"hold", "loop", "charge", "max", "wait"}:
        phase = 2
    elif words & {"end", "landing", "cancel", "fail", "miss"}:
        phase = 3
    else:
        phase = 0
    return SpecialMotion(MOVE_SLOT_NAMES.index(_DIR_TO_SLOT[direction]),
                         int(step or 0), phase, bool(air), moves)


_motions: Optional[Dict[int, Dict[int, SpecialMotion]]] = None
_types: Optional[dict] = None


def _load() -> None:
    global _motions, _types
    motions: Dict[int, Dict[int, SpecialMotion]] = {}
    types: dict = {}
    try:
        with open(MOTIONS_FILE, encoding="utf-8") as fh:
            raw = json.load(fh)
        for kind, entry in raw.items():
            if kind.startswith("_"):
                continue
            moving = set(entry["move"])
            parsed = ((n, parse_motion(n, n in moving)) for n in entry["special"])
            motions[int(kind)] = {hash40(n): p for n, p in parsed if p is not None}
        with open(TYPES_FILE, encoding="utf-8") as fh:
            types = yaml.safe_load(fh) or {}
        logger.info(f"Fiche des coups spéciaux chargée : {len(motions)} persos")
    except (OSError, ValueError, KeyError, yaml.YAMLError) as exc:
        logger.warning(f"⚠️  Fiche des coups spéciaux incomplète ({exc})")
    _motions, _types = motions, types


def special_motion(f) -> Optional[SpecialMotion]:
    """Spécial en cours de ce fighter, ou None."""
    if _motions is None:
        _load()
    return _motions.get(int(f.character_kind), {}).get(int(f.motion_kind_hash) & 0xFFFFFFFFFF)


def fix_special_slot(f) -> None:
    """Complète current_move_slot quand le mod n'a pas reconnu un spécial."""
    if f.current_move_slot == -1:
        sm = special_motion(f)
        if sm is not None:
            f.current_move_slot = sm.slot


def move_sheet_features(f) -> List[float]:
    """
    N_MOVE_SHEET_FEATURES (35) valeurs 0/1 pour le fighter f :
      [0-23]  coup en cours (one-hot MOVE_SLOT_NAMES, tout à 0 si aucun)
      puis, seulement pendant un spécial :
      [24-26] temps ou variante 1, 2, 3 et plus (side-B 1/2/3 de Cloud)
      [27-29] départ, tenue ou charge, fin
      [30]    version aérienne
      [31]    l'animation déplace le perso
      [32]    réappuyer peut lancer la suite
      [33]    projectile
      [34]    téléportation
    """
    out = [0.0] * N_MOVE_SHEET_FEATURES
    slot = int(f.current_move_slot)
    if 0 <= slot < len(MOVE_SLOT_NAMES):
        out[slot] = 1.0
    sm = special_motion(f)
    if sm is None:
        return out
    base = len(MOVE_SLOT_NAMES)
    if sm.step > 0:
        out[base + min(sm.step, 3) - 1] = 1.0
    if sm.phase > 0:
        out[base + 2 + sm.phase] = 1.0
    out[base + 6] = float(sm.air)
    out[base + 7] = float(sm.moves)
    key, letter = character_key_from_kind(int(f.character_kind)), _SLOT_TO_LETTER[sm.slot]
    n_steps = (_types.get("chain", {}).get(key) or {}).get(letter, 0)
    out[base + 8] = float(sm.phase == 0 and max(sm.step, 1) < n_steps)
    out[base + 9] = float(letter in (_types.get("projectile", {}).get(key) or ""))
    out[base + 10] = float(letter in (_types.get("teleport", {}).get(key) or ""))
    return out
