"""
extract_hurtboxes.py — vl.prc (hit_data) -> table de hurtbox pour le mod
=========================================================================
(2026-12-20, protocole v13)

Le jeu ne permet PAS de relire les hurtbox en direct (skyline-smash@258a566
n'expose que FighterUtil::set_hit_data / reset_hit_data). Leur forme est
une donnée statique : fighter/<perso>/param/vl.prc, liste `hit_data`, une
capsule par entrée : os porteur (node_id), deux points (offset1/offset2,
LOCAUX à l'os) et un rayon (size). Même lecture que l'éditeur Visionary
(Common-Leap/Visionary, src/data.rs).

Ce script lit un ou plusieurs vl.prc et GÉNÈRE :
  - smash_rl_bridge/src/hurtbox_table.rs  (compilé dans le mod : le mod
    place ces capsules sur les os à chaque frame, en coordonnées monde)
  - config/hurtboxes.yaml                 (même données, lisible)

Usage (le nom du perso = nom de dossier interne du jeu, ex: mario, samusd) :
    py -3.13 extract_hurtboxes.py mario=C:\\chemin\\vers\\mario\\param\\vl.prc
    py -3.13 extract_hurtboxes.py --fighter-dir C:\\dump\\fighter
        (prend tous les fighter/<nom>/param/vl.prc trouvés)
Puis recompiler le mod (cargo skyline build --release).

Le nom de dossier devient FIGHTER_KIND_<NOM EN MAJUSCULES> dans le Rust
généré : si une constante n'existe pas dans lua_const.rs, la compilation
échoue en le disant (pas de valeur devinée).

Perso absent de la table -> 0 hurtbox côté mod ; Python retombe alors
sur l'os "hip" comme centre du corps (comportement v12).
"""

import argparse
import struct
import sys
import zlib
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
RUST_OUT = PROJECT_ROOT / "smash_rl_bridge" / "src" / "hurtbox_table.rs"
YAML_OUT = PROJECT_ROOT / "config" / "hurtboxes.yaml"

# DOIT rester égal à MAX_HURTBOXES (types.rs) et mod_bridge.py.
MAX_HURTBOXES = 20


def hash40(s: str) -> int:
    b = s.encode()
    return (len(b) << 32) + zlib.crc32(b)


# Noms d'os courants, uniquement pour rendre la sortie lisible.
_BONE_NAMES = {hash40(n): n for n in [
    "top", "trans", "rot", "hip", "waist", "bust", "neck", "head", "jaw",
    "shoulderl", "shoulderr", "arml", "armr", "handl", "handr",
    "legl", "legr", "kneel", "kneer", "footl", "footr", "toel", "toer",
    "clavicler", "claviclel", "tail1", "tail2", "tail3", "s_stingd",
]}


def parse_prc(path: Path):
    """Lecteur minimal du format paracobn (param .prc de Smash Ultimate)."""
    d = path.read_bytes()
    if d[:8] != b"paracobn":
        raise ValueError(f"{path} : pas un fichier .prc (magic {d[:8]!r})")
    hsz, rsz = struct.unpack_from("<II", d, 8)
    hbase = 0x10
    hashes = [struct.unpack_from("<Q", d, hbase + 8 * i)[0] for i in range(hsz // 8)]
    rbase = hbase + hsz
    pbase = rbase + rsz

    def val(off):
        t = d[pbase + off]
        o = pbase + off + 1
        if t == 1:  return bool(d[o])
        if t == 2:  return struct.unpack_from("<b", d, o)[0]
        if t == 3:  return d[o]
        if t == 4:  return struct.unpack_from("<h", d, o)[0]
        if t == 5:  return struct.unpack_from("<H", d, o)[0]
        if t == 6:  return struct.unpack_from("<i", d, o)[0]
        if t == 7:  return struct.unpack_from("<I", d, o)[0]
        if t == 8:  return struct.unpack_from("<f", d, o)[0]
        if t == 9:  return ("hash40", hashes[struct.unpack_from("<I", d, o)[0]])
        if t == 10:
            so = struct.unpack_from("<I", d, o)[0]
            end = d.index(b"\0", rbase + so)
            return d[rbase + so:end].decode()
        if t == 11:
            n = struct.unpack_from("<I", d, o)[0]
            return [val(off + struct.unpack_from("<I", d, o + 4 + 4 * i)[0]) for i in range(n)]
        if t == 12:
            n, ro = struct.unpack_from("<II", d, o)
            out = {}
            for i in range(n):
                hi, po = struct.unpack_from("<II", d, rbase + ro + 8 * i)
                out[hashes[hi]] = val(off + po)
            return out
        raise ValueError(f"{path} : type de param inconnu {t} à l'offset {off}")

    return val(0)


_K = {n: hash40(n) for n in ["hit_data", "node_id", "size",
                             "offset1_x", "offset1_y", "offset1_z",
                             "offset2_x", "offset2_y", "offset2_z"]}


def read_hurtboxes(path: Path) -> list:
    root = parse_prc(path)
    hit_data = root.get(_K["hit_data"])
    if not isinstance(hit_data, list):
        raise ValueError(f"{path} : pas de liste hit_data")
    out = []
    for i, e in enumerate(hit_data):
        node = e[_K["node_id"]]
        if not (isinstance(node, tuple) and node[0] == "hash40"):
            raise ValueError(f"{path} : hit_data[{i}].node_id n'est pas un hash40")
        out.append({
            "node": node[1],
            "bone": _BONE_NAMES.get(node[1], f"0x{node[1]:010X}"),
            "o1": [float(e[_K["offset1_x"]]), float(e[_K["offset1_y"]]), float(e[_K["offset1_z"]])],
            "o2": [float(e[_K["offset2_x"]]), float(e[_K["offset2_y"]]), float(e[_K["offset2_z"]])],
            "size": float(e[_K["size"]]),
        })
    return out


def _f(x: float) -> str:
    s = f"{float(x):.6g}"
    return s if ("." in s or "e" in s) else s + ".0"


def write_rust(table: dict):
    lines = [
        "// GÉNÉRÉ par extract_hurtboxes.py — NE PAS MODIFIER À LA MAIN.",
        "// Source : fighter/<perso>/param/vl.prc (liste hit_data).",
        "// Offsets LOCAUX à l'os ; le mod les convertit en monde chaque frame",
        "// (ModelModule::joint_global_position_with_offset, validé en jeu).",
        "use smash::lib::lua_const::*;",
        "",
        "pub struct HurtDef { pub node: u64, pub o1: [f32; 3], pub o2: [f32; 3], pub size: f32 }",
        "",
    ]
    for name, boxes in sorted(table.items()):
        lines.append(f"static {name.upper()}: [HurtDef; {len(boxes)}] = [")
        for b in boxes:
            lines.append(
                f"    HurtDef {{ node: 0x{b['node']:010X}, "
                f"o1: [{', '.join(_f(v) for v in b['o1'])}], "
                f"o2: [{', '.join(_f(v) for v in b['o2'])}], "
                f"size: {_f(b['size'])} }}, // {b['bone']}"
            )
        lines.append("];")
        lines.append("")
    lines.append("/// Hurtbox du perso `kind` (FIGHTER_KIND_*), vide si perso pas encore extrait.")
    lines.append("pub unsafe fn hurtboxes_for(kind: i32) -> &'static [HurtDef] {")
    for name in sorted(table):
        lines.append(f"    if kind == *FIGHTER_KIND_{name.upper()} as i32 {{ return &{name.upper()}; }}")
    lines.append("    &[]")
    lines.append("}")
    RUST_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_yaml(table: dict):
    lines = ["# GÉNÉRÉ par extract_hurtboxes.py depuis vl.prc (hit_data) — ne pas modifier.",
             "# Capsules : os porteur, deux points LOCAUX à l'os, rayon."]
    for name, boxes in sorted(table.items()):
        lines.append(f"{name}:")
        for b in boxes:
            lines.append(f"  - {{bone: {b['bone']}, node: 0x{b['node']:010X}, "
                         f"o1: [{', '.join(f'{v:g}' for v in b['o1'])}], "
                         f"o2: [{', '.join(f'{v:g}' for v in b['o2'])}], size: {b['size']:g}}}")
    YAML_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entries", nargs="*", help="nom=chemin/vers/vl.prc (nom = dossier interne, ex: mario)")
    ap.add_argument("--fighter-dir", help="dossier 'fighter' extrait du data.arc")
    args = ap.parse_args()

    sources = {}
    for e in args.entries:
        if "=" not in e:
            sys.exit(f"Argument invalide '{e}' : attendu nom=chemin (ex: mario=C:\\...\\vl.prc)")
        name, p = e.split("=", 1)
        sources[name.strip().lower()] = Path(p)
    if args.fighter_dir:
        for p in sorted(Path(args.fighter_dir).glob("*/param/vl.prc")):
            sources.setdefault(p.parent.parent.name.lower(), p)
    if not sources:
        sys.exit("Aucun vl.prc donné. Voir l'aide : py -3.13 extract_hurtboxes.py -h")

    table = {}
    for name, path in sources.items():
        if not name.isidentifier():
            print(f"⚠️  {name} : nom de dossier inutilisable comme identifiant Rust, ignoré")
            continue
        try:
            boxes = read_hurtboxes(path)
        except Exception as ex:
            print(f"⚠️  {name} : {ex} — ignoré")
            continue
        if len(boxes) > MAX_HURTBOXES:
            print(f"⚠️  {name} : {len(boxes)} hurtbox, seules les {MAX_HURTBOXES} premières seront lues par le mod")
        table[name] = boxes
        print(f"✅ {name} : {len(boxes)} hurtbox ({', '.join(b['bone'] for b in boxes)})")

    if not table:
        sys.exit("Rien à écrire.")
    write_rust(table)
    write_yaml(table)
    print(f"\n📝 {RUST_OUT}\n📝 {YAML_OUT}\n→ Recompile le mod : cd smash_rl_bridge && cargo skyline build --release")


if __name__ == "__main__":
    main()
