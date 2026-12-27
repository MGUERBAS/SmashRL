"""
SmashRL - Train
===============
Point d'entrée de l'entraînement. Assemble tous les modules ensemble.

C'est ici que tout se connecte :
  SmashEnv → PPOTrainer → SmashNetwork → CheckpointManager → Logger

Analogie C# : c'est le Program.cs — le main() qui orchestre tout.
"""

import os
import sys
import time
from collections import deque
import yaml
import torch
import numpy as np
from pathlib import Path

# Ajoute la racine du projet au path pour les imports locaux
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from env.smash_env        import SmashEnv
from ai.network           import build_network
from ai.ppo               import PPOTrainer
from utils.logger         import get_logger
from utils.checkpoint     import CheckpointManager
from utils                import arret

logger = get_logger(__name__)


def load_config(path: str = "config/default.yaml") -> dict:
    """
    Charge la configuration depuis le fichier YAML.

    Analogie C# : comme lire un appsettings.json avec IConfiguration.

    Args:
        path : Chemin vers le fichier de config

    Returns:
        Dictionnaire de configuration
    """
    with open(path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    logger.info(f"Configuration chargée depuis {path}")
    return config


def train(config_path: str = "config/default.yaml"):
    """
    Boucle d'entraînement principale.

    Cycle :
        Pour chaque rollout :
            1. Joue rollout_steps frames dans Ryujinx
            2. Calcule les avantages GAE
            3. Met à jour le réseau PPO
            4. Sauvegarde si nécessaire
            5. Log les métriques

    Args:
        config_path : Chemin vers la config YAML
    """

    # ------------------------------------------------------------------ #
    #  Initialisation                                                      #
    # ------------------------------------------------------------------ #

    config = load_config(config_path)

    train_cfg      = config.get("training",   {})
    checkpoint_cfg = config.get("checkpoint", {})
    log_cfg        = config.get("logging",    {})

    max_episodes     = train_cfg.get("max_episodes",    100_000)
    save_frequency   = checkpoint_cfg.get("save_frequency", 500)
    log_frequency    = log_cfg.get("log_frequency",     10)

    # TensorBoard (optionnel)
    writer = None
    if log_cfg.get("tensorboard", True):
        try:
            from torch.utils.tensorboard import SummaryWriter
            writer = SummaryWriter(log_dir=log_cfg.get("log_dir", "logs/"))
            logger.info("TensorBoard activé")
        except ImportError:
            logger.warning("TensorBoard non disponible, logs désactivés")

    # ------------------------------------------------------------------ #
    #  Construction des composants                                         #
    # ------------------------------------------------------------------ #

    logger.info("Construction du réseau de neurones...")
    network = build_network(config)

    logger.info("Construction du trainer PPO...")
    trainer = PPOTrainer(network, config)

    logger.info("Construction du gestionnaire de checkpoints...")
    checkpoint_manager = CheckpointManager(
        save_dir=checkpoint_cfg.get("save_dir", "models/"),
        keep_last_n=checkpoint_cfg.get("keep_last_n", 10),
    )

    # Charge un checkpoint existant si disponible
    start_episode = checkpoint_manager.load(network, trainer.optimizer)

    # MULTI-INSTANCES (2026-12-19) : emulator.instances = nombre de
    # Ryujinx entraînés en parallèle (1 = comportement historique).
    # L'env i pilote le Ryujinx lancé avec SMASHRL_INSTANCE=i (lancé par
    # le launcher, ou adopté s'il est déjà ouvert avec cette variable).
    n_instances = max(1, int(config.get("emulator", {}).get("instances", 1)))
    logger.info(f"Construction de {n_instances} environnement(s) Smash...")
    envs = [SmashEnv(config, instance_id=i) for i in range(n_instances)]
    # Déclin des bonus "savoir" (combos + Smashtuces) basé sur le
    # compteur d'épisodes, persisté dans les checkpoints.
    for env in envs:
        env.set_knowledge_progress(start_episode)

    # SELF-PLAY (2026-12-20) : P2 joué par l'IA sur les instances listées
    # dans self_play.instances (défaut [1] ; l'instance 0 reste contre le
    # CPU). Pool de snapshots dans models/pool/ (pool_size gardés), un
    # ajout tous les self_play.update_frequency épisodes (= stocks).
    # Adversaire = version actuelle avec proba latest_prob, sinon un
    # snapshot tiré au hasard ; changé tous les swap_every_stocks stocks
    # et à chaque nouveau match. Voir env/self_play.py.
    sp_cfg = config.get("self_play", {}) or {}
    sp_envs = [e for e in envs if getattr(e, "self_play", False)]
    opponent_pool = None
    snapshot_every = max(1, int(sp_cfg.get("update_frequency", 100)))
    if sp_envs:
        from env.self_play import OpponentPool, OpponentAgent
        opponent_pool = OpponentPool(
            pool_dir=sp_cfg.get("pool_dir", os.path.join(checkpoint_cfg.get("save_dir", "models/"), "pool")),
            pool_size=sp_cfg.get("pool_size", 10),
            latest_prob=sp_cfg.get("latest_prob", 0.5),
        )
        if not opponent_pool.snapshots():
            opponent_pool.add(network, start_episode)
        for env in sp_envs:
            env.attach_opponent(OpponentAgent(
                network, opponent_pool, config,
                swap_every_stocks=sp_cfg.get("swap_every_stocks", 5),
            ))
        logger.info(f"🤖 Self-play sur instance(s) {[e.instance_id for e in sp_envs]} | "
                    f"pool {opponent_pool.pool_dir} | snapshot tous les {snapshot_every} épisodes")
    last_snapshot_bucket = start_episode // snapshot_every

    # ------------------------------------------------------------------ #
    #  Boucle d'entraînement                                              #
    # ------------------------------------------------------------------ #

    logger.info("=" * 60)
    logger.info("DÉMARRAGE DE L'ENTRAÎNEMENT")
    logger.info(f"  Episodes : {start_episode} → {max_episodes}")
    logger.info(f"  Device   : {trainer.device}")
    logger.info(f"  Ryujinx  : {n_instances} instance(s) en parallèle")
    logger.info(f"  Réseau   : {network.count_parameters():,} paramètres")
    logger.info("=" * 60)

    # MEILLEUR MODÈLE (2026-12-21) : jugé sur la moyenne glissante des
    # best_window derniers stocks joués contre le CPU (self-play exclu),
    # plus sur un seul rollout (3-4 stocks, beaucoup trop bruité). Le
    # score du meilleur est relu dans best_model.pt (avant : -inf à
    # chaque lancement -> écrasé par le 1er rollout venu), et la fenêtre
    # est reprise du dernier checkpoint pour ne pas repartir à vide.
    best_window      = max(1, int(checkpoint_cfg.get("best_window", 100)))
    best_min_eps     = max(1, min(int(checkpoint_cfg.get("best_min_episodes", best_window)), best_window))
    recent_rewards   = deque(
        [float(x) for x in checkpoint_manager.loaded_extra.get("recent_eval_rewards", [])][-best_window:],
        maxlen=best_window,
    )
    # CURRICULUM CPU (2026-12-21) : le niveau du CPU se règle à la main
    # dans le menu du jeu (instance 0) ; curriculum.cpu_level dit à
    # l'entraînement lequel est en place. On suit le taux de stocks
    # gagnés contre le CPU (self-play exclu) sur une fenêtre glissante
    # et on dit dans le log quand monter d'un niveau. Changer de niveau
    # remet la fenêtre, la moyenne du meilleur modèle et son score à
    # zéro (scores pas comparables d'un niveau à l'autre).
    cur_cfg        = config.get("curriculum", {}) or {}
    cpu_level      = cur_cfg.get("cpu_level")
    cpu_level      = int(cpu_level) if cpu_level is not None else None
    cur_window     = max(1, int(cur_cfg.get("window", 100)))
    cur_min        = max(1, min(int(cur_cfg.get("min_stocks", 50)), cur_window))
    cur_rate       = float(cur_cfg.get("promote_win_rate", 0.60))
    cur_max_level  = int(cur_cfg.get("max_level", 9))
    has_cpu_env    = any(not getattr(e, "self_play", False) for e in envs)
    loaded_extra   = checkpoint_manager.loaded_extra
    cpu_wins       = deque(maxlen=cur_window)
    if cpu_level is not None:
        prev_level = loaded_extra.get("cpu_level")
        if prev_level == cpu_level:
            cpu_wins.extend(int(x) for x in loaded_extra.get("cpu_wins", [])[-cur_window:])
        else:
            if recent_rewards:
                logger.info(f"Niveau du CPU changé ({prev_level if prev_level is not None else 'inconnu'}"
                            f" -> {cpu_level}) : moyenne glissante du meilleur modèle remise à zéro.")
            recent_rewards.clear()
        logger.info(f"Curriculum CPU : niveau {cpu_level} | monter d'un niveau dès "
                    f"{cur_rate:.0%} de stocks gagnés sur {cur_window} stocks contre le CPU "
                    f"(dès {cur_min}) | fenêtre reprise : {len(cpu_wins)} stock(s)")

    best_mean_reward = checkpoint_manager.best_score(cpu_level=cpu_level)
    logger.info(f"Meilleur modèle : moyenne glissante sur {best_window} stocks contre le CPU "
                f"(dès {best_min_eps}) | fenêtre reprise : {len(recent_rewards)} stock(s)")

    def _extra() -> dict:
        extra = {"recent_eval_rewards": list(recent_rewards)}
        if cpu_level is not None:
            extra["cpu_level"] = cpu_level
            extra["cpu_wins"] = list(cpu_wins)
        return extra

    episode          = start_episode
    rollout_count    = 0
    training_start   = time.time()
    total_steps      = 0

    # Bouton « Arrêter » de FSmashRL (2026-12-21) : à partir d'ici, il
    # passe par l'except KeyboardInterrupt ci-dessous (voir utils/arret.py).
    arret.activer()
    try:
        while episode < max_episodes:
            arret.verifier()

            rollout_start = time.time()

            # --- Étape 1 & 2 : Collecte + GAE ---
            rollout_stats = trainer.collect_rollouts(envs)
            episode      += rollout_stats["n_episodes"]
            for env in envs:
                env.set_knowledge_progress(episode)
            total_steps  += rollout_stats["rollout_steps"]
            rollout_count += 1

            # --- Étape 3 : Mise à jour PPO ---
            # Le jeu continue pendant update() : manettes relâchées pour
            # que l'IA ne reste pas bloquée sur son dernier input (2026-12-21).
            for env in envs:
                env.release_inputs()
            _t_upd = time.time()
            update_stats = trainer.update()
            update_stats["update_time_s"] = time.time() - _t_upd

            # --- Self-play : nouveau snapshot dans le pool ---
            if opponent_pool is not None and episode // snapshot_every > last_snapshot_bucket:
                last_snapshot_bucket = episode // snapshot_every
                opponent_pool.add(network, episode)

            rollout_time = time.time() - rollout_start

            # --- Métriques combinées ---
            # Listes brutes retirées des stats (elles finiraient dans les
            # logs de chaque sauvegarde).
            rollout_stats.pop("episode_rewards", None)
            recent_rewards.extend(rollout_stats.pop("eval_episode_rewards", []))
            cpu_wins.extend(rollout_stats.pop("cpu_episode_wins", []))
            rolling_mean = float(np.mean(recent_rewards)) if recent_rewards else 0.0
            stats = {**rollout_stats, **update_stats, "rollout_time": rollout_time,
                     "rolling_mean_reward": rolling_mean, "rolling_n": len(recent_rewards)}

            # --- Logging ---
            if rollout_count % log_frequency == 0:
                elapsed = time.time() - training_start
                # Steps RÉELLEMENT collectés (tous envs confondus) :
                # l'ancien calcul supposait rollout_steps pleins à chaque
                # rollout et un seul env.
                fps     = total_steps / elapsed

                logger.info(
                    f"[Episode {episode:6d}] "
                    f"reward={stats['mean_reward']:+.2f} "
                    f"(moy. {len(recent_rewards)} stocks={rolling_mean:+.2f}) | "
                    f"policy_loss={stats['policy_loss']:.4f} | "
                    f"value_loss={stats['value_loss']:.4f} | "
                    f"entropy={stats['entropy']:.4f} | "
                    f"fps={fps:.0f}"
                )
                # Distribution des boutons (2026-08-15) — voir
                # ppo.py::collect_rollout pour le calcul. Affichée à part
                # de la ligne principale (déjà chargée) pour rester
                # lisible en continu dans la console.
                logger.info(
                    f"   vitesse : {stats['game_fps']:.0f} frames de jeu/s par instance | "
                    f"{stats['frames_per_step']:.2f} frames/step | "
                    f"{stats['skipped_step_rate']:.0%} des steps ont raté des frames"
                )
                logger.info(
                    f"   temps/step : réseau={stats.get('ms_policy', 0.0):.1f} ms | "
                    f"calcul env={stats.get('ms_env_compute', 0.0):.1f} ms | "
                    f"attente jeu={stats.get('ms_wait', 0.0):.1f} ms "
                    f"(dont manette {stats.get('ms_ack', 0.0):.1f} ms, "
                    f"{stats.get('ack_misses', 0)} accusés manqués) | "
                    f"update PPO={update_stats.get('update_time_s', 0.0):.1f} s"
                )
                bf = stats["button_freq"]
                logger.info(
                    "   boutons : "
                    + " | ".join(f"{name}={freq:.1%}" for name, freq in bf.items())
                )
                # Stick aux décisions (2026-12-20, stick discret) : variété
                # (entropie des 17 positions / ln 17), part au neutre, en
                # haut, et part des SPECIAL faits stick en haut (= up-B).
                logger.info(
                    f"   stick   : variété={stats.get('stick_variety', 0.0):.0%} | "
                    f"neutre={stats.get('stick_neutral', 0.0):.1%} | "
                    f"haut={stats.get('stick_up', 0.0):.1%} | "
                    f"SPECIAL en haut (up-B)={stats.get('special_up', 0.0):.1%}"
                )
                # Décomposition du reward (2026-08-15, diagnostic) —
                # somme cumulée sur tout le rollout (pas une moyenne par
                # épisode) pour rester lisible même sur des rollouts à
                # plusieurs milliers de steps.
                rb = stats["reward_breakdown"]
                logger.info(
                    "   reward  : "
                    + " | ".join(f"{name}={val:+.1f}" for name, val in rb.items())
                )
                # Curriculum CPU (2026-12-21) : taux de stocks gagnés contre
                # le CPU sur la fenêtre glissante, et conseil de montée.
                if cpu_level is not None and has_cpu_env:
                    n_cpu = len(cpu_wins)
                    win_rate = sum(cpu_wins) / n_cpu if n_cpu else 0.0
                    logger.info(
                        f"   CPU     : niveau {cpu_level} | {sum(cpu_wins)}/{n_cpu} stocks gagnés "
                        f"({win_rate:.0%}) sur les {cur_window} derniers | objectif {cur_rate:.0%}"
                        + ("" if n_cpu >= cur_min else f" (avis dès {cur_min} stocks)")
                    )
                    if n_cpu >= cur_min and win_rate >= cur_rate:
                        if cpu_level < cur_max_level:
                            logger.warning(
                                f"⬆️  MONTE LE CPU D'UN NIVEAU : {win_rate:.0%} de stocks gagnés contre "
                                f"le CPU {cpu_level}. Règle le CPU au niveau {cpu_level + 1} sur "
                                f"l'instance 0, puis mets curriculum.cpu_level: {cpu_level + 1} "
                                f"dans config/default.yaml et relance l'entraînement."
                            )
                        else:
                            logger.warning(
                                f"🏁 {win_rate:.0%} de stocks gagnés contre le CPU {cpu_level} "
                                f"(niveau max) : le CPU ne suffit plus, le self-play prend le relais."
                            )
                    if writer:
                        writer.add_scalar("curriculum/cpu_win_rate", win_rate, episode)
                        writer.add_scalar("curriculum/cpu_level", cpu_level, episode)

                if writer:
                    writer.add_scalar("reward/mean",      stats["mean_reward"],  episode)
                    writer.add_scalar("reward/rolling_mean", rolling_mean,       episode)
                    writer.add_scalar("loss/policy",      stats["policy_loss"],  episode)
                    writer.add_scalar("loss/value",       stats["value_loss"],   episode)
                    writer.add_scalar("loss/entropy",     stats["entropy"],      episode)
                    for name in ("approx_kl", "clip_fraction", "explained_variance"):
                        if name in stats:
                            writer.add_scalar(f"ppo/{name}", stats[name], episode)
                    writer.add_scalar("stick/variety", stats.get("stick_variety", 0.0), episode)
                    writer.add_scalar("stick/neutral", stats.get("stick_neutral", 0.0), episode)
                    writer.add_scalar("stick/up",      stats.get("stick_up", 0.0),      episode)
                    writer.add_scalar("stick/special_up", stats.get("special_up", 0.0), episode)
                    writer.add_scalar("perf/fps",         fps,                   episode)
                    writer.add_scalar("perf/rollout_time",stats["rollout_time"], episode)
                    writer.add_scalar("perf/game_fps",    stats["game_fps"],     episode)
                    writer.add_scalar("perf/frames_per_step", stats["frames_per_step"], episode)
                    writer.add_scalar("perf/ms_policy", stats.get("ms_policy", 0.0), episode)
                    writer.add_scalar("perf/ms_env_compute", stats.get("ms_env_compute", 0.0), episode)
                    writer.add_scalar("perf/ms_wait", stats.get("ms_wait", 0.0), episode)
                    for name, freq in bf.items():
                        writer.add_scalar(f"actions/{name}", freq, episode)
                    for name, val in rb.items():
                        writer.add_scalar(f"reward_breakdown/{name}", val, episode)

            # --- Sauvegarde périodique ---
            if episode % save_frequency < rollout_stats["n_episodes"]:
                checkpoint_manager.save(
                    model=network,
                    optimizer=trainer.optimizer,
                    episode=episode,
                    stats=stats,
                    extra=_extra(),
                )

            # --- Sauvegarde du meilleur modèle ---
            # Seulement si de nouveaux stocks CPU sont arrivés, la fenêtre
            # est assez remplie, et la moyenne bat VRAIMENT l'ancien score.
            if (rollout_stats["n_episodes"] > 0 and len(recent_rewards) >= best_min_eps
                    and rolling_mean > best_mean_reward):
                best_mean_reward = rolling_mean
                checkpoint_manager.save_best(
                    model=network,
                    optimizer=trainer.optimizer,
                    episode=episode,
                    stats=stats,
                    extra={**_extra(), "best_rolling_mean": rolling_mean},
                )

    except KeyboardInterrupt:
        # Ctrl+C ou bouton « Arrêter » de FSmashRL — sauvegarde avant de quitter
        logger.info("Entraînement interrompu par l'utilisateur — sauvegarde...")
        checkpoint_manager.save(
            model=network,
            optimizer=trainer.optimizer,
            episode=episode,
            stats={"interrupted": True},
            extra=_extra(),
        )

    except Exception as e:
        # 2026-12-19 : Ryujinx a planté pendant un run de nuit -> exception
        # dans reset(), et rien n'était sauvegardé depuis le dernier
        # checkpoint périodique. On sauvegarde puis on laisse remonter
        # l'erreur (message et traceback inchangés).
        logger.error(f"Erreur pendant l'entraînement : {e} — sauvegarde d'urgence.")
        try:
            checkpoint_manager.save(
                model=network,
                optimizer=trainer.optimizer,
                episode=episode,
                stats={"crashed": True, "error": str(e)[:200]},
                extra=_extra(),
            )
        except Exception as save_err:
            logger.error(f"Sauvegarde d'urgence impossible : {save_err}")
        raise

    finally:
        # Toujours fermer l'environnement proprement
        logger.info("Fermeture de l'environnement...")
        for env in envs:
            try:
                env.close()
            except Exception as close_err:
                logger.error(f"Fermeture de l'env {env.instance_id} impossible : {close_err}")
        if writer:
            writer.close()
        arret.desactiver()

    total_time = time.time() - training_start
    logger.info("=" * 60)
    logger.info(f"Entraînement terminé en {total_time/3600:.1f}h")
    logger.info(f"Meilleur reward moyen (glissant sur {best_window} stocks) : {best_mean_reward:.2f}")
    logger.info("=" * 60)


# ------------------------------------------------------------------ #
#  Point d'entrée                                                     #
# ------------------------------------------------------------------ #

if __name__ == "__main__":
    # Lance l'entraînement avec la config par défaut
    # Pour utiliser une config différente :
    #   python ai/train.py --config config/my_config.yaml
    import argparse

    parser = argparse.ArgumentParser(description="SmashRL - Entraînement PPO")
    parser.add_argument(
        "--config",
        type=str,
        default="config/default.yaml",
        help="Chemin vers le fichier de configuration YAML"
    )
    args = parser.parse_args()

    train(config_path=args.config)
