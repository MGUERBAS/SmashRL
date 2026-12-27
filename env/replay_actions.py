"""
SmashRL - Conversion des inputs bruts d'un joueur en actions de l'IA
=====================================================================
Utilisé par record_replay.py (2026-12-20) pour transformer un replay
Ultimate en données d'imitation au même format que record_human_play.py
(obs, button, stick).

Entrée (par frame, par joueur) : champs pad_* de FighterData (protocole
v17) — bits CONTROL_PAD_BUTTON_* de ControlModule::check_button_on, stick
principal, stick C. Validé en jeu (2026-12-20) : à la relecture d'un
replay, ces valeurs sont identiques à 100 % à celles du match live.

Sortie : (button_id, stick) dans l'espace d'actions de l'IA :
    button_id ∈ BUTTON (NONE, ATTACK, SPECIAL, JUMP, SHIELD, GRAB, SHORT_HOP)
    stick     = (x, y) ∈ [-1, 1]² — train_imitation.py le ramène à la plus
                proche des 17 positions discrètes (ai/network.py).

RÈGLES (choix de conception, à ajuster selon les données) :
  1. Priorité des boutons tenus : GRAB (CATCH) > ATTACK > SPECIAL >
     SHORT_HOP (JUMP_MINI) > JUMP > SHIELD (GUARD). Bouclier + A donne
     CATCH dans le jeu (observé : GUARD+CATCH) -> GRAB, comme en jeu.
     Bouclier + saut = saut hors bouclier -> JUMP.
  2. Stick C (l'IA n'en a pas) : stick C poussé (> 0.5) sans autre
     bouton d'attaque = ATTACK + stick à fond dans la direction du stick
     C. Réglage par défaut d'Ultimate (stick C = smash) : au sol, ça
     approxime un smash, en l'air un aérien orienté — l'approximation est
     voulue, l'IA n'a pas d'autre moyen de produire ces coups.
  3. Saut au stick : FLICK_JUMP (bit 0xC) est allumé ~100 % du temps chez
     un joueur qui a le saut au stick activé (observé chez Mehdi ET le
     CPU) — c'est un RÉGLAGE, pas un appui. Si actif, un stick qui PASSE
     vers le haut sans bouton = étiquette JUMP, tenue tant que le stick
     reste en haut sans bouton (même logique que TapJumpTranslator de
     record_human_play.py). L'IA joue sans saut au stick : sans ça, elle
     apprendrait "stick haut" en croyant que ça saute.
"""

import math

import numpy as np

from emulator.input_sender import BUTTON, NONE_BUTTON_ID

# CONTROL_PAD_BUTTON_* (lua_const.rs @ skyline-smash 258a566)
PAD_ATTACK = 1 << 0x0
PAD_SPECIAL = 1 << 0x1
PAD_JUMP = 1 << 0x2
PAD_GUARD = 1 << 0x3
PAD_CATCH = 1 << 0x9
PAD_JUMP_MINI = 1 << 0xA
PAD_FLICK_JUMP = 1 << 0xC

PAD_BUTTON_NAMES = {
    0x0: "ATTACK", 0x1: "SPECIAL", 0x2: "JUMP", 0x3: "GUARD", 0x4: "SMASH",
    0x5: "APPEAL_HI", 0x6: "APPEAL_LW", 0x7: "APPEAL_S_L", 0x8: "APPEAL_S_R",
    0x9: "CATCH", 0xA: "JUMP_MINI", 0xB: "CSTICK_ON", 0xC: "FLICK_JUMP",
    0xD: "STOCK_SHARE", 0xE: "ATTACK_RAW", 0xF: "SPECIAL_RAW",
    0x10: "GUARD_HOLD", 0x11: "SPECIAL_RAW2",
}

_PRIORITY = (
    (PAD_CATCH, BUTTON["GRAB"]),
    (PAD_ATTACK, BUTTON["ATTACK"]),
    (PAD_SPECIAL, BUTTON["SPECIAL"]),
    (PAD_JUMP_MINI, BUTTON["SHORT_HOP"]),
    (PAD_JUMP, BUTTON["JUMP"]),
    (PAD_GUARD, BUTTON["SHIELD"]),
)

CSTICK_THRESHOLD = 0.5
TAP_JUMP_Y = 0.5   # même seuil que record_human_play.TAP_JUMP_Y


class ReplayActionTranslator:
    """Un traducteur PAR JOUEUR (il garde l'état du saut au stick)."""

    def __init__(self):
        self._was_up = False
        self._jumping = False
        self.n_cstick = 0       # stats pour le résumé de record_replay.py
        self.n_tap_jump = 0

    def translate(self, buttons: int, stick_x: float, stick_y: float,
                  sub_x: float, sub_y: float):
        buttons = int(buttons)
        button_id = NONE_BUTTON_ID
        for bit, bid in _PRIORITY:
            if buttons & bit:
                button_id = bid
                break
        stick = np.array([stick_x, stick_y], dtype=np.float32)

        # 2. Stick C -> ATTACK + direction à fond.
        c_mag = math.hypot(sub_x, sub_y)
        if c_mag > CSTICK_THRESHOLD and button_id in (NONE_BUTTON_ID, BUTTON["JUMP"],
                                                       BUTTON["SHORT_HOP"], BUTTON["SHIELD"]):
            button_id = BUTTON["ATTACK"]
            stick = np.array([sub_x / c_mag, sub_y / c_mag], dtype=np.float32)
            self.n_cstick += 1

        # 3. Saut au stick (seulement si le joueur l'a activé).
        up = float(stick[1]) > TAP_JUMP_Y
        if buttons & PAD_FLICK_JUMP:
            if not up or button_id != NONE_BUTTON_ID:
                self._jumping = False
            elif not self._was_up:
                self._jumping = True
            if self._jumping:
                button_id = BUTTON["JUMP"]
                self.n_tap_jump += 1
        else:
            self._jumping = False
        self._was_up = up

        return button_id, np.clip(stick, -1.0, 1.0)

    def translate_fighter(self, f):
        """f = _FighterData (mod_bridge.py, protocole >= 17)."""
        return self.translate(f.pad_buttons, f.pad_stick_x, f.pad_stick_y,
                              f.pad_sub_x, f.pad_sub_y)


def pad_names(mask: int) -> str:
    names = [n for b, n in PAD_BUTTON_NAMES.items() if int(mask) & (1 << b)]
    return "+".join(names) if names else "-"
