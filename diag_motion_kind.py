"""
Diagnostic motion_kind — collecte empirique hash40 -> coup réel
====================================================================
Objectif : vérifier que current_move_slot (décodé côté Rust depuis
motion_kind_hash, voir reader.rs::MOVE_SLOT_CANDIDATES) correspond bien
aux VRAIS coups joués en jeu, et repérer les cas où un special/Smash
Final connu reste à -1 (couverture partielle documentée, voir types.rs)
— auquel cas il faudra étendre la table avec le nom de motion manquant.

BUG CORRIGÉ (2026-08-10) : la première version filtrait sur un
changement de motion_kind_hash BRUT, qui change à CHAQUE transition
d'animation (marche, saut, atterrissage, bouclier, etc.), pas
seulement sur les attaques — noyait le signal utile sous du bruit
constant. Corrigé en filtrant sur current_move_slot à la place (déjà
réduit aux ~24 slots d'attaque connus côté Rust) : tout ce qui n'est
pas une attaque reconnue reste à -1 et n'affiche plus rien.

MODE D'EMPLOI :
    1. Lance ce script pendant un match (ou en training mode).
    2. Joue normalement — SEULES les transitions vers/depuis une
       attaque reconnue s'affichent maintenant (plus de bruit sur
       marche/saut/atterrissage/bouclier).
    3. Vérifie que le nom de slot affiché correspond bien au coup que
       tu viens de jouer.
    4. Si un special ou le Smash Final que tu sais actif reste à -1
       (pas de ligne affichée), c'est la couverture partielle connue —
       colle-moi la séquence (état avant/après) pour qu'on identifie le
       nom de motion manquant à ajouter à MOVE_SLOT_CANDIDATES.

Utilisation :
    py -3.13 tools/diag_motion_kind.py
"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pymem
from emulator.mod_bridge import ModBridge
from ai.character_knowledge import move_slot_name


def _fmt_hash(h: int) -> str:
    return f"0x{h:010X}"


def _fmt_slot(slot_index: int) -> str:
    name = move_slot_name(slot_index)
    return name if name is not None else f"-- ({slot_index})"


def main():
    print("🔍 Attache à Ryujinx...")
    pm = pymem.Pymem("Ryujinx.exe")
    print(f"   OK — PID {pm.process_id}")

    bridge = ModBridge()
    if not bridge.connect(pm):
        print("❌ Mod introuvable — relance après avoir vérifié qu'il est bien chargé "
              "(et que tu as bien la version v10 du .nro, avec current_move_slot).")
        return

    print("\n✅ Connecté. Ctrl+C pour arrêter.")
    print("Joue normalement — seules les attaques reconnues s'affichent.\n")
    print(f"{'temps':>7} {'frame':>8} | {'p1.status':>9} {'p1.slot':>16} {'p1.hash':>12} | "
          f"{'p2.status':>9} {'p2.slot':>16} {'p2.hash':>12}")
    print("-" * 100)

    t0 = time.time()
    last_p1_slot = None
    last_p2_slot = None

    try:
        while True:
            state = bridge.read()
            if state is None:
                time.sleep(0.5)
                continue

            p1_slot = state.p1.current_move_slot
            p2_slot = state.p2.current_move_slot

            # Filtre sur SLOT (pas hash brut) — voir docstring. -1->-1
            # (mouvement normal, pas une attaque reconnue) ne déclenche
            # RIEN, contrairement à l'ancienne version.
            p1_changed = last_p1_slot is not None and p1_slot != last_p1_slot
            p2_changed = last_p2_slot is not None and p2_slot != last_p2_slot

            if p1_changed or p2_changed or last_p1_slot is None:
                t = time.time() - t0
                print(
                    f"{t:>7.2f} {state.frame:>8} | "
                    f"{state.p1.status:>9} {_fmt_slot(p1_slot):>16} {_fmt_hash(state.p1.motion_kind_hash):>12} | "
                    f"{state.p2.status:>9} {_fmt_slot(p2_slot):>16} {_fmt_hash(state.p2.motion_kind_hash):>12}"
                    + ("  <- P1" if p1_changed else "")
                    + ("  <- P2" if p2_changed else "")
                )

            last_p1_slot = p1_slot
            last_p2_slot = p2_slot

            time.sleep(1 / 60)  # une frame de jeu, pas besoin de sur-échantillonner

    except KeyboardInterrupt:
        print("\n\nArrêté.")


if __name__ == "__main__":
    main()

