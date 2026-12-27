"""
SmashRL - Enregistrement de parties humaines (bootstrap par imitation)
=========================================================================
Capture des paires (observation, action) pendant que Mehdi joue au
clavier, pour constituer un dataset d'apprentissage par imitation
("behavior cloning") — servira de point de départ à l'entraînement RL
au lieu de partir de poids aléatoires (2026-08-15).

DÉCISION DE CONCEPTION : réutilise SmashEnv directement (reset()/step())
plutôt que de reconstruire la logique d'observation à part — garantit
que les données enregistrées sont EXACTEMENT dans le format que le
réseau consomme (character one-hot, physics, habit_features,
move_trait_features, move_timing_features...), sans risque de
désynchronisation. Un SEUL réseau partagé, conditionné par l'identité
du perso (déjà dans l'observation) — pas besoin de modèles séparés par
perso : il apprendra un comportement précis pour les persos bien
couverts par l'enregistrement, et généralisera raisonnablement pour les
autres via la compétence partagée + les stats/traits déjà injectés par
perso (voir discussion 2026-08-15).

MAPPING CLAVIER -> ESPACE D'ACTIONS RL :
    Switch A (ATTACK) -> touche Z
    Switch B (SPECIAL) -> touche X
    Switch X (JUMP)    -> touche C (ou V = Switch Y)
    C + V ensemble     -> SHORT_HOP (2026-12-20)
    Bouclier (ZR / ZL) -> touche A ou Q
    Saisie (L / R)     -> touche R ou E
    Stick -> flèches directionnelles ; Maj gauche = mi-course (tilt),
    comme manette_clavier.py (2026-12-20).

⚠️ Y/ZL/ZR (V/Q/A côté clavier) n'ont pas d'équivalent dans l'espace à
6 boutons de l'IA — ignorés ici, sans effet sur les données capturées.

CONTRÔLES PENDANT L'ENREGISTREMENT :
    F9  : démarre/mets en pause l'enregistrement
    F10 : arrête et sauvegarde définitivement

Utilisation :
    py -3.13 tools/record_human_play.py --out data/human_play_001.npz
"""

import argparse
import sys
from pathlib import Path

import numpy as np

try:
    import keyboard  # pip install keyboard --break-system-packages
except ImportError:
    print("Le module 'keyboard' n'est pas installe.")
    print("   pip install keyboard --break-system-packages")
    sys.exit(1)

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from env.smash_env import SmashEnv, OBS_SIZE
from emulator.input_sender import BUTTON, NONE_BUTTON_ID
from utils.logger import get_logger

logger = get_logger(__name__)

_KEY_TO_BUTTON = [
    ("z", BUTTON["ATTACK"]),
    ("x", BUTTON["SPECIAL"]),
    ("c", BUTTON["JUMP"]),
    # Clavier Ryujinx de Mehdi : A -> ZR (bouclier), R -> L et E -> R
    # (saisie toutes les deux dans Ultimate). Avant le 2026-12-19, "r"
    # était étiqueté SHIELD alors qu'il saisit en jeu.
    ("a", BUTTON["SHIELD"]),
    ("q", BUTTON["SHIELD"]),   # ZL dans manette_clavier.py (2026-12-20)
    ("r", BUTTON["GRAB"]),
    ("e", BUTTON["GRAB"]),
    ("v", BUTTON["JUMP"]),     # Switch Y = saut aussi
]

# Mêmes touches que manette_clavier.py (2026-12-20) : Maj gauche =
# stick à mi-course (tilt), C+V = saut court (X+Y).
TILT_KEY = "left shift"
TILT_SCALE = 0.5

_ARROW_TO_STICK = {
    "up":    (0.0, 1.0),
    "down":  (0.0, -1.0),
    "left":  (-1.0, 0.0),
    "right": (1.0, 0.0),
}


def read_keyboard_action():
    button_id = NONE_BUTTON_ID
    if keyboard.is_pressed("c") and keyboard.is_pressed("v"):
        button_id = BUTTON["SHORT_HOP"]
    else:
        for key, bid in _KEY_TO_BUTTON:
            if keyboard.is_pressed(key):
                button_id = bid
                break

    stick_x, stick_y = 0.0, 0.0
    for arrow, (dx, dy) in _ARROW_TO_STICK.items():
        if keyboard.is_pressed(arrow):
            stick_x += dx
            stick_y += dy
    stick = np.array([np.clip(stick_x, -1.0, 1.0), np.clip(stick_y, -1.0, 1.0)], dtype=np.float32)
    if keyboard.is_pressed(TILT_KEY):
        stick *= TILT_SCALE

    return button_id, stick


TAP_JUMP_Y = 0.5   # stick au-dessus = "en haut" pour le saut au stick


class TapJumpTranslator:
    """--tap-jump (2026-12-20) : Mehdi joue avec SON profil Ultimate où
    le saut au stick est activé, alors que l'IA joue sans. Un appui sur
    la flèche haut SANS bouton fait donc sauter le perso en jeu, mais
    serait étiqueté NONE + stick haut -> l'IA apprendrait un geste qui,
    avec son profil, ne saute pas. Ici : stick qui PASSE en haut sans
    bouton = étiquette JUMP, tenue tant que le stick reste en haut sans
    autre bouton (= JUMP tenu, saut complet, comme chez l'IA). Un
    nouveau passage en haut (en l'air) = nouveau JUMP = double saut.
    Haut + A / B / etc. = étiquette inchangée (up-tilt, up-B... ne
    sautent pas en jeu non plus)."""

    def __init__(self):
        self._was_up = False
        self._jumping = False

    def translate(self, button_id: int, stick: np.ndarray) -> int:
        up = float(stick[1]) > TAP_JUMP_Y
        if not up or button_id != NONE_BUTTON_ID:
            self._jumping = False
        elif not self._was_up:
            self._jumping = True
        self._was_up = up
        return BUTTON["JUMP"] if self._jumping else button_id


def _flush(out_path: Path, obs_buffer, button_buffer, stick_buffer, n_already_saved: int) -> int:
    n = len(obs_buffer)
    # BUG CORRIGÉ (2026-08-15) : out_path.with_stem() gardait le suffixe
    # D'ORIGINE de --out. Si --out n'avait pas ".npz" explicitement,
    # chunk_path n'en avait pas non plus, mais np.savez_compressed()
    # l'ajoute silencieusement en écrivant sur le disque — le fichier
    # réel ne correspondait plus au chemin affiché dans le message
    # (confirmé par Mehdi : fichier introuvable là où le message disait
    # qu'il avait été sauvegardé). Fix : extension ".npz" forcée
    # explicitement ici, jamais laissée à la discrétion de numpy.
    chunk_path = out_path.parent / f"{out_path.stem}_{n_already_saved:08d}.npz"
    np.savez_compressed(
        str(chunk_path),
        obs=np.array(obs_buffer, dtype=np.float32),
        button=np.array(button_buffer, dtype=np.int32),
        stick=np.array(stick_buffer, dtype=np.float32),
    )
    # Chemin ABSOLU résolu affiché (pas relatif) — élimine toute
    # ambiguïté sur "où" par rapport au dossier de lancement du script.
    print(f"   {n} frame(s) sauvegardee(s) -> {chunk_path.resolve()}")
    return n


def main():
    parser = argparse.ArgumentParser(description="Enregistre des parties humaines pour bootstrap par imitation")
    parser.add_argument("--config", type=str, default="config/default.yaml")
    parser.add_argument("--out", type=str, required=True, help="Fichier .npz de sortie (prefixe)")
    parser.add_argument("--tap-jump", action="store_true",
                        help="Ton profil Ultimate a le saut au stick activé (pas celui de l'IA) : "
                             "flèche haut sans bouton -> étiquette JUMP")
    parser.add_argument("--flush-every", type=int, default=18000,
                         help="Sauvegarde intermediaire tous les N frames (defaut: 5 min a 60fps)")
    args = parser.parse_args()

    import yaml
    with open(args.config, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    # AJOUTÉ (2026-08-15) : désactive l'envoi d'input côté InputSender —
    # c'est Mehdi qui contrôle directement via son propre clavier
    # configuré dans Ryujinx, pas besoin (et surtout pas SOUHAITABLE) que
    # SmashEnv réinjecte quoi que ce soit via la manette virtuelle. Sans
    # ça, les deux sources d'input entraient en conflit sur le même
    # personnage (bug confirmé par Mehdi).
    config.setdefault("env", {})["disable_input_sender"] = True

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"Dossier de sortie : {out_path.parent.resolve()}")

    print("Initialisation de SmashEnv...")
    env = SmashEnv(config)

    recording = False
    stop_requested = False

    def _toggle_recording():
        nonlocal recording
        recording = not recording
        state = "ENREGISTREMENT" if recording else "PAUSE"
        print(f"\n{state}\n")

    def _stop():
        nonlocal stop_requested
        stop_requested = True

    keyboard.add_hotkey("f9", _toggle_recording)
    keyboard.add_hotkey("f10", _stop)

    print("=" * 60)
    print("F9  = demarrer/mettre en pause l'enregistrement")
    print("F10 = arreter et sauvegarder definitivement")
    print("=" * 60)
    print("En pause au depart - appuie sur F9 quand tu es pret a jouer.\n")

    obs_buffer, button_buffer, stick_buffer = [], [], []
    n_saved_total = 0

    tap_jump = TapJumpTranslator() if args.tap_jump else None
    if tap_jump is not None:
        print("Saut au stick : flèche haut sans bouton enregistrée comme JUMP.")

    obs, _ = env.reset()

    try:
        while not stop_requested:
            button_id, stick = read_keyboard_action()
            if tap_jump is not None:
                button_id = tap_jump.translate(button_id, stick)

            if recording:
                obs_buffer.append(obs.copy())
                button_buffer.append(button_id)
                stick_buffer.append(stick.copy())

            action_dict = {"button": button_id, "stick": stick}
            obs, _reward, terminated, truncated, info = env.step(action_dict)

            if terminated or truncated:
                obs, _ = env.reset()

            if recording and len(obs_buffer) >= args.flush_every:
                n_saved_total += _flush(out_path, obs_buffer, button_buffer, stick_buffer, n_saved_total)
                obs_buffer.clear()
                button_buffer.clear()
                stick_buffer.clear()

    except KeyboardInterrupt:
        print("\nInterrompu (Ctrl+C).")

    if obs_buffer:
        n_saved_total += _flush(out_path, obs_buffer, button_buffer, stick_buffer, n_saved_total)

    print(f"\nEnregistrement termine - {n_saved_total} frame(s) au total dans {out_path.parent}/")
    env.close()


if __name__ == "__main__":
    main()
