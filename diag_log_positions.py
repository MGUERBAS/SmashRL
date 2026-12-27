"""
Enregistre ta position en continu dans un fichier CSV, pour mesurer
précisément les coordonnées de plateformes sans avoir à lire des
chiffres qui défilent pendant que tu bouges.

Utilisation :
    py -3.13 diag_log_positions.py

Puis en jeu :
  1. Va sur le stage à mesurer
  2. Marche du bord gauche au bord droit d'une plateforme,
     en passant bien PAR-DESSUS le vide avant et après
  3. Ctrl+C pour arrêter
  4. Ouvre positions_log.csv dans Excel/LibreOffice

Comment lire le résultat :
  - pos_y va chuter brutalement (tu tombes dans le vide) puis remonter
    d'un coup (tu atterris sur la plateforme) : ça te donne le bord
  - Une fois sur la plateforme, pos_y reste stable : c'est la hauteur
    de la plateforme (à utiliser comme 2ème valeur du tuple)
  - Le pos_x au moment exact de la chute/atterrissage te donne les
    bords gauche et droit : centre = (gauche+droit)/2,
    half_width = (droit-gauche)/2
"""

import sys
import time
import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pymem
from emulator.mod_bridge import ModBridge


def main():
    print("🔍 Attache à Ryujinx...")
    pm = pymem.Pymem("Ryujinx.exe")
    print(f"   OK — PID {pm.process_id}")

    bridge = ModBridge()
    if not bridge.connect(pm):
        print("❌ Mod introuvable.")
        return

    out_path = Path("positions_log.csv")
    print(f"\n✅ Connecté. Enregistrement dans {out_path.resolve()}")
    print("   Marche du bord gauche au bord droit d'une plateforme, en")
    print("   passant par-dessus le vide avant/après. Ctrl+C pour arrêter.\n")

    rows = []
    last_print = 0

    try:
        while True:
            state = bridge.read()
            if state is None:
                time.sleep(0.05)
                continue

            t = time.time()
            rows.append([
                f"{t:.3f}", state.stage_id,
                f"{state.p1.pos_x:.3f}", f"{state.p1.pos_y:.3f}",
                state.p1.on_ground, state.p1.in_air,
            ])

            # Affichage live simple pour se repérer pendant la marche
            if t - last_print > 0.15:
                print(f"\r  x={state.p1.pos_x:8.3f}  y={state.p1.pos_y:8.3f}  "
                      f"on_ground={state.p1.on_ground}  in_air={state.p1.in_air}   ",
                      end="", flush=True)
                last_print = t

            time.sleep(0.02)  # ~50 Hz, assez fin pour repérer les transitions

    except KeyboardInterrupt:
        pass

    with open(out_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "stage_id", "pos_x", "pos_y", "on_ground", "in_air"])
        writer.writerows(rows)

    print(f"\n\n✅ {len(rows)} lignes enregistrées dans {out_path.resolve()}")
    print("   Ouvre le fichier et cherche les transitions on_ground 0<->1")
    print("   pour repérer précisément les bords de la plateforme.")


if __name__ == "__main__":
    main()
