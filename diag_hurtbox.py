"""
Diagnostic hurtbox (protocole v13, 2026-12-20)
==============================================
Vérifie en jeu que les capsules de hurtbox (vl.prc -> hurtbox_table.rs)
tombent bien sur le corps du perso. Point à trancher : la conversion
os -> monde applique-t-elle l'échelle du modèle aux offsets ? On compare
la longueur MONDE de chaque capsule à sa longueur LOCALE (config/hurtboxes.yaml).
Ratio ~1 = pas d'échelle ; ratio stable ≠ 1 = échelle du modèle appliquée.
v14 : le mod mesure cette échelle lui-même en 3D (hurt_scale, affiché) ;
le ratio max des capsules de profil doit tomber sur hurt_scale.
Le ratio peut descendre sous 1 quand la capsule pointe vers la caméra
(axe z ignoré en 2D) : regarde surtout les capsules de profil (jambes debout).

Utilisation : perso en P1, au sol, immobile, puis accroupi, puis en l'air.
    py -3.13 diag_hurtbox.py            (P1 = Mario)
    py -3.13 diag_hurtbox.py koopa      (P1 = Bowser : nom de dossier interne du jeu)
Ctrl+C pour arrêter. Copie-moi quelques blocs affichés.
"""

import math
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pymem
import yaml
from emulator.mod_bridge import ModBridge


def main():
    table = yaml.safe_load((PROJECT_ROOT / "config" / "hurtboxes.yaml").read_text(encoding="utf-8")) or {}
    p1_name = sys.argv[1].lower() if len(sys.argv) > 1 else "mario"
    local = table.get(p1_name, [])
    if not local:
        print(f"⚠️  '{p1_name}' absent de config/hurtboxes.yaml — pas de comparaison locale. "
              f"Persos présents : {', '.join(sorted(table))}")

    pm = pymem.Pymem("Ryujinx.exe")
    bridge = ModBridge()
    if not bridge.connect(pm):
        print("❌ Mod introuvable (le .nro déployé est-il bien en v13 ?)")
        return
    print("✅ Connecté. Ctrl+C pour arrêter.\n")
    try:
        while True:
            s = bridge.read()
            if s is None:
                time.sleep(0.5)
                continue
            for name, f in (("P1", s.p1), ("P2", s.p2)):
                print(f"{name} kind={f.character_kind} status={f.status} pos=({f.pos_x:.1f},{f.pos_y:.1f}) "
                      f"hip=({f.hip_x:.1f},{f.hip_y:.1f}) n_hurtboxes={f.n_hurtboxes} hit_status={f.hit_status} "
                      f"hurt_scale={f.hurt_scale:.3f}")
                if f.n_hurtboxes == 0:
                    continue
                ys = []
                for j in range(f.n_hurtboxes):
                    hb = f.hurtboxes[j]
                    lw = math.hypot(hb.x2 - hb.x1, hb.y2 - hb.y1)
                    extra = ""
                    if name == "P1" and j < len(local):
                        o1, o2 = local[j]["o1"], local[j]["o2"]
                        ll = math.dist(o1, o2)
                        extra = f" | {local[j]['bone']:<9} long. locale={ll:.2f} -> ratio={lw / ll:.2f}" if ll > 1e-6 else f" | {local[j]['bone']}"
                    ys += [hb.y1 - hb.size, hb.y1 + hb.size, hb.y2 - hb.size, hb.y2 + hb.size]
                    print(f"   #{j:<2} ({hb.x1:7.2f},{hb.y1:7.2f})-({hb.x2:7.2f},{hb.y2:7.2f}) r={hb.size:.2f} "
                          f"long. monde={lw:.2f}{extra}")
                print(f"   hauteur totale du corps (hurtbox) : {min(ys) - f.pos_y:.1f} -> {max(ys) - f.pos_y:.1f} au-dessus de pos")
            print()
            time.sleep(1.0)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
