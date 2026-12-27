"""
Diagnostic — IDs de battle objects (armes/items/projectiles)
=========================================================================
Round 2 (2026-07-23) : le premier scan (0..0x1000, IDs séquentiels
supposés) n'a rien trouvé, même pas P1/P2. Grep confirmé sur cpp.rs a
révélé pourquoi :
  - BattleObjectModuleAccessor a un champ PUBLIC battle_object_id: u32
    directement sur la struct — le mod lit maintenant directement les
    VRAIS IDs de P1/P2 (garantis exacts, aucun scan requis pour eux).
  - L'encodage de l'ID est confirmé : catégorie = (id >> 28), les 4
    bits de poids fort. BATTLE_OBJECT_ID_INVALID = 0x50000000 confirme
    ce format.

Le mod scanne maintenant TOUTES les catégories (0-15) x une plage
d'index par catégorie, plutôt qu'un seul bloc plat 0..N.

Disposition de diag_bo_ids (16 slots) :
  [0]     = battle_object_id RÉEL de P1 (garanti exact)
  [1]     = battle_object_id RÉEL de P2 (garanti exact)
  [2..14] = résultats du scan par catégorie (jusqu'à 13 objets)
  [15]    = canari (frame du dernier scan exécuté, -1 = jamais exécuté)

Utilisation :
    py -3.13 diag_scan_projectiles.py

Lance ça PENDANT une partie. Les IDs de P1/P2 doivent apparaître
IMMÉDIATEMENT (pas besoin d'attendre le throttle du scan — ils sont mis
à jour chaque frame). Regarde le nibble de poids fort (premier chiffre
hex) de ces IDs : c'est la catégorie "fighter" confirmée. Puis fais
apparaître une bombe de Link et regarde quel(s) ID(s) apparaissent
dans la plage [2..14] avec un nibble de poids fort DIFFÉRENT — c'est
probablement la catégorie "item".
"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pymem
from emulator.mod_bridge import ModBridge, DIAG_BO_MAX

CANARY_IDX = DIAG_BO_MAX - 1  # 15
SCAN_RESULTS_START = 2
SCAN_RESULTS_END = CANARY_IDX  # exclusif

# Sous-ensemble de constantes ITEM_KIND_* (lua_const.rs, confirmées par
# grep le 2026-07-23) utile pour reconnaître directement ce que le scan
# trouve, sans avoir à deviner par corrélation temporelle manuelle.
# Complète cette table au besoin avec d'autres ITEM_KIND_* si tu testes
# d'autres objets ramassables.
KNOWN_ITEM_KINDS = {
    0x78: "LINKBOMB (bombe de Link)",
    0x9C: "LINKARROW (flèche de Link)",
    0x1D: "BOOMERANG (générique)",
    0x6: "POKEBALL",
    0x3: "CAPSULE",
    0x2: "BOX",
    0x1: "BARREL",
    0x0: "ASSIST",
}


def _fmt_kind(raw) -> str:
    if raw is None or raw == -1:
        return ""
    known = KNOWN_ITEM_KINDS.get(raw)
    return f" kind=0x{raw:X} [{known}]" if known else f" kind=0x{raw:X}"


def _fmt_id(raw) -> str:
    """Affiche un ID en hex avec sa catégorie (nibble de poids fort) isolée."""
    if raw is None or raw == -1:
        return "—"
    unsigned = raw & 0xFFFFFFFF
    category = (unsigned >> 28) & 0xF
    index = unsigned & 0x0FFFFFFF
    return f"0x{unsigned:08X} (cat={category:X}, idx=0x{index:X})"


def _scan_results(state) -> list:
    """Retourne une liste de (id, kind) pour chaque objet trouvé."""
    return [
        (state.diag_bo_ids[i], state.diag_bo_kinds[i])
        for i in range(SCAN_RESULTS_START, SCAN_RESULTS_END)
        if state.diag_bo_ids[i] != -1
    ]


def _canary_frame(state):
    val = state.diag_bo_ids[CANARY_IDX]
    return None if val == -1 else val


def main():
    print("🔍 Attache à Ryujinx...")
    pm = pymem.Pymem("Ryujinx.exe")
    print(f"   OK — PID {pm.process_id}")

    bridge = ModBridge()
    if not bridge.connect(pm):
        print("❌ Mod introuvable — vérifie que le .nro a été recompilé")
        print("   avec la dernière version de reader.rs/lib.rs.")
        return

    print("\n✅ Connecté. Ctrl+C pour arrêter.")
    print("   Les IDs P1/P2 doivent apparaître immédiatement. Fais ensuite")
    print("   apparaître une bombe de Link et observe les nouveaux IDs.\n")

    last_p1 = None
    last_p2 = None
    last_scan_ids = None
    last_canary = "jamais vu"
    last_canary_log_time = 0.0

    try:
        while True:
            state = bridge.read()
            if state is None:
                print("⚠️  Lecture échouée — mod déconnecté ?")
                time.sleep(1)
                continue

            p1_id = state.diag_bo_ids[0]
            p2_id = state.diag_bo_ids[1]
            scan_ids = _scan_results(state)
            canary = _canary_frame(state)

            if p1_id != last_p1 or p2_id != last_p2:
                print(f"[frame={state.frame:>8}] P1 id={_fmt_id(p1_id)}  |  P2 id={_fmt_id(p2_id)}")
                last_p1, last_p2 = p1_id, p2_id

            if scan_ids != last_scan_ids:
                readable = [f"{_fmt_id(i)}{_fmt_kind(k)}" for (i, k) in scan_ids]
                print(f"[frame={state.frame:>8}] scan trouvé {state.diag_bo_count} objet(s) : {readable}")
                last_scan_ids = scan_ids

            now = time.time()
            if now - last_canary_log_time > 2.0:
                status = f"frame {canary}" if canary is not None else "JAMAIS EXÉCUTÉ"
                if canary != last_canary:
                    print(f"   ↳ canari (dernier scan exécuté) : {status}")
                last_canary = canary
                last_canary_log_time = now

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n\nArrêté.")
        print("Compare le nibble de catégorie (cat=X) de P1/P2 avec celui des")
        print("objets trouvés par le scan pendant qu'une bombe était active —")
        print("une catégorie différente = probablement la catégorie 'item'.")


if __name__ == "__main__":
    main()
