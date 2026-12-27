"""
Diagnostic — validation de read_projectiles() en production
=========================================================================
Contrairement à diag_scan_projectiles.py (qui lit le canal DIAGNOSTIC
diag_bo_ids/diag_bo_kinds), ce script lit le VRAI state.projectiles[]
— exactement ce que smash_env.py utilise pour construire l'observation
envoyée au réseau. Sert à confirmer que l'implémentation de production
(reader.rs::read_projectiles(), catégorie item confirmée le 2026-07-23)
fonctionne correctement en conditions réelles, pas seulement dans le
diagnostic qui a servi à la découvrir.

Utilisation :
    py -3.13 diag_read_projectiles.py

Lance ça PENDANT une partie, fais apparaître une bombe de Link (ou tout
autre item ramassable) et vérifie que active=1 apparaît avec une
position qui bouge de façon cohérente avec ce que tu vois à l'écran.

⚠️ Cette validation ne couvre que les ITEMS (catégorie 4 du battle
object id, confirmée empiriquement). Les projectiles liés à un
personnage (boule de feu de Mario, flèche de Link tirée en spécial,
etc.) sont probablement dans une catégorie WEAPON séparée, PAS ENCORE
couverte par read_projectiles() — voir diag_scan_projectiles.py
(scan diagnostic, toutes catégories) pour identifier cette catégorie
si le test avec une boule de feu montre rien ici.
"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pymem
from emulator.mod_bridge import ModBridge


def _fmt_projectile(p) -> str:
    return (
        f"active={p.active} owner={p.owner} "
        f"pos=({p.pos_x:7.2f},{p.pos_y:7.2f}) "
        f"vel=({p.vel_x:6.2f},{p.vel_y:6.2f}) "
        f"category={p.category} kind=0x{p.kind:X} lifetime={p.lifetime}"
    )


def _snapshot(state) -> tuple:
    """Tuple hashable/comparable des projectiles actifs, pour détecter un changement."""
    return tuple(
        (p.active, p.owner, round(p.pos_x, 1), round(p.pos_y, 1))
        for p in state.projectiles
        if p.active
    )


def main():
    print("🔍 Attache à Ryujinx...")
    pm = pymem.Pymem("Ryujinx.exe")
    print(f"   OK — PID {pm.process_id}")

    bridge = ModBridge()
    if not bridge.connect(pm):
        print("❌ Mod introuvable — vérifie que le .nro a été recompilé")
        print("   avec la dernière version de reader.rs.")
        return

    print("\n✅ Connecté. Ctrl+C pour arrêter.")
    print("   Fais apparaître un item (ex: bombe de Link) et observe.\n")

    last_snapshot = None
    last_count = -1

    try:
        while True:
            state = bridge.read()
            if state is None:
                print("⚠️  Lecture échouée — mod déconnecté ?")
                time.sleep(1)
                continue

            snapshot = _snapshot(state)

            if state.projectile_count != last_count:
                print(f"[frame={state.frame:>8}] projectile_count = {state.projectile_count}")
                last_count = state.projectile_count

            if snapshot != last_snapshot and state.projectile_count > 0:
                for i in range(state.projectile_count):
                    p = state.projectiles[i]
                    if p.active:
                        print(f"    [{i}] {_fmt_projectile(p)}")
                last_snapshot = snapshot

            time.sleep(0.05)  # 20 Hz — assez pour suivre un projectile qui bouge

    except KeyboardInterrupt:
        print("\n\nArrêté.")
        print("Si tu as vu active=1 avec une position qui suit l'item à l'écran,")
        print("read_projectiles() fonctionne correctement en production.")
        print("N'oublie pas de tester aussi un projectile de spécial (boule de")
        print("feu de Mario, etc.) — probablement une catégorie différente,")
        print("pas encore couverte. Utilise diag_scan_projectiles.py pour ça.")


if __name__ == "__main__":
    main()
