"""
Diagnostic (2026-12-21) : détecteurs de techniques "Smashtuces" en LIVE
=====================================================================
Fait tourner config/technique_detectors.yaml sur le jeu en cours, sans
envoyer d'input (tu joues P1 toi-même, manette ou manette_clavier.py) et
affiche chaque détecteur qui aboutit, avec le bonus qu'il aurait payé
(déclin à 100 %).

À tester (Training, CPU P2) :
1. Bloque un coup puis punis tout de suite  -> "Punition hors bouclier".
2. Bouclier parfait (relâche le bouclier juste avant le coup). Chaque
   entrée en GUARD_DAMAGE affiche une ligne BOUCLIER avec le status d'avant
   et la baisse du bouclier : c'est ce qui permet de valider l'heuristique
   (parry = baisse ~0 ; blocage normal = baisse ~ dégâts du coup).
3. Touche le CPU pendant son lag d'atterrissage / sa saisie ratée.
4. Fais tomber le CPU au sol, touche-le pendant son relevé -> "Chasse au tech".
5. Accroche-toi au rebord, CPU proche, monte sans te faire toucher (30 f).
6. Touche le CPU hors-scène puis laisse-le mourir -> "Edgeguard réussi".
7. Météore sur le CPU hors-scène -> "Smash météore".
8. Petit saut + aérien sur le CPU au sol -> "Aérien en petit saut".
   Ici le petit saut est lu sur le bouton JUMP_MINI du pad (bit 10 de
   pad_buttons, NON vérifié) ; à l'entraînement c'est le bouton SHORT_HOP
   de l'IA qui compte.

    py -3.13 diag_techniques.py
Ctrl+C pour arrêter : affiche le total par détecteur. Copie-moi les lignes.
"""

import os
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(PROJECT_ROOT)

import pymem
from emulator.mod_bridge import ModBridge
from env.smash_env import _STAGE_BLASTZONES, _load_stage_ledges, _hit_gap
from env.technique_detectors import TechniqueDetectors, STATUS

_JUMP_MINI_BIT = 1 << 10        # CONTROL_PAD_BUTTON_JUMP_MINI = 0xA (lua_const.rs)
_GUARD_DAMAGE = STATUS["GUARD_DAMAGE"]
_NAMES = {v: k for k, v in STATUS.items()}


def main():
    pm = pymem.Pymem("Ryujinx.exe")
    bridge = ModBridge()
    if not bridge.connect(pm):
        print("❌ Mod introuvable (le .nro déployé est-il bien en v19 ?)")
        return
    eng = TechniqueDetectors(gap_fn=_hit_gap)
    if not eng.detectors:
        print("❌ Aucun détecteur actif (config/technique_detectors.yaml)")
        return
    ledges = _load_stage_ledges()
    print(f"✅ Connecté, {len(eng.detectors)} détecteurs. Ctrl+C pour arrêter.\n")
    prev = None
    total = 0.0
    try:
        while True:
            s = bridge.read()
            if s is None:
                time.sleep(0.5)
                continue
            if prev is not None and s.frame == prev.frame:
                time.sleep(0.001)
                continue
            if prev is None or s.frame < prev.frame:
                prev = s
                eng.reset()
                continue
            frames = min(max(int(s.frame - prev.frame), 1), 600)
            _, left, right, _top, bottom = _STAGE_BLASTZONES.get(s.stage_id, _STAGE_BLASTZONES[-1])
            lg = ledges.get(int(s.stage_id), {})
            edges = (lg.get("left", left + 15), lg.get("right", right - 15), bottom)
            sh = bool(int(getattr(s.p1, "pad_buttons", 0)) & _JUMP_MINI_BIT)

            if s.p1.status == _GUARD_DAMAGE and prev.p1.status != _GUARD_DAMAGE:
                drop = prev.p1.shield_health - s.p1.shield_health
                print(f"frame {s.frame} BOUCLIER : {_NAMES.get(prev.p1.status, prev.p1.status)} -> "
                      f"GUARD_DAMAGE, baisse du bouclier {drop:+.2f} "
                      f"({'parry ?' if drop < 0.5 else 'blocage normal'})")

            gain = eng.update(s, prev, frames, edges, short_hop_pressed=sh)
            if eng.last_fired:
                total += gain
                print(f"frame {s.frame} 🎯 {', '.join(eng.last_fired)}  (+{gain:.3f}) "
                      f"| P1 st={_NAMES.get(s.p1.status, s.p1.status)} "
                      f"P2 st={_NAMES.get(prev.p2.status, prev.p2.status)}->"
                      f"{_NAMES.get(s.p2.status, s.p2.status)} P2 dmg {s.p2.damage:.1f}")
            if s.p1.death_count != prev.p1.death_count or s.p2.death_count != prev.p2.death_count:
                print(f"frame {s.frame} --- stock perdu, compteurs d'épisode remis à zéro ---")
                eng.reset()
            prev = s
    except KeyboardInterrupt:
        pass
    print("\nDétecteurs aboutis (depuis le dernier stock) :",
          ", ".join(f"{k}={v}" for k, v in eng.counts().items()))
    print(f"Bonus total affiché : {total:+.3f}")


if __name__ == "__main__":
    main()
