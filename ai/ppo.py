"""
SmashRL - PPO (Proximal Policy Optimization)
=============================================
L'algorithme d'entraînement qui fait apprendre l'IA.

PPO est l'algo RL le plus utilisé en pratique (OpenAI, DeepMind...).
Il est stable, efficace, et relativement simple à implémenter.

Idée centrale :
  À chaque update, on veut améliorer la politique SANS trop s'éloigner
  de l'ancienne. Le "clipping" garantit ça — il empêche des mises à jour
  trop agressives qui déstabiliseraient l'apprentissage.

  C'est comme mettre un garde-fou sur l'optimizer :
  "Tu peux apprendre, mais pas trop vite."

Références :
  - PPO paper : https://arxiv.org/abs/1707.06347
  - Implémentation de référence : https://github.com/openai/baselines
"""

import time
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, wait

from ai.network import SmashNetwork, N_STICK_POSITIONS, stick_to_index
from emulator.input_sender import BUTTON_NAMES, N_BUTTON_ACTIONS
from utils.logger import get_logger
from utils import arret
from utils.pannes import JeuPerdu

logger = get_logger(__name__)


# ------------------------------------------------------------------ #
#  Structure de données pour stocker un rollout                       #
#  Un rollout = une séquence de N frames jouées dans le jeu          #
# ------------------------------------------------------------------ #

@dataclass
class RolloutBuffer:
    """
    Stocke les expériences collectées pendant un rollout.

    Analogie C# : c'est comme une List<Experience> où chaque Experience
    contient (état, action, reward, done, log_prob, value).

    Ces données servent à calculer les avantages (GAE) puis à entraîner
    le réseau sur plusieurs epochs.
    """

    # Chaque liste contient N éléments (un par frame)
    observations:    List[np.ndarray] = field(default_factory=list)
    button_actions:  List[int]        = field(default_factory=list)
    stick_actions:   List[np.ndarray] = field(default_factory=list)  # chacun (2,), x/y clippés [-1,1]
    rewards:         List[float]      = field(default_factory=list)
    dones:           List[bool]       = field(default_factory=list)
    log_probs:       List[float]      = field(default_factory=list)  # log_prob COMBINÉ bouton+stick
    values:           List[float]      = field(default_factory=list)
    # True = l'action du réseau a réellement été jouée à ce step (voir
    # info["decision_accepted"] dans smash_env.py). Les autres steps
    # (l'env rejoue la décision précédente) servent au critique et au
    # GAE, mais pas à la loss de politique ni à l'entropie.
    decision_mask:   List[bool]       = field(default_factory=list)

    # Calculés après la collecte
    advantages:   Optional[np.ndarray] = None
    returns:      Optional[np.ndarray] = None

    def add(self, obs: np.ndarray, button_action: int, stick_action: np.ndarray, reward: float,
            done: bool, log_prob: float, value: float, decision: bool = True):
        """Ajoute une transition au buffer."""
        self.decision_mask.append(decision)
        self.observations.append(obs)
        self.button_actions.append(button_action)
        self.stick_actions.append(stick_action)
        self.rewards.append(reward)
        self.dones.append(done)
        self.log_probs.append(log_prob)
        self.values.append(value)

    def clear(self):
        """Vide le buffer pour le prochain rollout."""
        self.observations.clear()
        self.button_actions.clear()
        self.stick_actions.clear()
        self.rewards.clear()
        self.dones.clear()
        self.log_probs.clear()
        self.values.clear()
        self.decision_mask.clear()
        self.advantages = None
        self.returns    = None

    def __len__(self) -> int:
        return len(self.observations)


@dataclass
class _EnvSlot:
    """
    MULTI-INSTANCES (2026-12-19) : tout ce qui était propre à "l'env"
    dans PPOTrainer (buffer, obs/état LSTM portés d'un rollout à
    l'autre, état LSTM de début de rollout) — un slot par Ryujinx.
    Avec un seul env, le slot 0 reproduit exactement l'ancien
    comportement.
    """
    label: str = "env0"
    buffer: RolloutBuffer = field(default_factory=RolloutBuffer)
    carried_obs: Optional[np.ndarray] = None
    carried_hidden_state: Optional[tuple] = None
    start_hidden: Optional[tuple] = None
    # Reward déjà cumulé du stock en cours quand le rollout est coupé en
    # plein match (2026-12-21) : sans ça, un stock à cheval sur deux
    # rollouts n'était compté que pour sa 2e partie dans mean_reward.
    carried_reward: float = 0.0
    # Ryujinx de cet env planté : plus collecté jusqu'au redémarrage.
    perdu: bool = False


def _variety(counts: np.ndarray) -> float:
    total = counts.sum()
    if total <= 0 or len(counts) < 2:
        return 0.0
    p = counts[counts > 0] / total
    return float(-(p * np.log(p)).sum() / np.log(len(counts)))


class PPOTrainer:
    """
    Entraîne le réseau SmashNetwork avec l'algorithme PPO.

    Cycle complet :
        1. collect_rollout() — joue N frames, stocke les expériences
        2. compute_gae()     — calcule les avantages (GAE)
        3. update()          — met à jour le réseau sur plusieurs epochs
        4. Répète

    Analogie C# : c'est le "moteur" d'entraînement, comme un Trainer<T>
    qui encapsule la logique d'optimisation.
    """

    def __init__(self, network: SmashNetwork, config: dict):
        """
        Args:
            network : Le réseau acteur-critique (SmashNetwork)
            config  : Configuration depuis default.yaml
        """
        self.network = network
        self.config  = config

        train_cfg = config.get("training", {})

        # --- Hyperparamètres PPO ---
        self.lr              = train_cfg.get("learning_rate",    3e-4)
        self.gamma           = train_cfg.get("gamma",            0.99)
        self.gae_lambda      = train_cfg.get("gae_lambda",       0.95)
        self.clip_epsilon    = train_cfg.get("clip_epsilon",     0.2)
        self.epochs          = train_cfg.get("epochs_per_update", 4)
        self.batch_size      = train_cfg.get("batch_size",       64)
        self.rollout_steps   = train_cfg.get("rollout_steps",    2048)
        self.entropy_coef    = train_cfg.get("entropy_coef",     0.01)
        # 2026-12-20 : part de l'entropie du stick (discret, 17 positions,
        # bornée) dans le bonus d'entropie. Voir network.py STICK_POSITIONS.
        self.network.stick_entropy_weight = float(train_cfg.get("stick_entropy_weight", 1.0))
        self.value_loss_coef = train_cfg.get("value_loss_coef",  0.5)
        self.max_grad_norm   = 0.5  # Gradient clipping (stabilité)

        # BPTT tronqué (2026-08-15, correction d'un bug — voir update()
        # pour le détail complet) — longueur des segments sur lesquels
        # le gradient rétropropage réellement en mode LSTM. Valeur par
        # défaut (64) dans la fourchette usuelle (8-256) pour ce genre
        # de setup ; pas encore ajustée empiriquement pour CE jeu
        # précis — à surveiller/ajuster si besoin une fois validée en
        # conditions réelles (entropie qui recommence à bouger,
        # policy_loss qui n'est plus quasi nul).
        self.bptt_chunk_size = train_cfg.get("bptt_chunk_size", 64)

        # --- Device (GPU si disponible, sinon CPU) ---
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.network.to(self.device)
        logger.info(f"Device utilisé : {self.device}")

        # --- Optimiseur Adam ---
        # Adam est l'optimiseur standard pour le RL moderne.
        # Analogie C# : c'est le "moteur de descente de gradient"
        self.optimizer = optim.Adam(
            self.network.parameters(),
            lr=self.lr,
            eps=1e-5  # Stabilité numérique
        )

        # --- Buffers de rollout : un slot par env (voir _EnvSlot) ---
        # Chaque slot porte aussi l'état "porté" d'un appel de
        # collect_rollout() à l'autre (carried_obs / carried_hidden_state) :
        # None = rien à reprendre, il faut appeler env.reset() normalement
        # (premier appel, ou le rollout précédent s'est terminé sur un
        # VRAI nouveau match dont on a déjà l'observation de départ).
        self._slots: List[_EnvSlot] = [_EnvSlot()]
        # Slots remplis par le DERNIER collect_rollout(s), lus par update().
        self._active_slots: List[_EnvSlot] = []
        # Threads de collecte, gardés d'un rollout à l'autre (2026-12-22) :
        # sous Windows, PyTorch crée un groupe de threads par thread appelant et
        # ne le libère pas. Un pool neuf à chaque rollout ajoutait ~20
        # threads à chaque fois, soit ~280 Mo de RAM par heure.
        self._pool: Optional[ThreadPoolExecutor] = None

        logger.info(
            f"PPOTrainer initialisé | "
            f"lr={self.lr} | gamma={self.gamma} | "
            f"clip={self.clip_epsilon} | rollout={self.rollout_steps}"
        )

    # ------------------------------------------------------------------ #
    #  Étape 1 : Collecte d'un rollout                                    #
    # ------------------------------------------------------------------ #

    @property
    def buffer(self) -> RolloutBuffer:
        """Compat : buffer du premier env (ancien attribut self.buffer)."""
        return self._slots[0].buffer

    def _slot(self, index: int) -> _EnvSlot:
        while len(self._slots) <= index:
            self._slots.append(_EnvSlot(label=f"env{len(self._slots)}"))
        return self._slots[index]

    def collect_rollout(self, env) -> Dict[str, float]:
        """Un seul env (comportement historique) — voir _collect_into()."""
        slot = self._slot(0)
        raw = self._collect_into(env, slot)
        self._active_slots = [slot]
        return self._summarize([raw])

    def collect_rollouts(self, envs: list) -> Dict[str, float]:
        """
        MULTI-INSTANCES (2026-12-19) : collecte EN PARALLÈLE sur plusieurs
        Ryujinx, un thread par env. Chaque Ryujinx tourne en temps réel à
        60 Hz de son côté : step() passe l'essentiel de son temps à
        ATTENDRE la frame suivante (time.sleep + ReadProcessMemory, qui
        relâchent le GIL), donc N threads collectent ~N fois plus de
        frames dans le même temps. Les envs ne sont PAS synchronisés
        entre eux (pas de lockstep : un env lent ne freine pas les autres).

        Le réseau est partagé, en lecture seule pendant la collecte
        (torch.no_grad) ; chaque env a son buffer, son état LSTM et son
        obs portée (voir _EnvSlot). update() s'entraîne ensuite sur
        tous les buffers, chacun gardé comme une séquence séparée.

        Si le Ryujinx d'un env plante (JeuPerdu), son rollout en cours est
        jeté et l'entraînement continue avec les autres (2026-12-22).
        JeuPerdu ne remonte que s'il ne reste aucun jeu. Toute autre
        exception remonte (après la fin des autres threads).
        """
        if len(envs) == 1:
            return self.collect_rollout(envs[0])
        actifs = [(env, slot) for env, slot in
                  ((e, self._slot(i)) for i, e in enumerate(envs)) if not slot.perdu]
        self.network.eval()
        raws, slots, panne = [], [], None
        if self._pool is None:
            self._pool = ThreadPoolExecutor(max_workers=len(envs), thread_name_prefix="smashrl-env")
        futures = [self._pool.submit(self._collect_into, env, slot) for env, slot in actifs]
        try:
            for (_, slot), future in zip(actifs, futures):
                try:
                    raws.append(future.result())
                    slots.append(slot)
                except JeuPerdu as e:
                    panne = e
                    slot.perdu = True
                    slot.buffer.clear()
                    logger.error(f"💥 [{slot.label}] {e}")
        finally:
            wait(futures)   # aucun env ne doit encore jouer pendant update()/close()
        if not raws:
            raise panne
        if panne is not None:
            logger.warning(
                f"⚠ L'entraînement continue sur {', '.join(s.label for s in slots)}. "
                "Pour récupérer l'autre jeu : arrête l'entraînement, remets les jeux "
                "en match, puis relance."
            )
        self._active_slots = slots
        return self._summarize(raws, any(not getattr(e, "self_play", False) for e in envs))

    def _summarize(self, raws: list, cpu_prevu: Optional[bool] = None) -> Dict[str, float]:
        """Agrège les stats brutes d'un ou plusieurs envs (même format qu'avant).

        cpu_prevu : un env joue contre le CPU, même s'il a planté. Les
        stocks de self-play ne doivent alors pas le remplacer dans le
        score du meilleur modèle."""
        if cpu_prevu is None:
            cpu_prevu = any(not r.get("self_play", False) for r in raws)
        episode_rewards: List[float] = []
        # Stocks joués contre le CPU (hors self-play) : base du "meilleur
        # modèle" dans train.py (2026-12-21) — contre une copie de
        # lui-même, le score ne dit pas si l'IA progresse.
        eval_rewards: List[float] = []
        cpu_wins: List[int] = []   # issues des stocks contre le CPU (curriculum)
        reward_breakdown_sum: Dict[str, float] = {"dmg_dealt": 0.0, "dmg_taken": 0.0, "other": 0.0}
        button_counts = np.zeros(N_BUTTON_ACTIONS, dtype=np.int64)
        stick_counts = np.zeros(4, dtype=np.int64)
        stick_pos_counts = np.zeros(N_STICK_POSITIONS, dtype=np.int64)
        n_decisions = 0
        n_steps = 0
        n_episodes = 0
        frames_sum = frames_n = frames_skipped = 0
        game_fps = []
        t_policy = t_env = t_wait = t_ack = 0.0
        ack_misses = 0
        for r in raws:
            t_ack += r.get("t_ack", 0.0)
            ack_misses += r.get("ack_misses", 0)
            t_policy += r.get("t_policy", 0.0)
            t_env += r.get("t_env", 0.0)
            t_wait += r.get("t_wait", 0.0)
            frames_sum += r["frames_sum"]
            frames_n += r["frames_n"]
            frames_skipped += r["frames_skipped_steps"]
            if r["duration_s"] > 0:
                game_fps.append(r["frames_sum"] / r["duration_s"])
            episode_rewards.extend(r["episode_rewards"])
            if not r.get("self_play", False):
                eval_rewards.extend(r["episode_rewards"])
                cpu_wins.extend(r.get("episode_wins", []))
            for k, v in r["reward_breakdown"].items():
                reward_breakdown_sum[k] = reward_breakdown_sum.get(k, 0.0) + v
            button_counts += r["button_counts"]
            stick_counts += r.get("stick_counts", 0)
            stick_pos_counts += r.get("stick_pos_counts", 0)
            n_decisions += r["n_decisions"]
            n_steps += r["n_steps"]
            n_episodes += r["n_episodes"]

        n_total_actions = max(n_decisions, 1)
        stats = {
            "mean_reward":    np.mean(episode_rewards) if episode_rewards else 0.0,
            "n_episodes":     n_episodes,
            "episode_rewards": [float(x) for x in episode_rewards],
            # Aucun env contre le CPU -> tous les stocks comptent.
            "eval_episode_rewards": [float(x) for x in (eval_rewards if cpu_prevu
                                                       else episode_rewards)],
            # Stocks contre le CPU uniquement (vide si tous les envs sont en
            # self-play) : 1 = gagné, 0 = perdu.
            "cpu_episode_wins": [int(x) for x in cpu_wins],
            "decision_rate":  n_decisions / n_steps if n_steps else 0.0,
            "rollout_steps":  n_steps,
            "button_freq":    {
                name: float(button_counts[i]) / n_total_actions
                for i, name in enumerate(BUTTON_NAMES)
            },
            "stick_neutral":  float(stick_counts[0]) / n_total_actions,
            # Variété du stick : entropie des positions choisies / ln 17
            # (0 % = toujours la même position, 100 % = uniforme).
            "stick_variety":  _variety(stick_pos_counts),
            "stick_up":       float(stick_counts[1]) / n_total_actions,
            "special_up":     float(stick_counts[3]) / max(int(stick_counts[2]), 1),
            "reward_breakdown": reward_breakdown_sum,
            "n_envs":         len(raws),
            # Vitesse (2026-12-19) : frames de jeu par step (1.0 = aucune
            # frame ratée), part des steps qui ont raté au moins une frame,
            # et frames de jeu par seconde réelle (moyenne par instance).
            "frames_per_step": frames_sum / frames_n if frames_n else 1.0,
            "skipped_step_rate": frames_skipped / frames_n if frames_n else 0.0,
            "game_fps":       float(np.mean(game_fps)) if game_fps else 0.0,
            # Profilage par step (ms) : réseau, calcul Python de step()
            # (hors attente), attente du jeu. attente ≈ 0 et frames/step
            # > frame_skip => Python trop lent pour la vitesse du jeu.
            "ms_policy":      1000.0 * t_policy / n_steps if n_steps else 0.0,
            "ms_env_compute": 1000.0 * (t_env - t_wait) / n_steps if n_steps else 0.0,
            "ms_wait":        1000.0 * t_wait / n_steps if n_steps else 0.0,
            # Lockstep : part de l'attente passée à attendre l'accusé de
            # Ryujinx (cadence de lecture de la manette), et nombre total
            # d'accusés jamais reçus (cumul depuis le lancement).
            "ms_ack":         1000.0 * t_ack / n_steps if n_steps else 0.0,
            "ack_misses":     ack_misses,
        }
        return stats

    def _collect_into(self, env, slot: _EnvSlot) -> dict:
        """
        Collecte les expériences d'UN MATCH RÉEL ENTIER (potentiellement
        plusieurs stocks), pas d'un seul stock — CHANGEMENT du 2026-07-20
        (mémoire des habitudes adverses sur tout le match). Auparavant,
        malgré ce que disait ce docstring, la boucle s'arrêtait dès le
        PREMIER `done` (= une seule perte de stock, voir la redéfinition
        d'épisode dans smash_env.py) : ce docstring était resté en
        décalage avec le code réel depuis cette redéfinition — corrigé ici.

        Pourquoi ce changement : pour qu'un LSTM (network.use_lstm=True)
        puisse retenir les habitudes de l'adversaire (spam de roulade,
        tendances de recovery...) À TRAVERS plusieurs stocks d'un même
        match, son hidden_state doit être PORTÉ d'un stock au suivant, pas
        réinitialisé à chaque `done`. Le signal qui distingue "juste un
        respawn dans le même match" d'un "vrai nouveau match" vient de
        SmashEnv.reset() : voir son info["is_new_match"], basé sur
        match_active (reste à 1 en continu pendant tout un match réel,
        propriété déjà vérifiée empiriquement dans ce projet).

        Le GAE (compute_gae) gérait déjà correctement les rollouts
        multi-épisodes AVANT ce changement (chaque `done` y coupe déjà la
        propagation de l'avantage via next_non_terminal) — aucun
        changement nécessaire de ce côté.

        DEPUIS LE 2026-12-19 : rollout_steps EST une limite. En 99 stocks
        (réglage de Mehdi), un match ne finit presque jamais : 21 000
        steps sans aucune mise à jour PPO. Le rollout s'arrête donc tous
        les rollout_steps steps, MÊME en plein match, SANS reset() : obs
        et état LSTM sont portés au rollout suivant (_carried_obs /
        _carried_hidden_state) et la valeur du dernier état sert de
        bootstrap au GAE. Remplace l'ancien plafond de 100 000 steps,
        qui faisait un reset() en plein match (suivi combos/répétitions
        effacé).

        Args:
            env : L'environnement SmashEnv

        Returns:
            stats : Dictionnaire avec les métriques du rollout
        """
        slot.buffer.clear()
        self.network.eval()  # Mode évaluation (désactive dropout si présent)

        if slot.carried_obs is not None:
            # Reprise d'un rollout précédent qui s'était arrêté pile au
            # début d'un nouveau match réel (voir la fin de cette
            # fonction) — pas de nouveau env.reset() ici, ça romprait
            # inutilement la continuité (double reset) et fausserait le
            # timing de _wait_for_match()/death_baselines déjà posés lors
            # du reset() précédent.
            obs = slot.carried_obs
            hidden_state = slot.carried_hidden_state
            if hidden_state is None:
                hidden_state = self.network.initial_hidden_state(device=self.device)
            slot.carried_obs = None
            slot.carried_hidden_state = None
            # 2026-12-21 : le jeu était en pause pendant update() (voir
            # SmashEnv.pause_game). S'il a quand même continué sans l'IA,
            # le stock en cours est abandonné : ni reward, ni victoire/
            # défaite, l'IA n'y a pas joué.
            if hasattr(env, "resume_game") and not env.resume_game():
                logger.warning(f"⚠️ [{slot.label}] Le jeu a continué pendant l'update — stock en cours ignoré.")
                obs, _ = env.reset()
                slot.carried_reward = 0.0
        else:
            obs, _ = env.reset()
            slot.carried_reward = 0.0   # vrai nouveau match : rien à reporter
            # Vrai début de match réel -> hidden_state repart de zéro.
            hidden_state = self.network.initial_hidden_state(device=self.device)

        # État LSTM au DÉBUT de ce rollout : update() doit repartir de
        # lui (et non de zéros) pour recalculer les mêmes log_probs qu'à
        # la collecte quand le rollout commence en plein match.
        slot.start_hidden = (
            tuple(h.clone() for h in hidden_state) if hidden_state is not None else None
        )

        episode_rewards = []
        # Issue de chaque stock (1 = gagné, 0 = perdu), pour le curriculum
        # CPU de train.py (2026-12-21).
        episode_wins: List[int] = []
        current_reward  = slot.carried_reward   # stock commencé au rollout précédent
        slot.carried_reward = 0.0
        n_episodes      = 0  # nombre de STOCKS joués dans ce rollout (peut être > 1)
        step            = 0

        # Accumulation de la décomposition du reward sur tout le rollout
        # (2026-08-15, diagnostic) — voir smash_env.py::_compute_reward
        # pour le détail des 3 buckets (dmg_dealt/dmg_taken/other).
        reward_breakdown_sum: Dict[str, float] = {"dmg_dealt": 0.0, "dmg_taken": 0.0, "other": 0.0}

        frames_sum = 0
        frames_n = 0
        frames_skipped_steps = 0
        # Profilage (2026-12-21) : réseau / step() total / attente du jeu
        t_policy = t_env = t_wait = t_ack = 0.0
        ack_misses = 0
        t_start = time.time()

        logger.info(f"🎮 [{slot.label}] Début de collect_rollout() — {self.rollout_steps} steps max")

        # Boucle jusqu'à la fin du MATCH RÉEL (potentiellement plusieurs
        # stocks) — PAS de limite de steps hors garde-fou de sécurité.
        while True:
            arret.verifier()   # bouton « Arrêter » de FSmashRL
            step += 1
            
            # Convertit l'observation numpy en tensor PyTorch
            obs_tensor = torch.FloatTensor(obs).to(self.device)

            # Demande au réseau de choisir une action (bouton discret +
            # stick continu — voir network.py, refonte DI 2026-07-16)
            # torch.no_grad() = pas de calcul de gradient (économie mémoire)
            _t0 = time.perf_counter()
            with torch.no_grad():
                button_action, stick_action, log_prob, value, hidden_state = self.network.get_action(
                    obs_tensor, hidden_state
                )
            t_policy += time.perf_counter() - _t0

            # Convertit en valeurs Python/numpy pour l'environnement
            button_int  = button_action.item()
            stick_np    = stick_action.cpu().numpy()
            log_prob_f  = log_prob.item()
            value_f     = value.item()

            # Envoie l'action au jeu — dict {"button": int, "stick": (2,)},
            # cf. action_space = spaces.Dict(...) dans smash_env.py
            action_dict = {"button": button_int, "stick": stick_np}
            _t0 = time.perf_counter()
            next_obs, reward, terminated, truncated, info = env.step(action_dict)
            t_env += time.perf_counter() - _t0
            t_wait += float(info.get("t_wait_s", 0.0))
            t_ack += float(info.get("t_ack_s", 0.0))
            ack_misses = int(info.get("ack_misses", ack_misses))

            for key, val in info.get("reward_breakdown", {}).items():
                reward_breakdown_sum[key] = reward_breakdown_sum.get(key, 0.0) + val
            fe = int(info.get("frames_elapsed", 1))
            if 0 < fe < 600:   # ignore les sauts (respawn, écran de résultats)
                frames_sum += fe
                frames_n += 1
                # "frames ratées" = plus que le frame_skip voulu (Python en retard)
                frames_skipped_steps += fe > int(info.get("frame_skip", 1))
            done = terminated or truncated

            # Stocke la transition
            slot.buffer.add(
                obs=obs,
                button_action=button_int,
                stick_action=stick_np,
                reward=reward,
                done=done,
                log_prob=log_prob_f,
                value=value_f,
                decision=bool(info.get("decision_accepted", True)),
            )

            current_reward += reward

            # DEBUG: affiche toutes les 1000 steps
            if step % 1000 == 0:
                logger.info(f"  [collect {slot.label}] {step} steps — done={done} — n_episodes={n_episodes}")

            if done:
                episode_rewards.append(current_reward)
                # Même règle que smash_env.step() : gagné = P2 meurt et pas P1.
                episode_wins.append(int(int(info.get("p2_new_deaths", 0)) >= 1
                                        and int(info.get("p1_new_deaths", 0)) == 0))
                current_reward = 0.0
                n_episodes    += 1

                # Un stock vient d'être perdu — Gymnasium exige un
                # reset() avant tout nouveau step(). Le résultat de CE
                # reset() nous dit si on continue le MÊME rollout (même
                # match réel, juste un respawn) ou si on s'arrête ici.
                reset_obs, reset_info = env.reset()

                if reset_info.get("is_new_match", True):
                    # Fin du rollout : un vrai nouveau match commence.
                    # On NE consomme PAS reset_obs maintenant — on le
                    # garde pour le PROCHAIN appel de collect_rollout(),
                    # avec un hidden_state remis à zéro (vrai début de
                    # match). obs est mis à jour ici uniquement pour le
                    # bootstrap value ci-dessous (state juste avant la
                    # fin de CE rollout).
                    obs = reset_obs
                    slot.carried_obs = reset_obs
                    slot.carried_hidden_state = self.network.initial_hidden_state(device=self.device)
                    logger.info(
                        f"✅ [{slot.label}] Match terminé après {len(slot.buffer)} steps | {n_episodes} stock(s)"
                    )
                    break

                # Même match réel — on continue de collecter dans CE
                # MÊME rollout, hidden_state PORTÉ tel quel (pas
                # réinitialisé) pour que la mémoire du match persiste.
                #
                # BUG CORRIGÉ (2026-12-19, "l'IA ne fait que se suicider") :
                # une perte de stock était un état TERMINAL pour le GAE
                # (next_non_terminal=0 -> tout le futur valait 0). Comme
                # le reward courant est en moyenne négatif (dégâts subis),
                # mourir revenait à "sortir" d'un flux de pénalités pour
                # seulement -15 : l'autodestruction était la meilleure
                # stratégie apprise. Le match continue après un respawn,
                # donc le GAE continue aussi : seule la vraie fin de match
                # reste terminale. Le -15 de la mort reste bien appliqué.
                slot.buffer.dones[-1] = False
                obs = reset_obs

            else:
                obs = next_obs
            
            # Coupure en plein match (voir docstring) : pas de reset(),
            # obs + état LSTM portés au rollout suivant. Inputs relâchés
            # pendant l'update (le jeu continue de tourner).
            if step >= self.rollout_steps:
                slot.carried_obs = obs
                slot.carried_hidden_state = hidden_state
                slot.carried_reward = current_reward
                if hasattr(env, "release_inputs"):
                    env.release_inputs()
                logger.info(f"⏸️  [{slot.label}] Rollout coupé à {step} steps en plein match — reprise sans reset")
                break

        # Fige le jeu jusqu'au prochain rollout : pendant update(), et
        # pendant que les autres envs finissent leur collecte (2026-12-21).
        if hasattr(env, "pause_game"):
            env.pause_game()

        # Valeur bootstrap de la dernière observation
        # (pour GAE, on a besoin de V(s_T) même si le match n'est pas fini)
        # hidden_state ici = l'état caché APRÈS le dernier step de la
        # boucle — c'est le bon état pour évaluer l'observation suivante.
        with torch.no_grad():
            last_obs_tensor = torch.FloatTensor(obs).to(self.device)
            last_value      = self.network.get_value(last_obs_tensor, hidden_state).item()

        # Calcule les avantages GAE
        self.compute_gae(last_value, slot.buffer)

        # Distribution des boutons choisis pendant ce rollout (2026-08-15)
        # — diagnostic direct de "la politique a-t-elle vraiment collapsé
        # sur un seul bouton (ex: ATTACK en boucle), ou explore-t-elle
        # SHIELD/JUMP/etc. ne serait-ce qu'un peu ?" Plus interprétable
        # qu'un entropy loss agrégé (qui mélange bouton ET stick, et ne
        # dit pas LEQUEL des boutons domine). slot.buffer.button_actions
        # contient un entier (index BUTTON_NAMES) par step du rollout.
        # Depuis le 2026-12-19 : seulement les steps de décision (les
        # autres ne sont pas des choix de l'IA, voir decision_mask).
        _dec = np.asarray(slot.buffer.decision_mask, dtype=bool)
        _btn = np.asarray(slot.buffer.button_actions, dtype=np.int64)[_dec]
        button_counts = np.bincount(_btn, minlength=N_BUTTON_ACTIONS)
        # Où est le stick aux décisions (2026-12-20, diag "double saut +
        # up-B") : neutre (|x|,|y| < 0.3), haut (y > 0.5), et part des
        # SPECIAL faits stick en haut (= up-B voulu ou non).
        _stk = np.asarray(slot.buffer.stick_actions, dtype=np.float32).reshape(-1, 2)[_dec]
        if len(_stk):
            _up = _stk[:, 1] > 0.5
            _neutral = (np.abs(_stk[:, 0]) < 0.3) & (np.abs(_stk[:, 1]) < 0.3)
            _spec = _btn == BUTTON_NAMES.index("SPECIAL")
            stick_counts = np.array([_neutral.sum(), _up.sum(), _spec.sum(), (_spec & _up).sum()], dtype=np.int64)
            stick_pos_counts = np.bincount(
                stick_to_index(torch.from_numpy(_stk)).numpy(), minlength=N_STICK_POSITIONS)
        else:
            stick_counts = np.zeros(4, dtype=np.int64)
            stick_pos_counts = np.zeros(N_STICK_POSITIONS, dtype=np.int64)

        mean_reward = np.mean(episode_rewards) if episode_rewards else 0.0
        logger.info(
            f"[{slot.label}] Rollout terminé | {len(slot.buffer)} steps | "
            f"{n_episodes} stock(s) | "
            f"reward moyen : {mean_reward:.2f}"
        )

        # Stats BRUTES : agrégées (un ou plusieurs envs) par _summarize().
        return {
            "episode_rewards":  episode_rewards,
            "episode_wins":     episode_wins,
            "self_play":        bool(getattr(env, "self_play", False)),
            "n_episodes":       n_episodes,
            "n_steps":          len(slot.buffer),
            "n_decisions":      int(_dec.sum()),
            "button_counts":    button_counts,
            "stick_counts":     stick_counts,
            "stick_pos_counts": stick_pos_counts,
            "reward_breakdown": reward_breakdown_sum,
            "frames_sum":       frames_sum,
            "frames_n":         frames_n,
            "frames_skipped_steps": frames_skipped_steps,
            "duration_s":       time.time() - t_start,
            "t_policy":         t_policy,
            "t_env":            t_env,
            "t_wait":           t_wait,
            "t_ack":            t_ack,
            "ack_misses":       ack_misses,
        }

    # ------------------------------------------------------------------ #
    #  Étape 2 : Calcul des avantages (GAE)                              #
    # ------------------------------------------------------------------ #

    def compute_gae(self, last_value: float, buffer: Optional[RolloutBuffer] = None):
        """
        Calcule les avantages avec GAE (Generalized Advantage Estimation).

        L'avantage A(s, a) répond à la question :
        "Cette action était-elle meilleure ou moins bonne que la moyenne ?"

        A > 0 → action meilleure qu'attendu → augmenter sa probabilité
        A < 0 → action moins bonne qu'attendu → diminuer sa probabilité

        GAE lisse les avantages sur plusieurs frames (paramètre lambda)
        pour réduire la variance tout en gardant un biais faible.

        Args:
            last_value : V(s_T) — valeur de la dernière observation
            buffer     : buffer de l'env concerné (défaut : premier env)

        MULTI-INSTANCES (2026-12-19) : la NORMALISATION des avantages
        n'est plus faite ici mais dans update(), sur tous les buffers
        réunis (mêmes stats pour tous les envs). En mono-env le résultat
        est strictement identique à avant.
        """
        if buffer is None:
            buffer = self.buffer
        rewards   = buffer.rewards
        values    = buffer.values
        dones     = buffer.dones
        n         = len(rewards)

        advantages = np.zeros(n, dtype=np.float32)
        returns    = np.zeros(n, dtype=np.float32)

        # Calcul en remontant dans le temps (de la fin vers le début)
        # C'est la formule GAE standard du papier PPO
        gae = 0.0
        for t in reversed(range(n)):
            # Valeur de l'état suivant (0 si fin d'épisode)
            if t == n - 1:
                next_value = last_value
            else:
                next_value = values[t + 1]

            next_non_terminal = 1.0 - float(dones[t])

            # Delta de Bellman : reward + gamma * V(s+1) - V(s)
            # C'est l'erreur de prédiction du critique
            delta = (
                rewards[t]
                + self.gamma * next_value * next_non_terminal
                - values[t]
            )

            # GAE : accumule les deltas avec un facteur de décroissance
            gae = delta + self.gamma * self.gae_lambda * next_non_terminal * gae
            advantages[t] = gae

        # Returns = avantages + valeurs (target pour le critique)
        returns = advantages + np.array(values, dtype=np.float32)

        # Avantages BRUTS : normalisés dans update() (_normalize_advantages).
        buffer.advantages = advantages
        buffer.returns    = returns

    def _normalize_advantages(self, slots: List[_EnvSlot]):
        """
        Normalise les avantages (moyenne 0, écart-type 1), indispensable
        pour la stabilité de l'entraînement. Stats calculées sur les steps
        de décision seulement (les seuls qui entrent dans la loss de
        politique), sur TOUS les envs réunis.
        """
        adv_all = np.concatenate([sl.buffer.advantages for sl in slots])
        mask = np.concatenate([np.asarray(sl.buffer.decision_mask, dtype=bool) for sl in slots])
        ref = adv_all[mask] if mask.sum() > 1 else adv_all
        mean, std = ref.mean(), ref.std() + 1e-8
        for sl in slots:
            sl.buffer.advantages = (sl.buffer.advantages - mean) / std

    # ------------------------------------------------------------------ #
    #  Étape 3 : Mise à jour du réseau                                    #
    # ------------------------------------------------------------------ #

    def _ppo_loss_step(self, new_lps, values, entropy, old_lps_b, adv_b, returns_b, mask_b) -> Tuple[torch.Tensor, float, float, float]:
        """
        Un seul pas d'optimisation PPO (calcul de loss + backward + step),
        factorisé ici car IDENTIQUE dans les deux chemins de update()
        (LSTM séquence complète vs MLP minibatché) — seule la façon dont
        new_lps/values/entropy sont obtenus diffère entre les deux.
        """
        # --- Ratio PPO ---
        # exp(log_new - log_old) = new_prob / old_prob
        ratio = torch.exp(new_lps - old_lps_b)

        # --- Loss acteur avec clipping ---
        policy_loss_1 = ratio * adv_b
        policy_loss_2 = (
            torch.clamp(ratio, 1.0 - self.clip_epsilon, 1.0 + self.clip_epsilon)
            * adv_b
        )
        # Politique et entropie : steps de décision seulement (audit P0
        # n°1, 2026-12-19). Si un segment n'en contient aucun, seule la
        # loss du critique compte.
        n_dec = mask_b.sum()
        if n_dec > 0:
            # Mesures seulement (aucun effet sur l'apprentissage) : écart
            # entre ancienne et nouvelle politique, et part des décisions
            # où le clip PPO agit.
            with torch.no_grad():
                kl = ((ratio - 1.0) - (new_lps - old_lps_b)) * mask_b
                clipped = ((ratio - 1.0).abs() > self.clip_epsilon).float() * mask_b
                self._diag += np.array([kl.sum().item(), clipped.sum().item(), n_dec.item()])
            policy_loss = -(torch.min(policy_loss_1, policy_loss_2) * mask_b).sum() / n_dec
            entropy = (entropy * mask_b).sum() / n_dec
        else:
            policy_loss = torch.zeros((), device=values.device)
            entropy = torch.zeros((), device=values.device)

        # --- Loss critique ---
        value_loss = F.mse_loss(values, returns_b)

        # --- Loss total ---
        loss = (
            policy_loss
            + self.value_loss_coef * value_loss
            - self.entropy_coef   * entropy
        )

        self.optimizer.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(self.network.parameters(), self.max_grad_norm)
        self.optimizer.step()

        return loss, policy_loss.item(), value_loss.item(), entropy.item()

    def update(self) -> Dict[str, float]:
        """
        Met à jour le réseau sur les données du rollout.

        C'est ici que la magie PPO opère :
        - Ratio r(θ) = nouvelle_proba / ancienne_proba
        - On clippe r(θ) dans [1-ε, 1+ε] pour limiter les changements

        Deux chemins selon self.network.use_lstm (backlog point 12) :

          MLP (comportement historique, inchangé) : plusieurs epochs,
          chaque epoch mélange les timesteps en minibatches aléatoires —
          sans risque puisqu'un MLP n'a aucune dépendance temporelle
          entre les frames.

          LSTM : le buffer entier (= UN épisode complet, un échange de
          stock — voir smash_env.py et collect_rollout()) est passé en
          UNE SEULE séquence par epoch, jamais découpé ni mélangé. Un
          LSTM a besoin de voir les frames dans l'ordre pour que son état
          caché (sa "mémoire" entre les frames) reste cohérent — mélanger
          reviendrait à lui faire apprendre sur des transitions qui n'ont
          jamais existé dans cet ordre. network.training.batch_size est
          donc ignoré dans ce mode.

        Returns:
            Dictionnaire de métriques (losses, etc.)
        """
        self.network.train()  # Mode entraînement

        # MULTI-INSTANCES (2026-12-19) : un jeu de tensors PAR env. En
        # LSTM chaque buffer reste une séquence séparée (on ne colle
        # jamais la fin d'un env au début d'un autre) ; en MLP ils sont
        # simplement concaténés avant le mélange.
        slots = [sl for sl in (self._active_slots or [self._slots[0]]) if len(sl.buffer) > 0]
        if not slots:
            logger.warning("update() appelé sans aucune donnée collectée — ignoré.")
            return {"policy_loss": 0.0, "value_loss": 0.0, "entropy": 0.0}
        self._normalize_advantages(slots)
        self._diag = np.zeros(3)   # somme KL, décisions clippées, décisions
        # Part des retours que le critique prévoyait déjà (1 = parfait,
        # 0 = pas mieux qu'une constante).
        ret = np.concatenate([np.asarray(sl.buffer.returns) for sl in slots])
        val = np.concatenate([np.asarray(sl.buffer.values) for sl in slots])
        explained_var = float(1.0 - np.var(ret - val) / (np.var(ret) + 1e-8))

        def to_tensors(buf: RolloutBuffer):
            return {
                "obs":     torch.FloatTensor(np.array(buf.observations)).to(self.device),
                "button":  torch.LongTensor(buf.button_actions).to(self.device),
                "stick":   torch.FloatTensor(np.array(buf.stick_actions)).to(self.device),
                "old_lps": torch.FloatTensor(buf.log_probs).to(self.device),
                "adv":     torch.FloatTensor(buf.advantages).to(self.device),
                "returns": torch.FloatTensor(buf.returns).to(self.device),
                "mask":    torch.FloatTensor(np.asarray(buf.decision_mask, dtype=np.float32)).to(self.device),
            }

        per_slot = [(sl, to_tensors(sl.buffer)) for sl in slots]

        # Métriques accumulées sur tous les epochs
        total_policy_loss = 0.0
        total_value_loss  = 0.0
        total_entropy     = 0.0
        n_updates         = 0

        if self.network.use_lstm:
            # --- Chemin récurrent : BPTT TRONQUÉ (2026-08-15) ---
            #
            # BUG CORRIGÉ (2026-08-15) : avant, TOUT le buffer (jusqu'à
            # 100 000 pas) était passé comme UNE SEULE séquence pour la
            # rétropropagation — du BPTT complet sur 100k pas, largement
            # au-delà de ce qu'un LSTM peut rétropropager utilement (la
            # pratique standard va de 8 à quelques centaines de pas). Le
            # gradient s'évanouit sur une séquence aussi longue : les
            # pas de fin de rollout ne peuvent quasiment plus influencer
            # l'apprentissage des tout premiers pas. Symptôme observé et
            # confirmé par Mehdi : policy_loss quasi nul et entropie
            # QUASI IDENTIQUE (4.6305 -> 4.63050, 5e décimale) entre deux
            # checkpoints espacés de plusieurs centaines d'épisodes —
            # signe clair d'un gradient qui ne fait pratiquement rien,
            # pas juste "besoin de plus de temps".
            #
            # Fix : BPTT TRONQUÉ — le rollout est découpé en segments de
            # self.bptt_chunk_size pas. L'état caché du LSTM est transmis
            # d'un segment au suivant (garde la cohérence temporelle du
            # FORWARD pass, comme avant), mais DÉTACHÉ entre segments
            # (.detach()) — le gradient ne rétropropage que DANS un
            # segment, jamais au-delà. Chaque segment déclenche son
            # propre zero_grad/backward/step (via _ppo_loss_step),
            # exactement comme chaque minibatch le fait déjà côté MLP.
            for epoch in range(self.epochs):
                for slot, T in per_slot:
                    n = T["obs"].shape[0]
                    hidden = slot.start_hidden
                    if hidden is None:
                        hidden = self.network.initial_hidden_state(device=self.device)

                    for start in range(0, n, self.bptt_chunk_size):
                        end = min(start + self.bptt_chunk_size, n)

                        new_lps, values, entropy, hidden = self.network.evaluate_actions(
                            T["obs"][start:end], T["button"][start:end],
                            T["stick"][start:end], hidden
                        )
                        _, pl, vl, ent = self._ppo_loss_step(
                            new_lps, values, entropy,
                            T["old_lps"][start:end], T["adv"][start:end], T["returns"][start:end],
                            T["mask"][start:end],
                        )
                        total_policy_loss += pl
                        total_value_loss  += vl
                        total_entropy     += ent
                        n_updates         += 1

                        # Détache l'état caché : le FORWARD pass du segment
                        # suivant part bien de là où celui-ci s'est arrêté
                        # (cohérence temporelle préservée), mais le graphe de
                        # calcul de CE segment est libéré — aucun gradient ne
                        # remonte au-delà de bptt_chunk_size pas en arrière.
                        if hidden is not None:
                            hidden = tuple(h.detach() for h in hidden)

        else:
            # --- Chemin MLP classique (inchangé) : minibatches mélangés ---
            cat = {k: torch.cat([T[k] for _, T in per_slot]) for k in per_slot[0][1]}
            obs_t, button_actions_t, stick_actions_t = cat["obs"], cat["button"], cat["stick"]
            old_lps_t, advantages_t, returns_t, mask_t = cat["old_lps"], cat["adv"], cat["returns"], cat["mask"]
            n = obs_t.shape[0]
            for epoch in range(self.epochs):
                # Mélange aléatoire des indices pour les mini-batches
                indices = np.random.permutation(n)

                for start in range(0, n, self.batch_size):
                    end   = start + self.batch_size
                    batch = indices[start:end]

                    obs_b           = obs_t[batch]
                    button_actions_b = button_actions_t[batch]
                    stick_actions_b  = stick_actions_t[batch]
                    old_lps_b       = old_lps_t[batch]
                    adv_b           = advantages_t[batch]
                    returns_b       = returns_t[batch]
                    mask_b          = mask_t[batch]

                    new_lps, values, entropy, _ = self.network.evaluate_actions(
                        obs_b, button_actions_b, stick_actions_b
                    )
                    _, pl, vl, ent = self._ppo_loss_step(
                        new_lps, values, entropy, old_lps_b, adv_b, returns_b, mask_b
                    )
                    total_policy_loss += pl
                    total_value_loss  += vl
                    total_entropy     += ent
                    n_updates         += 1

        stats = {
            "policy_loss": total_policy_loss / n_updates,
            "value_loss":  total_value_loss  / n_updates,
            "entropy":     total_entropy     / n_updates,
            "approx_kl":     float(self._diag[0] / max(self._diag[2], 1.0)),
            "clip_fraction": float(self._diag[1] / max(self._diag[2], 1.0)),
            "explained_variance": explained_var,
        }

        logger.info(
            f"Update | "
            f"policy_loss={stats['policy_loss']:.4f} | "
            f"value_loss={stats['value_loss']:.4f} | "
            f"entropy={stats['entropy']:.4f} | "
            f"kl={stats['approx_kl']:.4f} | "
            f"clip={stats['clip_fraction']:.1%} | "
            f"critique={stats['explained_variance']:.0%}"
        )

        return stats


# Import ici pour éviter les imports circulaires
import torch.nn.functional as F
