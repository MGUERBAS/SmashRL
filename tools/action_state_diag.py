"""
SmashRL - Action State Diagnostic
===================================
Trouve l'adresse de l'action state par diff de snapshots.

Stratégie :
  Snapshot A — P1 IMMOBILE debout (Wait = 14)
  Snapshot B — P1 en train de MARCHER (WalkSlow=15, WalkMiddle=16, WalkFast=17)

  On cherche les adresses où :
    - bytes_a interprété en int32 == 14
    - bytes_b interprété en int32 IN (15, 16, 17)

  C'est un signal très précis — pas de faux positifs possibles.

  Si trop de candidats, on fait un 3ème snapshot en saut (JumpF=25, JumpB=26).

py -3.13 tools/action_state_diag.py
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

# Action states documentés (Smashboards)
WAIT       = 14
WALK_IDS   = {15, 16, 17}
JUMP_IDS   = {24, 25, 26}          # KneeBend, JumpF, JumpB
FALL_IDS   = {29, 30, 31, 32}      # Fall, FallF, FallB, FallAerial
GUARD_IDS  = {0xB3, 0xB4, 0xB5}   # GuardOn, Guard, GuardOff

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

def snapshot_zone(pm, addrs):
    result = {}
    for addr in addrs:
        try:
            result[addr] = pm.read_bytes(addr, 4)
        except Exception:
            pass
    return result

def build_scan_zone(pm, base, size, known_offsets, window=0x400000):
    """±window autour de chaque ancre connue, step=4."""
    addrs = set()
    for name, offset in known_offsets.items():
        anchor = base + offset
        for a in range(anchor - window, anchor + window, 4):
            if base <= a < base + size:
                addrs.add(a)
    if not addrs:
        # Fallback : RAM complète step=4
        CHUNK = 0x400000
        for chunk_start in range(base, base + size, CHUNK):
            chunk_end = min(chunk_start + CHUNK, base + size)
            for a in range(chunk_start, chunk_end - 4, 4):
                addrs.add(a)
    return addrs

def read_int(b: bytes) -> int:
    return struct.unpack("<i", b)[0]

def filter_by_value(snap, target_val):
    """Garde les adresses où int32 == target_val."""
    return {addr: b for addr, b in snap.items()
            if len(b) == 4 and read_int(b) == target_val}

def filter_by_values(snap, target_vals):
    """Garde les adresses où int32 in target_vals."""
    return {addr: b for addr, b in snap.items()
            if len(b) == 4 and read_int(b) in target_vals}

def monitor_live(pm, addr, base, duration=15.0):
    offset = addr - base
    known_names = {
        14: "Wait", 15: "WalkSlow", 16: "WalkMiddle", 17: "WalkFast",
        18: "TurnRun", 19: "Dash", 20: "Run", 21: "RunDirect", 22: "RunBrake",
        24: "KneeBend", 25: "JumpF", 26: "JumpB",
        27: "JumpAerialF", 28: "JumpAerialB",
        29: "Fall", 30: "FallF", 31: "FallB", 32: "FallAerial",
        37: "LandLight", 38: "LandHeavy",
        0xB3: "GuardOn", 0xB4: "Guard", 0xB5: "GuardOff",
        0xBC: "Escape", 0xBD: "EscapeF", 0xBE: "EscapeB",
        0xD4: "Catch", 0xD6: "CatchWait",
        0x4B: "DamageFly",
    }
    print(f"\n  Monitoring 0x{offset:08X} pendant {duration:.0f}s")
    print(f"  Bouge P1 dans tous les sens pour voir les IDs changer.")
    print(f"  Ctrl+C pour arrêter")
    input("  [Entrée]")
    try:
        while True:
            raw = pm.read_bytes(addr, 4)
            val = read_int(raw)
            name = known_names.get(val, f"Unknown")
            print(f"\r  action_state = {val:4d} (0x{val:04X})  {name:20s}    ",
                  end="", flush=True)
            time.sleep(1/30)
    except KeyboardInterrupt:
        pass
    print()

def main():
    print("\n" + "="*60)
    print("  Action State Diagnostic — diff Wait→Walk")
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

    known_offsets = {}
    if Path(OUTPUT_FILE).exists():
        with open(OUTPUT_FILE) as f:
            data = yaml.safe_load(f) or {}
        for name, val in data.get("offsets", {}).items():
            known_offsets[name] = int(val, 16)
    logger.info(f"{len(known_offsets)} offsets connus chargés")

    scan_zone = build_scan_zone(pm, base, size, known_offsets, window=0x400000)
    logger.info(f"Zone de scan : {len(scan_zone):,} adresses (±4 Mo autour des ancres)")

    # ── Snapshot A : P1 IMMOBILE (Wait=14) ──────────────────────────────
    print("\n  ── Snapshot A : P1 IMMOBILE ──")
    print("  Jeu en PAUSE. P1 debout, immobile (état Wait = ID 14).")
    input("  [Entrée pour capturer A]")

    snap_a = snapshot_zone(pm, scan_zone)
    wait_candidates = filter_by_value(snap_a, WAIT)
    logger.info(f"Snapshot A : {len(snap_a):,} adresses lues, "
                f"{len(wait_candidates):,} valent 14 (Wait)")

    if not wait_candidates:
        print(f"  ❌ Aucune adresse à 14 dans la zone.")
        print(f"  Essaie d'élargir la fenêtre (WINDOW=0x800000) ou de scanner toute la RAM.")
        sys.exit(1)

    print(f"  {len(wait_candidates):,} adresses valent 14 (Wait).")

    # ── Snapshot B : P1 EN TRAIN DE MARCHER ─────────────────────────────
    print("\n  ── Snapshot B : P1 EN TRAIN DE MARCHER ──")
    print("  Dépauses, fais marcher P1 (stick gauche), repauses.")
    print("  P1 doit être en mouvement au moment où tu repaueses.")
    input("  En pause, P1 en marche ? [Entrée pour capturer B]")

    snap_b = snapshot_zone(pm, wait_candidates)  # on ne relit que les candidats
    walk_candidates = filter_by_values(snap_b, WALK_IDS)
    logger.info(f"Snapshot B : {len(walk_candidates):,} adresses passées de 14 à 15/16/17")

    print(f"  {len(walk_candidates)} candidat(s) ont changé de Wait(14) → Walk(15/16/17).")

    if not walk_candidates:
        print("  ❌ Aucun candidat n'a suivi. Essais alternatifs :")
        print("  - Le personnage marchait-il vraiment au moment de la capture ?")
        print("  - Essaie avec Dash ou Run plutôt que Walk.")
        sys.exit(1)

    # ── Snapshot C : P1 EN SAUT (si trop de candidats) ──────────────────
    survivors = walk_candidates
    if len(survivors) > 3:
        print(f"\n  {len(survivors)} candidats — snapshot supplémentaire en saut.")
        print("  Dépauses, fais SAUTER P1, repauses en l'air.")
        input("  En pause en l'air ? [Entrée pour capturer C]")

        snap_c = snapshot_zone(pm, survivors)
        jump_survivors = {addr: b for addr, b in snap_c.items()
                         if read_int(b) in JUMP_IDS}

        if jump_survivors:
            survivors = jump_survivors
            logger.info(f"Snapshot C : {len(survivors)} candidat(s) après filtre saut")
        else:
            print("  Filtre saut n'a rien donné — on garde les candidats Walk.")

    # ── Résultat ─────────────────────────────────────────────────────────
    print(f"\n  {len(survivors)} candidat(s) final(aux) :")
    print(f"  {'':>4} {'Offset':>10} | {'Val B':>6} | {'Val actuelle':>12}")
    print(f"  {'-'*4}-{'-'*10}-+-{'-'*6}-+-{'-'*12}")

    sorted_s = sorted(survivors.items())
    for i, (addr, b) in enumerate(sorted_s[:20]):
        offset = addr - base
        val_b  = read_int(b)
        try:
            cur_raw = pm.read_bytes(addr, 4)
            cur_val = read_int(cur_raw)
        except Exception:
            cur_val = -1
        print(f"  [{i:2d}] 0x{offset:08X} | {val_b:6d} | {cur_val:12d}")

    if not sorted_s:
        sys.exit(0)

    # Monitoring
    while True:
        try:
            idx_str = input(f"\n  Index à monitorer (0-{min(19,len(sorted_s)-1)}) "
                           f"ou Entrée pour le [0] : ").strip()
            idx = int(idx_str) if idx_str else 0
            if 0 <= idx < len(sorted_s):
                break
        except ValueError:
            pass

    chosen_addr = sorted_s[idx][0]
    monitor_live(pm, chosen_addr, base, duration=20.0)

    # Sauvegarde
    ans = input("  Correct ? Sauvegarder comme p?_action_state (1/2/n) : ").strip()
    if ans in ("1", "2"):
        data = {}
        if Path(OUTPUT_FILE).exists():
            with open(OUTPUT_FILE) as f:
                data = yaml.safe_load(f) or {}
        data.setdefault("offsets", {})
        field = f"p{ans}_action_state"
        offset = chosen_addr - base
        data["offsets"][field] = hex(offset)
        with open(OUTPUT_FILE, "w") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
        logger.info(f"💾 {field} → 0x{offset:08X} sauvegardé")
        print(f"  ✅ Sauvegardé !")

if __name__ == "__main__":
    main()
