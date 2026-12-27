"""
Diagnostic — trouve TOUTES les occurrences de magic+version=3 en
mémoire (pas juste la première), y compris dans les grosses régions
normalement exclues, puis observe chacune quelques secondes pour voir
laquelle évolue réellement (= la vraie structure active) vs laquelle
reste figée (= probablement une copie statique du fichier .nro,
jamais exécutée).

Utilisation :
    py -3.13 diag_find_all_candidates.py

Lance ça pendant que Ryujinx + SSBU tournent. Ça peut prendre
plusieurs minutes (scan complet, sans filtre de taille cette fois).
"""

import ctypes
import time
import pymem

MAGIC_BYTES = b'\x42\x52\x4D\x53'
VERSION_BYTES = (3).to_bytes(4, byteorder='little')
SIGNATURE = MAGIC_BYTES + VERSION_BYTES  # 8 octets à chercher


class MBI(ctypes.Structure):
    _fields_ = [
        ("BaseAddress", ctypes.c_ulonglong), ("AllocationBase", ctypes.c_ulonglong),
        ("AllocationProtect", ctypes.c_ulong), ("RegionSize", ctypes.c_ulonglong),
        ("State", ctypes.c_ulong), ("Protect", ctypes.c_ulong), ("Type", ctypes.c_ulong),
    ]

MEM_COMMIT = 0x1000
READABLE = {0x02, 0x04, 0x20, 0x40}  # toutes les protections lisibles cette fois


def find_all_candidates(pm, max_results=20):
    """Scan complet SANS filtre de taille — cherche magic+version partout."""
    handle = pm.process_handle
    mbi = MBI()
    addr = 0
    found = []
    BIG_CHUNK = 0x1000000  # 16 Mo, lecture opportuniste comme dans mod_bridge.py
    t0 = time.time()
    regions_seen = 0

    print("🔍 Scan complet (sans filtre de taille) — peut prendre plusieurs minutes...")

    while addr < 0x7FFF_FFFF_FFFF and len(found) < max_results:
        if not ctypes.windll.kernel32.VirtualQueryEx(
            handle, ctypes.c_ulonglong(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)
        ):
            break

        if mbi.State == MEM_COMMIT and mbi.Protect in READABLE:
            regions_seen += 1
            if regions_seen % 1000 == 0:
                print(f"   ...{regions_seen} régions vues, {len(found)} candidat(s) "
                      f"trouvé(s), {time.time()-t0:.0f}s écoulées")

            try:
                chunk = pm.read_bytes(mbi.BaseAddress, BIG_CHUNK)
                # Cherche TOUTES les occurrences dans ce chunk, pas juste la première
                start = 0
                while True:
                    idx = chunk.find(SIGNATURE, start)
                    if idx < 0:
                        break
                    candidate_addr = mbi.BaseAddress + idx
                    found.append(candidate_addr)
                    print(f"   ✅ Candidat #{len(found)} : 0x{candidate_addr:016X}")
                    start = idx + 1
                nxt = mbi.BaseAddress + BIG_CHUNK - 8
                addr = nxt if nxt > addr else addr + 0x1000
                continue
            except Exception:
                try:
                    chunk = pm.read_bytes(mbi.BaseAddress, mbi.RegionSize)
                    start = 0
                    while True:
                        idx = chunk.find(SIGNATURE, start)
                        if idx < 0:
                            break
                        candidate_addr = mbi.BaseAddress + idx
                        found.append(candidate_addr)
                        print(f"   ✅ Candidat #{len(found)} : 0x{candidate_addr:016X}")
                        start = idx + 1
                except Exception:
                    pass

        nxt = mbi.BaseAddress + mbi.RegionSize
        addr = nxt if nxt > addr else addr + 0x1000

    print(f"\n   Scan terminé — {len(found)} candidat(s) sur {regions_seen} région(s), "
          f"{time.time()-t0:.0f}s")
    return found


def monitor_candidate(pm, addr, duration_s=3.0):
    """Lit le champ 'frame' (offset 8, juste après magic+version) plusieurs
    fois sur une courte période pour voir s'il évolue."""
    samples = []
    t_end = time.time() + duration_s
    while time.time() < t_end:
        try:
            raw = pm.read_bytes(addr + 8, 4)  # frame est juste après magic(4)+version(4)
            frame_val = int.from_bytes(raw, byteorder='little')
            samples.append(frame_val)
        except Exception:
            samples.append(None)
        time.sleep(0.2)
    return samples


def main():
    print("🔍 Attache à Ryujinx.exe...")
    pm = pymem.Pymem("Ryujinx.exe")
    print(f"   OK — PID {pm.process_id}\n")

    candidates = find_all_candidates(pm)

    if not candidates:
        print("\n❌ Aucun candidat trouvé du tout — le mod n'écrit peut-être "
              "vraiment jamais sa signature en mémoire active (main() ne "
              "s'exécute probablement pas).")
        return

    print(f"\n🧪 Observation de chaque candidat pendant 3s pour voir lequel évolue...")
    print(f"   (bouge ton personnage dans le jeu PENDANT ce test si possible)\n")

    for addr in candidates:
        samples = monitor_candidate(pm, addr)
        valid = [s for s in samples if s is not None]
        if not valid:
            print(f"0x{addr:016X} : lecture impossible")
            continue
        is_stable = len(set(valid)) == 1
        status = "🟢 ÉVOLUE (probablement la vraie structure active)" if not is_stable else "⚪ figé"
        print(f"0x{addr:016X} : frame={valid} — {status}")

    print(f"\n✅ Terminé. Si un candidat 'ÉVOLUE', c'est la bonne adresse — "
          f"utilise-la pour comprendre pourquoi mod_bridge.py trouve l'autre.")


if __name__ == "__main__":
    main()
