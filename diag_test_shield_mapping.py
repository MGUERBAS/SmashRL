"""
SmashRL - Test du mapping bouclier (L / ZL / R)
=================================================
Tranche empiriquement la question : quand l'IA envoie l'action SHIELD
(bit L dans input_sender.py), est-ce que le perso fait un BOUCLIER ou
une SAISIE ?

Le script passe par EXACTEMENT le même canal que l'entraînement
(mémoire partagée "SmashRL_GamepadState" lue par SmashRLGamepad.cs),
puis lit la réaction du perso via le mod (shield_active, status,
current_move_slot). Aucun fichier du projet n'est modifié.

Conditions :
  - Ryujinx lancé, "SmashRL Virtual Gamepad" en Joueur 1
  - un match EN COURS (le mod ne répond qu'en match)
  - les deux persos AU SOL, immobiles, loin l'un de l'autre
    (CPU niveau 1 ou adversaire qui ne touche à rien)
  - le script affiche la réaction de P1 ET de P2 : si c'est P2 qui
    réagit, la manette virtuelle ne contrôle pas le perso que l'IA
    croit jouer
  - l'entraînement (main.py) ARRÊTÉ : il écrit dans la même mémoire

Utilisation :
    py -3.13 diag_test_shield_mapping.py
"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pymem
from emulator.mod_bridge import ModBridge
from emulator.input_sender import InputSender, BIT_L, BIT_ZL, BIT_R
from ai.character_knowledge import move_slot_name

HOLD_S = 1.0      # durée d'appui maintenu par test
REST_S = 2.0      # pause entre deux tests (laisse finir une saisie ratée)

TESTS = [
    ("L   (= action SHIELD actuelle de l'IA)", BIT_L),
    ("ZL  (candidat pour le vrai bouclier)", BIT_ZL),
    ("R   (= action GRAB actuelle de l'IA)", BIT_R),
]


def _watch(fighter, acc):
    """Accumule la réaction d'un joueur (p1 ou p2) pendant l'appui."""
    if acc["ground"] is None:
        acc["ground"] = bool(fighter.on_ground)
    acc["shield"] |= bool(fighter.shield_active)
    if not acc["statuses"] or acc["statuses"][-1] != fighter.status:
        acc["statuses"].append(fighter.status)
    name = move_slot_name(fighter.current_move_slot)
    if name and name not in acc["slots"]:
        acc["slots"].append(name)


def _verdict(acc):
    grab = "grab" in acc["slots"]
    if grab and acc["shield"]:
        return "SAISIE d'abord, puis bouclier car le bouton reste maintenu"
    if grab:
        return "SAISIE"
    if acc["shield"]:
        return "BOUCLIER"
    if len(acc["statuses"]) > 1:
        return "a réagi (ni bouclier ni saisie)"
    return "aucune réaction"


def run_test(sender: InputSender, bridge: ModBridge, label: str, bits: int) -> None:
    # On surveille les DEUX joueurs : ça montre aussi quel perso
    # la manette virtuelle contrôle réellement (P1 attendu par le code).
    accs = {k: {"ground": None, "shield": False, "statuses": [], "slots": []}
            for k in ("p1", "p2")}

    sender._state.buttons = bits          # bit brut, hors espace d'actions
    sender._state.stick_x = 0.0
    sender._state.stick_y = 0.0
    sender._state.frame_counter += 1

    t0 = time.time()
    while time.time() - t0 < HOLD_S:
        s = bridge.read()
        if s is not None:
            _watch(s.p1, accs["p1"])
            _watch(s.p2, accs["p2"])
        time.sleep(0.005)

    sender.release_all()

    print(f"\n[{label}]")
    for k in ("p1", "p2"):
        a = accs[k]
        print(f"   {k.upper()} : au sol={a['ground']}  shield={a['shield']}  "
              f"coups={a['slots'] or '-'}  statuts={a['statuses']}")
        print(f"        => {_verdict(a)}")


def main():
    print("Attache à Ryujinx...")
    pm = pymem.Pymem("Ryujinx.exe")
    bridge = ModBridge()
    if not bridge.connect(pm):
        print("Mod introuvable : lance un match puis relance ce script.")
        return

    sender = InputSender()
    if not sender.connect():
        print("Mémoire partagée indisponible.")
        return

    print("\nMets les deux persos AU SOL, immobiles. Début dans 3 s...")
    sender.release_all()
    time.sleep(3)

    try:
        for label, bits in TESTS:
            run_test(sender, bridge, label, bits)
            time.sleep(REST_S)
    finally:
        sender.release_all()

    print("\nCopie-colle tout ce bloc dans la conversation.")


if __name__ == "__main__":
    main()
