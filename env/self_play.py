"""
SmashRL — Self-play (2026-12-20)
================================
P2 piloté par une version de l'IA (actuelle ou passée) au lieu du CPU.

Ce fichier regroupe tout ce qui est propre au self-play côté env, pour
ne pas toucher au chemin P1 déjà validé en jeu (smash_env.py) :

  - PadController : délai de réaction + durée d'engagement + sémantique
    d'appui pour UN joueur (ici P2), sur SA manette virtuelle
    (InputSender(player=2) -> mémoire "..._P2", voir SmashRLGamepad.cs).
    Reprend EXACTEMENT les règles de SmashEnv.step() pour P1, pour que
    l'adversaire joue avec les mêmes contraintes "humaines".
  - ComboMeta : miroir, vu de P2, des 4 features méta de combo que
    _compute_reward() tient pour P1 (_combo_active, _combo_counter,
    _last_hit_ago, _last_dmg_dealt). Sans ça, l'obs de P2 aurait ces
    colonnes figées à des valeurs jamais vues à l'entraînement.
  - SwappedState : vue de l'état où p1 et p2 sont inversés (obs vue de P2).
  - OpponentPool / OpponentAgent : snapshots du réseau dans models/pool/,
    tirage de l'adversaire (version actuelle ou ancienne), état LSTM
    propre à l'adversaire, stats de victoire par version.

Phase 1 (choix validé par Mehdi le 2026-12-20) : l'adversaire est FIGÉ
(pas d'apprentissage sur ses données). Seules les transitions de P1
vont dans le buffer PPO : reward de P1 inchangé.
"""

import copy
import glob
import json
import os
import random
import re
import threading
from collections import deque
from typing import Dict, List, Optional, Tuple

import numpy as np

from emulator.input_sender import (
    NONE_BUTTON_ID, HOLD_BUTTONS, CONTINUOUS_HOLD_BUTTONS,
)
from utils.logger import get_logger

logger = get_logger(__name__)


# ------------------------------------------------------------------ #
#  Vue inversée de l'état (obs vue de P2)                              #
# ------------------------------------------------------------------ #

class SwappedState:
    """Délègue tout à l'état réel, sauf p1 <-> p2 inversés.

    Toutes les fonctions d'obs qui lisent state.p1 / state.p2
    (projectiles, hitbox de projectiles...) voient donc P2 comme "soi".
    """
    __slots__ = ("_s",)

    def __init__(self, state):
        object.__setattr__(self, "_s", state)

    @property
    def p1(self):
        return self._s.p2

    @property
    def p2(self):
        return self._s.p1

    def __getattr__(self, name):
        return getattr(self._s, name)


# ------------------------------------------------------------------ #
#  Méta combo vue de P2                                                #
# ------------------------------------------------------------------ #

class ComboMeta:
    """Même logique que la partie "combo" de SmashEnv._compute_reward()
    pour P1, appliquée à `attacker` qui touche `target` (sans reward)."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.active = False
        self.counter = 0
        self.last_hit_ago = 9999
        self.last_dmg = 0.0
        self._hit_registered = False

    def update(self, attacker, target, prev_attacker, prev_target) -> None:
        if bool(prev_attacker.is_attacking) != bool(attacker.is_attacking):
            self._hit_registered = False
        delta = target.damage - prev_target.damage
        if delta > 0:
            if not self._hit_registered:
                if self.last_hit_ago < 60:
                    self.counter += 1
                    self.active = True
                else:
                    self.counter, self.active = 1, True
                self._hit_registered = True
            self.last_hit_ago, self.last_dmg = 0, delta
        if attacker.damage - prev_attacker.damage > 0:
            self.active, self.counter = False, 0
        if self.last_hit_ago > 60:
            self.active, self.counter = False, 0

    def tick(self, frames: int = 1) -> None:
        self.last_hit_ago += frames


# ------------------------------------------------------------------ #
#  Manette d'un joueur : délai, engagement, appuis                     #
# ------------------------------------------------------------------ #

class PadController:
    """Copie des règles de SmashEnv.step() (P1) pour une autre manette.

    RÈGLE : si la logique de délai/engagement/appui change pour P1 dans
    smash_env.py, faire le même changement ici.
    """

    def __init__(self, sender, human_cfg: dict):
        self.sender = sender
        self.rd_min = int(human_cfg.get("reaction_delay_frames_min", 0))
        self.rd_max = int(human_cfg.get("reaction_delay_frames_max", 0))
        self.cm_min = int(human_cfg.get("commit_frames_min", 6))
        self.cm_max = int(human_cfg.get("commit_frames_max", 15))
        self.press_frames = max(1, int(human_cfg.get("press_frames", 2)))
        self.reset()

    def reset(self) -> None:
        self.queue: "deque[Tuple[int, np.ndarray, int]]" = deque()
        self.last_sent_button: Optional[int] = None
        self.last_sent_stick: Optional[np.ndarray] = None
        self.commit_left = 0
        self.last_can_act: Optional[bool] = None
        self.decision_age = 0
        self.decision_gap = 0
        self.physical_sent = NONE_BUTTON_ID

    def _physical(self, button: int) -> int:
        if button == NONE_BUTTON_ID:
            return NONE_BUTTON_ID
        age = self.decision_age - self.decision_gap
        if age < 0:
            return NONE_BUTTON_ID
        if button in HOLD_BUTTONS or age < self.press_frames:
            return button
        return NONE_BUTTON_ID

    def frames_until_change(self) -> int:
        """Frames avant que l'appui physique change (cf. SmashEnv._frames_until_phys_change)."""
        button = self.last_sent_button
        if button is None or button == NONE_BUTTON_ID:
            return 1 << 30
        age = self.decision_age - self.decision_gap
        if age < 0:
            return -age
        if button in HOLD_BUTTONS or age >= self.press_frames:
            return 1 << 30
        return self.press_frames - age

    def advance(self, frames: int) -> None:
        """frames de jeu écoulées (frame_skip) : vieillit la décision et
        met à jour l'appui physique s'il a changé."""
        self.decision_age += frames
        if self.last_sent_button is None:
            return
        physical = self._physical(self.last_sent_button)
        if physical != self.physical_sent:
            self.physical_sent = physical
            self.sender.send_action(physical, self.last_sent_stick)

    def apply(self, button: int, stick: np.ndarray, fighter, frame: int,
              elapsed: int = 1) -> Tuple[int, np.ndarray, bool]:
        """Décision fraîche -> envoie ce qui doit l'être à CETTE frame.
        Retourne (bouton logique joué, stick joué, décision acceptée)."""
        button = int(button)
        stick = np.asarray(stick, dtype=np.float32)

        if self.rd_max > 0:
            self.queue.append((button, stick, frame + random.randint(self.rd_min, self.rd_max)))
            if self.queue and self.queue[0][2] <= frame:
                button, stick, _ = self.queue.popleft()
            else:
                button, stick = NONE_BUTTON_ID, np.zeros(2, dtype=np.float32)

        is_respawning = bool(fighter.invincible) and not bool(fighter.on_ledge)
        can_act = bool(fighter.can_act)
        if self.last_can_act is False and can_act:
            self.commit_left = 0
        self.last_can_act = can_act
        if self.commit_left > 0:
            self.commit_left -= elapsed     # frames écoulées depuis le step précédent

        accepted = bool((self.commit_left <= 0 and (can_act or is_respawning))
                        or self.last_sent_button is None)
        if accepted:
            self.last_sent_button, self.last_sent_stick = button, stick
            self.commit_left = random.randint(self.cm_min, self.cm_max)
            self.decision_age = 0
            self.decision_gap = int(
                button != NONE_BUTTON_ID
                and button == self.physical_sent
                and button not in CONTINUOUS_HOLD_BUTTONS
            )
        else:
            button, stick = self.last_sent_button, self.last_sent_stick
            # decision_age avance en frames via advance()

        physical = self._physical(button)
        self.physical_sent = physical
        self.sender.send_action(physical, stick)
        return button, stick, accepted

    def release(self) -> None:
        if self.sender is not None:
            self.sender.release_all()
        self.physical_sent = NONE_BUTTON_ID


# ------------------------------------------------------------------ #
#  Pool d'adversaires                                                  #
# ------------------------------------------------------------------ #

_SNAP_RE = re.compile(r"snap_ep(\d+)\.pt$")


class OpponentPool:
    """Snapshots du réseau (state_dict seul) dans `pool_dir`.

    Partagé entre threads d'env : toutes les opérations sont sous verrou.
    Les stats (stocks gagnés/perdus par P1 contre chaque version) sont
    persistées dans pool_dir/stats.json.
    """

    LATEST = "actuelle"

    def __init__(self, pool_dir: str, pool_size: int = 10, latest_prob: float = 0.5):
        self.pool_dir = pool_dir
        self.pool_size = max(1, int(pool_size))
        self.latest_prob = float(latest_prob)
        self._lock = threading.Lock()
        os.makedirs(pool_dir, exist_ok=True)
        self._stats_path = os.path.join(pool_dir, "stats.json")
        self.stats: Dict[str, List[int]] = {}
        try:
            with open(self._stats_path, encoding="utf-8") as f:
                self.stats = {k: list(v) for k, v in json.load(f).items()}
        except (OSError, ValueError):
            self.stats = {}

    def snapshots(self) -> List[str]:
        files = glob.glob(os.path.join(self.pool_dir, "snap_ep*.pt"))
        return sorted(files, key=lambda p: int(_SNAP_RE.search(p).group(1)) if _SNAP_RE.search(p) else -1)

    def add(self, network, episode: int) -> str:
        import torch
        path = os.path.join(self.pool_dir, f"snap_ep{int(episode):06d}.pt")
        with self._lock:
            torch.save({"model_state": network.state_dict(), "episode": int(episode)}, path)
            snaps = self.snapshots()
            for old in snaps[:-self.pool_size]:
                try:
                    os.remove(old)
                except OSError:
                    pass
        logger.info(f"🧊 Snapshot self-play ajouté au pool : {os.path.basename(path)} "
                    f"({min(len(snaps), self.pool_size)}/{self.pool_size})")
        return path

    def sample(self) -> Optional[str]:
        """None = version actuelle du réseau, sinon chemin d'un snapshot."""
        with self._lock:
            snaps = self.snapshots()
        if not snaps or random.random() < self.latest_prob:
            return None
        return random.choice(snaps)

    def record(self, tag: str, p1_won: bool) -> Tuple[int, int]:
        with self._lock:
            w_l = self.stats.setdefault(tag, [0, 0])
            w_l[0 if p1_won else 1] += 1
            try:
                with open(self._stats_path, "w", encoding="utf-8") as f:
                    json.dump(self.stats, f, indent=1)
            except OSError:
                pass
            return w_l[0], w_l[1]


class OpponentAgent:
    """Joue P2 avec une copie figée du réseau. Une instance par env.

    - swap() : tire une nouvelle version (actuelle ou du pool) et remet
      l'état LSTM de l'adversaire à zéro.
    - Changement d'adversaire tous les `swap_every_stocks` stocks (en
      99 stocks un match ne finit quasiment jamais) et à chaque nouveau
      match.
    """

    def __init__(self, live_network, pool: OpponentPool, config: dict,
                 swap_every_stocks: int = 5, deterministic: bool = False):
        import torch
        self._torch = torch
        self.live_network = live_network
        self.pool = pool
        self.swap_every_stocks = max(1, int(swap_every_stocks))
        self.deterministic = bool(deterministic)
        self.device = torch.device("cpu")
        self.net = copy.deepcopy(live_network).to(self.device)
        self.net.eval()
        for p in self.net.parameters():
            p.requires_grad_(False)
        self.tag = OpponentPool.LATEST
        self.hidden = None
        self.stocks_with_current = 0
        self._won = 0
        self._lost = 0
        self.swap()

    def swap(self) -> None:
        torch = self._torch
        path = self.pool.sample()
        tag = OpponentPool.LATEST
        if path is None:
            self.net.load_state_dict(self.live_network.state_dict())
        else:
            try:
                ckpt = torch.load(path, map_location="cpu", weights_only=False)
                # Snapshot d'avant le stick discret (2026-12-20) : tête
                # du stick prise sur la version actuelle.
                from ai.network import migrate_stick_head
                self.net.load_state_dict(self.live_network.state_dict())
                state, _ = migrate_stick_head(self.net, ckpt["model_state"])
                try:
                    self.net.load_state_dict(state)
                except RuntimeError as e:
                    # Snapshot d'une obs plus petite (ex. 515 avant la frame
                    # data v19, réseau actuel 527) : même greffe que les
                    # checkpoints (2026-12-21) — anciens poids gardés,
                    # nouvelles colonnes d'entrée à zéro.
                    from utils.checkpoint import CheckpointManager
                    if "size mismatch" not in str(e) or not CheckpointManager._try_graft(self.net, state):
                        raise
                tag = os.path.basename(path)[:-3]
            except Exception as e:
                # Snapshot d'une ancienne taille d'obs/réseau : inutilisable.
                logger.warning(f"⚠️ Snapshot {os.path.basename(path)} illisible ({e}) — "
                               f"adversaire = version actuelle.")
                self.net.load_state_dict(self.live_network.state_dict())
        if self.stocks_with_current:
            logger.info(f"🤖 Fin de série contre {self.tag} : P1 {self._won} stock(s) gagné(s) / "
                        f"{self._lost} perdu(s)")
        self.tag = tag
        self.stocks_with_current = 0
        self._won = self._lost = 0
        self.reset_hidden()
        logger.info(f"🤖 Adversaire self-play : {self.tag}")

    def reset_hidden(self) -> None:
        self.hidden = self.net.initial_hidden_state(device=self.device)

    def act(self, obs: np.ndarray) -> Tuple[int, np.ndarray]:
        torch = self._torch
        with torch.no_grad():
            b, s, _, _, self.hidden = self.net.get_action(
                torch.as_tensor(obs, dtype=torch.float32), self.hidden,
                deterministic=self.deterministic,
            )
        return int(b.item()), s.numpy().astype(np.float32)

    def on_stock_end(self, p1_won: bool) -> None:
        w, l = self.pool.record(self.tag, p1_won)
        self.stocks_with_current += 1
        if p1_won:
            self._won += 1
        else:
            self._lost += 1
        logger.info(f"🤖 vs {self.tag} : {'P1 gagne' if p1_won else 'P1 perd'} le stock "
                    f"(total contre cette version : {w} gagnés / {l} perdus)")
        if self.stocks_with_current >= self.swap_every_stocks:
            self.swap()

    def on_new_match(self) -> None:
        self.swap()
