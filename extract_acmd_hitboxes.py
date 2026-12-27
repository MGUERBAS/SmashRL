"""
extract_acmd_hitboxes.py — dump ACMD -> table des hitbox par coup et par frame
===============================================================================
(2026-12-20, "hitbox à venir")

Sources (dépôts communautaires publics) :
  - WuBoytH/SSBU-Dumped-Scripts : scripts ACMD du jeu, dossier smashline/
    (<perso>/<perso>/<Script>.txt, fonctions `game_xxx`).
  - WuBoytH/SSBU-Dumped-Motion-Lists : motion_list.yml de chaque perso,
    qui relie chaque motion (ex: attack_11) à son script (game_attack11).
  - lua_const.rs de skyline-smash@258a566 : FIGHTER_KIND_<NOM> -> entier,
    pour que Python retrouve la table du perso à partir de character_kind.

Sortie : config/acmd_hitboxes.json
  { "<fighter_kind>": { "name": "mario",
                        "motions": { "<hash40 motion en hex>": [événement, ...] } } }
  événement = [debut, fin, degats, rayon, angle, kb, os_top, x, y, z]
    debut/fin : en frames de MOTION (MotionModule::frame) — validé en jeu le
                2026-12-20 : motion_frame = frame ACMD - 1 (jab de Mario :
                ATTACK à frame(2), vu actif à motion_frame 1). fin = -1 si la
                hitbox n'est jamais retirée explicitement (jusqu'à la fin du coup).
    kb       : BKB + KBG + FKB (même indicateur que l'obs live)
    os_top   : 1 si la hitbox est sur l'os "top" (offset alors relatif au
               perso : z = vers l'avant, y = hauteur) ; 0 sinon.

Interpréteur volontairement SIMPLE (limites connues, documentées) :
  - frame()/wait() suivis ; boucles `for _ in 0..N` déroulées ;
  - `if ... { }` exécutés, branches `else` ignorées (approximation) ;
  - ATTACK_ABS (lancers) ignoré ; FT_MOTION_RATE sans effet (on travaille en
    frames d'animation, comme motion_frame).

Usage :
    py -3.13 extract_acmd_hitboxes.py --scripts <...>/SSBU-Dumped-Scripts/smashline
        --motion-lists <...>/SSBU-Dumped-Motion-Lists/fighter --lua-const <...>/lua_const.rs
"""

import argparse
import json
import re
import sys
import zlib
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
OUT = PROJECT_ROOT / "config" / "acmd_hitboxes.json"


def hash40(s: str) -> int:
    b = s.encode()
    return (len(b) << 32) + zlib.crc32(b)


_FN_RE = re.compile(r'unsafe\s+extern\s+"C"\s+fn\s+(game_\w+)\s*\(')
_FRAME_RE = re.compile(r'^\s*frame\([^,]+,\s*([0-9.]+)\s*\)')
_WAIT_RE = re.compile(r'^\s*wait\([^,]+,\s*([0-9.]+)\s*\)')
_FOR_RE = re.compile(r'^\s*for\s+_?\w*\s+in\s+0\.\.(\d+)\s*\{')
_ATTACK_RE = re.compile(r'(?:macros::)?ATTACK\((.*)\);')
_CLEAR_ALL_RE = re.compile(r'AttackModule::clear_all\(')
_CLEAR_RE = re.compile(r'AttackModule::clear\([^,]+,\s*(\d+)')


def _split_args(s: str) -> list:
    out, depth, cur = [], 0, []
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append("".join(cur).strip()); cur = []
        else:
            cur.append(ch)
    if cur:
        out.append("".join(cur).strip())
    return out


def _num(s: str):
    try:
        return float(s)
    except ValueError:
        return None


def split_functions(text: str) -> dict:
    """{nom_fonction: [lignes du corps]} pour chaque game_xxx du fichier."""
    funcs = {}
    matches = list(_FN_RE.finditer(text))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        funcs[m.group(1)] = text[m.end():end].splitlines()
    return funcs


def _block(lines, i):
    """Lignes du bloc ouvert à la ligne i (accolade en fin de ligne) -> (corps, index après)."""
    depth = lines[i].count("{") - lines[i].count("}")
    body = []
    j = i + 1
    while j < len(lines) and depth > 0:
        depth += lines[j].count("{") - lines[j].count("}")
        if depth > 0:
            body.append(lines[j])
        j += 1
    return body, j


def interpret(lines) -> list:
    state = {"f": 0.0, "open": {}, "events": []}

    def close(hid, at):
        ev = state["open"].pop(hid, None)
        if ev is not None:
            ev[1] = at
            state["events"].append(ev)

    def run(ls):
        i = 0
        while i < len(ls):
            line = ls[i]
            s = line.strip()
            m = _FOR_RE.match(line)
            if m:
                body, i = _block(ls, i)
                for _ in range(int(m.group(1))):
                    run(body)
                continue
            if s.startswith("else") or s.startswith("} else"):
                # Saute la branche else : profondeur 1 à l'ouverture.
                depth, j = 1, i + 1
                while j < len(ls) and depth > 0:
                    depth += ls[j].count("{") - ls[j].count("}")
                    j += 1
                i = j
                continue
            m = _FRAME_RE.match(line)
            if m:
                state["f"] = float(m.group(1))
            m = _WAIT_RE.match(line)
            if m:
                state["f"] += float(m.group(1))
            if "ATTACK_ABS" not in s:
                m = _ATTACK_RE.search(s)
                if m:
                    a = _split_args(m.group(1))
                    if len(a) >= 16:
                        hid = _num(a[1])
                        bone_m = re.search(r'"([^"]+)"', a[3])
                        vals = [_num(x) for x in a[4:13]]
                        if hid is not None and bone_m and None not in vals:
                            dmg, ang, kbg, fkb, bkb, size, x, y, z = vals
                            hid = int(hid)
                            close(hid, state["f"])
                            # [debut, fin, dmg, size, angle, kb, top, x, y, z] en frames ACMD
                            state["open"][hid] = [state["f"], -1, dmg, size, int(ang),
                                                  kbg + fkb + bkb,
                                                  1 if bone_m.group(1) == "top" else 0, x, y, z]
            if _CLEAR_ALL_RE.search(s):
                for hid in list(state["open"]):
                    close(hid, state["f"])
            else:
                m = _CLEAR_RE.search(s)
                if m:
                    close(int(m.group(1)), state["f"])
            i += 1

    run(lines)
    for hid in list(state["open"]):
        ev = state["open"].pop(hid)
        state["events"].append(ev)   # fin = -1 (jamais retirée)
    out = []
    for ev in state["events"]:
        start = ev[0] - 1.0                       # frame ACMD -> motion_frame
        end = ev[1] - 1.0 if ev[1] >= 0 else -1.0
        if end >= 0 and end <= start:
            continue                              # hitbox d'une frame "fantôme" (redéfinie aussitôt)
        out.append([round(start, 2), round(end, 2)] + [round(v, 3) if isinstance(v, float) else v for v in ev[2:]])
    out.sort(key=lambda e: e[0])
    return out


def load_motion_scripts(motion_list: Path) -> dict:
    """{nom_motion: game_script} depuis motion_list.yml (lecture ligne à ligne, sans PyYAML)."""
    res, cur = {}, None
    for line in motion_list.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^  ([A-Za-z0-9_]+):\s*$", line)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r"^    game_script:\s*(\S+)", line)
        if m and cur:
            res[cur] = m.group(1)
    return res


def load_fighter_kinds(lua_const: Path) -> dict:
    kinds = {}
    for m in re.finditer(r"^\s*FIGHTER_KIND_([A-Z0-9_]+):\s*(0x[0-9A-Fa-f]+|\d+),",
                         lua_const.read_text(encoding="utf-8", errors="replace"), re.M):
        kinds[m.group(1).lower()] = int(m.group(2), 0)
    return kinds


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scripts", required=True, help="dossier smashline/ de SSBU-Dumped-Scripts")
    ap.add_argument("--motion-lists", required=True, help="dossier fighter/ de SSBU-Dumped-Motion-Lists")
    ap.add_argument("--lua-const", required=True, help="lua_const.rs de skyline-smash")
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()

    kinds = load_fighter_kinds(Path(args.lua_const))
    table, n_motions, n_events = {}, 0, 0
    for fdir in sorted(Path(args.scripts).iterdir()):
        name = fdir.name
        body_dir = fdir / name
        ml = Path(args.motion_lists) / name / "motion" / "body" / "c00" / "motion_list.yml"
        if name not in kinds or not body_dir.is_dir() or not ml.is_file():
            continue
        funcs = {}
        for f in body_dir.glob("*.txt"):
            funcs.update(split_functions(f.read_text(encoding="utf-8", errors="replace")))
        motions = {}
        for motion, script in load_motion_scripts(ml).items():
            if script in funcs:
                evs = interpret(funcs[script])
                if evs:
                    motions[f"0x{hash40(motion):010X}"] = evs
                    n_events += len(evs)
        if motions:
            table[str(kinds[name])] = {"name": name, "motions": motions}
            n_motions += len(motions)
            print(f"✅ {name:<14} kind={kinds[name]:<4} {len(motions):>4} coups avec hitbox")
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(table, separators=(",", ":")), encoding="utf-8")
    print(f"\n📝 {args.out} — {len(table)} persos, {n_motions} coups, {n_events} hitbox")


if __name__ == "__main__":
    main()
