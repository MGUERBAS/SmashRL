"""
SmashRL - Shield Live Monitor
==============================
Affiche EN DIRECT toutes les adresses qui changent pendant qu'on tient ZL.
Aucun filtre sur la valeur — on voit tout ce qui bouge.

Utilisation :
    1. Lance une partie dans Ryujinx
    2. Lance ce script (admin)
    3. Laisse le jeu tourner, NE TIENS PAS ZL encore
    4. Appuie Entrée → snapshot de référence
    5. TIENS ZL pendant 3 secondes
    6. Appuie Entrée → snapshot après
    7. Le script affiche tout ce qui a changé, avec interprétation float+int

py -3.13 tools/shield_live.py
"""

import sys, struct, time, ctypes, yaml, pymem
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.logger import get_logger
logger = get_logger(__name__, level="INFO")

RYUJINX_PROCESS = "Ryujinx.exe"
MIN_SWITCH_RAM  = 0x40000000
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
    handle, regions, address = pm.process_handle, [], 0
    mbi = MEMORY_BASIC_INFORMATION()
    while True:
        if not ctypes.windll.kernel32.VirtualQueryEx(
                handle, ctypes.c_ulonglong(address),
                ctypes.byref(mbi), ctypes.sizeof(mbi)):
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

def read_region(pm, base, size, step=4):
    """
    Lit toute la zone mémoire par blocs et retourne dict {addr: bytes4}.
    step=4 : aligne sur 4 bytes (va 4x plus vite, rate les non-alignés).
    step=1 : octet par octet (complet mais lent).
    """
    CHUNK = 0x400000
    result = {}
    for chunk_start in range(base, base + size, CHUNK):
        chunk_size = min(CHUNK, base + size - chunk_start)
        try:
            data = pm.read_bytes(chunk_start, chunk_size)
        except Exception:
            continue
        for i in range(0, len(data) - 4, step):
            result[chunk_start + i] = data[i:i+4]
    return result

def interpret(b: bytes):
    """Interprète 4 bytes en float et int, retourne strings."""
    parts = []
    try:
        f = struct.unpack("<f", b)[0]
        if f == f and -1e6 < f < 1e6:  # pas NaN, pas inf
            parts.append(f"f={f:.3f}")
    except Exception:
        pass
    try:
        i = struct.unpack("<i", b)[0]
        parts.append(f"i={i}")
    except Exception:
        pass
    try:
        h = struct.unpack("<H", b[:2])[0]
        parts.append(f"u16={h}")
    except Exception:
        pass
    return "  ".join(parts) if parts else "???"

def main():
    print("\n" + "="*60)
    print("  Shield Live Monitor — tout ce qui change pendant ZL")
    print("="*60)

    if not ctypes.windll.shell32.IsUserAnAdmin():
        print("❌ Lance en ADMINISTRATEUR.")
        sys.exit(1)

    try:
        pm = pymem.Pymem(RYUJINX_PROCESS)
    except pymem.exception.ProcessNotFound:
        print(f"❌ {RYUJINX_PROCESS} introuvable.")
        sys.exit(1)

    base, size = get_ram_base(pm)
    logger.info(f"RAM Switch : 0x{base:016X} ({size/(1024**3):.1f} Go)")

    # Charge les offsets connus pour restreindre la zone de scan
    known_offsets = {}
    if Path(OUTPUT_FILE).exists():
        with open(OUTPUT_FILE) as f:
            data = yaml.safe_load(f) or {}
        for name, val in data.get("offsets", {}).items():
            known_offsets[name] = int(val, 16)

    # Construit la zone de scan : ±4 Mo autour de chaque ancre connue
    # Si pas d'ancres → scan RAM complète (plus lent)
    WINDOW = 0x400000  # 4 Mo
    scan_addrs = set()
    for name, offset in known_offsets.items():
        anchor = base + offset
        # step=4 pour la vitesse, le shield est probablement aligné
        for a in range(anchor - WINDOW, anchor + WINDOW, 4):
            if base <= a < base + size:
                scan_addrs.add(a)

    if scan_addrs:
        print(f"\n  Zone de scan : ±4 Mo autour de {len(known_offsets)} ancres")
        print(f"  = {len(scan_addrs):,} adresses (step=4 bytes)")
    else:
        print(f"\n  Aucune ancre connue → scan RAM complète ({size/(1024**3):.1f} Go)")
        print(f"  (ça prend ~30s)")

    # ── Snapshot A : ZL relâché ──────────────────────────────────────────
    print("\n  ── Snapshot A ──")
    print("  Jeu en cours (pas en pause), ZL RELÂCHÉ.")
    print("  Le personnage est debout au repos.")
    input("  [Entrée pour capturer A]")

    if scan_addrs:
        snap_a = {}
        for addr in scan_addrs:
            try:
                snap_a[addr] = pm.read_bytes(addr, 4)
            except Exception:
                pass
    else:
        snap_a = read_region(pm, base, size, step=4)

    logger.info(f"Snapshot A : {len(snap_a):,} adresses")

    # ── Attente ZL ──────────────────────────────────────────────────────
    print("\n  ── Action ──")
    print("  TIENS ZL MAINTENANT et garde-le enfoncé.")
    print("  Attends 3 secondes que le bouclier diminue visuellement.")
    print("  NE RELÂCHE PAS ZL avant d'appuyer Entrée.")
    input("  [Entrée pour capturer B — ZL toujours enfoncé]")

    # ── Snapshot B : ZL enfoncé ──────────────────────────────────────────
    if scan_addrs:
        snap_b = {}
        for addr in snap_a:
            try:
                snap_b[addr] = pm.read_bytes(addr, 4)
            except Exception:
                pass
    else:
        snap_b = read_region(pm, base, size, step=4)

    logger.info(f"Snapshot B : {len(snap_b):,} adresses")

    # ── Diff : tout ce qui a changé ──────────────────────────────────────
    changed = {
        addr: (snap_a[addr], snap_b[addr])
        for addr in snap_a
        if addr in snap_b and snap_a[addr] != snap_b[addr]
    }

    print(f"\n  {len(changed)} adresse(s) ont changé entre A et B.")

    if not changed:
        print("\n  ❌ RIEN n'a changé.")
        print("  Causes possibles :")
        print("  1. ZL n'est pas reconnu par le jeu (vérifie les contrôles Ryujinx)")
        print("  2. Le personnage contrôlé n'est pas P1 (vérifie qui tu contrôles)")
        print("  3. Le scan ne couvre pas la bonne zone mémoire")
        print("\n  Essaie de relancer avec une zone plus large :")
        print("  → Modifie WINDOW = 0x1000000 dans le script (16 Mo)")
        sys.exit(1)

    # Interprète et affiche les changements
    # Trie par "ressemble le plus à un shield" :
    # float qui part de ~50 et descend → score élevé
    def score(item):
        addr, (ba, bb) = item
        try:
            fa = struct.unpack("<f", ba)[0]
            fb = struct.unpack("<f", bb)[0]
            if fa == fa and fb == fb and 40 < fa < 60 and fb < fa:
                return abs(fa - 50)   # plus proche de 50 = meilleur (score bas = mieux)
        except Exception:
            pass
        return 999

    sorted_changed = sorted(changed.items(), key=score)

    print(f"\n  Adresses changées (triées par ressemblance avec shield≈50) :")
    print(f"  {'':>4} {'Offset':>10} | {'Avant':>16} | {'Après':>16}")
    print(f"  {'-'*4}-{'-'*10}-+-{'-'*16}-+-{'-'*16}")

    for i, (addr, (ba, bb)) in enumerate(sorted_changed[:30]):
        offset = addr - base
        before = interpret(ba)
        after  = interpret(bb)
        # Marque les candidats "shield" probables
        marker = ""
        try:
            fa, fb = struct.unpack("<f", ba)[0], struct.unpack("<f", bb)[0]
            if fa == fa and fb == fb and 40 < fa < 60 and fb < fa:
                marker = " ◄ SHIELD?"
        except Exception:
            pass
        print(f"  [{i:2d}] 0x{offset:08X} | {before:>16} | {after:>16}{marker}")

    if len(changed) > 30:
        print(f"  ... et {len(changed)-30} autres")

    if not sorted_changed:
        sys.exit(0)

    # ── Monitoring live ──────────────────────────────────────────────────
    print(f"\n  Entre un index pour monitorer en live (tiens/relâche ZL) :")
    while True:
        try:
            idx = int(input(f"  Index (0-{min(29, len(sorted_changed)-1)}) : "))
            if 0 <= idx < len(sorted_changed):
                break
        except ValueError:
            pass

    chosen_addr = sorted_changed[idx][0]
    offset      = chosen_addr - base
    ba, bb      = sorted_changed[idx][1]

    # Détecte le type le plus probable
    vtype = "int"
    try:
        fa, fb = struct.unpack("<f", ba)[0], struct.unpack("<f", bb)[0]
        if fa == fa and fb == fb and -1e6 < fa < 1e6:
            vtype = "float"
    except Exception:
        pass

    fmt = "<f" if vtype == "float" else "<i"

    print(f"\n  Monitoring 0x{offset:08X} ({vtype}) — tiens ZL, relâche, retiens...")
    print(f"  Ctrl+C pour arrêter")
    input("  [Entrée]")

    try:
        while True:
            raw = pm.read_bytes(chosen_addr, 4)
            val = struct.unpack(fmt, raw)[0]
            disp = f"{val:8.3f}" if vtype == "float" else f"{val:8d}"
            print(f"\r  0x{offset:08X} = {disp}    ", end="", flush=True)
            time.sleep(1/30)
    except KeyboardInterrupt:
        pass
    print()

    # Sauvegarde optionnelle
    ans = input("  Sauvegarder comme p?_shield_health ? (1/2/n) : ").strip()
    if ans in ("1", "2"):
        data = {}
        if Path(OUTPUT_FILE).exists():
            with open(OUTPUT_FILE) as f:
                data = yaml.safe_load(f) or {}
        data.setdefault("offsets", {})
        field = f"p{ans}_shield_health"
        data["offsets"][field] = hex(offset)
        with open(OUTPUT_FILE, "w") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
        print(f"  ✅ {field} → 0x{offset:08X} sauvegardé")

if __name__ == "__main__":
    main()
