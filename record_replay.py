"""
SmashRL - Conversion d'un REPLAY Ultimate en données d'imitation
=================================================================
Pendant que Ryujinx RELIT un replay, enregistre pour chaque frame
l'observation de l'IA et les inputs réels du joueur, au MÊME format que
record_human_play.py (fichiers .npz "obs" / "button" / "stick"), donc
directement utilisable par train_imitation.py.

POURQUOI ÇA MARCHE (validé en jeu le 2026-12-20, diag_replay_inputs.py) :
un replay Ultimate ne stocke que les inputs des joueurs + la graine RNG ;
le jeu recalcule le match, et ControlModule renvoie exactement les inputs
enregistrés (100 % identiques au match live, P1 humain comme CPU). Le
mod (protocole v17) les publie dans FighterData.pad_*.

CE QUI EST ENREGISTRÉ :
  - P1 : obs vue de P1 (identique à l'entraînement), action de P1.
  - P2 : obs vue de P2 (même calcul que le self-play : p1/p2 inversés,
    habitudes et combo de P2), action de P2.
  Un fichier par joueur : <out>_p1.npz et <out>_p2.npz. Ne garde que le
  joueur qui t'intéresse avec --players (ex: --players 1 si P2 est un CPU).

ÉTIQUETTE = input de la frame SUIVANTE : l'obs de la frame t est associée
aux inputs que le joueur a donnés APRÈS avoir vu cette frame (lus à t+1),
comme une politique qui décide à partir de ce qu'elle voit.

Conversion inputs -> actions de l'IA : voir env/replay_actions.py (stick C
-> ATTACK + direction, saut au stick -> JUMP, priorité des boutons).

ARRÊT : automatique à la fin du replay (écran de résultats, stage 310),
ou Ctrl+C (sauvegarde ce qui a été enregistré).

PROCÉDURE :
  1. Ryujinx lancé avec le .nro v17, PAS de manette_clavier.py ni
     d'entraînement en parallèle.
  2. Coffre -> Replays -> choisis le replay, lance la lecture.
  3. Tout de suite :
         py -3.13 record_replay.py --out data\\replays\\mon_replay
     Ne mets pas en pause, n'accélère pas (les frames sautées sont
     perdues ; le script les compte).
  4. Puis : py -3.13 train_imitation.py --data data\\replays

Utilisation :
    py -3.13 record_replay.py --out data\\replays\\nom [--players 1,2]
"""

import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from env.smash_env import SmashEnv
from env.replay_actions import ReplayActionTranslator
from emulator.input_sender import BUTTON_NAMES, NONE_BUTTON_ID
from emulator.mod_bridge import PROTOCOL_VERSION

VICTORY_SCREEN_STAGE_ID = 310


class PlayerBuffer:
    def __init__(self, player: int):
        self.player = player
        self.translator = ReplayActionTranslator()
        self.obs, self.button, self.stick = [], [], []

    def add(self, obs: np.ndarray, fighter) -> None:
        button_id, stick = self.translator.translate_fighter(fighter)
        self.obs.append(obs.copy())
        self.button.append(button_id)
        self.stick.append(stick)

    def save(self, out_prefix: Path) -> None:
        n = len(self.obs)
        path = out_prefix.parent / f"{out_prefix.name}_p{self.player}.npz"
        if n == 0:
            print(f"P{self.player} : aucune frame, rien sauvegardé.")
            return
        # Extension .npz forcée (même bug évité que record_human_play._flush).
        np.savez_compressed(
            str(path),
            obs=np.array(self.obs, dtype=np.float32),
            button=np.array(self.button, dtype=np.int32),
            stick=np.array(self.stick, dtype=np.float32),
        )
        counts = Counter(self.button)
        dist = ", ".join(f"{BUTTON_NAMES[b]} {c / n:.0%}" for b, c in counts.most_common())
        neutral = float(np.mean(np.abs(np.array(self.stick)).max(axis=1) < 0.2))
        print(f"P{self.player} : {n} frames -> {path.resolve()}")
        print(f"     boutons : {dist}")
        print(f"     stick neutre : {neutral:.0%}   stick C converti : "
              f"{self.translator.n_cstick}   saut au stick converti : {self.translator.n_tap_jump}")


def main():
    parser = argparse.ArgumentParser(description="Convertit un replay en données d'imitation")
    parser.add_argument("--config", type=str, default="config/default.yaml")
    parser.add_argument("--out", type=str, required=True,
                        help="Préfixe de sortie (ex: data/replays/kaden_vs_x) -> _p1.npz / _p2.npz")
    parser.add_argument("--players", type=str, default="1,2",
                        help="Joueurs à garder : 1, 2 ou 1,2 (défaut)")
    args = parser.parse_args()
    players = sorted({int(p) for p in args.players.split(",") if p.strip() in ("1", "2")})
    if not players:
        parser.error("--players doit contenir 1 et/ou 2")

    import yaml
    with open(args.config, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    # Lecture seule : aucun input envoyé (le replay joue tout seul), pas de
    # self-play (P2 n'est pas notre IA ici).
    config.setdefault("env", {})["disable_input_sender"] = True
    config.setdefault("self_play", {})["enabled"] = False

    out_prefix = Path(args.out)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)

    print(f"Protocole mod attendu : v{PROTOCOL_VERSION} (il faut le .nro v17 ou plus).")
    print("Initialisation de SmashEnv (lance la lecture du replay si ce n'est pas fait)...")
    env = SmashEnv(config)
    obs1, _ = env.reset()
    state = env._prev_state
    obs2 = env._build_obs(state, perspective=2) if state is not None else None
    # Les logs de récompense de SmashEnv ("Stock gagné", "Smash météore"...)
    # n'ont aucun sens ici (on ne fait que lire) : masqués une fois les
    # persos détectés. Les avertissements restent affichés.
    import logging
    logging.getLogger("env.smash_env").setLevel(logging.WARNING)

    buffers = {p: PlayerBuffer(p) for p in players}
    n_steps = n_skipped = n_frozen = 0
    print("Enregistrement... (arrêt auto à la fin du replay, ou Ctrl+C)")

    try:
        while True:
            prev = env._prev_state
            # L'action passée à step() est ignorée (envoi désactivé) ; seule
            # compte la lecture passive de l'état suivant.
            new_obs1, _r, terminated, _t, info = env.step(
                {"button": NONE_BUTTON_ID, "stick": np.zeros(2, dtype=np.float32)})
            state = env._prev_state

            if not info.get("match_active", True) or state is None or prev is None:
                obs1, obs2 = new_obs1, None
                if terminated:
                    obs1, _ = env.reset()
                    obs2 = None
                continue

            if state.frame == prev.frame:
                # Replay en pause / jeu figé : rien de nouveau à apprendre.
                n_frozen += 1
                continue

            # Combo de P2 (le step() ne le tient qu'en self-play) : même
            # ordre que step() — update, obs, tick.
            env._opp_combo.update(state.p2, state.p1, prev.p2, prev.p1)
            new_obs2 = env._build_obs(state, perspective=2)
            env._opp_combo.tick()

            if info.get("frames_elapsed", 1) > 1:
                n_skipped += info["frames_elapsed"] - 1

            # Étiquette de l'obs t = inputs lus à t+1 (state).
            if 1 in buffers:
                buffers[1].add(obs1, state.p1)
            if 2 in buffers and obs2 is not None:
                buffers[2].add(obs2, state.p2)
            n_steps += 1
            if n_steps % 600 == 0:
                print(f"   {n_steps} frames ({n_steps / 60:.0f} s de replay)")

            obs1, obs2 = new_obs1, new_obs2

            if state.stage_id == VICTORY_SCREEN_STAGE_ID:
                print("Fin du replay détectée (écran de résultats).")
                break
            if terminated:
                # Stock perdu : nouvel "épisode" côté env (baselines), le
                # replay continue. Même comportement que record_human_play.
                obs1, _ = env.reset()
                state = env._prev_state
                obs2 = env._build_obs(state, perspective=2) if state is not None else None
    except KeyboardInterrupt:
        print("\nInterrompu (Ctrl+C).")

    print(f"\n{n_steps} frames enregistrées, {n_skipped} frames sautées "
          f"(Python trop lent ou replay accéléré), {n_frozen} lectures sans nouvelle frame.")
    for b in buffers.values():
        b.save(out_prefix)
    env.close()


if __name__ == "__main__":
    main()
