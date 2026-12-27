"""
SmashRL - Diagnostic Live
=========================
Lit p1_damage, p2_damage, p1_stocks, p2_stocks en temps réel
et les affiche côte à côte pour vérifier qu'ils correspondent
à ce que Ryujinx affiche à l'écran.

Utilisation :
    py -3.13 diag_live.py

Lance une partie dans Ryujinx, puis observe si les valeurs
correspondent à ce que tu vois à l'écran.

Si les % restent à 0.0 ou si les stocks affichent des grands nombres
(92, 97...) c'est que la base address ou les offsets sont mauvais.
"""

import sys
import struct
import time
import ctypes
import yaml
import pymem
from pathlib import Path

YAML_FILE = "config/memory_addresses.yaml"
RYUJINX  = "Ryujinx.exe"
MIN_RAM  = 0x40000000  # 1 Go

class MBI(ctypes.Structure):
    _fields_ = [
        ("BaseAddress",       ctypes.c_ulonglong),
        ("AllocationBase",    ctypes.c_ulonglong),
        ("AllocationProtect", ctypes.c_ulong),
        ("RegionSize",        ctypes.c_ulonglong),
        ("State",             ctypes.c_ulong),
        ("Protect",           ctypes.c_ulong),
        ("Type",              ctypes.c_ulong),
    ]

def get_all_large_regions(pm):
    handle, regions, addr = pm.process_handle, [], 0
    mbi = MBI()
    while True:
        if not ctypes.windll.kernel32.VirtualQueryEx(
                handle, ctypes.c_ulonglong(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
            break
        if mbi.State == 0x1000 and mbi.Protect == 0x04 and mbi.RegionSize >= MIN_RAM:
            regions.append((mbi.BaseAddress, mbi.RegionSize))
        next_addr = mbi.BaseAddress + mbi.RegionSize
        if next_addr <= addr or next_addr >= 0x7FFFFFFFFFFF:
            break
        addr = next_addr
    return sorted(regions, key=lambda x: x[1], reverse=True)

def read_float(pm, addr):
    try:
        return struct.unpack("<f", pm.read_bytes(addr, 4))[0]
    except:
        return None

def read_int(pm, addr):
    try:
        return struct.unpack("<i", pm.read_bytes(addr, 4))[0]
    except:
        return None

def main():
    print("\n" + "="*70)
    print("  SmashRL — Diagnostic live des offsets")
    print("="*70)

    if not ctypes.windll.shell32.IsUserAnAdmin():
        print("❌ Lance en ADMINISTRATEUR.")
        sys.exit(1)

    # Charge les offsets
    with open(YAML_FILE) as f:
        data = yaml.safe_load(f)
    offsets = {k: int(v, 16) for k, v in data["offsets"].items()}
    print(f"\nOffsets chargés : {list(offsets.keys())}")

    # Attache à Ryujinx
    try:
        pm = pymem.Pymem(RYUJINX)
        print(f"Attaché à Ryujinx (PID {pm.process_id})")
    except:
        print(f"❌ Ryujinx introuvable.")
        sys.exit(1)

    # Trouve toutes les grandes régions
    regions = get_all_large_regions(pm)
    print(f"\n{len(regions)} région(s) ≥ 1 Go trouvée(s) :")
    for i, (base, size) in enumerate(regions):
        print(f"  [{i}] 0x{base:016X}  ({size/(1024**3):.2f} Go)")

    print()
    print("Lecture en cours — compare avec l'écran Ryujinx.")
    print("Ctrl+C pour arrêter.\n")

    # Header
    header = f"{'Région':>3} | {'p1_dmg':>8} | {'p1_stk':>8} | {'p2_dmg':>8} | {'p2_stk':>8}"
    sep    = "-" * len(header)

    # Pour chaque région, affiche les valeurs côte à côte
    # Utile pour identifier QUELLE région donne les bonnes valeurs
    try:
        while True:
            lines = []
            for i, (base, _) in enumerate(regions[:4]):  # Max 4 régions
                p1d = read_float(pm, base + offsets.get("p1_damage", 0))
                p1s = read_int  (pm, base + offsets.get("p1_stocks", 0))
                p2d = read_float(pm, base + offsets.get("p2_damage", 0))
                p2s = read_int  (pm, base + offsets.get("p2_stocks", 0))

                def fmt_f(v): return f"{v:8.1f}" if v is not None and -9999 < v < 9999 else "     ???"
                def fmt_i(v): return f"{v:8d}"   if v is not None else "     ???"

                lines.append(f"  [{i}] | {fmt_f(p1d)} | {fmt_i(p1s)} | {fmt_f(p2d)} | {fmt_i(p2s)}")

            # Efface et réaffiche
            print(f"\r{header}", flush=True)
            print(sep)
            for line in lines:
                print(line)
            # Remonte les lignes pour écraser au prochain tour
            up = len(lines) + 2
            print(f"\033[{up}A", end="", flush=True)

            time.sleep(0.2)

    except KeyboardInterrupt:
        print(f"\n\n{sep}")
        print("Arrêté.")
        print()
        print("Identifie la ligne [N] dont p1_dmg et p1_stk correspondent à l'écran.")
        print("La base address de cette région est la bonne.")


if __name__ == "__main__":
    main()
