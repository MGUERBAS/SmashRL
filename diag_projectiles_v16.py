"""
Diagnostic v16 (2026-12-20) : hitbox des projectiles + hitbox À VENIR
=====================================================================
1. Projectiles : lance une boule de feu (Mario), un laser (Fox), une bombe
   (Link)... Chaque projectile actif doit afficher n_hitboxes >= 1 avec une
   position monde proche de pos, des dégâts cohérents (boule de feu Mario
   ~5 %). Si le jeu plante dès qu'un projectile sort : mettre
   PROJECTILE_HITBOXES_ENABLED = false dans reader.rs et me prévenir.
2. Hitbox à venir (dump ACMD, config/acmd_hitboxes.json) : fais un jab, un
   smash avant... "dans N f" doit descendre jusqu'à 0 au moment où la vraie
   hitbox (n_hitboxes live) apparaît.

    py -3.13 diag_projectiles_v16.py
Ctrl+C pour arrêter. Copie-moi quelques lignes.
"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import os
os.chdir(PROJECT_ROOT)   # config/acmd_hitboxes.json est lu en relatif

import pymem
from emulator.mod_bridge import ModBridge
from env.smash_env import _upcoming_hitbox_features, _projectile_hitbox_features


def main():
    pm = pymem.Pymem("Ryujinx.exe")
    bridge = ModBridge()
    if not bridge.connect(pm):
        print("❌ Mod introuvable (le .nro déployé est-il bien en v16 ?)")
        return
    print("✅ Connecté. Ctrl+C pour arrêter.\n")
    last = None
    try:
        while True:
            s = bridge.read()
            if s is None:
                time.sleep(0.5)
                continue
            if s.frame == last:
                time.sleep(0.002)
                continue
            last = s.frame
            lines = []
            for i in range(s.projectile_count):
                p = s.projectiles[i]
                hbs = [f"({h.x1:.1f},{h.y1:.1f}) r={h.size:.1f} dmg={h.power:.1f} ang={h.angle}"
                       for h in p.hitboxes[:max(0, min(p.n_hitboxes, len(p.hitboxes)))]]
                lines.append(f"  proj{i} cat={p.category} kind=0x{p.kind:X} pos=({p.pos_x:.1f},{p.pos_y:.1f}) "
                             f"n_hitboxes={p.n_hitboxes} {' | '.join(hbs)}")
            if s.projectile_count:
                pf = _projectile_hitbox_features(s)
                lines.append("  feats proj : " + " ".join(f"{v:.2f}" for v in pf))
            f = s.p1
            up = _upcoming_hitbox_features(f)
            if up[0] > 0 or f.n_hitboxes > 0:
                lines.append(f"  P1 motion=0x{f.motion_kind_hash & 0xFFFFFFFFFF:010X} mf={f.motion_frame:.1f} "
                             f"live_hitboxes={f.n_hitboxes} | à venir : dans {up[1]*30:.0f} f, "
                             f"dmg={up[2]*30:.1f} r={up[3]*15:.1f} avant={up[5]*30:.1f} haut={up[6]*30:.1f} "
                             f"fin_active={up[7]*30:.0f} f")
            if lines:
                print(f"frame {s.frame}\n" + "\n".join(lines))
            time.sleep(0.002)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
