"""
Diagnostic live du mod smash_rl_bridge
========================================
Affiche en continu ce que le mod écrit RÉELLEMENT en mémoire, pour
identifier précisément pourquoi match_active reste à 0 :

  1. frame n'avance jamais        -> le hook smashline ne se déclenche pas
  2. frame avance, p1 reste figé  -> entry_id ne vaut jamais 0 pour P1
  3. frame ET p1 avancent normalement, match_active reste à 0
                                   -> logique match_active à revoir

Utilisation :
    py -3.13 diag_live_mod.py

Lance ça PENDANT un match (ou en essayant d'en lancer un), et regarde
quelles valeurs bougent et lesquelles restent figées.
"""

import sys
import time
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
        print("❌ Mod introuvable — relance après avoir vérifié qu'il est bien chargé.")
        return

    print("\n✅ Connecté. Ctrl+C pour arrêter.\n")
    print(f"{'frame':>8} {'match':>5} {'stage':>5} | "
          f"{'p1.kind':>12} {'p1.status':>9} {'p1.dmg':>7} {'p1.x':>7} {'p1.y':>7} {'p1.death':>8} {'p1.jmp':>6} {'p1.ad':>5} | "
          f"{'p2.status':>9} {'p2.dmg':>7} {'p2.x':>7} {'p2.y':>7} {'p2.death':>8} {'p2.jmp':>6} {'p2.ad':>5}")
    print("-" * 153)

    last_frame = None
    frame_stuck_since = None
    last_p1_pos = None
    p1_pos_stuck_since = None

    try:
        while True:
            state = bridge.read()
            if state is None:
                print("⚠️  Lecture échouée — mod déconnecté ?")
                time.sleep(1)
                continue

            # Détection "figé" pour frame
            if last_frame is not None and state.frame == last_frame:
                if frame_stuck_since is None:
                    frame_stuck_since = time.time()
            else:
                frame_stuck_since = None
            last_frame = state.frame

            # Détection "figé" pour position P1 (même si frame avance,
            # ça peut vouloir dire que read_fighter(P1) n'est jamais
            # appelé alors que le hook tourne pour d'autres raisons)
            p1_pos = (round(state.p1.pos_x, 2), round(state.p1.pos_y, 2))
            if last_p1_pos is not None and p1_pos == last_p1_pos:
                if p1_pos_stuck_since is None:
                    p1_pos_stuck_since = time.time()
            else:
                p1_pos_stuck_since = None
            last_p1_pos = p1_pos

            # character_kind de P1 en décimal ET hex côte à côte — c'est
            # la valeur brute FIGHTER_KIND_* attendue par CHARACTER_KIND_MAP
            # (character_knowledge.py). -1 = jamais lu (mod tout juste
            # connecté, pas encore de fighter présent).
            p1_kind_str = f"{state.p1.character_kind}(0x{state.p1.character_kind:X})" \
                if state.p1.character_kind >= 0 else "-1"

            print(
                f"{state.frame:>8} {state.match_active:>5} {state.stage_id:>5} | "
                f"{p1_kind_str:>12} "
                f"{state.p1.status:>9} {state.p1.damage:>7.1f} "
                f"{state.p1.pos_x:>7.2f} {state.p1.pos_y:>7.2f} {state.p1.death_count:>8} "
                # jumps_left / air_dodge_used : remplis par le mod depuis
                # le 2026-12-19 (audit P0 n°2), 0 en dur avant.
                f"{state.p1.jumps_left:>6} {state.p1.air_dodge_used:>5} | "
                f"{state.p2.status:>9} {state.p2.damage:>7.1f} "
                f"{state.p2.pos_x:>7.2f} {state.p2.pos_y:>7.2f} {state.p2.death_count:>8} "
                f"{state.p2.jumps_left:>6} {state.p2.air_dodge_used:>5}",
                end="\r"
            )

            if frame_stuck_since and time.time() - frame_stuck_since > 5:
                print(f"\n⚠️  frame figé à {state.frame} depuis >5s — "
                      f"LE HOOK SMASHLINE NE SE DÉCLENCHE PAS (ou plus).")
                frame_stuck_since = time.time()  # évite de spammer

            if p1_pos_stuck_since and time.time() - p1_pos_stuck_since > 5 and not frame_stuck_since:
                print(f"\n⚠️  position P1 figée depuis >5s alors que frame avance — "
                      f"entry_id ne vaut probablement jamais 0 pour P1 "
                      f"(le hook tourne mais jamais avec P1).")
                p1_pos_stuck_since = time.time()

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n\nArrêté.")


if __name__ == "__main__":
    main()
