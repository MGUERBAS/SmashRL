"""
Diagnostic v19 (2026-12-21) : frame data LIVE du coup en cours
==============================================================
Vérifie en jeu les 6 champs ajoutés au mod v19 (types.rs) et les features
qu'en tire l'observation (smash_env.py, _frame_data_features()).

À faire (Mario contre un CPU immobile en entraînement, puis un perso lourd) :
1. Jab 1 dans le vide : à la frame où "actionable" repasse à 1, comparer mf
   à cancel_frame (attendu : mf ~ cancel_frame) et "avant d'agir" doit être
   descendu jusqu'à 0. Avantage bouclier prédit : UFD dit -14 pour le jab 1,
   -22 pour le smash avant (loin), -13 pour le tilt avant.
2. Jab / smash avant sur le BOUCLIER du CPU : la ligne SHIELDSTUN montre
   shieldstun_left du CPU frame par frame. S'il DESCEND, c'est bien le
   restant ; s'il reste fixe, c'est le total (dis-le-moi). "avantage live"
   au moment où les deux redeviennent actionnables = vrai avantage bouclier.
3. Prends un coup (hitstun) : hitstun_left doit descendre jusqu'à 0.
4. Un aérien puis atterrissage : pendant le landing lag, "avant d'agir"
   doit donner le landing lag restant.

    py -3.13 diag_frame_data.py
Ctrl+C pour arrêter. Copie-moi les lignes autour de chaque test.
"""

import os
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(PROJECT_ROOT)   # config/acmd_hitboxes.json est lu en relatif

import pymem
from emulator.mod_bridge import ModBridge
from env.smash_env import (
    _frame_data_features, _frames_until_actionable, _move_shield_advantage,
)


def _line(name, f, opp) -> str:
    adv = _move_shield_advantage(f)
    feats = _frame_data_features(f, opp)
    return (f"  {name} st={f.status:3d} motion=0x{f.motion_kind_hash & 0xFFFFFFFFFF:010X} "
            f"mf={f.motion_frame:5.1f} end={f.motion_end_frame:5.1f} rate={f.motion_rate:.2f} "
            f"cancel={f.cancel_frame:5.1f} act={f.actionable} "
            f"hitstun={f.hitstun_left:5.1f} shieldstun={f.shieldstun_left:4.1f} | "
            f"avant d'agir={_frames_until_actionable(f):5.1f} f "
            f"avantage live={feats[2] * 30:+5.1f} "
            f"bouclier prédit={'?' if adv is None else f'{adv:+.0f}'}")


def main():
    pm = pymem.Pymem("Ryujinx.exe")
    bridge = ModBridge()
    if not bridge.connect(pm):
        print("❌ Mod introuvable (le .nro déployé est-il bien en v19 ?)")
        return
    print("✅ Connecté. Ctrl+C pour arrêter.\n")
    last = None
    prev_act = {}
    try:
        while True:
            s = bridge.read()
            if s is None:
                time.sleep(0.5)
                continue
            if s.frame == last:
                time.sleep(0.001)
                continue
            last = s.frame
            out = []
            for name, f, opp in (("P1", s.p1, s.p2), ("P2", s.p2, s.p1)):
                busy = (not f.actionable) or f.shieldstun_left > 0 or f.hitstun_left > 0
                if busy or prev_act.get(name) == 0:
                    out.append(_line(name, f, opp))
                if prev_act.get(name) == 0 and f.actionable:
                    out.append(f"  >>> {name} redevient actionnable à mf={f.motion_frame:.1f} "
                               f"(cancel_frame={f.cancel_frame:.1f}, end={f.motion_end_frame:.1f})")
                prev_act[name] = f.actionable
            if out:
                print(f"frame {s.frame}\n" + "\n".join(out))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
