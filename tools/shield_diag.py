"""
SmashRL - Shield Health Diagnostic
===================================
Script standalone pour trouver l'adresse du shield health
en utilisant une approche INVERSE :

  Au lieu de chercher une valeur fixe (50.0) et espérer qu'elle bouge,
  on fait deux snapshots de la RAM entière — un bouclier plein, un bouclier
  partiellement vidé — et on cherche les adresses dont la valeur a BAISSÉ
  entre les deux.

  C'est la méthode la plus fiable quand l'approche par voisinage
  donne des faux positifs.

Utilisation :
    py -3.13 tools/shield_diag.py

⚠️  Admin requis.
"""

import sys
import struct
import time
import ctypes
import pymem
import pymem.process
from pathlib import Path
from typing import List, Tuple, Optional

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import yaml
from utils.logger import get_logger
logger = get_logger(__name__, level="DEBUG")

RYUJINX_PROCESS  = "Ryujinx.exe"
MIN_SWITCH_RAM   = 0x40000000   # 1 Go
CHUNK_SIZE       = 0x400000     # 4 Mo par chunk (plus petit = plus rapide à lire)
OUTPUT_FILE      = "config/memory_addresses.yaml"


class MEMORY_BASIC_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("BaseAddress",       ctypes.c_ulonglong),
        ("AllocationBase",    ctypes.c_ulonglong),
        ("AllocationProtect", ctypes.c_ulong),
        ("RegionSize",        ctypes.c_ulonglong),
        ("State",             ctypes.c_ulong),
        ("Protect",           ctypes.c_ulong),
        ("Type",              ctypes.c_ulong),
    ]

MEM_COMMIT     = 0x1000
PAGE_READWRITE = 0x04


def get_large_rw_region(pm: pymem.Pymem) -> Tuple[int, int]:
    """Retourne (base, size) de la plus grande région RW du processus."""
    handle  = pm.process_handle
    regions = []
    address = 0
    mbi     = MEMORY_BASIC_INFORMATION()

    while True:
        r = ctypes.windll.kernel32.VirtualQueryEx(
            handle, ctypes.c_ulonglong(address),
            ctypes.byref(mbi), ctypes.sizeof(mbi)
        )
        if not r:
            break
        if (mbi.State == MEM_COMMIT and mbi.Protect == PAGE_READWRITE
                and mbi.RegionSize >= MIN_SWITCH_RAM):
            regions.append((mbi.BaseAddress, mbi.RegionSize))
        address = mbi.BaseAddress + mbi.RegionSize
        if address >= 0x7FFFFFFFFFFF:
            break

    if not regions:
        return 0, 0
    regions.sort(key=lambda x: x[1], reverse=True)
    return regions[0]


def snapshot_region(pm: pymem.Pymem, base: int, size: int,
                    value_range: Tuple[float, float] = (0.0, 60.0)) -> dict:
    """
    Lit toute la RAM Switch et retourne un dict {adresse: valeur_float}
    pour chaque float dans value_range.

    On ne garde que les floats dans (0, 60) pour éviter de stocker
    des milliards d'entrées inutiles.
    """
    lo, hi   = value_range
    result   = {}
    n_chunks = size // CHUNK_SIZE

    print(f"  Lecture de {size / (1024**3):.1f} Go en {n_chunks} chunks...", flush=True)

    for i in range(n_chunks):
        addr = base + i * CHUNK_SIZE
        try:
            data = pm.read_bytes(addr, CHUNK_SIZE)
        except Exception:
            continue
        # Scan octet par octet pour ne rater aucune adresse non-alignée
        for j in range(0, len(data) - 4):
            raw = data[j:j + 4]
            val = struct.unpack("<f", raw)[0]
            if val != val:          # NaN
                continue
            if lo <= val <= hi:
                result[addr + j] = val
        if i % 16 == 0:
            print(f"\r  {(i/n_chunks)*100:.0f}%  ({len(result):,} candidats)", end="", flush=True)

    print(f"\r  100%  ({len(result):,} candidats trouvés dans ({lo}, {hi}))    ")
    return result


def find_shield_by_diff(pm: pymem.Pymem, base: int, size: int,
                        known_offsets: dict) -> Optional[int]:
    """
    Stratégie par différence de snapshots :

      1. Snapshot A — bouclier PLEIN (jeu en pause, ZL relâché)
      2. L'utilisateur dépauses, tient ZL jusqu'à ce que le bouclier
         soit partiellement vidé (visuellement ~mi-chemin), repauses
      3. Snapshot B
      4. On cherche les adresses où B < A - 1.0 (a baissé d'au moins 1 HP)
         ET A était dans (40, 55) — plage du shield au repos

    Pour accélérer, on ne scanne que le voisinage des adresses déjà
    connues (±0x100000) en priorité, et on fait un fallback RAM complète
    si rien n'est trouvé.
    """
    # Filtre sur les adresses proches des offsets déjà connus
    neighbor_addrs = set()
    WINDOW = 0x100000   # ±1 Mo autour de chaque ancre connue
    for name, offset in known_offsets.items():
        anchor_abs = base + offset
        for a in range(anchor_abs - WINDOW, anchor_abs + WINDOW, 1):
            neighbor_addrs.add(a)
    use_neighbors = len(neighbor_addrs) > 0

    def do_scan(restrict_to: Optional[set] = None) -> dict:
        """Scanne et retourne {adresse: valeur} pour les floats ≈50.0 (±1.5)."""
        result = {}
        n_chunks = size // CHUNK_SIZE
        for i in range(n_chunks):
            addr = base + i * CHUNK_SIZE
            try:
                data = pm.read_bytes(addr, CHUNK_SIZE)
            except Exception:
                continue
            for j in range(0, len(data) - 4):
                abs_addr = addr + j
                if restrict_to is not None and abs_addr not in restrict_to:
                    continue
                raw = data[j:j + 4]
                val = struct.unpack("<f", raw)[0]
                if val != val:
                    continue
                # Uniquement les valeurs proches de 50.0 (le max du shield)
                if abs(val - 50.0) <= 1.5:
                    result[abs_addr] = val
            if i % 16 == 0:
                print(f"\r  Scan {(i/n_chunks)*100:.0f}%  ({len(result):,} candidats)", end="", flush=True)
        print(f"\r  Scan 100%  ({len(result):,} candidats à ≈50.0)          ")
        return result

    # ── Snapshot A (bouclier plein) ──────────────────────────────────────
    print("\n  ── Snapshot A : bouclier PLEIN ──")
    print("  Mets la partie en PAUSE, bouclier relâché (valeur max).")
    input("  En pause ? [Entrée]")

    if use_neighbors:
        print(f"  Scan prioritaire dans le voisinage (±1 Mo des adresses connues)...")
        snap_a = do_scan(restrict_to=neighbor_addrs)
        if len(snap_a) < 5:
            print(f"  Peu de résultats dans le voisinage — scan RAM complète...")
            snap_a = do_scan(restrict_to=None)
    else:
        snap_a = do_scan(restrict_to=None)

    logger.info(f"Snapshot A : {len(snap_a):,} adresses dans (40, 55)")

    # ── L'utilisateur vide partiellement le bouclier ────────────────────
    print("\n  ── Action : vide le bouclier ──")
    print("  Dépauses le jeu.")
    print("  Tiens ZL JUSQU'À ce que le bouclier soit à environ mi-chemin")
    print("  (visuellement : bouclier réduit de moitié).")
    print("  Repauses PENDANT que le bouclier est encore petit.")
    print("  NE RELÂCHE PAS ZL AVANT DE REPAUSER.")
    input("  En pause avec bouclier partiellement vidé ? [Entrée]")

    # ── Snapshot B (bouclier vidé) ───────────────────────────────────────
    print("\n  ── Snapshot B : bouclier partiellement vidé ──")
    # Ne scanne que les adresses de snap_a pour gagner du temps
    print(f"  Lecture de {len(snap_a):,} adresses candidates...")
    snap_b = {}
    for i, (addr, _) in enumerate(snap_a.items()):
        try:
            raw = pm.read_bytes(addr, 4)
            val = struct.unpack("<f", raw)[0]
            if val == val:   # pas NaN
                snap_b[addr] = val
        except Exception:
            continue
        if i % 50000 == 0:
            print(f"\r  {i:,}/{len(snap_a):,}", end="", flush=True)
    print(f"\r  {len(snap_b):,} adresses relues          ")

    # ── Diff : A ≈ 50 ET B < A - 1.0 ───────────────────────────────────
    # On exige que val_a soit proche de 50 (le max documenté du shield).
    # Un faux positif qui partait de 51, 53... n'est pas un shield plein.
    SHIELD_MAX     = 50.0
    SHIELD_MAX_TOL = 1.5    # ±1.5 pour les arrondis Ryujinx (48.5–51.5)
    MIN_DROP       = 1.0    # doit avoir baissé d'au moins 1 HP

    survivors = {}
    for addr, val_a in snap_a.items():
        if abs(val_a - SHIELD_MAX) > SHIELD_MAX_TOL:
            continue        # snapshot A pas proche de 50 → pas un shield plein
        if addr not in snap_b:
            continue
        val_b = snap_b[addr]
        drop  = val_a - val_b
        if drop >= MIN_DROP:
            survivors[addr] = (val_a, val_b, drop)

    logger.info(f"Diff A→B : {len(survivors)} adresses ont baissé d'≥1 HP")
    return survivors


def main():
    print("\n" + "="*60)
    print("  SmashRL — Diagnostic Shield Health (approche diff)")
    print("="*60)

    # Droits admin
    if not ctypes.windll.shell32.IsUserAnAdmin():
        print("❌ Lance ce script en ADMINISTRATEUR.")
        sys.exit(1)

    # Attachement
    try:
        pm = pymem.Pymem(RYUJINX_PROCESS)
        logger.info(f"Attaché à {RYUJINX_PROCESS} (PID {pm.process_id})")
    except pymem.exception.ProcessNotFound:
        print(f"❌ {RYUJINX_PROCESS} introuvable. Lance Ryujinx avec une partie en cours.")
        sys.exit(1)

    base, size = get_large_rw_region(pm)
    if base == 0:
        print("❌ Impossible de trouver la RAM Switch.")
        sys.exit(1)
    logger.info(f"Base RAM Switch : 0x{base:016X} ({size/(1024**3):.1f} Go)")

    # Charge les offsets déjà connus pour restreindre le scan au voisinage
    known_offsets = {}
    if Path(OUTPUT_FILE).exists():
        with open(OUTPUT_FILE) as f:
            data = yaml.safe_load(f)
        for name, val in data.get("offsets", {}).items():
            known_offsets[name] = int(val, 16)
        logger.info(f"{len(known_offsets)} offsets connus chargés depuis {OUTPUT_FILE}")

    # Lance la recherche par diff
    survivors = find_shield_by_diff(pm, base, size, known_offsets)

    if not survivors:
        print("\n❌ Aucune adresse n'a baissé entre les deux snapshots.")
        print("   Vérifie que le bouclier était bien visuellement plus petit au snapshot B.")
        sys.exit(1)

    # Affiche les résultats triés par baisse décroissante
    print(f"\n  {len(survivors)} candidat(s) ayant baissé :")
    print(f"  {'':>4} {'Offset':>12} | {'Val A':>8} | {'Val B':>8} | {'Baisse':>8}")
    print(f"  {'-'*4}-{'-'*12}-+-{'-'*8}-+-{'-'*8}-+-{'-'*8}")
    sorted_s = sorted(survivors.items(), key=lambda x: x[1][2], reverse=True)
    for i, (addr, (va, vb, drop)) in enumerate(sorted_s[:20]):
        offset = addr - base
        print(f"  [{i:2d}] 0x{offset:08X}   | {va:8.3f} | {vb:8.3f} | {drop:8.3f}")

    if len(sorted_s) == 0:
        return

    # Choix
    while True:
        try:
            idx = int(input(f"\n  Index du bon candidat (0-{min(19, len(sorted_s)-1)}) ? : "))
            if 0 <= idx < len(sorted_s):
                break
            print(f"  ⚠️  Entre un index entre 0 et {min(19, len(sorted_s)-1)}")
        except ValueError:
            print("  ⚠️  Entre un nombre entier")

    chosen_addr  = sorted_s[idx][0]
    chosen_offset = chosen_addr - base
    logger.info(f"✅ shield_health choisi → offset 0x{chosen_offset:08X}")

    # Monitoring live pour confirmer
    print(f"\n  Monitoring live 15s — tiens ZL, relâche, retiens...")
    input("  [Entrée]")
    start = time.time()
    try:
        while time.time() - start < 15.0:
            raw = pm.read_bytes(chosen_addr, 4)
            val = struct.unpack("<f", raw)[0]
            print(f"\r  shield_health = {val:6.2f}    ", end="", flush=True)
            time.sleep(1/30)
    except KeyboardInterrupt:
        pass
    print()

    answer = input("  Cette valeur est-elle correcte ? (o/n) : ").strip().lower()
    if answer != "o":
        print("  Rejeté. Relance le script et choisis un autre index.")
        sys.exit(0)

    # Sauvegarde dans le YAML
    data = {}
    if Path(OUTPUT_FILE).exists():
        with open(OUTPUT_FILE) as f:
            data = yaml.safe_load(f) or {}
    if "offsets" not in data:
        data["offsets"] = {}

    # Détermine le bon nom (p1 ou p2 selon le contexte)
    player = input("  C'est le shield de quel joueur ? (1 ou 2) : ").strip()
    field  = f"p{player}_shield_health"
    data["offsets"][field] = hex(chosen_offset)

    with open(OUTPUT_FILE, "w") as f:
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True)

    logger.info(f"💾 {field} → 0x{chosen_offset:08X} sauvegardé dans {OUTPUT_FILE}")
    print(f"\n✅ Terminé ! Offset sauvegardé.")


if __name__ == "__main__":
    main()
