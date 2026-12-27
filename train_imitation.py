"""
SmashRL - Entraînement par imitation (behavior cloning)
===========================================================
Pré-entraîne SmashNetwork sur les parties humaines enregistrées
(record_human_play.py, et plus tard la version ControlModule pour les
replays existants) — but : donner à l'entraînement RL un point de
départ compétent plutôt que des poids aléatoires (2026-08-15, décision
suite à la discussion sur le temps d'entraînement nécessaire).

FORMAT D'ENTRÉE : n'importe quel(s) fichier(s) .npz contenant les
tableaux "obs" (N, OBS_SIZE), "button" (N,), "stick" (N, 2) — peu
importe qu'ils viennent du clavier ou d'un replay rejoué, TOUT ce qui
respecte ce format est utilisable (voir discussion "faire les deux",
2026-08-15).

MÉTHODE :
    - button : classification (cross-entropy) sur button_logits vs le
      bouton réellement choisi par Mehdi.
    - stick : classification (cross-entropy) sur les 17 positions du
      stick discret (2026-12-20, ai/network.py STICK_POSITIONS) vs la
      position la plus proche du stick réellement utilisé.
    - BPTT TRONQUÉ (mode LSTM) : même technique que la correction du
      2026-08-15 dans ppo.py — chaque fichier .npz est traité comme sa
      PROPRE séquence (état caché repart de zéro à chaque fichier,
      simplification acceptable pour un pré-entraînement, pas une
      garantie de continuité temporelle parfaite entre fichiers issus
      de sessions d'enregistrement différentes), découpée en segments
      de bptt_chunk_size pour la rétropropagation.
    - Split train/val PAR FICHIER (pas par frame) — des frames voisines
      dans le temps se ressemblent énormément, un split par frame
      donnerait un score de validation trompeusement optimiste.

SORTIE : un checkpoint standard (même format que checkpoint.py),
directement chargeable par mode_train pour continuer en RL classique
à partir de ce point de départ au lieu de poids aléatoires.

Utilisation :
    py -3.13 tools/train_imitation.py --data data/ --epochs 20
    py -3.13 tools/train_imitation.py --data data/ --epochs 20 --config config/default.yaml
"""

import argparse
import sys
from pathlib import Path
from typing import List, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ai.network import build_network, OBS_SIZE, stick_to_index
from ai.character_knowledge import OBS_SIZE_V11, OBS_SIZE_V16, OBS_SIZE_V19
from emulator.input_sender import BUTTON
from utils.checkpoint import CheckpointManager
from utils.logger import get_logger

logger = get_logger(__name__)


def load_dataset(data_dir: Path, legacy: bool = False,
                 legacy_shield_is_grab: bool = False) -> List[Tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """
    legacy (2026-12-20) : accepte aussi les enregistrements à obs 397
    (OBS_SIZE_V11, avant hitbox/hurtbox/projectiles). Les features
    ajoutées depuis l'ont toutes été EN FIN de vecteur : on complète
    avec des zéros (une entrée à zéro ne modifie pas ses poids, donc ces
    colonnes restent telles quelles). legacy_shield_is_grab : dans ces
    vieux fichiers, l'étiquette SHIELD venait de la touche R = saisie en
    jeu (bug corrigé le 2026-12-19) -> réétiquetée GRAB.

    Charge tous les .npz d'un dossier — chaque fichier reste une
    séquence SÉPARÉE (voir docstring du module, simplification du BPTT
    tronqué par fichier). Retourne une liste de (obs, button, stick).
    """
    files = sorted(data_dir.glob("*.npz"))
    if not files:
        logger.error(f"Aucun fichier .npz trouvé dans {data_dir.resolve()}")
        sys.exit(1)

    sequences = []
    total_frames = 0
    for f in files:
        with np.load(f) as data:
            obs, button, stick = data["obs"], data["button"], data["stick"]
        if legacy and obs.shape[1] == OBS_SIZE_V11 < OBS_SIZE:
            obs = np.concatenate(
                [obs, np.zeros((len(obs), OBS_SIZE - OBS_SIZE_V11), dtype=obs.dtype)], axis=1)
            if legacy_shield_is_grab:
                button = np.where(button == BUTTON["SHIELD"], BUTTON["GRAB"], button)
            logger.info(f"{f.name} : ancien format (obs {OBS_SIZE_V11}) complété à {OBS_SIZE}.")
        if obs.shape[1] == OBS_SIZE_V16 < OBS_SIZE:
            # 2026-12-21 : enregistrements d'avant la frame data live (obs 515).
            # Les 12 features v19 sont en FIN de vecteur -> complétées à zéro,
            # comme la greffe de checkpoint. Pas de réétiquetage (format récent).
            obs = np.concatenate(
                [obs, np.zeros((len(obs), OBS_SIZE - OBS_SIZE_V16), dtype=obs.dtype)], axis=1)
            logger.info(f"{f.name} : obs {OBS_SIZE_V16} (avant frame data v19) complétée à {OBS_SIZE}.")
        if obs.shape[1] == OBS_SIZE_V19 < OBS_SIZE:
            # 2026-12-25 : enregistrements d'avant la fiche du coup en cours.
            obs = np.concatenate(
                [obs, np.zeros((len(obs), OBS_SIZE - OBS_SIZE_V19), dtype=obs.dtype)], axis=1)
            logger.info(f"{f.name} : obs {OBS_SIZE_V19} (avant fiche du coup) complétée à {OBS_SIZE}.")
        if obs.shape[1] != OBS_SIZE:
            logger.warning(
                f"{f.name} : obs de taille {obs.shape[1]}, attendu {OBS_SIZE} "
                f"(OBS_SIZE a changé depuis cet enregistrement ?) — fichier ignoré."
            )
            continue
        sequences.append((obs, button, stick))
        total_frames += len(obs)

    logger.info(f"{len(sequences)} fichier(s) chargé(s), {total_frames} frame(s) au total.")
    return sequences


def train_val_split(sequences: List, val_fraction: float, seed: int = 42):
    """Split PAR FICHIER, pas par frame — voir docstring du module."""
    rng = np.random.RandomState(seed)
    indices = rng.permutation(len(sequences))
    n_val = max(1, int(len(sequences) * val_fraction)) if len(sequences) > 1 else 0
    val_idx = set(indices[:n_val])
    train = [s for i, s in enumerate(sequences) if i not in val_idx]
    val = [s for i, s in enumerate(sequences) if i in val_idx]
    return train, val


def compute_button_class_weights(sequences, n_classes: int) -> torch.Tensor:
    """
    Calcule des poids inversement proportionnels à la fréquence de
    chaque bouton dans le dataset d'entraînement — corrige le
    déséquilibre de classes (2026-08-15) : sur une partie réelle, la
    grande majorité des frames sont du déplacement pur (bouton NONE),
    un appui ATTACK/JUMP/etc. ne dure que 1-3 frames à chaque fois. Sans
    pondération, une cross-entropy standard apprend à prédire NONE
    presque tout le temps (ça minimise la perte), même si c'est une très
    mauvaise imitation du comportement réel — confirmé par Mehdi sur un
    modèle entraîné sur 130 parties : "utilise surtout le stick, presque
    aucune attaque/saut, se suicide en courant dans le vide" (JUMP
    sous-représenté).

    Formule standard "inverse frequency", normalisée pour que la moyenne
    des poids soit 1.0 (garde l'échelle globale de la loss comparable
    à une cross-entropy non pondérée).
    """
    counts = np.zeros(n_classes, dtype=np.int64)
    for _, button, _ in sequences:
        for b in range(n_classes):
            counts[b] += (button == b).sum()

    total = counts.sum()
    logger.info("Distribution des boutons dans le dataset d'entraînement :")
    for b in range(n_classes):
        pct = 100.0 * counts[b] / total if total > 0 else 0.0
        logger.info(f"   bouton {b} : {counts[b]:>8d} frame(s) ({pct:5.1f}%)")

    # +1 pour éviter une division par zéro si une classe est absente du
    # dataset (ex: si Mehdi n'a jamais utilisé GRAB pendant l'enregistrement).
    weights = total / (n_classes * (counts + 1))
    weights = weights / weights.mean()  # normalise autour de 1.0
    logger.info(f"Poids de classe appliqués : {np.round(weights, 2).tolist()}")

    return torch.FloatTensor(weights)


def run_epoch(network, sequences, device, bptt_chunk_size, optimizer=None,
              button_loss_weight=1.0, stick_loss_weight=1.0, button_class_weights=None):
    """
    Une passe sur toutes les séquences. optimizer=None -> mode
    évaluation (pas de backward/step), utilisé pour le split val.
    Retourne (button_loss_moyenne, stick_loss_moyenne, accuracy_bouton).
    """
    training = optimizer is not None
    network.train(training)

    total_button_loss, total_stick_loss, total_correct, total_n = 0.0, 0.0, 0, 0
    stick_correct = 0

    for obs, button, stick in sequences:
        obs_t = torch.FloatTensor(obs).to(device)
        button_t = torch.LongTensor(button).to(device)
        stick_t = torch.FloatTensor(stick).to(device)
        n = len(obs)

        hidden = network.initial_hidden_state(device=device) if network.use_lstm else None

        for start in range(0, n, bptt_chunk_size):
            end = min(start + bptt_chunk_size, n)
            obs_chunk = obs_t[start:end]
            button_chunk = button_t[start:end]
            stick_chunk = stick_t[start:end]

            if network.use_lstm:
                button_logits, stick_logits, _, _, hidden = network.forward(obs_chunk, hidden)
            else:
                button_logits, stick_logits, _, _, _ = network.forward(obs_chunk, None)

            button_loss = F.cross_entropy(button_logits, button_chunk, weight=button_class_weights)
            # Stick discret (2026-12-20) : classification sur la position
            # STICK_POSITIONS la plus proche du stick enregistré.
            stick_idx_chunk = stick_to_index(stick_chunk)
            stick_loss = F.cross_entropy(stick_logits, stick_idx_chunk)
            loss = button_loss_weight * button_loss + stick_loss_weight * stick_loss

            if training:
                optimizer.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(network.parameters(), 0.5)
                optimizer.step()

            if network.use_lstm and hidden is not None:
                hidden = tuple(h.detach() for h in hidden)

            chunk_n = end - start
            total_button_loss += button_loss.item() * chunk_n
            total_stick_loss += stick_loss.item() * chunk_n
            stick_correct += (stick_logits.argmax(dim=-1) == stick_idx_chunk).sum().item()
            total_correct += (button_logits.argmax(dim=-1) == button_chunk).sum().item()
            total_n += chunk_n

    stick_acc = stick_correct / max(total_n, 1)
    return total_button_loss / total_n, total_stick_loss / total_n, total_correct / total_n, stick_acc


# (2026-12-20) Plus de calibrage du std du stick : le stick est discret
# (Categorical, voir ai/network.py STICK_POSITIONS), sa "variance" est
# directement apprise par la cross-entropy.




def main():
    parser = argparse.ArgumentParser(description="Entraînement par imitation (behavior cloning)")
    parser.add_argument("--data", type=str, required=True, help="Dossier contenant les .npz")
    parser.add_argument("--config", type=str, default="config/default.yaml")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--val-fraction", type=float, default=0.15)
    parser.add_argument("--button-loss-weight", type=float, default=1.0)
    parser.add_argument("--stick-loss-weight", type=float, default=1.0)
    parser.add_argument("--save-every", type=int, default=5, help="Sauvegarde tous les N epochs")
    # 2026-12-20 : partir du modèle RL actuel au lieu de poids neufs.
    parser.add_argument("--init-from", type=str, default="latest",
                        help="'latest' = dernier checkpoint_ep*.pt de models/ (défaut), "
                             "'none' = poids neufs, ou chemin d'un .pt")
    parser.add_argument("--train", type=str, default="actor", choices=("stick", "actor"),
                        help="stick = seule la tête du stick apprend ; actor = tout sauf "
                             "le critique (défaut)")
    parser.add_argument("--out-dir", type=str, default="models/imitation/",
                        help="Dossier des checkpoints d'imitation (séparé de models/)")
    parser.add_argument("--no-install", action="store_true",
                        help="Ne pas copier le meilleur modèle dans models/ pour la reprise RL")
    parser.add_argument("--legacy", action="store_true",
                        help="Accepter aussi les anciens enregistrements (obs 397), complétés par des zéros")
    parser.add_argument("--legacy-shield-is-grab", action="store_true",
                        help="Avec --legacy : SHIELD des anciens fichiers -> GRAB (touche R d'avant le 19/12)")
    args = parser.parse_args()

    import yaml
    with open(args.config, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info(f"Device : {device}")

    sequences = load_dataset(Path(args.data), args.legacy, args.legacy_shield_is_grab)
    train_seqs, val_seqs = train_val_split(sequences, args.val_fraction)
    logger.info(f"Train : {len(train_seqs)} fichier(s) | Val : {len(val_seqs)} fichier(s)")

    network = build_network(config)
    rl_dir = config.get("checkpoint", {}).get("save_dir", "models/")
    start_episode = 0
    if args.init_from != "none":
        path = None if args.init_from == "latest" else args.init_from
        # load() migre un ancien checkpoint à stick gaussien (tête stick neuve).
        start_episode = CheckpointManager(save_dir=rl_dir).load(network, None, filepath=path)
        if start_episode == 0 and args.init_from == "latest":
            logger.info("Aucun checkpoint RL : départ de poids neufs.")
    network.to(device)

    # Paramètres entraînés. Le critique n'a pas de loss en imitation ; on
    # le gèle explicitement pour qu'il reste celui du RL.
    for name, p in network.named_parameters():
        if args.train == "stick":
            p.requires_grad = name.startswith("actor_stick_dir_head.")
        else:
            p.requires_grad = not name.startswith("critic_head.")
    trainable = [p for p in network.parameters() if p.requires_grad]
    logger.info(f"Imitation : mode '{args.train}', {sum(p.numel() for p in trainable):,} paramètres entraînés")
    optimizer = torch.optim.Adam(trainable, lr=args.lr)

    bptt_chunk_size = config.get("training", {}).get("bptt_chunk_size", 64)

    # Poids de classe (2026-08-15) — voir compute_button_class_weights().
    # Calculés UNIQUEMENT sur le train set (jamais sur val, pour ne pas
    # laisser filtrer d'info du split de validation dans la loss).
    from emulator.input_sender import N_BUTTON_ACTIONS
    button_class_weights = compute_button_class_weights(train_seqs, N_BUTTON_ACTIONS).to(device)

    # Dossier SÉPARÉ (2026-12-20) : avant, l'imitation écrivait ses
    # checkpoint_ep000005.pt et best_model.pt dans models/, mélangés au RL.
    checkpoint_manager = CheckpointManager(save_dir=args.out_dir)
    best_state = None

    best_val_loss = float("inf")

    for epoch in range(1, args.epochs + 1):
        train_bl, train_sl, train_acc, train_rms = run_epoch(
            network, train_seqs, device, bptt_chunk_size, optimizer,
            args.button_loss_weight, args.stick_loss_weight, button_class_weights,
        )

        if val_seqs:
            with torch.no_grad():
                val_bl, val_sl, val_acc, val_rms = run_epoch(
                    network, val_seqs, device, bptt_chunk_size, optimizer=None,
                    button_loss_weight=args.button_loss_weight,
                    stick_loss_weight=args.stick_loss_weight,
                    button_class_weights=button_class_weights,
                )
        else:
            val_bl, val_sl, val_acc, val_rms = train_bl, train_sl, train_acc, train_rms
            logger.warning("Pas de fichier de validation (dataset trop petit) — "
                            "val = train, chiffres à interpréter avec prudence.")

        logger.info(
            f"[Epoch {epoch:3d}/{args.epochs}] "
            f"train: button_loss={train_bl:.4f} stick_loss={train_sl:.4f} acc={train_acc:.1%} | "
            f"val: button_loss={val_bl:.4f} stick_loss={val_sl:.4f} acc={val_acc:.1%}"
        )

        logger.info(f"   précision du stick (position exacte) : train={train_rms:.1%} val={val_rms:.1%}")

        val_total = val_bl * args.button_loss_weight + val_sl * args.stick_loss_weight
        stats = {
            "epoch": epoch, "train_button_loss": train_bl, "train_stick_loss": train_sl,
            "train_button_acc": train_acc, "val_button_loss": val_bl, "val_stick_loss": val_sl,
            "val_button_acc": val_acc, "source": "imitation_learning",
        }

        if val_total < best_val_loss:
            best_val_loss = val_total
            checkpoint_manager.save_best(network, optimizer, epoch, stats)
            best_state = {k: v.detach().cpu().clone() for k, v in network.state_dict().items()}
            logger.info(f"   Meilleur modèle d'imitation sauvegardé (val_loss={val_total:.4f})")

        if epoch % args.save_every == 0 or epoch == args.epochs:
            checkpoint_manager.save(network, optimizer, epoch, stats)

    # Installation pour la reprise RL (2026-12-20) : le meilleur modèle
    # est écrit dans models/ sous le numéro d'épisode SUIVANT, donc
    # train.py (qui charge le dernier checkpoint_ep*.pt) repart de lui.
    # Le checkpoint RL d'origine reste intact. Adam neuf sur TOUS les
    # paramètres (format attendu par train.py).
    if best_state is not None and not args.no_install:
        network.load_state_dict(best_state)
        for p in network.parameters():
            p.requires_grad = True
        rl_ckpt = CheckpointManager(save_dir=rl_dir, keep_last_n=10**6)
        path = rl_ckpt.save(network, torch.optim.Adam(network.parameters(), lr=args.lr),
                            start_episode + 1, {"source": "imitation_learning",
                                                "best_val_loss": best_val_loss})
        logger.info(f"Modèle d'imitation installé pour le RL : {path} "
                    f"(train.py repartira de lui ; --no-install pour éviter)")
    logger.info(f"Entraînement par imitation terminé. Checkpoints d'imitation : {args.out_dir}")


if __name__ == "__main__":
    main()
