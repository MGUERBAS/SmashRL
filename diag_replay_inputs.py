"""
Diagnostic inputs / replay — étape 1 du chantier "apprendre des replays"
=========================================================================
Lit le bloc mémoire SÉPARÉ "SMIN" écrit par input_diag.rs (le .nro de
diag). RL_BRIDGE (v16) n'est pas touché : ce script ne gêne rien d'autre.

QUESTION À TRANCHER : quand Ultimate RELIT un replay, ControlModule
renvoie-t-il les inputs enregistrés des joueurs ? Si oui, on peut
convertir n'importe quel replay en données d'imitation sans décoder le
fichier .bin.

PROTOCOLE DE TEST (~10 min) :
  1. Lance Ryujinx avec le .nro de diag, puis un match COURT (1 stock ou
     1 min, Mario vs CPU niveau 3 par ex.). P1 = toi via manette_clavier.py.
  2. Dès le début du match :
         py -3.13 diag_replay_inputs.py record --out replay_diag_live.npz
     Joue normalement (jabs, sauts, specials, bouclier, quelques
     smashs, déplacements des deux côtés). Fin du match -> Ctrl+C.
  3. Sauvegarde le replay à l'écran de résultats.
  4. Coffre -> Replays -> relis CE replay, et lance au début :
         py -3.13 diag_replay_inputs.py record --out replay_diag_replay.npz
     Ctrl+C à la fin du replay.
  5. Compare les deux :
         py -3.13 diag_replay_inputs.py compare replay_diag_live.npz replay_diag_replay.npz
     -> envoie-moi la sortie (et diag_replay_inputs_log.txt).

Lecture du verdict : si les deux enregistrements s'alignent (positions
identiques, ce qui est normal pour un replay) ET que les boutons/stick
concordent à ~100 %, la voie replay est validée. Si pendant le replay
les inputs sont tous à zéro alors que les persos bougent, ControlModule
ne voit pas les inputs du replay et il faudra chercher ailleurs.

Utilisation :
    py -3.13 diag_replay_inputs.py record [--out fichier.npz]
    py -3.13 diag_replay_inputs.py compare live.npz replay.npz
    py -3.13 diag_replay_inputs.py stats live.npz replay.npz   (les données varient-elles ?)
"""

import argparse
import ctypes
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# --- Miroir EXACT de input_diag.rs (tailles vérifiées par assert des deux côtés) ---
DIAG_MAGIC_BYTES = b"\x4E\x49\x4D\x53"   # 0x534D494E "SMIN" little-endian
DIAG_VERSION = 1
INPUT_RING_LEN = 256


class InputSample(ctypes.Structure):
    _fields_ = [
        ("seq", ctypes.c_uint32), ("valid", ctypes.c_uint32),
        ("button_raw", ctypes.c_int32), ("button_on_mask", ctypes.c_uint32),
        ("cmd_cat", ctypes.c_int32 * 4),
        ("stick_x", ctypes.c_float), ("stick_y", ctypes.c_float),
        ("sub_x", ctypes.c_float), ("sub_y", ctypes.c_float),
        ("pos_x", ctypes.c_float), ("pos_y", ctypes.c_float),
        ("status", ctypes.c_int32), ("_pad", ctypes.c_int32),
    ]


class InputFrame(ctypes.Structure):
    _fields_ = [
        ("frame", ctypes.c_uint32), ("stage_id", ctypes.c_int32),
        ("p", InputSample * 2),
    ]


class RLInputDiagHeader(ctypes.Structure):
    _fields_ = [
        ("magic", ctypes.c_uint32), ("version", ctypes.c_uint32),
        ("frame", ctypes.c_uint32), ("write_count", ctypes.c_uint32),
    ]


assert ctypes.sizeof(InputSample) == 64, ctypes.sizeof(InputSample)
assert ctypes.sizeof(InputFrame) == 136, ctypes.sizeof(InputFrame)
HEADER_SIZE = ctypes.sizeof(RLInputDiagHeader)
RING_SIZE = ctypes.sizeof(InputFrame) * INPUT_RING_LEN

# CONTROL_PAD_BUTTON_* (lua_const.rs @ skyline-smash 258a566)
PAD_BUTTONS = {
    0x0: "ATTACK", 0x1: "SPECIAL", 0x2: "JUMP", 0x3: "GUARD", 0x4: "SMASH",
    0x5: "APPEAL_HI", 0x6: "APPEAL_LW", 0x7: "APPEAL_S_L", 0x8: "APPEAL_S_R",
    0x9: "CATCH", 0xA: "JUMP_MINI", 0xB: "CSTICK_ON", 0xC: "FLICK_JUMP",
    0xD: "STOCK_SHARE", 0xE: "ATTACK_RAW", 0xF: "SPECIAL_RAW",
    0x10: "GUARD_HOLD", 0x11: "SPECIAL_RAW2",
}

FIELDS = ("button_raw", "button_on_mask", "stick_x", "stick_y",
          "sub_x", "sub_y", "pos_x", "pos_y", "status", "seq", "valid")
LOG_PATH = PROJECT_ROOT / "diag_replay_inputs_log.txt"


def mask_names(mask: int) -> str:
    names = [n for b, n in PAD_BUTTONS.items() if mask & (1 << b)]
    return "+".join(names) if names else "-"


# ------------------------------------------------------------------ #
#  RECORD                                                             #
# ------------------------------------------------------------------ #

def connect():
    import pymem
    import emulator.mod_bridge as mb

    print("🔍 Attache à Ryujinx...")
    pm = pymem.Pymem("Ryujinx.exe")
    print(f"   OK — PID {pm.process_id}")
    # Même astuce que diag_hitbox.py : on réutilise le scan éprouvé de
    # ModBridge (vivacité sur frame à l'offset 8) avec NOTRE signature.
    mb.SIGNATURE = DIAG_MAGIC_BYTES + DIAG_VERSION.to_bytes(4, "little")
    bridge = mb.ModBridge()
    bridge._pm = pm
    print("🔍 Recherche du bloc diag inputs (SMIN)... lance un match / un replay si ce n'est pas fait.")
    addr = 0
    start = time.time()
    while addr == 0 and time.time() - start < 300:
        addr = bridge._scan(deadline=time.time() + 90)
        if addr == 0:
            print("   pas encore trouvé, nouvel essai...")
            time.sleep(2)
    if addr == 0:
        print("❌ Bloc SMIN introuvable. Le .nro déployé est-il bien le build de diag "
              "(DIAG_INPUT_ENABLED = true) ?")
        sys.exit(1)
    print(f"✅ Connecté à 0x{addr:016X}. Ctrl+C pour arrêter et sauvegarder.\n")
    return pm, addr


def record(out_path: Path):
    pm, addr = connect()
    log = open(LOG_PATH, "a", encoding="utf-8")
    log.write(f"\n===== record {out_path.name} {time.strftime('%Y-%m-%d %H:%M:%S')} =====\n")

    def out(line):
        print(line)
        log.write(line + "\n")

    rows = []          # (frame, stage, p1 fields..., p2 fields...)
    last_count = None
    lost = 0
    prev_desc = [None, None]
    raw_vs_mask = Counter()   # vérifie si get_button == masque check_button_on

    try:
        while True:
            hdr = RLInputDiagHeader.from_buffer_copy(pm.read_bytes(addr, HEADER_SIZE))
            if last_count is None:
                last_count = hdr.write_count   # on ignore l'historique d'avant le lancement
            if hdr.write_count == last_count:
                time.sleep(0.002)
                continue
            ring = (InputFrame * INPUT_RING_LEN).from_buffer_copy(
                pm.read_bytes(addr + HEADER_SIZE, RING_SIZE))
            new = (hdr.write_count - last_count) & 0xFFFFFFFF
            if new > INPUT_RING_LEN:
                lost += new - INPUT_RING_LEN
                last_count = (hdr.write_count - INPUT_RING_LEN) & 0xFFFFFFFF
                new = INPUT_RING_LEN
            for k in range(new):
                e = ring[(last_count + k) % INPUT_RING_LEN]
                row = [e.frame, e.stage_id]
                for pi in range(2):
                    s = e.p[pi]
                    row += [getattr(s, f) for f in FIELDS] + list(s.cmd_cat)
                    if not s.valid:
                        continue
                    raw_vs_mask["egal" if (s.button_raw & 0x3FFFF) == s.button_on_mask
                                else "different"] += 1
                    desc = (s.button_on_mask, round(s.stick_x, 1), round(s.stick_y, 1),
                            round(s.sub_x, 1), round(s.sub_y, 1))
                    if desc != prev_desc[pi]:
                        out(f"f{e.frame:>7} P{pi + 1} [{mask_names(s.button_on_mask)}] "
                            f"raw=0x{s.button_raw & 0xFFFFFFFF:08X} "
                            f"stick=({s.stick_x:+.2f},{s.stick_y:+.2f}) "
                            f"C=({s.sub_x:+.2f},{s.sub_y:+.2f}) "
                            f"cat=[{' '.join(f'{c & 0xFFFFFFFF:X}' for c in s.cmd_cat)}] "
                            f"pos=({s.pos_x:.1f},{s.pos_y:.1f}) st={s.status}")
                        prev_desc[pi] = desc
                rows.append(row)
            last_count = hdr.write_count
    except KeyboardInterrupt:
        pass

    out(f"\n{len(rows)} frames enregistrées, {lost} perdues (anneau dépassé).")
    out(f"get_button vs masque check_button_on : {dict(raw_vs_mask)}")
    if rows:
        arr = np.array(rows, dtype=np.float64)
        np.savez(out_path, data=arr, fields=np.array(FIELDS))
        nz = [(arr[:, 2 + pi * 15 + 1] != 0).mean() for pi in range(2)]   # button_on_mask
        st = [(np.abs(arr[:, 2 + pi * 15 + 2]) + np.abs(arr[:, 2 + pi * 15 + 3]) > 0.05).mean()
              for pi in range(2)]
        out(f"frames avec au moins un bouton : P1 {nz[0]:.0%}  P2 {nz[1]:.0%}")
        out(f"frames avec stick hors neutre  : P1 {st[0]:.0%}  P2 {st[1]:.0%}")
        out(f"📄 Sauvegardé dans {out_path}")
    log.close()


# ------------------------------------------------------------------ #
#  COMPARE                                                            #
# ------------------------------------------------------------------ #

def col(pi: int, name: str) -> int:
    if name.startswith("cat"):
        return 2 + pi * 15 + len(FIELDS) + int(name[3])
    return 2 + pi * 15 + FIELDS.index(name)


def find_offset(a: np.ndarray, b: np.ndarray):
    """Offset k tel que a[i] ≈ b[i + k], par vote sur les positions exactes
    (un replay est déterministe : les positions doivent être identiques)."""
    def key(r):
        return tuple(np.round(r[[col(0, "pos_x"), col(0, "pos_y"),
                                 col(1, "pos_x"), col(1, "pos_y")]], 2))
    index = {}
    for j, r in enumerate(b):
        index.setdefault(key(r), []).append(j)
    votes = Counter()
    moving = np.where(np.abs(np.diff(a[:, col(0, "pos_x")])) > 0.01)[0]
    sample = moving[:: max(1, len(moving) // 400)] if len(moving) else range(0, len(a), 10)
    for i in sample:
        for j in index.get(key(a[i]), [])[:5]:
            votes[j - i] += 1
    if not votes:
        return None, 0
    k, n = votes.most_common(1)[0]
    return k, n / max(1, len(sample))


def compare(live_path: Path, replay_path: Path):
    a = np.load(live_path)["data"]
    b = np.load(replay_path)["data"]
    log = open(LOG_PATH, "a", encoding="utf-8")

    def out(line):
        print(line)
        log.write(line + "\n")

    out(f"\n===== compare {live_path.name} vs {replay_path.name} =====")
    out(f"live : {len(a)} frames   replay : {len(b)} frames")
    k, conf = find_offset(a, b)
    if k is None:
        out("❌ Impossible d'aligner les deux enregistrements sur les positions.")
        out("   Soit ce n'est pas le même match, soit le replay a divergé (désync).")
        return
    out(f"Alignement : replay = live décalé de {k:+d} frames "
        f"(confiance {conf:.0%} des frames testées)")

    lo, hi = max(0, -k), min(len(a), len(b) - k)
    A, B = a[lo:hi], b[lo + k:hi + k]
    out(f"Recouvrement : {len(A)} frames")
    if len(A) < 60:
        out("❌ Recouvrement trop court pour conclure.")
        return

    pos_err = max(np.abs(A[:, col(pi, f)] - B[:, col(pi, f)]).max()
                  for pi in range(2) for f in ("pos_x", "pos_y"))
    out(f"Écart max de position : {pos_err:.3f} (≈0 attendu si le replay est fidèle)")

    for pi in range(2):
        out(f"\n--- P{pi + 1} ---")
        m_eq = (A[:, col(pi, "button_on_mask")] == B[:, col(pi, "button_on_mask")]).mean()
        r_eq = (A[:, col(pi, "button_raw")] == B[:, col(pi, "button_raw")]).mean()
        sx = np.abs(A[:, col(pi, "stick_x")] - B[:, col(pi, "stick_x")])
        sy = np.abs(A[:, col(pi, "stick_y")] - B[:, col(pi, "stick_y")])
        cx = np.abs(A[:, col(pi, "sub_x")] - B[:, col(pi, "sub_x")])
        cat_eq = np.mean([(A[:, col(pi, f"cat{c}")] == B[:, col(pi, f"cat{c}")]).mean()
                          for c in range(4)])
        live_active = (A[:, col(pi, "button_on_mask")] != 0).mean()
        rep_active = (B[:, col(pi, "button_on_mask")] != 0).mean()
        out(f"boutons (masque) identiques : {m_eq:.1%}   get_button identique : {r_eq:.1%}")
        out(f"stick : écart moyen x={sx.mean():.3f} y={sy.mean():.3f}  "
            f"(frames avec écart > 0.1 : {((sx > 0.1) | (sy > 0.1)).mean():.1%})")
        out(f"stick C : écart moyen x={cx.mean():.3f}")
        out(f"command flags identiques : {cat_eq:.1%}")
        out(f"frames avec bouton : live {live_active:.0%}  replay {rep_active:.0%}")
        # Les 5 premiers désaccords de boutons, pour comprendre la nature d'un écart.
        bad = np.where(A[:, col(pi, "button_on_mask")] != B[:, col(pi, "button_on_mask")])[0][:5]
        for i in bad:
            out(f"   ex. frame live {int(A[i, 0])} : live [{mask_names(int(A[i, col(pi, 'button_on_mask')]))}]"
                f"  replay [{mask_names(int(B[i, col(pi, 'button_on_mask')]))}]")

    out("\nLecture : boutons ~100 % et stick ~0 d'écart pour P1 = voie replay validée.")
    out("Inputs du replay tous à 0 alors que les persos bougent = ControlModule ne les voit pas.")
    log.close()


def stats(paths):
    """Vérifie que les données VARIENT vraiment (un champ constant ou à 0
    donnerait aussi 100 % de concordance au compare)."""
    log = open(LOG_PATH, "a", encoding="utf-8")

    def out(line):
        print(line)
        log.write(line + "\n")

    for path in paths:
        a = np.load(path)["data"]
        out(f"\n===== stats {Path(path).name} : {len(a)} frames =====")
        for pi in range(2):
            m = a[:, col(pi, "button_on_mask")].astype(np.int64)
            raw = a[:, col(pi, "button_raw")].astype(np.int64)
            out(f"--- P{pi + 1} ---")
            out(f"masques distincts : {len(np.unique(m))}   changements de masque : "
                f"{int((np.diff(m) != 0).sum())}   get_button distincts : {len(np.unique(raw))}")
            bits = [f"{n}={((m >> b) & 1).mean():.0%}" for b, n in PAD_BUTTONS.items()
                    if ((m >> b) & 1).any()]
            out("bits allumés (% des frames) : " + (", ".join(bits) if bits else "aucun"))
            top = Counter(m.tolist()).most_common(6)
            out("masques les plus fréquents : " + ", ".join(
                f"[{mask_names(k)}] {v / len(m):.0%}" for k, v in top))
            for f in ("stick_x", "stick_y", "sub_x", "sub_y"):
                v = a[:, col(pi, f)]
                out(f"{f:8s} min={v.min():+.2f} max={v.max():+.2f} écart-type={v.std():.3f} "
                    f"hors neutre (>0.2)={(np.abs(v) > 0.2).mean():.0%}")
            cats = [len(np.unique(a[:, col(pi, f'cat{c}')])) for c in range(4)]
            out(f"command flags distincts par catégorie : {cats}   "
                f"status distincts : {len(np.unique(a[:, col(pi, 'status')]))}")
    log.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record")
    r.add_argument("--out", default="replay_diag.npz")
    c = sub.add_parser("compare")
    c.add_argument("live")
    c.add_argument("replay")
    st = sub.add_parser("stats")
    st.add_argument("files", nargs="+")
    args = parser.parse_args()
    if args.cmd == "stats":
        stats(args.files)
    elif args.cmd == "record":
        record(PROJECT_ROOT / args.out if not Path(args.out).is_absolute() else Path(args.out))
    else:
        compare(Path(args.live), Path(args.replay))


if __name__ == "__main__":
    main()
