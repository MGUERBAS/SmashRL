"""
SmashRL - Piloter au clavier la manette virtuelle de l'IA
==========================================================
But (2026-12-19) : ne PLUS jamais toucher à la config des contrôles de
Ryujinx. Joueur 1 reste en permanence sur 'SmashRL Virtual Gamepad'
(la mémoire partagée "SmashRL_GamepadState" lue par SmashRLGamepad.cs).
  - Quand l'IA joue : main.py / train écrit dans la mémoire partagée.
  - Quand Mehdi joue : CE script écrit dans la même mémoire partagée,
    à partir du clavier.

Rien à modifier côté C# / Ryujinx : la mémoire partagée est nommée,
n'importe quel processus peut l'ouvrir et y écrire (c'est exactement
ce que fait InputSender). On réutilise donc la struct _SmashRLPadState
et les bits BIT_* de input_sender.py, pour rester en phase avec le C#.

Différence avec InputSender.send_action() : ici on écrit les boutons
Switch BRUTS (A, B, X, Y, L, R, ZL, ZR, +, -...), pas l'espace à 7
boutons de l'IA, et sans sémantique PULSE/HOLD : une touche tenue =
bouton tenu, comme une vraie manette (smash chargé, bouclier, etc.).

MAPPING : identique à l'ancien mapping clavier Ryujinx de Mehdi, pour
garder les mêmes réflexes ET rester cohérent avec record_human_play.py
(qui lit les mêmes touches de son côté) :
    Z -> A        X -> B        C -> X        V -> Y
    R -> L        E -> R        Q -> ZL       A -> ZR
    P -> +        O -> -        Flèches -> stick gauche
    Shift gauche (tenu) -> stick à mi-course (tilts, marche)
    F6  -> activer / mettre en pause (en pause = tout relâché, la
           manette est laissée libre ; utile pour taper ailleurs)
    F7  -> passer au Ryujinx suivant (multi-instances, voir plus bas)
    F12 -> quitter (relâche tout)

MULTI-INSTANCES (2026-12-19) : chaque Ryujinx lancé avec la variable
d'environnement SMASHRL_INSTANCE=N lit SA propre manette virtuelle
("SmashRL_GamepadState" pour N=0 ou sans variable,
"SmashRL_GamepadState_N" sinon — voir SmashRLGamepad.cs et
input_sender.shared_memory_name()). Ce script pilote UNE instance à la
fois : --instance N au démarrage, puis F7 pour passer à la suivante
(parmi les Ryujinx ouverts). En changeant d'instance, la manette
précédente est relâchée. Les touches arrivent dans l'instance CIBLÉE,
quelle que soit la fenêtre Ryujinx qui a le focus.
    py -3.13 manette_clavier.py --list         # Ryujinx ouverts + instance

⚠️ Ne pas piloter une instance EN COURS d'entraînement : les deux
écriraient dans la même manette (le dernier qui écrit gagne, à chaque
frame). Piloter une AUTRE instance pendant l'entraînement est sans
risque ; pour naviguer les menus d'une instance entraînée, mets le
script en pause (F6) dès que le match a démarré.
Pour un enregistrement d'imitation, c'est en revanche le bon combo :
    terminal 1 : py -3.13 manette_clavier.py
    terminal 2 : py -3.13 record_human_play.py --out data/human_play_001.npz
(record_human_play.py désactive déjà son propre InputSender et lit le
clavier de son côté — rien à changer chez lui.)

Le module `keyboard` capte les touches globalement : la fenêtre
Ryujinx peut (et doit) avoir le focus pendant que tu joues. Pense à ne
PAS avoir le clavier assigné à un joueur dans Ryujinx, sinon le jeu
recevrait les touches deux fois.

Utilisation :
    py -3.13 manette_clavier.py
    py -3.13 manette_clavier.py --tilt 0.4     # force du stick avec Shift
    py -3.13 manette_clavier.py --instance 2   # pilote le Ryujinx n°2
    py -3.13 manette_clavier.py --instance 1 --player 2   # manette P2 (self-play)
"""

import argparse
import mmap
import sys
import time
from pathlib import Path

try:
    import keyboard  # pip install keyboard
except ImportError:
    print("Le module 'keyboard' n'est pas installe :  pip install keyboard")
    sys.exit(1)

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from emulator.input_sender import (  # noqa: E402
    _SmashRLPadState, STRUCT_SIZE, MAGIC, PROTOCOL_VERSION, shared_memory_name,
    BIT_A, BIT_B, BIT_X, BIT_Y, BIT_L, BIT_R, BIT_ZL, BIT_ZR,
    BIT_PLUS, BIT_MINUS,
)

KEY_TO_BIT = [
    ("z", BIT_A),
    ("x", BIT_B),
    ("c", BIT_X),
    ("v", BIT_Y),
    ("r", BIT_L),
    ("e", BIT_R),
    ("q", BIT_ZL),
    ("a", BIT_ZR),
    ("p", BIT_PLUS),
    ("o", BIT_MINUS),
]

BIT_LABELS = [
    (BIT_A, "A"), (BIT_B, "B"), (BIT_X, "X"), (BIT_Y, "Y"),
    (BIT_L, "L"), (BIT_R, "R"), (BIT_ZL, "ZL"), (BIT_ZR, "ZR"),
    (BIT_PLUS, "+"), (BIT_MINUS, "-"),
]

TOGGLE_KEY = "f6"
NEXT_INSTANCE_KEY = "f7"
QUIT_KEY = "f12"
TILT_KEY = "left shift"

# 250 Hz : largement au-dessus des 60 Hz du jeu, donc au pire ~4 ms de
# latence ajoutée par la boucle — invisible à l'échelle d'une frame.
POLL_HZ = 250


def read_pad(tilt: float):
    buttons = 0
    for key, bit in KEY_TO_BIT:
        if keyboard.is_pressed(key):
            buttons |= bit

    x = (1.0 if keyboard.is_pressed("right") else 0.0) - (1.0 if keyboard.is_pressed("left") else 0.0)
    y = (1.0 if keyboard.is_pressed("up") else 0.0) - (1.0 if keyboard.is_pressed("down") else 0.0)
    if x and y:
        # Diagonale : on garde un vecteur de norme 1 (comme un vrai stick
        # au bord de sa course), sinon (1,1) serait hors du cercle.
        x *= 0.7071
        y *= 0.7071
    if keyboard.is_pressed(TILT_KEY):
        x *= tilt
        y *= tilt
    # Convention d'axe : y=+1 = HAUT, la même que InputSender.
    return buttons, x, y


def describe(buttons: int, x: float, y: float) -> str:
    names = [label for bit, label in BIT_LABELS if buttons & bit]
    return f"[{' '.join(names) or '-':<14}] stick=({x:+.2f}, {y:+.2f})"


class Pad:
    """Manette virtuelle d'UNE instance Ryujinx (mémoire partagée nommée)."""

    def __init__(self, instance: int, player: int = 1):
        self.player = player   # 2 = manette "SmashRL Virtual Gamepad P2" (self-play)
        self.instance = -1
        self._shm = None
        self._state = None
        self._frame = 0
        self.switch(instance)

    def switch(self, instance: int):
        if instance == self.instance:
            return
        self.close()
        self.instance = instance
        self._shm = mmap.mmap(-1, STRUCT_SIZE, tagname=shared_memory_name(instance, self.player))
        self._state = _SmashRLPadState.from_buffer(self._shm)
        self._state.magic = MAGIC
        self._state.version = PROTOCOL_VERSION
        self._frame = self._state.frame_counter

    def write(self, buttons: int, x: float, y: float):
        self._frame = (self._frame + 1) & 0xFFFFFFFF
        self._state.buttons = buttons
        self._state.stick_x = x
        self._state.stick_y = y
        self._state.frame_counter = self._frame

    def close(self):
        """Relâche tout puis ferme le mapping (la manette est laissée libre)."""
        if self._state is None:
            return
        self.write(0, 0.0, 0.0)
        self._state = None  # libère le buffer exporté avant de fermer le mmap
        self._shm.close()
        self._shm = None


def open_instances():
    """[(pid, instance)] des Ryujinx ouverts, triés ; None si psutil absent."""
    try:
        from emulator.launcher import RyujinxLauncher
    except ImportError:
        return None
    return sorted(RyujinxLauncher.list_instances(), key=lambda p: (p[1] is None, p[1] or 0, p[0]))


def next_instance(current: int) -> int:
    """Instance suivante parmi les Ryujinx ouverts (boucle). Sans Ryujinx
    détecté (ou psutil absent), reste sur l'instance courante."""
    known = sorted({inst for _, inst in (open_instances() or []) if inst is not None})
    if not known:
        print("\n  (aucun Ryujinx detecte - instance inchangee)")
        return current
    later = [i for i in known if i > current]
    return later[0] if later else known[0]


def main():
    parser = argparse.ArgumentParser(description="Pilote la manette virtuelle SmashRL au clavier")
    parser.add_argument("--tilt", type=float, default=0.5,
                        help="Force du stick quand Shift gauche est tenu (defaut 0.5)")
    parser.add_argument("--instance", type=int, default=0,
                        help="Ryujinx a piloter (valeur de SMASHRL_INSTANCE, defaut 0)")
    parser.add_argument("--player", type=int, default=1, choices=(1, 2),
                        help="Manette a piloter : 1 (defaut) ou 2 = 'SmashRL Virtual Gamepad P2'")
    parser.add_argument("--list", action="store_true",
                        help="Affiche les Ryujinx ouverts et leur instance, puis quitte")
    args = parser.parse_args()

    if args.list:
        instances = open_instances()
        if instances is None:
            print("psutil indisponible : impossible de lister les Ryujinx.")
        elif not instances:
            print("Aucun Ryujinx.exe ouvert.")
        for pid, inst in instances or []:
            label = "?" if inst is None else str(inst)
            print(f"  PID {pid:>6}  ->  instance {label}  ({shared_memory_name(inst or 0)})")
        return

    pad = Pad(args.instance, args.player)
    active = True
    # Un seul thread écrit dans la manette : les hotkeys (thread du
    # module keyboard) posent une demande, la boucle principale l'applique.
    pending = {"toggle": False, "next": False}

    keyboard.add_hotkey(TOGGLE_KEY, lambda: pending.__setitem__("toggle", True))
    keyboard.add_hotkey(NEXT_INSTANCE_KEY, lambda: pending.__setitem__("next", True))

    print("=" * 60)
    print("  SmashRL - manette virtuelle au clavier")
    print("=" * 60)
    print("  Z=A  X=B  C=X  V=Y  R=L  E=R  Q=ZL  A=ZR  P=+  O=-")
    print(f"  Fleches = stick  |  Shift gauche = stick a {args.tilt:.0%}")
    print(f"  {TOGGLE_KEY.upper()} = pause/reprise  |  {NEXT_INSTANCE_KEY.upper()} = Ryujinx suivant"
          f"  |  {QUIT_KEY.upper()} = quitter")
    print("  Ryujinx : Joueur 1 = 'SmashRL Virtual Gamepad' (une fois pour toutes)")
    print("=" * 60)
    print(f"ACTIF -> instance {pad.instance} ({shared_memory_name(pad.instance, pad.player)})\n")

    period = 1.0 / POLL_HZ
    last_line = ""
    try:
        while not keyboard.is_pressed(QUIT_KEY):
            if pending["toggle"]:
                pending["toggle"] = False
                active = not active
                if not active:
                    pad.write(0, 0.0, 0.0)
                print(f"\n{'ACTIF' if active else 'EN PAUSE (manette relachee)'}"
                      f" -> instance {pad.instance}")
                last_line = ""
            if pending["next"]:
                pending["next"] = False
                pad.switch(next_instance(pad.instance))
                print(f"\nInstance {pad.instance} ({shared_memory_name(pad.instance, pad.player)})"
                      f"{'' if active else ' - EN PAUSE'}")
                last_line = ""
            if active:
                buttons, x, y = read_pad(args.tilt)
                pad.write(buttons, x, y)
                line = describe(buttons, x, y)
                if line != last_line:
                    print(f"\r  {line}   ", end="", flush=True)
                    last_line = line
            time.sleep(period)
    except KeyboardInterrupt:
        pass
    finally:
        pad.close()
        print("\n\nManette relachee. A plus !")


if __name__ == "__main__":
    main()
