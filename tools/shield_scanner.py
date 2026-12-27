"""
SmashRL - Shield Scanner v3
============================
Trouve l'offset de shield_health en réutilisant EXACTEMENT la même
classe MemoryReader que la production (memory_reader.py).

Pourquoi une v3 alors qu'il existe déjà shield_diag.py / shield_diag2.py /
shield_live.py :
  Ces scripts recalculent leur propre base address avec une logique
  "plus grande région ≥ 1 Go" qui peut tomber sur la mauvaise région
  quand plusieurs régions de même taille existent (cas réel observé :
  des dizaines de régions de 256 Mo identiques dans les logs récents).
  MemoryReader._find_base_by_scanning() + _pick_validated_base() sont
  plus robustes car ils valident p1_damage ET p1_stocks ensemble avant
  de choisir une région — c'est cette même validation qu'on réutilise
  ici, garantissant que la base trouvée pendant le diagnostic est
  EXACTEMENT celle que la production utilisera pendant l'entraînement.

Stratégie (diff de snapshots, sans hypothèse sur le type) :
  1. Attache via MemoryReader (même code qu'en production)
  2. Snapshot A — bouclier PLEIN, jeu en pause
  3. Tu vides le bouclier (ZL), repauses pendant qu'il est encore réduit
  4. Snapshot B
  5. Garde les adresses dont la valeur a baissé, dans le voisinage des
     ancres déjà connues (p1_damage, p1_stocks...)
  6. Confirmation visuelle obligatoire en live avant toute sauvegarde

Utilisation :
    py -3.13 tools/shield_scanner.py

⚠️  ADMINISTRATEUR requis (lecture mémoire d'un autre processus).
"""

import sys
import struct
import time
import yaml
from pathlib import Path
from typing import Optional, Dict, Tuple

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import ctypes
from emulator.memory_reader import MemoryReader, DEFAULT_ADDRESSES_FILE
from utils.logger import get_logger

logger = get_logger(__name__, level="INFO")

OUTPUT_FILE = DEFAULT_ADDRESSES_FILE

# Valeur documentée du shield au repos dans SSBU (SmashWiki / ssbwiki.com/Shield)
SHIELD_REST_VALUE = 50.0
SHIELD_TOLERANCE  = 2.0   # marge pour arrondis internes Ryujinx

# Fenêtre de recherche autour de chaque ancre connue, en octets.
# Élargie progressivement si rien n'est trouvé à la fenêtre précédente.
WINDOW_SIZES = [0x1000, 0x4000, 0x10000, 0x40000]


def is_admin() -> bool:
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def read_float(pm, addr: int) -> Optional[float]:
    try:
        return struct.unpack("<f", pm.read_bytes(addr, 4))[0]
    except Exception:
        return None


def snapshot_window(pm, base: int, anchor_offsets: Dict[str, int],
                     window: int) -> Dict[int, float]:
    """
    Lit tous les floats octet-par-octet dans ±window autour de chaque
    ancre connue (p1_damage, p1_stocks, etc.), filtrés sur la plage
    plausible pour un shield (proche de SHIELD_REST_VALUE au départ,
    mais on élargit après le premier snapshot pour suivre la baisse).

    Returns:
        Dict {adresse_absolue: valeur_float}
    """
    result: Dict[int, float] = {}
    for name, offset in anchor_offsets.items():
        if offset == 0:
            continue
        anchor_addr = base + offset
        start = anchor_addr - window
        size  = window * 2
        try:
            data = pm.read_bytes(start, size)
        except Exception:
            logger.debug(f"   Lecture voisinage '{name}' échouée (ancre 0x{offset:08X})")
            continue

        for i in range(0, len(data) - 4):
            raw = data[i:i + 4]
            try:
                val = struct.unpack("<f", raw)[0]
            except struct.error:
                continue
            if val != val:  # NaN
                continue
            # Plage large : 0 à 60 couvre le shield plein (50) et vidé (0+)
            if 0.0 <= val <= 60.0:
                result[start + i] = val

    return result


def monitor_candidate(pm, address: int, duration: float = 10.0):
    """Affiche la valeur d'une adresse en live pour confirmation visuelle."""
    print(f"\n  Monitoring en live pendant {duration:.0f}s — ")
    print("  tiens ZL pour voir baisser, relâche pour voir remonter vers 50.")
    input("  [Entrée pour démarrer]")

    start = time.time()
    try:
        while time.time() - start < duration:
            val = read_float(pm, address)
            disp = f"{val:6.2f}" if val is not None else "  ???"
            print(f"\r  shield_health = {disp}    ", end="", flush=True)
            time.sleep(1 / 30)
    except KeyboardInterrupt:
        pass
    print()


def save_offset(player: str, offset: int):
    """Sauvegarde l'offset trouvé dans memory_addresses.yaml."""
    data = {}
    path = Path(OUTPUT_FILE)
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    data.setdefault("offsets", {})
    field = f"p{player}_shield_health"
    data["offsets"][field] = hex(offset)

    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True)

    logger.info(f"💾 {field} → 0x{offset:08X} sauvegardé dans {OUTPUT_FILE}")


def main():
    print("\n" + "=" * 60)
    print("  SmashRL — Shield Scanner v3 (base address de production)")
    print("=" * 60)

    if not is_admin():
        print("\n❌ Lance ce script en ADMINISTRATEUR.")
        sys.exit(1)

    # --- Attachement via la même classe que la production ---
    reader = MemoryReader()
    if not reader.attach():
        print("\n❌ Impossible de s'attacher à Ryujinx.")
        print("   Lance une partie en cours avant de relancer ce script.")
        sys.exit(1)

    pm = reader._pm
    base = reader._addr.RYUJINX_BASE_OFFSET
    logger.info(f"Base address de production confirmée : 0x{base:016X}")

    # Ancres disponibles pour centrer la recherche (depuis le YAML +
    # les offsets dérivés automatiquement par SmashMemoryAddresses)
    anchors = {
        "p1_damage": reader._addr.P1_DAMAGE,
        "p1_pos_x":  reader._addr.P1_POS_X,
        "p1_facing": reader._addr.P1_FACING,
        "p2_damage": reader._addr.P2_DAMAGE,
        "p2_pos_x":  reader._addr.P2_POS_X,
        "p2_facing": reader._addr.P2_FACING,
    }
    anchors = {k: v for k, v in anchors.items() if v != 0}
    if not anchors:
        print("\n❌ Aucune ancre chargée — lance d'abord tools/memory_scanner.py "
              "pour obtenir p1_damage/p1_stocks.")
        sys.exit(1)
    logger.info(f"Ancres utilisées pour centrer la recherche : {list(anchors.keys())}")

    # --- Snapshot A : bouclier plein, jeu en pause ---
    print("\n  ── Snapshot A : bouclier PLEIN ──")
    print("  Mets la partie en PAUSE, P1 debout, bouclier relâché.")
    input("  [Entrée pour capturer A]")

    snap_a: Dict[int, float] = {}
    used_window = WINDOW_SIZES[-1]
    for window in WINDOW_SIZES:
        snap_a = snapshot_window(pm, base, anchors, window)
        # On ne garde que les valeurs proches du repos (~50) pour ce
        # premier snapshot : ça réduit le bruit avant le diff.
        near_rest = {a: v for a, v in snap_a.items()
                     if abs(v - SHIELD_REST_VALUE) <= SHIELD_TOLERANCE}
        logger.info(f"   Fenêtre ±0x{window:X} → {len(snap_a)} floats dans [0,60], "
                    f"{len(near_rest)} proches de {SHIELD_REST_VALUE}")
        if near_rest:
            snap_a = near_rest
            used_window = window
            break

    if not snap_a:
        print("\n❌ Aucun candidat trouvé même à la fenêtre la plus large.")
        print("   Vérifie que le bouclier de P1 est bien à 50 (pas déjà entamé).")
        sys.exit(1)

    print(f"\n  {len(snap_a)} candidat(s) à ≈{SHIELD_REST_VALUE} (fenêtre ±0x{used_window:X}).")

    # --- Action : vider partiellement le bouclier ---
    print("\n  ── Action : vide le bouclier ──")
    print("  1. Dépauses le jeu")
    print("  2. Tiens ZL jusqu'à ce que le bouclier soit visiblement à mi-chemin")
    print("  3. Repauses PENDANT que le bouclier est encore réduit (lâche ZL après)")
    input("  En pause avec bouclier partiellement vidé ? [Entrée]")

    # --- Snapshot B : relit uniquement les adresses de snap_a ---
    snap_b: Dict[int, float] = {}
    for addr in snap_a:
        val = read_float(pm, addr)
        if val is not None:
            snap_b[addr] = val

    # --- Diff : ne garde que ce qui a baissé ---
    survivors = {
        addr: (snap_a[addr], snap_b[addr])
        for addr in snap_a
        if addr in snap_b and snap_b[addr] < snap_a[addr] - 0.5
    }

    if not survivors:
        print("\n❌ Rien n'a baissé entre les deux snapshots.")
        print("   Le bouclier était-il vraiment plus petit visuellement au snapshot B ?")
        print("   Relance le script — la fenêtre s'élargira automatiquement si besoin.")
        sys.exit(1)

    sorted_survivors = sorted(survivors.items(), key=lambda kv: kv[1][0] - kv[1][1], reverse=True)

    print(f"\n  {len(sorted_survivors)} candidat(s) ayant baissé :")
    print(f"  {'':>4} {'Offset':>12} | {'Avant':>8} | {'Après':>8} | {'Baisse':>8}")
    print(f"  {'-'*4}-{'-'*12}-+-{'-'*8}-+-{'-'*8}-+-{'-'*8}")
    for i, (addr, (va, vb)) in enumerate(sorted_survivors[:15]):
        offset = addr - base
        print(f"  [{i:2d}] 0x{offset:08X}   | {va:8.2f} | {vb:8.2f} | {va - vb:8.2f}")

    while True:
        try:
            idx = int(input(f"\n  Index du bon candidat (0-{min(14, len(sorted_survivors)-1)}) ? : "))
            if 0 <= idx < len(sorted_survivors):
                break
        except ValueError:
            pass

    chosen_addr = sorted_survivors[idx][0]
    chosen_offset = chosen_addr - base

    # --- Confirmation visuelle obligatoire avant sauvegarde ---
    monitor_candidate(pm, chosen_addr, duration=10.0)

    answer = input("\n  La valeur affichée correspond-elle au bouclier de P1 ? (o/n) : ").strip().lower()
    if answer != "o":
        print("  Rejeté. Relance le script et choisis un autre index.")
        sys.exit(0)

    save_offset(player="1", offset=chosen_offset)

    print("\n" + "=" * 60)
    print("✅ p1_shield_health sauvegardé !")
    print("   Refais la même procédure pour P2 si besoin (manuellement,")
    print("   ou adapte ce script — P2 est généralement à p1_offset + 0x60")
    print("   d'après le pattern documenté dans memory_reader.py).")
    print("=" * 60)

    reader.detach()


if __name__ == "__main__":
    main()
