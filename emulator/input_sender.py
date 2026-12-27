"""
SmashRL - Input Sender (Shared Memory v3)
============================================
Envoie les inputs via mémoire partagée (MemoryMappedFile), lue en direct
par le driver custom SmashRLGamepad.cs greffé dans Ryujinx (voir le patch
Ryujinx.Input/SmashRL/ + MainWindow.axaml.cs). Remplace vgamepad/ViGEm.

Pourquoi ce changement (par rapport à v2/vgamepad) :
  vgamepad/ViGEm crée un périphérique SYSTÈME — Windows le voit comme une
  vraie manette Xbox branchée, ce qui capte les inputs de TOUT ce qui
  écoute les manettes sur la machine (Steam, autres jeux, navigation
  manette Windows), empêchant Mehdi d'utiliser son PC normalement pendant
  l'entraînement. La mémoire partagée ne fuit nulle part ailleurs :
  Ryujinx est le SEUL programme qui la lit (via SmashRLGamepad.cs).

⚠️ Miroir EXACT de la struct C# (SmashRLGamepad.cs, SmashRLPadState) —
Pack=1 des deux côtés. Toute modification de champ ici doit être répercutée
côté C# ET la version bumpée des deux côtés (même règle stricte que
mod_bridge.py / smash_rl_bridge pour RLBridgeState).

CHANGEMENT DE SÉMANTIQUE bouton (assumé, pas une erreur) : plus de
distinction "appui bref" vs "maintenu" (HOLDABLE_ACTIONS de la v2). Ici
c'est un état CONTINU écrit chaque step : le bouton choisi par l'IA à ce
step est "pressé" pendant tout ce step, point — comme une vraie manette.
S'il est choisi au step suivant aussi, il reste enfoncé naturellement.
Plus simple, plus proche du comportement réel d'un joueur humain.
"""

import ctypes
import mmap
import time
from typing import Optional
import numpy as np

from utils.logger import get_logger

logger = get_logger(__name__)

# ------------------------------------------------------------------ #
#  Espace de boutons — inchangé par rapport à v2                     #
# ------------------------------------------------------------------ #

# SHORT_HOP ajouté le 2026-12-19 (audit P0 n°6) : avec des boutons
# maintenus, JUMP donnait toujours un grand saut. SHORT_HOP envoie X+Y
# en même temps, ce qui fait un petit saut dans Ultimate quelle que
# soit la durée d'appui. Ajouté EN FIN de liste : les indices 0-5
# existants ne bougent pas (enregistrements humains toujours valides).
BUTTON_NAMES = ["NONE", "ATTACK", "SPECIAL", "JUMP", "SHIELD", "GRAB", "SHORT_HOP"]
BUTTON = {name: i for i, name in enumerate(BUTTON_NAMES)}
N_BUTTON_ACTIONS = len(BUTTON_NAMES)  # 7

NONE_BUTTON_ID = BUTTON["NONE"]

# ------------------------------------------------------------------ #
#  Structure partagée — miroir EXACT de SmashRLPadState (C#)         #
# ------------------------------------------------------------------ #

MAGIC = 0x534D5250          # doit matcher SmashRLGamepad.Magic
PROTOCOL_VERSION = 2        # doit matcher SmashRLGamepad.ExpectedVersion
                            # v2 (2026-12-21) = + ack_counter (écrit par Ryujinx), 28 octets
SHARED_MEMORY_NAME = "SmashRL_GamepadState"   # doit matcher BaseSharedMemoryName

# MULTI-INSTANCES (2026-12-19) : un Ryujinx lancé avec la variable
# d'environnement SMASHRL_INSTANCE=N (N >= 1) lit "SmashRL_GamepadState_N"
# au lieu du nom historique (voir SmashRLGamepad.cs). Instance 0 (ou
# variable absente) = nom historique, comportement d'avant inchangé.
INSTANCE_ENV_VAR = "SMASHRL_INSTANCE"          # doit matcher InstanceEnvVar


# SELF-PLAY (2026-12-20) : la manette virtuelle P2 ("smashrl_p2") lit le
# nom P1 suivi de "_P2" — voir SmashRLGamepad.SharedMemoryNameFor() (C#).
P2_SUFFIX = "_P2"                              # doit matcher P2Suffix


def shared_memory_name(instance_id: int = 0, player: int = 1) -> str:
    """Nom de la mémoire partagée lue par le Ryujinx d'instance `instance_id`
    pour le joueur `player` (1 ou 2). Miroir EXACT du calcul C#."""
    instance_id = int(instance_id)
    name = SHARED_MEMORY_NAME if instance_id <= 0 else f"{SHARED_MEMORY_NAME}_{instance_id}"
    return name + P2_SUFFIX if int(player) == 2 else name

# Bits du champ buttons — DOIVENT matcher exactement les constantes
# Bit* de SmashRLGamepad.cs (côté C#).
BIT_A            = 1 << 0   # ATTACK
BIT_B            = 1 << 1   # SPECIAL
BIT_X            = 1 << 2   # JUMP
BIT_Y            = 1 << 3   # avec X : SHORT_HOP
BIT_L            = 1 << 4   # = saisie dans les contrôles Ultimate de Mehdi
BIT_R            = 1 << 5   # GRAB
BIT_ZL           = 1 << 6
BIT_ZR           = 1 << 7
BIT_DPAD_UP      = 1 << 8
BIT_DPAD_DOWN    = 1 << 9
BIT_DPAD_LEFT    = 1 << 10
BIT_DPAD_RIGHT   = 1 << 11
BIT_PLUS         = 1 << 12
BIT_MINUS        = 1 << 13
BIT_LSTICK_CLICK = 1 << 14
BIT_RSTICK_CLICK = 1 << 15

# Mapping bouton logique (BUTTON_NAMES) -> bit(s) envoyé(s). Repris de la
# convention déjà utilisée avec vgamepad en v2 (ATTACK->A, SPECIAL->B,
# JUMP->X, GRAB->R) pour ne rien changer côté RL/entraînement.
# SHIELD : ZL et non L. Test diag_test_shield_mapping.py du 2026-12-19 :
# L -> status 55 (saisie) puis bouclier ; ZL -> bouclier direct (27/28).
_BUTTON_TO_BIT = {
    BUTTON["NONE"]:    0,
    BUTTON["ATTACK"]:  BIT_A,
    BUTTON["SPECIAL"]: BIT_B,
    BUTTON["JUMP"]:    BIT_X,
    BUTTON["SHIELD"]:  BIT_ZL,
    BUTTON["GRAB"]:    BIT_R,
    BUTTON["SHORT_HOP"]: BIT_X | BIT_Y,
}

# Sémantique d'appui (2026-12-19, audit P0 n°6). Avant, le bouton de la
# décision restait maintenu pendant toute la fenêtre d'engagement
# (6-15 frames) : jab qui part en rafale, smash qui se charge, et un
# même bouton choisi deux fois de suite n'était jamais ré-appuyé.
#   HOLD  : maintenu toute la décision (le bouclier doit être tenu ;
#           JUMP tenu = grand saut, voulu puisque SHORT_HOP existe).
#   PULSE : appuyé `press_frames` frames au début de la décision,
#           puis relâché.
# Dans les deux cas, un bouton re-choisi alors qu'il était encore
# enfoncé reçoit d'abord 1 frame relâchée, pour que le jeu voie un
# nouvel appui (double saut, 2e coup de jab...). Exception : SHIELD
# re-choisi continue simplement d'être tenu.
HOLD_BUTTONS = frozenset({BUTTON["JUMP"], BUTTON["SHIELD"]})
CONTINUOUS_HOLD_BUTTONS = frozenset({BUTTON["SHIELD"]})


class _SmashRLPadState(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("magic", ctypes.c_uint32),
        ("version", ctypes.c_uint32),
        ("frame_counter", ctypes.c_uint32),
        ("buttons", ctypes.c_uint32),
        ("stick_x", ctypes.c_float),
        ("stick_y", ctypes.c_float),
        # v2 (2026-12-21, lockstep) : ÉCRIT PAR RYUJINX — dernier
        # frame_counter vu par SmashRLGamepad.cs quand il a pris l'état
        # de la manette. ack == frame_counter => Ryujinx a l'input.
        ("ack_counter", ctypes.c_uint32),
    ]


STRUCT_SIZE = ctypes.sizeof(_SmashRLPadState)  # 28 octets


class InputSender:
    """
    Écrit bouton (discret, 6 choix) + stick (continu, x/y dans
    [-1.0, 1.0]) dans la mémoire partagée lue par SmashRLGamepad.cs.

    Remplace intégralement vgamepad/ViGEm (v2). Le stick est réenvoyé à
    CHAQUE step — il représente la position ACTUELLE voulue, pas un
    événement ponctuel (identique à la v2 sur ce point).
    """

    def __init__(self, disabled: bool = False, instance_id: int = 0, player: int = 1):
        self._instance_id = int(instance_id)
        self._player = 2 if int(player) == 2 else 1
        self._shm_name = shared_memory_name(self._instance_id, self._player)
        self._mmap: Optional[mmap.mmap] = None
        self._state: Optional[_SmashRLPadState] = None
        self._frame_counter = 0
        # AJOUTÉ (2026-08-15) : pour les outils qui LISENT l'état du jeu
        # (ModBridge) sans jamais vouloir ENVOYER d'input — ex:
        # record_human_play.py, où c'est un humain qui contrôle
        # directement via son propre clavier configuré dans Ryujinx.
        # Sans ce mode, InputSender exigeait quand même la connexion à
        # 'SmashRL Virtual Gamepad' et réinjectait des actions qui
        # entraient en conflit avec l'input humain réel (confirmé par
        # Mehdi : deux sources d'input se battaient pour le même perso).
        # disabled=True : connect() ne fait rien, send_action()/
        # release_all() sont des no-op silencieux.
        self._disabled = disabled

    def connect(self) -> bool:
        """
        Crée ou rejoint le mapping de mémoire partagée nommé. Peu importe
        si Ryujinx est déjà lancé ou pas encore — celui des deux processus
        (Python ou C#) qui démarre en premier crée le mapping, l'autre le
        rejoint simplement (tagname identique des deux côtés, mécanisme
        Windows standard CreateFileMapping/OpenFileMapping).

        disabled=True (voir __init__) : ne fait rien, retourne toujours
        True — mode lecture seule pour les outils où un humain contrôle
        directement (ex: record_human_play.py).
        """
        if self._disabled:
            logger.info("🎮 InputSender désactivé (mode lecture seule) — "
                        "pas de connexion à la manette virtuelle.")
            return True
        try:
            # length=STRUCT_SIZE, tagname=... -> mapping nommé backé par le
            # pagefile système, PAS un fichier disque. -1 = pas de handle
            # fichier (spécifique Windows, mmap.ANONYMOUS n'existe pas ici).
            self._mmap = mmap.mmap(-1, STRUCT_SIZE, tagname=self._shm_name)
            # from_buffer (pas from_buffer_copy) : on veut écrire EN PLACE
            # dans le mapping, pas dans une copie locale.
            self._state = _SmashRLPadState.from_buffer(self._mmap)

            self._state.magic = MAGIC
            self._state.version = PROTOCOL_VERSION
            self._state.frame_counter = 0
            self._state.buttons = 0
            self._state.stick_x = 0.0
            self._state.stick_y = 0.0
            self._frame_counter = 0

            logger.info(
                f"🎮 Mémoire partagée '{self._shm_name}' connectée "
                f"({STRUCT_SIZE} octets) — Ryujinx doit avoir "
                + ("'SmashRL Virtual Gamepad P2' sélectionné en Joueur 2."
                   if self._player == 2 else
                   "'SmashRL Virtual Gamepad' sélectionné en Joueur 1.")
            )
            return True
        except Exception as e:
            logger.error(f"❌ Impossible de créer/ouvrir la mémoire partagée : {e}")
            return False

    def disconnect(self):
        """Relâche tout et ferme le mapping."""
        self.release_all()
        if self._mmap is not None:
            try:
                self._mmap.close()
            except Exception:
                pass
        self._mmap = None
        self._state = None
        logger.info("🔌 InputSender déconnecté")

    def send_action(self, button_id: int, stick: np.ndarray):
        """
        Écrit bouton + stick pour CE step.

        Args:
            button_id : index dans BUTTON_NAMES (0-6)
            stick     : np.array([x, y]), chaque composante clippée à
                        [-1.0, 1.0] — envoyée telle quelle, SANS
                        discrétisation (stick analogique réellement continu
                        côté C#, contrairement au clavier de la v1).

        ⚠️ Convention d'axe non vérifiée empiriquement (héritée de v1/v2) :
        y=+1.0 supposé HAUT. À confirmer en jeu avant de faire confiance à
        la détection de recovery dans smash_env.py.
        """
        if self._state is None:
            if not self._disabled:
                logger.warning("Mémoire partagée non connectée — action ignorée.")
            return

        if button_id < 0 or button_id >= N_BUTTON_ACTIONS:
            logger.warning(f"Bouton invalide : {button_id}")
            button_id = NONE_BUTTON_ID

        x = float(np.clip(stick[0], -1.0, 1.0))
        y = float(np.clip(stick[1], -1.0, 1.0))

        # frame_counter écrit EN DERNIER (2026-12-21) : un accusé de
        # Ryujinx sur ce compteur garantit qu'il a lu boutons ET stick.
        self._state.buttons = _BUTTON_TO_BIT[button_id]
        self._state.stick_x = x
        self._state.stick_y = y
        self._frame_counter = (self._frame_counter + 1) & 0xFFFFFFFF
        self._state.frame_counter = self._frame_counter

    def wait_ack(self, timeout_s: float = 0.05, poll_interval_s: float = 0.0002) -> bool:
        """Attend que Ryujinx ait lu le dernier état écrit (lockstep).
        True si accusé reçu (ou sender désactivé), False au timeout."""
        if self._state is None:
            return True
        target = self._frame_counter & 0xFFFFFFFF
        if self._state.ack_counter == target:
            return True
        start = time.perf_counter()
        while time.perf_counter() - start < timeout_s:
            if self._state.ack_counter == target:
                return True
            time.sleep(poll_interval_s)
        return False

    def release_all(self):
        """Relâche tout (bouton + stick à zéro). Ne touche pas magic/version."""
        if self._state is None:
            return
        self._state.buttons = 0
        self._state.stick_x = 0.0
        self._state.stick_y = 0.0
        self._frame_counter = (self._frame_counter + 1) & 0xFFFFFFFF
        self._state.frame_counter = self._frame_counter
