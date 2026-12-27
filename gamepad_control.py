"""
SmashRL - Gamepad Control Manuel
==================================
Contrôle la manette virtuelle Xbox (vgamepad) depuis le clavier.
Utile pour naviguer dans les menus de Ryujinx avant de lancer
l'entraînement.

Utilisation :
    py -3.13 tools/gamepad_control.py

Touches :
    Z         → A (confirmer)
    X         → B (annuler)
    Q         → X (saut)
    S         → Y
    Entrée    → Start (+)
    Backspace → Select (-)
    ↑↓←→      → Stick gauche
    W         → ZL (bouclier)
    E         → ZR (grab)
    Espace    → Relâche tout
    Échap     → Quitter
"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    import vgamepad as vg
except ImportError:
    print("❌ vgamepad non installé. Lance : pip install vgamepad")
    sys.exit(1)

try:
    import keyboard
except ImportError:
    print("❌ keyboard non installé. Lance : pip install keyboard")
    sys.exit(1)


def main():
    print("\n" + "="*55)
    print("  SmashRL — Contrôle manette virtuelle")
    print("="*55)
    print("""
  Touches :
    Z         → A (confirmer)
    X         → B (annuler)
    Q         → X (saut)
    S         → Y
    Entrée    → Start (+)
    Backspace → Select (-)
    Flèches   → Stick gauche
    W         → ZL (bouclier)
    E         → ZR (grab)
    Espace    → Relâche tout
    Échap     → Quitter
""")

    gamepad = vg.VX360Gamepad()
    print("  ✅ Manette virtuelle créée — configure Ryujinx si besoin")
    print("  En attente d'inputs (clique sur la fenêtre Ryujinx d'abord)...\n")

    STICK_VALUE = 1.0   # Force du stick (0.0 à 1.0)
    PRESS_DURATION = 0.1  # Durée d'un appui en secondes

    def press(button):
        gamepad.press_button(button=button)
        gamepad.update()
        time.sleep(PRESS_DURATION)
        gamepad.release_button(button=button)
        gamepad.update()
        time.sleep(0.05)

    def stick(x, y):
        gamepad.left_joystick_float(x_value_float=x, y_value_float=y)
        gamepad.update()
        time.sleep(PRESS_DURATION)
        gamepad.left_joystick_float(x_value_float=0.0, y_value_float=0.0)
        gamepad.update()
        time.sleep(0.05)

    def release_all():
        gamepad.reset()
        gamepad.update()

    # Mapping touches → actions
    bindings = {
        "z":          lambda: press(vg.XUSB_BUTTON.XUSB_GAMEPAD_A),
        "x":          lambda: press(vg.XUSB_BUTTON.XUSB_GAMEPAD_B),
        "q":          lambda: press(vg.XUSB_BUTTON.XUSB_GAMEPAD_X),
        "s":          lambda: press(vg.XUSB_BUTTON.XUSB_GAMEPAD_Y),
        "enter":      lambda: press(vg.XUSB_BUTTON.XUSB_GAMEPAD_START),
        "backspace":  lambda: press(vg.XUSB_BUTTON.XUSB_GAMEPAD_BACK),
        "w":          lambda: press(vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER),
        "e":          lambda: press(vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_SHOULDER),
        "up":         lambda: stick(0.0,  STICK_VALUE),
        "down":       lambda: stick(0.0, -STICK_VALUE),
        "left":       lambda: stick(-STICK_VALUE, 0.0),
        "right":      lambda: stick( STICK_VALUE, 0.0),
        "space":      lambda: release_all(),
    }

    print("  Prêt. Appuie sur Échap pour quitter.\n")

    try:
        while True:
            for key, action in bindings.items():
                if keyboard.is_pressed(key):
                    action()
                    name = {
                        "z": "A", "x": "B", "q": "X", "s": "Y",
                        "enter": "Start", "backspace": "Select",
                        "w": "ZL", "e": "ZR",
                        "up": "↑", "down": "↓",
                        "left": "←", "right": "→",
                        "space": "Release",
                    }.get(key, key)
                    print(f"\r  [{name}]          ", end="", flush=True)
                    time.sleep(0.15)  # Anti-repeat

            if keyboard.is_pressed("esc"):
                break

            time.sleep(0.01)

    except KeyboardInterrupt:
        pass

    release_all()
    print("\n\n  Manette relâchée. À bientôt !")


if __name__ == "__main__":
    main()
