#"""
#SmashRL - Checkpoint Manager
# /utils/checkpoint.py
#=============================
#Gère la sauvegarde et le chargement des modèles entraînés.

#C'est l'équivalent de la sérialisation en C# (BinaryFormatter, JsonSerializer...),
#mais ici on sauvegarde les poids du réseau de neurones PyTorch.
#"""

import os
import glob
import shutil
import torch
import numpy as np
from typing import Optional
from utils.logger import get_logger

logger = get_logger(__name__)


class CheckpointManager:
    """
    Gère les sauvegardes du modèle pendant l'entraînement.

    Fonctionnement :
    - Sauvegarde régulière (tous les N épisodes)
    - Garde les N derniers checkpoints, supprime les anciens
    - Sauvegarde aussi le "meilleur" modèle séparément

    Analogie C# : c'est comme un gestionnaire de fichiers JSON
    qui sauvegarde l'état complet d'une application.
    """

    def __init__(self, save_dir: str = "models/", keep_last_n: int = 10):
        """
        Args:
            save_dir    : Dossier de sauvegarde
            keep_last_n : Nombre de checkpoints à conserver
        """
        self.save_dir = save_dir
        self.keep_last_n = keep_last_n
        # Données hors stats du dernier checkpoint chargé (ex. rewards des
        # derniers stocks pour la moyenne glissante du meilleur modèle).
        self.loaded_extra: dict = {}
        os.makedirs(save_dir, exist_ok=True)
        logger.info(f"CheckpointManager initialisé → {save_dir}")

    @staticmethod
    def _ecrire(contenu: dict, filepath: str) -> None:
        """Écrit à côté puis renomme : un arrêt forcé en pleine écriture ne
        laisse pas un dernier checkpoint tronqué, illisible au lancement."""
        tmp = filepath + ".tmp"
        torch.save(contenu, tmp)
        os.replace(tmp, filepath)

    def save(self, model: torch.nn.Module, optimizer: torch.optim.Optimizer,
             episode: int, stats: dict, extra: Optional[dict] = None) -> str:
        """
        Sauvegarde l'état complet de l'entraînement.

        Args:
            model     : Le réseau de neurones PyTorch
            optimizer : L'optimiseur (contient les taux d'apprentissage adaptatifs)
            episode   : Numéro d'épisode actuel
            stats     : Dictionnaire de statistiques (reward moyen, etc.)

        Returns:
            Chemin du fichier sauvegardé
        """
        # Nom du fichier avec le numéro d'épisode (padding à 6 chiffres)
        filename = f"checkpoint_ep{episode:06d}.pt"
        filepath = os.path.join(self.save_dir, filename)

        # torch.save() sérialise l'objet Python en binaire
        self._ecrire({
            "episode":          episode,
            "model_state":      model.state_dict(),       # Poids du réseau
            "optimizer_state":  optimizer.state_dict(),   # État de l'optimiseur
            "stats":            stats,                     # Métriques
            "extra":            extra or {},               # Hors log (moyenne glissante...)
        }, filepath)

        logger.info(f"💾 Checkpoint sauvegardé : {filename} | Stats : {stats}")

        # Nettoie les anciens checkpoints
        self._cleanup_old_checkpoints()

        return filepath

    def save_best(self, model: torch.nn.Module, optimizer: torch.optim.Optimizer,
                  episode: int, stats: dict, extra: Optional[dict] = None) -> str:
        """Sauvegarde le meilleur modèle (écrase le précédent best).
        extra["best_rolling_mean"] = score qui a fait de lui le meilleur,
        relu par best_score() au prochain lancement."""
        filepath = os.path.join(self.save_dir, "best_model.pt")
        self._ecrire({
            "episode":          episode,
            "model_state":      model.state_dict(),
            "optimizer_state":  optimizer.state_dict(),
            "stats":            stats,
            "extra":            extra or {},
        }, filepath)
        logger.info(f"🏆 Meilleur modèle sauvegardé ! Épisode {episode} | Stats : {stats}")
        return filepath

    def best_score(self, cpu_level=None) -> float:
        """
        Score (moyenne glissante) du best_model.pt existant, -inf s'il n'y
        en a pas.

        BUG CORRIGÉ (2026-12-21, run de Mehdi, épisode 4507) : train.py
        repartait de best = -inf à CHAQUE lancement, donc le 1er rollout
        après un redémarrage écrasait toujours best_model.pt (ici un
        rollout de 4 stocks à -11,38 alors que la moyenne tournait vers
        +13). Le score du meilleur est maintenant stocké dans le fichier
        et relu ici.

        Un best_model.pt d'avant ce correctif (sans "best_rolling_mean")
        a été jugé sur UN seul rollout : score pas comparable. Il est
        mis de côté une fois (best_model_avant_moyenne_glissante.pt,
        jamais écrasé) et on repart de -inf pour la nouvelle mesure.

        CURRICULUM CPU (2026-12-21) : un score obtenu contre un autre
        niveau de CPU n'est pas comparable (contre un CPU 3, la moyenne
        bat facilement celle d'un CPU 8, et inversement). Si cpu_level
        est donné et diffère de extra["cpu_level"] du best_model.pt (absent
        = meilleur modèle d'avant le curriculum), ce fichier est copié une
        fois dans best_model_cpu<N>.pt (ou best_model_avant_curriculum.pt)
        et le meilleur score repart de -inf pour le nouveau niveau.
        """
        filepath = os.path.join(self.save_dir, "best_model.pt")
        if not os.path.exists(filepath):
            return float("-inf")
        try:
            ckpt = torch.load(filepath, map_location="cpu", weights_only=False)
        except Exception as e:
            logger.warning(f"best_model.pt illisible ({e}) : meilleur score repart de -inf.")
            return float("-inf")
        extra = ckpt.get("extra") or {}
        score = extra.get("best_rolling_mean")
        best_level = extra.get("cpu_level")
        if score is not None and cpu_level is not None and best_level != cpu_level:
            name = (f"best_model_cpu{best_level}.pt" if best_level is not None
                    else "best_model_avant_curriculum.pt")
            backup = os.path.join(self.save_dir, name)
            if not os.path.exists(backup):
                shutil.copy2(filepath, backup)
            logger.info(f"🏆 best_model.pt jugé contre un autre niveau de CPU "
                        f"({best_level if best_level is not None else 'inconnu'} -> {cpu_level}) : "
                        f"copié dans {name}, meilleur score repart de zéro pour le CPU {cpu_level}.")
            return float("-inf")
        if score is not None:
            logger.info(f"🏆 Meilleur modèle actuel : épisode {ckpt.get('episode', '?')} | "
                        f"moyenne glissante {score:+.2f}")
            return float(score)
        backup = os.path.join(self.save_dir, "best_model_avant_moyenne_glissante.pt")
        if not os.path.exists(backup):
            shutil.copy2(filepath, backup)
            logger.info(f"🏆 Ancien best_model.pt (jugé sur un seul rollout) copié dans "
                        f"{os.path.basename(backup)} ; nouveau meilleur basé sur la moyenne glissante.")
        return float("-inf")

    def load(self, model: torch.nn.Module, optimizer: Optional[torch.optim.Optimizer] = None,
             filepath: Optional[str] = None) -> int:
        """
        Charge un checkpoint. Retourne le numéro d'épisode.

        Args:
            model     : Le réseau à charger (modifié en place)
            optimizer : L'optimiseur à restaurer (optionnel)
            filepath  : Chemin spécifique, ou None pour charger le dernier

        Returns:
            Numéro d'épisode du checkpoint chargé (0 si aucun)
        """
        if filepath is None:
            filepath = self._get_latest_checkpoint()

        if filepath is None:
            logger.info("Aucun checkpoint trouvé, démarrage depuis zéro.")
            return 0

        logger.info(f"📂 Chargement du checkpoint : {filepath}")
        # BUG CORRIGÉ (2026-08-15) : PyTorch 2.6 a changé le défaut de
        # weights_only de False à True, ce qui bloque le chargement de
        # nos checkpoints (ils contiennent des objets numpy — état RNG,
        # stats d'entraînement — pas juste des tenseurs bruts, donc hors
        # de l'allowlist par défaut sous weights_only=True). Explicite
        # ici à False : sûr dans notre cas, ces fichiers sont générés
        # localement par notre propre entraînement, pas téléchargés
        # d'une source externe non fiable — le risque que weights_only
        # protège contre (exécution de code arbitraire depuis un
        # checkpoint malveillant) ne s'applique pas ici.
        # map_location permet de charger un modèle GPU sur CPU si nécessaire
        checkpoint = torch.load(filepath, map_location="cpu", weights_only=False)

        grafted = False
        # Stick discret (2026-12-20) : ancien checkpoint à stick gaussien
        # -> on garde tout sauf la tête du stick (repart neuve).
        from ai.network import migrate_stick_head
        checkpoint["model_state"], stick_migrated = migrate_stick_head(model, checkpoint["model_state"])
        if stick_migrated:
            grafted = True
            logger.info("🕹  Ancien checkpoint à stick gaussien : tête du stick "
                        "réinitialisée (stick discret), reste du réseau conservé.")
        try:
            model.load_state_dict(checkpoint["model_state"])
        except RuntimeError as e:
            # Cas le plus fréquent sur ce projet : OBS_SIZE (ou l'archi
            # réseau — ex. bascule MLP<->LSTM) a changé depuis que ce
            # checkpoint a été sauvegardé. PyTorch le signale déjà très
            # clairement dans le message d'erreur ("size mismatch for
            # shared.0.weight: ... from checkpoint ... in current model"),
            # mais le laisser remonter tel quel plante tout main.py avec
            # un stack trace opaque plutôt qu'une explication actionnable.
            # Ici on préfère démarrer proprement à zéro (comme si aucun
            # checkpoint n'existait) plutôt que de crasher — l'ancien
            # checkpoint reste intact sur disque, rien n'est perdu, juste
            # ignoré pour cette session.
            # GREFFE (2026-12-20, protocole v12 / hitbox) : si la SEULE
            # différence est que des entrées ont été AJOUTÉES EN FIN du
            # vecteur d'obs, on recopie les anciens poids et on met les
            # nouvelles colonnes à zéro -> au départ le réseau se comporte
            # EXACTEMENT comme l'ancien (les nouvelles entrées n'ont aucun
            # effet), puis il apprend à s'en servir.
            if "size mismatch" in str(e) and self._try_graft(model, checkpoint["model_state"]):
                grafted = True
            elif "size mismatch" in str(e):
                logger.error(
                    f"❌ Checkpoint incompatible avec l'architecture actuelle "
                    f"du réseau (obs_size ou structure du modèle a changé "
                    f"depuis la sauvegarde de '{filepath}').\n"
                    f"   Détail PyTorch : {e}\n"
                    f"   → Vide models/*.pt pour repartir de zéro avec la "
                    f"nouvelle architecture, ou restaure l'ancien code si "
                    f"tu voulais reprendre CE checkpoint précis."
                )
                logger.info("Démarrage depuis zéro (checkpoint incompatible ignoré).")
                return 0
            else:
                raise  # Autre RuntimeError (fichier corrompu, etc.) — pas notre cas connu, on ne masque pas

        if grafted:
            # Moments Adam de forme différente pour la 1re couche : on
            # repart d'un optimiseur neuf (les POIDS, eux, sont conservés).
            logger.info("   Optimiseur non restauré (greffe) — poids conservés, Adam réinitialisé.")
        elif optimizer is not None and "optimizer_state" in checkpoint:
            optimizer.load_state_dict(checkpoint["optimizer_state"])

        episode = checkpoint.get("episode", 0)
        stats   = checkpoint.get("stats", {})
        self.loaded_extra = checkpoint.get("extra", {}) or {}
        logger.info(f"✅ Checkpoint chargé ! Reprise à l'épisode {episode} | Stats : {stats}")
        return episode

    @staticmethod
    def _try_graft(model: torch.nn.Module, old_state: dict) -> bool:
        """
        Greffe un ancien state_dict dans `model` quand seules des colonnes
        d'entrée ont été ajoutées EN FIN (tenseur 2D, même nombre de
        lignes, plus de colonnes). Tout autre écart -> False, rien n'est
        modifié. Les nouvelles colonnes sont mises à ZÉRO (et non
        aléatoires) pour que le comportement initial soit identique.
        """
        cur = model.state_dict()
        if set(cur.keys()) != set(old_state.keys()):
            return False
        new_state = {}
        grafted_keys = []
        for k, v in cur.items():
            old = old_state[k]
            if old.shape == v.shape:
                new_state[k] = old
            elif (old.dim() == 2 and v.dim() == 2 and old.shape[0] == v.shape[0]
                  and old.shape[1] < v.shape[1]):
                w = torch.zeros_like(v)
                w[:, :old.shape[1]] = old
                new_state[k] = w
                grafted_keys.append(f"{k} {tuple(old.shape)} -> {tuple(v.shape)}")
            else:
                return False
        if not grafted_keys:
            return False
        model.load_state_dict(new_state)
        logger.info(
            "🧬 Checkpoint GREFFÉ (nouvelles entrées d'obs ajoutées en fin, "
            "colonnes à zéro) : " + ", ".join(grafted_keys)
        )
        return True

    def _get_latest_checkpoint(self) -> Optional[str]:
        """Trouve le checkpoint le plus récent dans le dossier."""
        pattern = os.path.join(self.save_dir, "checkpoint_ep*.pt")
        checkpoints = sorted(glob.glob(pattern))  # Tri alphabétique = tri chronologique grâce au padding
        return checkpoints[-1] if checkpoints else None

    def _cleanup_old_checkpoints(self):
        """Supprime les anciens checkpoints pour économiser de l'espace disque."""
        pattern = os.path.join(self.save_dir, "checkpoint_ep*.pt")
        checkpoints = sorted(glob.glob(pattern))

        # Garde les N derniers, supprime le reste
        to_delete = checkpoints[:-self.keep_last_n]
        for path in to_delete:
            os.remove(path)
            logger.debug(f"🗑️ Ancien checkpoint supprimé : {os.path.basename(path)}")