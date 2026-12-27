"""
SmashRL - Network v7 (stick discret, 2026-12-20)
=================================================
obs_size = OBS_SIZE (importé depuis ai.character_knowledge, source
unique — voir ce fichier pour le détail complet et l'historique du bug
de désynchronisation corrigé le 2026-08-14). Valeur exacte non figée
dans ce docstring pour éviter qu'il redevienne obsolète comme les
précédentes versions de ce commentaire (339, puis 371, jamais mises à
jour en même temps que le code).

ESPACE D'ACTIONS HYBRIDE (backlog "DI", décision prise le 2026-07-16) :
avant, un unique Categorical sur 25 actions discrètes (dont des
combinaisons figées bouton+direction type JUMP_LEFT). Remplacé par
DEUX têtes indépendantes :
  - bouton  : Categorical sur 6 choix (NONE/ATTACK/SPECIAL/JUMP/SHIELD/GRAB)
  - stick   : (v7, 2026-12-20) Categorical sur 17 positions fixes
              (STICK_POSITIONS) ; avant : Normal continue 2D, pour
              permettre une vraie DI/mash — impossible à obtenir avec
              des touches clavier binaires (voir input_sender.py, qui
              est passé de PostMessage clavier à vgamepad/ViGEm pour
              rendre ce stick réellement analogique côté jeu).

Le log_prob combiné = somme des deux log_prob (bouton + stick), ce qui
reste mathématiquement valide pour PPO tant que la MÊME convention est
utilisée à la collecte ET à l'update (voir la note sur le clipping du
stick dans get_action()).

LSTM (tranché le 2026-07-16, voir version précédente du fichier) :
inchangé par cette refonte — toujours optionnel via use_lstm, toujours
branché entre la couche partagée et les têtes de sortie.
"""

import numpy as np
import math
import torch
import torch.nn as nn
from torch.distributions import Categorical
from typing import Optional, Tuple
from utils.logger import get_logger
from ai.character_knowledge import OBS_SIZE

logger = get_logger(__name__)

# BUG VÉCU (2026-08-14) : OBS_SIZE était codé en dur ici, dupliqué par
# rapport à smash_env.py, avec pour seule protection un commentaire
# "⚠️ DOIT rester synchronisé". Cette copie n'a jamais suivi les 3
# derniers ajouts de features (traits, timing) → crash au premier
# entraînement lancé après coup ("mat1 and mat2 shapes cannot be
# multiplied (1x397 and 371x512)"), le réseau ayant été construit avec
# l'ancien OBS_SIZE=371 pendant que smash_env.py produisait déjà des
# observations de taille 397. Corrigé en import direct depuis
# ai.character_knowledge, qui est la source unique (voir ce fichier
# pour le détail de la formule) — AUCUNE dépendance lourde (pas de
# pymem/gymnasium) n'est tirée par cet import, donc la raison d'être de
# la duplication d'origine (garder network.py léger) reste respectée.
# Détail complet de la formule (139 + one-hot perso + physics + habitudes
# + traits du coup actif + timing précis, x2 joueurs) : voir
# ai/character_knowledge.py.

HiddenState = Optional[Tuple[torch.Tensor, torch.Tensor]]  # (h, c) du LSTM, ou None si use_lstm=False

# STICK DISCRET (2026-12-20, v7). Avant : gaussienne (moyenne tanh +
# std global). Deux échecs vus en jeu par Mehdi : (1) le bonus
# d'entropie gonflait le std jusqu'au plafond (stick = bruit, collé en
# coin) ; (2) une fois le std plafonné, la MOYENNE s'est collée à +1 en
# y (log du 20/12 : haut=100 %, up-B=100 %, neutre=0 %). Une gaussienne
# n'a qu'UN mode : elle ne peut pas dire "neutre OU haut selon le coup",
# et tanh saturé (dérivée ~0) l'empêche de revenir. Une Categorical sur
# des positions fixes représente plusieurs choix à la fois, et son
# entropie (bornée, max ln 17) maintient de l'exploration sans dériver.
# Positions : neutre + 8 directions à fond + 8 directions à mi-course
# (tilts, marche). Angles 0° = droite, 90° = haut (y > 0 = haut).
def _stick_positions() -> torch.Tensor:
    pos = [(0.0, 0.0)]
    for mag in (1.0, 0.5):
        for k in range(8):
            a = math.radians(45 * k)
            pos.append((round(mag * math.cos(a), 4), round(mag * math.sin(a), 4)))
    return torch.tensor(pos, dtype=torch.float32)


STICK_POSITIONS = _stick_positions()          # (17, 2)
N_STICK_POSITIONS = STICK_POSITIONS.shape[0]  # 17


def stick_to_index(stick: torch.Tensor) -> torch.Tensor:
    """(…, 2) -> (…,) index de la position la plus proche (exact pour
    les valeurs produites par get_action ; arrondi pour un stick humain
    enregistré, ex. clavier (1, 1) -> diagonale à fond)."""
    table = STICK_POSITIONS.to(stick.device)
    d = ((stick.unsqueeze(-2) - table) ** 2).sum(dim=-1)
    return d.argmin(dim=-1)


def init_weights(module: nn.Module, gain: float = 1.0):
    if isinstance(module, nn.Linear):
        nn.init.orthogonal_(module.weight, gain=gain)
        nn.init.constant_(module.bias, 0.0)
    elif isinstance(module, nn.LSTM):
        for name, param in module.named_parameters():
            if "weight" in name:
                nn.init.orthogonal_(param)
            elif "bias" in name:
                nn.init.constant_(param, 0.0)


class SmashNetwork(nn.Module):
    """
    Deux modes pour le tronc partagé (identique à avant) :
      use_lstm=False : Input (obs_size) → [512 → 512 → 256] → têtes
      use_lstm=True  : Input (obs_size) → [512 → 512] → LSTM(lstm_hidden) → têtes

    Trois têtes de sortie (nouveau) :
      actor_button_head : Linear(*, 6)  → logits Categorical
      actor_stick_dir_head : Linear(*, 17) → logits Categorical sur
                            STICK_POSITIONS (stick discret, 2026-12-20)
      critic_head         : Linear(*, 1) → valeur d'état (inchangé)
    """

    def __init__(self, obs_size: int = OBS_SIZE, n_button_actions: int = 6, hidden_size: int = 512,
                 use_lstm: bool = False, lstm_hidden: int = 128):
        super().__init__()
        self.obs_size, self.n_button_actions, self.hidden_size = obs_size, n_button_actions, hidden_size
        self.use_lstm = use_lstm
        self.lstm_hidden = lstm_hidden

        self.shared = nn.Sequential(
            nn.Linear(obs_size, hidden_size), nn.ReLU(),
            nn.Linear(hidden_size, hidden_size), nn.ReLU(),
        )
        self.shared.apply(lambda m: init_weights(m, gain=np.sqrt(2)))

        if use_lstm:
            self.lstm = nn.LSTM(input_size=hidden_size, hidden_size=lstm_hidden, batch_first=True)
            init_weights(self.lstm)
            head_input_size = lstm_hidden
        else:
            self.extra = nn.Sequential(
                nn.Linear(hidden_size, hidden_size // 2), nn.ReLU(),
            )
            self.extra.apply(lambda m: init_weights(m, gain=np.sqrt(2)))
            head_input_size = hidden_size // 2

        self.actor_button_head = nn.Linear(head_input_size, n_button_actions)
        self.actor_stick_dir_head = nn.Linear(head_input_size, N_STICK_POSITIONS)
        self.critic_head       = nn.Linear(head_input_size, 1)
        init_weights(self.actor_button_head, gain=0.01)
        init_weights(self.actor_stick_dir_head, gain=0.01)
        init_weights(self.critic_head, gain=1.0)

        # Poids de l'entropie du stick dans l'entropie renvoyée par
        # evaluate_actions. Catégorielle -> bornée, sans risque de
        # dérive : 1.0 par défaut (réglé par PPO depuis
        # training.stick_entropy_weight).
        self.stick_entropy_weight = 1.0

        mode_desc = f"LSTM({lstm_hidden})" if use_lstm else f"MLP({hidden_size//2})"
        logger.info(
            f"SmashNetwork v7 | obs={obs_size} → [{hidden_size}→{hidden_size}] → "
            f"{mode_desc} → bouton={n_button_actions} + stick({N_STICK_POSITIONS} positions)"
        )

    def initial_hidden_state(self, device: torch.device = torch.device("cpu")) -> HiddenState:
        """Voir network v5 — inchangé par cette refonte."""
        if not self.use_lstm:
            return None
        h = torch.zeros(1, 1, self.lstm_hidden, device=device)
        c = torch.zeros(1, 1, self.lstm_hidden, device=device)
        return (h, c)

    def forward(self, obs: torch.Tensor, hidden_state: HiddenState = None):
        """
        obs : (seq_len, obs_size).
        Returns : button_logits (seq_len, n_button_actions),
                  stick_logits (seq_len, N_STICK_POSITIONS),
                  None (ancien stick_std, gardé pour la forme du tuple),
                  value (seq_len, 1),
                  nouvel état caché (ou None en mode MLP).
        """
        feat = self.shared(obs)

        if self.use_lstm:
            feat = feat.unsqueeze(0)
            feat, new_hidden = self.lstm(feat, hidden_state)
            feat = feat.squeeze(0)
        else:
            feat = self.extra(feat)
            new_hidden = None

        button_logits = self.actor_button_head(feat)
        stick_logits  = self.actor_stick_dir_head(feat)
        value         = self.critic_head(feat)
        return button_logits, stick_logits, None, value, new_hidden

    def get_action(self, obs: torch.Tensor, hidden_state: HiddenState = None,
                    deterministic: bool = False):
        """
        Un seul step (collect_rollout). obs : (obs_size,).

        Stick discret : on tire un index de STICK_POSITIONS et on renvoie
        la position (x, y) correspondante — l'env et le buffer gardent
        donc un stick (2,) comme avant ; evaluate_actions retrouve
        l'index avec stick_to_index().

        Returns : button_action, stick_action (clippé, (2,)), log_prob
        combiné (scalaire), value, nouvel état caché.
        """
        obs_seq = obs.unsqueeze(0)
        button_logits, stick_logits, _, value, new_hidden = self.forward(obs_seq, hidden_state)

        button_dist = Categorical(logits=button_logits[0])
        button_action = torch.argmax(button_logits[0]) if deterministic else button_dist.sample()

        stick_dist = Categorical(logits=stick_logits[0])
        stick_idx = torch.argmax(stick_logits[0]) if deterministic else stick_dist.sample()
        stick_action = STICK_POSITIONS.to(stick_logits.device)[stick_idx]

        log_prob = button_dist.log_prob(button_action) + stick_dist.log_prob(stick_idx)
        return button_action, stick_action, log_prob, value[0], new_hidden

    def evaluate_actions(self, obs: torch.Tensor, button_actions: torch.Tensor,
                          stick_actions: torch.Tensor, hidden_state: HiddenState = None):
        """
        Mode LSTM (update()) : obs = UN SEGMENT (pas l'épisode entier
        depuis le 2026-08-15, voir ppo.py::update() — BPTT tronqué).
        Mode MLP (update()) : obs = minibatch mélangé, hidden_state ignoré.

        stick_actions : (seq_len/batch, 2) — positions stockées dans le
        buffer, reconverties en index par stick_to_index().

        Retourne aussi le nouvel état caché (2026-08-15) — auparavant
        jeté (`_`), maintenant nécessaire pour transmettre l'état d'un
        segment de BPTT tronqué au suivant sans recalculer depuis zéro.
        """
        button_logits, stick_logits, _, values, new_hidden = self.forward(obs, hidden_state)

        button_dist = Categorical(logits=button_logits)
        stick_dist  = Categorical(logits=stick_logits)
        stick_idx   = stick_to_index(stick_actions)

        new_lps = button_dist.log_prob(button_actions) + stick_dist.log_prob(stick_idx)
        # Entropie PAR STEP (2026-12-19) et non plus moyennée ici :
        # ppo.py la moyenne uniquement sur les steps de décision.
        entropy = button_dist.entropy() + self.stick_entropy_weight * stick_dist.entropy()
        return new_lps, values.squeeze(-1), entropy, new_hidden

    def get_value(self, obs: torch.Tensor, hidden_state: HiddenState = None) -> torch.Tensor:
        """Valeur bootstrap de fin de rollout. obs : (obs_size,)."""
        obs_seq = obs.unsqueeze(0)
        _, _, _, value, _ = self.forward(obs_seq, hidden_state)
        return value[0]

    def count_parameters(self) -> int:
        return sum(p.numel() for p in self.parameters() if p.requires_grad)


def migrate_stick_head(model: nn.Module, state: dict):
    """Checkpoint d'avant le stick discret (v6 : actor_stick_head (2) +
    stick_log_std) -> v7. Les anciennes clés du stick sont retirées et
    la tête actor_stick_dir_head prend les poids ACTUELS de `model`
    (neuve si model sort de __init__). Tout le reste (tronc, LSTM, tête
    bouton, critique) est conservé. Retourne (state, migré: bool)."""
    old_keys = [k for k in state if k.startswith("actor_stick_head.") or k == "stick_log_std"]
    if not old_keys or not hasattr(model, "actor_stick_dir_head"):
        return state, False
    state = {k: v for k, v in state.items() if k not in old_keys}
    for k, v in model.state_dict().items():
        if k.startswith("actor_stick_dir_head."):
            state[k] = v.detach().clone()
    return state, True


def build_network(config: dict) -> SmashNetwork:
    from emulator.input_sender import N_BUTTON_ACTIONS
    net_cfg = config.get("network", {})
    hidden_size = net_cfg.get("hidden_size", 512)
    use_lstm    = net_cfg.get("use_lstm", False)
    lstm_hidden = net_cfg.get("lstm_hidden", 128)

    network = SmashNetwork(
        obs_size=OBS_SIZE, n_button_actions=N_BUTTON_ACTIONS, hidden_size=hidden_size,
        use_lstm=use_lstm, lstm_hidden=lstm_hidden,
    )
    logger.info(f"Réseau construit | {network.count_parameters():,} paramètres")
    return network
