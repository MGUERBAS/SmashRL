"""
Diagnostic hitbox — étape 1 du chantier "hitbox dans les observations"
=======================================================================
Lit le bloc mémoire SÉPARÉ "SMHD" écrit par hitbox_diag.rs (le .nro de
diag). RL_BRIDGE (v11) n'est pas touché : ce script ne gêne rien d'autre.

QUESTION À TRANCHER : AttackData.x/y/z est-il un offset LOCAL (relatif à
l'os porteur) ou déjà une position MONDE ? Le script affiche, pour chaque
hitbox active :
    raw     = AttackData.x/y brut
    w_true  = conversion monde via joint_global_position_with_offset(.., true)
    w_false = idem avec false
et la distance de chacun à la position du perso (pos). Une vraie hitbox de
jab est à ~5-15 unités du perso : la bonne colonne est celle qui reste
proche de pos ET qui suit le perso quand il se déplace sur le stage.

PROTOCOLE DE TEST (Mario en P1, n'importe quel adversaire en P2) :
  1. Au centre du stage : 3 jabs face à droite, puis 3 face à gauche.
  2. Va au bord droit du stage, refais 2 jabs (la position change
     beaucoup -> si raw ne bouge pas, raw est local).
  3. Un fsmash, un nair, un up-B (hitbox étirées / plusieurs ids).
  4. Une roulade et une esquive sur place (vérifie hit_status : doit
     passer à 2 = intangible pendant l'esquive).
  5. Ctrl+C -> résumé + fichier diag_hitbox_log.txt à m'envoyer.

Utilisation :
    py -3.13 diag_hitbox.py
"""

import ctypes
import math
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pymem
import emulator.mod_bridge as mb

# --- Miroir EXACT de hitbox_diag.rs (tailles vérifiées par assert des deux côtés) ---
DIAG_MAGIC_BYTES = b"\x44\x48\x4D\x53"   # 0x534D4844 "SMHD" little-endian
DIAG_VERSION = 1
DIAG_HITBOX_IDS = 8
F3 = ctypes.c_float * 3


class DiagHitbox(ctypes.Structure):
    _fields_ = [
        ("node", ctypes.c_uint64),
        ("active", ctypes.c_int32), ("data_ok", ctypes.c_int32),
        ("raw_x", ctypes.c_float), ("raw_y", ctypes.c_float), ("raw_z", ctypes.c_float),
        ("raw_x2", ctypes.c_float), ("raw_y2", ctypes.c_float), ("raw_z2", ctypes.c_float),
        ("power", ctypes.c_float), ("size", ctypes.c_float),
        ("vector", ctypes.c_int32), ("r_eff", ctypes.c_int32),
        ("r_fix", ctypes.c_int32), ("r_add", ctypes.c_int32),
        ("w_true", F3), ("w_false", F3), ("w2_true", F3),
        ("_pad", ctypes.c_int32),
    ]


class DiagFighter(ctypes.Structure):
    _fields_ = [
        ("pos_x", ctypes.c_float), ("pos_y", ctypes.c_float),
        ("facing", ctypes.c_float), ("motion_frame", ctypes.c_float),
        ("status", ctypes.c_int32), ("hit_total_status", ctypes.c_int32),
        ("part_size", ctypes.c_uint64),
        ("n_active", ctypes.c_int32), ("_pad0", ctypes.c_int32),
        ("bone_top", F3), ("bone_hip", F3), ("bone_head", F3),
        ("_pad1", ctypes.c_int32),
        ("hitboxes", DiagHitbox * DIAG_HITBOX_IDS),
    ]


class RLHitboxDiag(ctypes.Structure):
    _fields_ = [
        ("magic", ctypes.c_uint32), ("version", ctypes.c_uint32),
        ("frame", ctypes.c_uint32), ("_pad", ctypes.c_uint32),
        ("p1", DiagFighter), ("p2", DiagFighter),
    ]


assert ctypes.sizeof(DiagHitbox) == 104, ctypes.sizeof(DiagHitbox)
assert ctypes.sizeof(DiagFighter) == 912, ctypes.sizeof(DiagFighter)
assert ctypes.sizeof(RLHitboxDiag) == 1840, ctypes.sizeof(RLHitboxDiag)

HIT_STATUS_NAMES = {0: "normal", 1: "INVINCIBLE", 2: "INTANGIBLE", 3: "off"}
LOG_PATH = PROJECT_ROOT / "diag_hitbox_log.txt"


def dist(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


class Stats:
    """Accumule les distances au perso pour le verdict final."""
    def __init__(self):
        self.n = 0
        self.raw = self.wt = self.wf = 0.0
        self.raw_max = self.wt_max = self.wf_max = 0.0
        self.pos_spread = []   # (pos_x, raw_x, wt_x) pour voir qui suit le perso

    def add(self, f, h):
        dr = dist(h.raw_x, h.raw_y, f.pos_x, f.pos_y)
        dt = dist(h.w_true[0], h.w_true[1], f.pos_x, f.pos_y)
        df = dist(h.w_false[0], h.w_false[1], f.pos_x, f.pos_y)
        self.n += 1
        self.raw += dr; self.wt += dt; self.wf += df
        self.raw_max = max(self.raw_max, dr)
        self.wt_max = max(self.wt_max, dt)
        self.wf_max = max(self.wf_max, df)
        self.pos_spread.append((f.pos_x, h.raw_x, h.w_true[0]))


def span(values):
    return (max(values) - min(values)) if values else 0.0


def main():
    print("🔍 Attache à Ryujinx...")
    pm = pymem.Pymem("Ryujinx.exe")
    print(f"   OK — PID {pm.process_id}")

    # Réutilise le scan éprouvé de ModBridge (grosses régions d'abord +
    # test de vivacité sur frame à l'offset 8), avec NOTRE signature.
    # check_chunk() lit mb.SIGNATURE au moment de l'appel -> on le remplace.
    mb.SIGNATURE = DIAG_MAGIC_BYTES + DIAG_VERSION.to_bytes(4, "little")
    bridge = mb.ModBridge()
    bridge._pm = pm
    print("🔍 Recherche du bloc diag hitbox (SMHD)... lance un match si ce n'est pas fait.")
    addr = 0
    start = time.time()
    while addr == 0 and time.time() - start < 300:
        addr = bridge._scan(deadline=time.time() + 90)
        if addr == 0:
            print("   pas encore trouvé, nouvel essai...")
            time.sleep(2)
    if addr == 0:
        print("❌ Bloc SMHD introuvable. Le .nro déployé est-il bien le build de diag ?")
        return
    print(f"✅ Connecté à 0x{addr:016X}. Ctrl+C pour arrêter et voir le résumé.\n")

    size = ctypes.sizeof(RLHitboxDiag)
    log = open(LOG_PATH, "w", encoding="utf-8")

    def out(line):
        print(line)
        log.write(line + "\n")

    stats = {1: Stats(), 2: Stats()}
    last_frame = None
    last_hit_status = {1: None, 2: None}
    prev_active = {1: 0, 2: 0}
    bones_printed = False

    try:
        while True:
            d = RLHitboxDiag.from_buffer_copy(pm.read_bytes(addr, size))
            if d.frame == last_frame:
                time.sleep(0.002)
                continue
            last_frame = d.frame

            if not bones_printed and (d.p1.bone_top[0] or d.p1.bone_hip[1]):
                for pi, f in ((1, d.p1), (2, d.p2)):
                    out(f"[os] P{pi} pos=({f.pos_x:.1f},{f.pos_y:.1f}) "
                        f"top=({f.bone_top[0]:.1f},{f.bone_top[1]:.1f}) "
                        f"hip=({f.bone_hip[0]:.1f},{f.bone_hip[1]:.1f}) "
                        f"head=({f.bone_head[0]:.1f},{f.bone_head[1]:.1f}) "
                        f"part_size={f.part_size}")
                bones_printed = True

            for pi, f in ((1, d.p1), (2, d.p2)):
                if f.hit_total_status != last_hit_status[pi]:
                    out(f"f{d.frame:>7} P{pi} hit_status -> {f.hit_total_status} "
                        f"({HIT_STATUS_NAMES.get(f.hit_total_status, '?')}) status={f.status}")
                    last_hit_status[pi] = f.hit_total_status

                if f.n_active == 0:
                    if prev_active[pi]:
                        out(f"f{d.frame:>7} P{pi} -- plus de hitbox (motion_frame={f.motion_frame:.1f})")
                    prev_active[pi] = 0
                    continue

                if not prev_active[pi]:
                    out(f"f{d.frame:>7} P{pi} ++ hitbox ON  status={f.status} "
                        f"motion_frame={f.motion_frame:.1f} facing={f.facing:+.0f} "
                        f"pos=({f.pos_x:.1f},{f.pos_y:.1f}) "
                        f"hip=({f.bone_hip[0]:.1f},{f.bone_hip[1]:.1f}) "
                        f"head=({f.bone_head[0]:.1f},{f.bone_head[1]:.1f})")
                prev_active[pi] = 1

                for i in range(DIAG_HITBOX_IDS):
                    h = f.hitboxes[i]
                    if not h.active:
                        continue
                    if not h.data_ok:
                        out(f"           id{i} actif mais attack_data NULL")
                        continue
                    stats[pi].add(f, h)
                    capsule = (h.raw_x2, h.raw_y2, h.raw_z2) != (0.0, 0.0, 0.0)
                    out(f"           id{i} node=0x{h.node:010X} "
                        f"raw=({h.raw_x:7.2f},{h.raw_y:7.2f},{h.raw_z:6.2f}) "
                        f"w_true=({h.w_true[0]:7.2f},{h.w_true[1]:7.2f}) "
                        f"w_false=({h.w_false[0]:7.2f},{h.w_false[1]:7.2f}) "
                        f"| d_raw={dist(h.raw_x, h.raw_y, f.pos_x, f.pos_y):6.1f} "
                        f"d_true={dist(h.w_true[0], h.w_true[1], f.pos_x, f.pos_y):6.1f} "
                        f"d_false={dist(h.w_false[0], h.w_false[1], f.pos_x, f.pos_y):6.1f} "
                        f"| r={h.size:.1f} dmg={h.power:.1f} ang={h.vector} "
                        f"kbg={h.r_eff} fkb={h.r_fix} bkb={h.r_add}"
                        + (f" capsule2_raw=({h.raw_x2:.1f},{h.raw_y2:.1f}) "
                           f"w2_true=({h.w2_true[0]:.1f},{h.w2_true[1]:.1f})" if capsule else ""))
    except KeyboardInterrupt:
        pass

    out("\n===== RÉSUMÉ =====")
    for pi in (1, 2):
        s = stats[pi]
        if s.n == 0:
            out(f"P{pi} : aucune hitbox vue.")
            continue
        out(f"P{pi} : {s.n} hitbox-frames")
        out(f"   distance moyenne au perso : raw={s.raw/s.n:.1f}  w_true={s.wt/s.n:.1f}  "
            f"w_false={s.wf/s.n:.1f}")
        out(f"   distance max              : raw={s.raw_max:.1f}  w_true={s.wt_max:.1f}  "
            f"w_false={s.wf_max:.1f}")
        px = [p for p, _, _ in s.pos_spread]
        rx = [r for _, r, _ in s.pos_spread]
        wx = [w for _, _, w in s.pos_spread]
        out(f"   amplitude en x sur la session : perso={span(px):.1f}  raw={span(rx):.1f}  "
            f"w_true={span(wx):.1f}")
        out("   lecture : la bonne colonne a une distance moyenne de ~5-20 ET une "
            "amplitude en x proche de celle du perso.")
    log.close()
    print(f"\n📄 Log écrit dans {LOG_PATH}")


if __name__ == "__main__":
    main()
