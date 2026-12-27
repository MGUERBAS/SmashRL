"""
SmashRL - Shield Diagnostic v2
================================
Approche sans hypothèse sur le type ou la valeur :

  Snapshot A  — bouclier PLEIN, jeu en pause
  Tu vides le bouclier, repauses
  Snapshot B  — bouclier partiellement vidé

  On garde TOUTES les adresses où les 4 bytes ont changé entre A et B,
  puis on interprète chaque survivant comme float ET int pour voir
  ce qui a du sens.

  On restreint au voisinage ±0x200000 des adresses déjà connues
  pour aller vite, avec fallback RAM complète si rien ne sort.
"""

import sys, struct, time, ctypes, yaml, pymem, pymem.process
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.logger import get_logger
logger = get_logger(__name__, level="DEBUG")

RYUJINX_PROCESS = "Ryujinx.exe"
MIN_SWITCH_RAM  = 0x40000000
CHUNK_SIZE      = 0x400000
OUTPUT_FILE     = "config/memory_addresses.yaml"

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

def get_ram_base(pm):
    handle, regions, address, mbi = pm.process_handle, [], 0, MEMORY_BASIC_INFORMATION()
    while True:
        if not ctypes.windll.kernel32.VirtualQueryEx(handle, ctypes.c_ulonglong(address), ctypes.byref(mbi), ctypes.sizeof(mbi)):
            break
        if mbi.State == 0x1000 and mbi.Protect == 0x04 and mbi.RegionSize >= MIN_SWITCH_RAM:
            regions.append((mbi.BaseAddress, mbi.RegionSize))
        address = mbi.BaseAddress + mbi.RegionSize
        if address >= 0x7FFFFFFFFFFF:
            break
    if not regions:
        return 0, 0
    regions.sort(key=lambda x: x[1], reverse=True)
    return regions[0]

def snapshot(pm, addrs):
    """Lit les 4 bytes de chaque adresse. Retourne dict {addr: bytes}."""
    result = {}
    for addr in addrs:
        try:
            result[addr] = pm.read_bytes(addr, 4)
        except Exception:
            pass
    return result

def scan_region(pm, base, size, restrict_addrs=None):
    """
    Lit toute la RAM (ou seulement restrict_addrs) et retourne
    dict {addr: bytes} pour TOUTES les adresses (pas de filtre sur la valeur).
    """
    result = {}
    if restrict_addrs is not None:
        for addr in restrict_addrs:
            try:
                result[addr] = pm.read_bytes(addr, 4)
            except Exception:
                pass
        return result

    n_chunks = size // CHUNK_SIZE
    for i in range(n_chunks):
        chunk_addr = base + i * CHUNK_SIZE
        try:
            data = pm.read_bytes(chunk_addr, CHUNK_SIZE)
        except Exception:
            continue
        for j in range(0, len(data) - 4):
            result[chunk_addr + j] = data[j:j+4]
        if i % 8 == 0:
            print(f"\r  Scan {i/n_chunks*100:.0f}% ({len(result):,} adresses)", end="", flush=True)
    print(f"\r  Scan 100% ({len(result):,} adresses lues)          ")
    return result

def main():
    print("\n" + "="*60)
    print("  Shield Diagnostic v2 — scan de changement brut")
    print("="*60)

    if not ctypes.windll.shell32.IsUserAnAdmin():
        print("❌ Lance en ADMINISTRATEUR.")
        sys.exit(1)

    try:
        pm = pymem.Pymem(RYUJINX_PROCESS)
        logger.info(f"Attaché (PID {pm.process_id})")
    except pymem.exception.ProcessNotFound:
        print(f"❌ {RYUJINX_PROCESS} introuvable.")
        sys.exit(1)

    base, size = get_ram_base(pm)
    logger.info(f"Base RAM : 0x{base:016X} ({size/(1024**3):.1f} Go)")

    # Charge les offsets connus pour restreindre le scan
    known_offsets = {}
    if Path(OUTPUT_FILE).exists():
        with open(OUTPUT_FILE) as f:
            data = yaml.safe_load(f) or {}
        for name, val in data.get("offsets", {}).items():
            known_offsets[name] = int(val, 16)
        logger.info(f"{len(known_offsets)} offsets connus")

    # Construit la liste des adresses voisines
    WINDOW = 0x200000  # ±2 Mo autour de chaque ancre
    neighbor_addrs = set()
    for name, offset in known_offsets.items():
        anchor = base + offset
        # On scanne par blocs de 4 pour rester aligné
        for a in range(anchor - WINDOW, anchor + WINDOW, 4):
            neighbor_addrs.add(a)
    
    use_neighbors = len(neighbor_addrs) > 0
    logger.info(f"Voisinage : {len(neighbor_addrs):,} adresses (±0x{WINDOW:X} autour de {len(known_offsets)} ancres)")

    # ── Snapshot A ──────────────────────────────────────────────────────
    print("\n  ── Snapshot A : bouclier PLEIN ──")
    print("  Jeu en PAUSE, bouclier relâché.")
    input("  [Entrée]")

    print(f"  Lecture {'du voisinage' if use_neighbors else 'RAM complète'}...")
    snap_a = scan_region(pm, base, size, restrict_addrs=neighbor_addrs if use_neighbors else None)
    logger.info(f"Snapshot A : {len(snap_a):,} adresses lues")

    # ── Vide le bouclier ────────────────────────────────────────────────
    print("\n  ── Action : vide le bouclier ──")
    print("  1. Dépauses le jeu")
    print("  2. Tiens ZL jusqu'à ce que le bouclier soit à ~mi-chemin visuellement")
    print("  3. Repauses PENDANT que le bouclier est encore petit (sans relâcher ZL)")
    input("  En pause avec bouclier partiellement vidé ? [Entrée]")

    # ── Snapshot B ──────────────────────────────────────────────────────
    print("  Snapshot B en cours...")
    snap_b = snapshot(pm, snap_a.keys())
    logger.info(f"Snapshot B : {len(snap_b):,} adresses relues")

    # ── Diff : adresses dont les bytes ont changé ────────────────────────
    changed = {addr: (snap_a[addr], snap_b[addr])
               for addr in snap_a
               if addr in snap_b and snap_a[addr] != snap_b[addr]}
    logger.info(f"{len(changed):,} adresses ont changé entre A et B")

    if not changed:
        print("\n❌ Rien n'a changé entre les deux snapshots.")
        if use_neighbors:
            print("   Le shield est peut-être hors du voisinage — relance avec RAM complète.")
            print("   (Supprime temporairement les offsets du YAML pour forcer le scan complet)")
        else:
            print("   Vérifie que le bouclier était bien visuellement plus petit au snapshot B.")
        sys.exit(1)

    # ── Interprète chaque adresse changée ───────────────────────────────
    # On cherche celles qui ressemblent à un shield :
    #   - float : val_a proche de 50, val_b < val_a
    #   - int   : val_a dans (0, 200), val_b < val_a
    candidates = []
    for addr, (bytes_a, bytes_b) in changed.items():
        offset = addr - base
        row = {"addr": addr, "offset": offset}

        # Float
        try:
            fa = struct.unpack("<f", bytes_a)[0]
            fb = struct.unpack("<f", bytes_b)[0]
            if fa == fa and fb == fb and 0 < fa <= 60 and fb < fa:
                row["float"] = (fa, fb, fa - fb)
        except Exception:
            pass

        # Int32
        try:
            ia = struct.unpack("<i", bytes_a)[0]
            ib = struct.unpack("<i", bytes_b)[0]
            if 0 < ia <= 200 and 0 <= ib < ia:
                row["int32"] = (ia, ib, ia - ib)
        except Exception:
            pass

        # Int16 (les deux shorts dans les 4 bytes)
        try:
            sa1, sa2 = struct.unpack("<hh", bytes_a)
            sb1, sb2 = struct.unpack("<hh", bytes_b)
            shorts = []
            for sa, sb in [(sa1, sb1), (sa2, sb2)]:
                if 0 < sa <= 200 and 0 <= sb < sa:
                    shorts.append((sa, sb, sa - sb))
            if shorts:
                row["int16"] = shorts
        except Exception:
            pass

        if len(row) > 2:  # a au moins un type interprétable
            candidates.append(row)

    # Trie : priorité aux floats qui partent de ≈50
    def score(r):
        if "float" in r:
            fa, fb, drop = r["float"]
            return -abs(fa - 50.0)   # plus proche de 50 = meilleur score
        return -999

    candidates.sort(key=score, reverse=True)

    print(f"\n  {len(candidates)} adresse(s) changée(s) avec une valeur plausible :")
    print(f"  {'':>4} {'Offset':>12} | {'Type':>6} | {'Val A':>8} | {'Val B':>8} | {'Baisse':>8}")
    print(f"  {'-'*4}-{'-'*12}-+-{'-'*6}-+-{'-'*8}-+-{'-'*8}-+-{'-'*8}")

    for i, row in enumerate(candidates[:25]):
        offset = row["offset"]
        if "float" in row:
            fa, fb, drop = row["float"]
            marker = " ◄ proche 50" if abs(fa - 50.0) < 2 else ""
            print(f"  [{i:2d}] 0x{offset:08X}   | float | {fa:8.3f} | {fb:8.3f} | {drop:8.3f}{marker}")
        elif "int32" in row:
            ia, ib, drop = row["int32"]
            print(f"  [{i:2d}] 0x{offset:08X}   | int32 | {ia:8d} | {ib:8d} | {drop:8d}")
        elif "int16" in row:
            print(f"  [{i:2d}] 0x{offset:08X}   | int16 | {row['int16']}")

    if not candidates:
        print("  (aucun candidat plausible parmi les adresses changées)")
        sys.exit(1)

    # ── Monitoring live ──────────────────────────────────────────────────
    while True:
        try:
            idx = int(input(f"\n  Index à monitorer en live (0-{min(24, len(candidates)-1)}) : "))
            if 0 <= idx < len(candidates):
                break
        except ValueError:
            pass

    chosen = candidates[idx]
    chosen_addr = chosen["addr"]
    vtype = "float" if "float" in chosen else "int32"
    fmt   = "<f" if vtype == "float" else "<i"

    print(f"\n  Monitoring live 20s ({vtype}) — tiens ZL, relâche, retiens...")
    input("  [Entrée]")
    start = time.time()
    try:
        while time.time() - start < 20.0:
            raw = pm.read_bytes(chosen_addr, 4)
            val = struct.unpack(fmt, raw)[0]
            disp = f"{val:8.3f}" if vtype == "float" else f"{val:8d}"
            print(f"\r  shield = {disp}    ", end="", flush=True)
            time.sleep(1/30)
    except KeyboardInterrupt:
        pass
    print()

    answer = input("  Correct ? (o/n) : ").strip().lower()
    if answer != "o":
        print("  Rejeté. Choisis un autre index et relance le monitoring.")
        sys.exit(0)

    # Sauvegarde
    data = {}
    if Path(OUTPUT_FILE).exists():
        with open(OUTPUT_FILE) as f:
            data = yaml.safe_load(f) or {}
    data.setdefault("offsets", {})

    player = input("  Shield de quel joueur ? (1/2) : ").strip()
    field  = f"p{player}_shield_health"
    data["offsets"][field] = hex(chosen["offset"])

    with open(OUTPUT_FILE, "w") as f:
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True)

    logger.info(f"💾 {field} → 0x{chosen['offset']:08X} sauvegardé")
    print("✅ Terminé !")

if __name__ == "__main__":
    main()
