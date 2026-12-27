"""
SmashRL - Main
==============
Point d'entrée unique du projet.

Au lieu de lancer les scripts individuellement, ce fichier
propose un menu simple pour tout contrôler depuis un seul endroit.

Utilisation :
    py -3.13 main.py                  # Menu interactif
    py -3.13 main.py --mode train     # Lancer l'entraînement directement
    py -3.13 main.py --mode scan      # Lancer le scanner mémoire
    py -3.13 main.py --mode eval      # Évaluer le meilleur modèle
    py -3.13 main.py --mode test      # Tester que tout fonctionne
"""

import os
import sys
import argparse
import atexit
from pathlib import Path

import psutil

# Force l'UTF-8 sur stdout/stderr — utile si la console Windows est en
# cp850/cp1252 et que les emojis (✅❌🚀) posent problème.
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Ajoute la racine du projet au path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.logger import get_logger
from utils import arret

logger = get_logger(__name__)

LOCK_FILE = PROJECT_ROOT / "smashrl.lock"


# ------------------------------------------------------------------ #
#  Verrou anti double-instance                                        #
# ------------------------------------------------------------------ #

def _ensure_single_instance():
    """
    Empêche de lancer deux instances de main.py en même temps.

    Le hook F8 (module `keyboard`) est global à Windows : deux scripts
    actifs en parallèle reçoivent TOUS les deux le même appui F8, et
    chacun a son propre RyujinxLauncher qui l'ignore.
    """
    if LOCK_FILE.exists():
        try:
            old_pid = int(LOCK_FILE.read_text().strip())
        except ValueError:
            old_pid = None

        if old_pid is not None and psutil.pid_exists(old_pid):
            print(f"\n❌ Une autre instance de SmashRL tourne déjà (PID {old_pid}).")
            print("   Ferme-la avant d'en relancer une nouvelle.\n")
            sys.exit(1)
        else:
            LOCK_FILE.unlink()  # fichier orphelin d'un crash précédent

    LOCK_FILE.write_text(str(os.getpid()))
    atexit.register(lambda: LOCK_FILE.unlink(missing_ok=True))


# ------------------------------------------------------------------ #
#  Modes disponibles                                                   #
# ------------------------------------------------------------------ #

def mode_train(config_path: str):
    """Lance l'entraînement PPO."""
    from ai.train import train
    logger.info("🚀 Démarrage de l'entraînement...")
    train(config_path=config_path)


def mode_scan():
    """Lance le scanner mémoire interactif."""
    logger.info("🔍 Démarrage du scanner mémoire...")

    # Vérifie les droits admin avant de lancer
    import ctypes
    is_admin = ctypes.windll.shell32.IsUserAnAdmin()
    if not is_admin:
        print("\n❌ Le scanner mémoire nécessite les droits ADMINISTRATEUR.")
        print("   Relance VS Code ou ton terminal en tant qu'administrateur.")
        print("   (Clic droit → Exécuter en tant qu'administrateur)\n")
        sys.exit(1)

    from tools.memory_scanner import run_interactive_scan
    run_interactive_scan()


def mode_monitor():
    """
    Monitore en live les adresses mémoire depuis config/memory_addresses.yaml.
    Affiche une seule ligne qui se met à jour en continu (Ctrl+C pour arrêter).

    Exemple d'affichage :
        P1  83.6%  ×3  x=  12.4  y=   0.0  → |  P2  41.2%  ×2  x= -34.1  y=   0.0
    """
    import struct
    import ctypes
    import time
    import yaml
    import pymem

    YAML_FILE    = "config/memory_addresses.yaml"
    RYUJINX      = "Ryujinx.exe"
    MIN_RAM      = 0x40000000

    class MBI(ctypes.Structure):
        _fields_ = [
            ("BaseAddress",       ctypes.c_ulonglong),
            ("AllocationBase",    ctypes.c_ulonglong),
            ("AllocationProtect", ctypes.c_ulong),
            ("RegionSize",        ctypes.c_ulonglong),
            ("State",             ctypes.c_ulong),
            ("Protect",           ctypes.c_ulong),
            ("Type",              ctypes.c_ulong),
        ]

    def find_base(pm, offsets):
        """Cherche la base address en scannant toutes les régions RW."""
        handle, addr = pm.process_handle, 0
        mbi, candidates = MBI(), []
        p1d_off = offsets.get("p1_damage", 0)
        if not p1d_off:
            return 0
        while addr < 0x7FFFFFFFFFFF:
            if not ctypes.windll.kernel32.VirtualQueryEx(
                    handle, ctypes.c_ulonglong(addr),
                    ctypes.byref(mbi), ctypes.sizeof(mbi)):
                break
            if mbi.State == 0x1000 and mbi.Protect == 0x04 and p1d_off < mbi.RegionSize:
                try:
                    raw = pm.read_bytes(mbi.BaseAddress + p1d_off, 4)
                    val = struct.unpack("<f", raw)[0]
                    if val == val and 0.0 <= val <= 999.0:
                        candidates.append((mbi.BaseAddress, mbi.RegionSize))
                except Exception:
                    pass
            next_addr = mbi.BaseAddress + mbi.RegionSize
            if next_addr <= addr:
                next_addr = addr + 0x1000
            addr = next_addr
        if not candidates:
            return 0
        candidates.sort(key=lambda x: x[1], reverse=True)
        return candidates[0][0]

    def rf(pm, base, off):
        try:
            return struct.unpack("<f", pm.read_bytes(base + off, 4))[0]
        except Exception:
            return None

    def ri(pm, base, off):
        try:
            return struct.unpack("<i", pm.read_bytes(base + off, 4))[0]
        except Exception:
            return None

    # Charge les offsets
    try:
        with open(YAML_FILE) as f:
            data = yaml.safe_load(f)
        offsets = {k: int(v, 16) for k, v in data.get("offsets", {}).items()}
    except Exception as e:
        print(f"❌ Impossible de charger {YAML_FILE} : {e}")
        return

    print(f"\n  {len(offsets)} offsets chargés : {', '.join(offsets.keys())}")

    # Attache à Ryujinx
    try:
        pm = pymem.Pymem(RYUJINX)
        print(f"  Attaché à Ryujinx (PID {pm.process_id})")
    except Exception:
        print(f"❌ Ryujinx introuvable. Lance une partie d'abord.")
        return

    print("  Recherche de la base address...")
    base = find_base(pm, offsets)
    if base == 0:
        print("❌ Base address introuvable. Lance une partie avec des dégâts non nuls.")
        return
    print(f"  Base : 0x{base:016X}")
    print("  Monitoring en cours — Ctrl+C pour arrêter.\n")

    try:
        while True:
            p1d  = rf(pm, base, offsets.get("p1_damage", 0))
            p1s  = ri(pm, base, offsets.get("p1_stocks", 0))
            p1x  = rf(pm, base, offsets.get("p1_pos_x",  0))
            p1y  = rf(pm, base, offsets.get("p1_pos_y",  0))
            p1f  = rf(pm, base, offsets.get("p1_facing", 0))
            p2d  = rf(pm, base, offsets.get("p2_damage", 0))
            p2s  = ri(pm, base, offsets.get("p2_stocks", 0))
            p2x  = rf(pm, base, offsets.get("p2_pos_x",  0))
            p2y  = rf(pm, base, offsets.get("p2_pos_y",  0))
            p2f  = rf(pm, base, offsets.get("p2_facing", 0))

            def ff(v, w=6): return f"{v:{w}.1f}" if v is not None else "  ???"
            def fi(v, w=3): return f"{v:{w}d}"   if v is not None else "???"
            def fd(v):      return ("→" if v > 0 else "←") if v is not None else "?"

            line = (
                f"P1 {ff(p1d)}%  ×{fi(p1s)}  "
                f"x={ff(p1x,7)}  y={ff(p1y,7)}  {fd(p1f)}"
                f"  |  "
                f"P2 {ff(p2d)}%  ×{fi(p2s)}  "
                f"x={ff(p2x,7)}  y={ff(p2y,7)}  {fd(p2f)}" #f"X={ff(p2x,7)} #########################################################################################################################################################################
            )
            print(f"\r  {line}   ", end="", flush=True)
            time.sleep(1 / 30)  # 30 Hz

    except KeyboardInterrupt:
        print("\n\n  Monitoring arrêté.")


def mode_eval(config_path: str, stochastic: bool = False):
    """
    Évalue le meilleur modèle sauvegardé sur 10 épisodes face à un
    adversaire live.

    stochastic=False (défaut) : argmax/moyenne exacte à chaque décision
        — la politique répond TOUJOURS de façon identique à un même
        état de jeu. Utile pour un score de benchmark propre et
        reproductible (pas de bruit d'échantillonnage qui vient flouter
        la mesure), PAS pour observer un style de jeu varié.

    stochastic=True (2026-08-14, backlog "diversité stylistique") :
        échantillonne les actions (Categorical.sample() / Normal.rsample())
        au lieu de prendre l'argmax/la moyenne — donne à la politique la
        possibilité d'exprimer différentes options qu'elle a apprises
        pour une même situation, plutôt que de toujours répéter le même
        choix jugé "optimal". À utiliser quand tu regardes/joues contre
        l'IA pour du plaisir de jeu, PAS pour mesurer un score.
    """
    import torch
    import yaml
    from ai.network import build_network
    from utils.checkpoint import CheckpointManager
    from env.smash_env import SmashEnv

    logger.info("🎮 Démarrage de l'évaluation...")

    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    network = build_network(config)
    checkpoint_manager = CheckpointManager(
        save_dir=config.get("checkpoint", {}).get("save_dir", "models/")
    )

    # Charge le meilleur modèle
    best_model_path = Path(config.get("checkpoint", {}).get("save_dir", "models/")) / "best_model.pt"
    if not best_model_path.exists():
        logger.error("❌ Aucun modèle trouvé. Lance l'entraînement d'abord.")
        sys.exit(1)

    checkpoint_manager.load(network, filepath=str(best_model_path))
    network.eval()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    network.to(device)

    env = SmashEnv(config)

    mode_label = "stochastique (style varié)" if stochastic else "déterministe (benchmark)"
    logger.info(f"Évaluation sur 10 épisodes (mode {mode_label})...")
    rewards = []

    for ep in range(10):
        obs, _ = env.reset()
        total_reward = 0.0
        done = False
        # BUG CORRIGÉ (2026-08-15) : cette boucle datait d'avant le
        # passage à l'espace d'actions hybride (bouton discret + stick
        # continu, 2026-07-16) — déballage à 3 valeurs alors que
        # get_action() en retourne 5, et env.step(action.item()) qui
        # suppose une action scalaire unique alors que step() attend un
        # dict {"button":..., "stick":...}. Dead code jamais exécuté
        # avec succès depuis ce changement (personne n'avait lancé
        # `eval` depuis). Corrigé pour suivre EXACTEMENT le même
        # pattern que collect_rollout() dans ppo.py, y compris le
        # hidden_state du LSTM, qui repart de zéro à CHAQUE épisode ici
        # (contrairement à collect_rollout qui le porte entre stocks
        # d'un même match réel — pas nécessaire en éval, chaque épisode
        # de la boucle ci-dessus correspond déjà à un épisode complet
        # indépendant).
        hidden_state = network.initial_hidden_state(device=device)

        while not done:
            obs_t = torch.FloatTensor(obs).to(device)
            with torch.no_grad():
                button_action, stick_action, _, _, hidden_state = network.get_action(
                    obs_t, hidden_state, deterministic=not stochastic
                )
            action_dict = {
                "button": button_action.item(),
                "stick": stick_action.cpu().numpy(),
            }
            obs, reward, terminated, truncated, _ = env.step(action_dict)
            total_reward += reward
            done = terminated or truncated

        rewards.append(total_reward)
        logger.info(f"  Épisode {ep+1:2d} | Reward : {total_reward:+.2f}")

    import numpy as np
    logger.info(f"\nMoyenne : {np.mean(rewards):.2f} | Écart-type : {np.std(rewards):.2f}")
    env.close()


def mode_test(config_path: str):
    """
    Teste que tous les composants fonctionnent correctement.
    Utile pour diagnostiquer des problèmes sans lancer Ryujinx.
    """
    import yaml

    print("\n" + "="*55)
    print("  SmashRL — Diagnostic du projet")
    print("="*55)

    errors   = []
    warnings = []

    # --- Test 1 : Imports ---
    print("\n[1/6] Vérification des imports...")
    modules = {
        "torch":      "PyTorch",
        "gymnasium":  "Gymnasium",
        "pymem":      "pymem",
        "vgamepad":   "vgamepad",
        "numpy":      "numpy",
        "yaml":       "PyYAML",
        "colorlog":   "colorlog",
        "psutil":     "psutil",
        "mss":        "mss",
        "PIL":        "Pillow",
        "tensorboard":"TensorBoard",
    }
    for module, name in modules.items():
        try:
            __import__(module)
            print(f"   ✅ {name}")
        except ImportError:
            print(f"   ❌ {name} — manquant")
            errors.append(f"{name} non installé")

    # --- Test 2 : Config ---
    print("\n[2/6] Vérification de la configuration...")
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        print(f"   ✅ {config_path}")
    except FileNotFoundError:
        print(f"   ❌ {config_path} introuvable")
        errors.append(f"config introuvable : {config_path}")
        config = {}

    # --- Test 3 : Chemins émulateur ---
    print("\n[3/6] Vérification des chemins...")
    emu_cfg = config.get("emulator", {})

    ryujinx_path = emu_cfg.get("ryujinx_path", "")
    if Path(ryujinx_path).exists():
        print(f"   ✅ Ryujinx.exe trouvé")
    else:
        print(f"   ⚠️  Ryujinx.exe introuvable : {ryujinx_path}")
        warnings.append("Ryujinx introuvable — mets à jour emulator.ryujinx_path dans default.yaml")

    rom_path = emu_cfg.get("rom_path", "")
    if Path(rom_path).exists():
        print(f"   ✅ ROM trouvée")
    else:
        print(f"   ⚠️  ROM introuvable : {rom_path}")
        warnings.append("ROM introuvable — mets à jour emulator.rom_path dans default.yaml")

    # --- Test 4 : Adresses mémoire ---
    print("\n[4/6] Vérification des adresses mémoire...")
    addr_file = Path("config/memory_addresses.yaml")
    if addr_file.exists():
        from emulator.memory_reader import SmashMemoryAddresses
        addr = SmashMemoryAddresses.from_yaml(str(addr_file))
        if addr.is_loaded:
            print(f"   ✅ Adresses chargées ({str(addr_file)})")
        else:
            print(f"   ⚠️  Fichier présent mais vide ou invalide")
            warnings.append("Relance tools/memory_scanner.py")
    else:
        print(f"   ⚠️  Pas encore de fichier d'adresses")
        warnings.append("Lance tools/memory_scanner.py pour générer les adresses")

    # --- Test 5 : GPU ---
    print("\n[5/6] Vérification GPU...")
    try:
        import torch
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            vram     = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            print(f"   ✅ GPU détecté : {gpu_name} ({vram:.1f} Go VRAM)")
        else:
            print(f"   ⚠️  Pas de GPU CUDA — entraînement sur CPU (lent)")
            warnings.append("CPU uniquement — l'entraînement sera lent")
    except Exception as e:
        print(f"   ❌ Erreur GPU : {e}")

    # --- Test 6 : Réseau de neurones ---
    print("\n[6/6] Test du réseau de neurones...")
    try:
        import torch
        from ai.network import build_network
        if config:
            net = build_network(config)
            # net.obs_size (pas un nombre en dur) — évite la désynchro
            # déjà vue une fois ici : ce test disait encore "133" alors
            # que OBS_SIZE était déjà passé à 139 ailleurs dans le code.
            dummy = torch.zeros(net.obs_size)
            with torch.no_grad():
                # BUG CORRIGÉ (2026-08-15) : même dead code préexistant
                # que mode_eval — déballage à 3 valeurs alors que
                # get_action() en retourne 5 depuis le passage à
                # l'espace d'actions hybride (bouton+stick, 2026-07-16).
                button_action, stick_action, log_prob, value, _ = net.get_action(dummy)
            print(f"   ✅ Réseau OK | {net.count_parameters():,} paramètres")
            print(f"      Forward pass : bouton={button_action.item()} | "
                  f"stick={stick_action.cpu().numpy()} | value={value.item():.4f}")
        else:
            print(f"   ⚠️  Config manquante, test ignoré")
    except Exception as e:
        print(f"   ❌ Erreur réseau : {e}")
        errors.append(f"Réseau KO : {e}")

    # --- Résumé ---
    print("\n" + "="*55)
    if errors:
        print(f"❌ {len(errors)} erreur(s) à corriger :")
        for err in errors:
            print(f"   • {err}")
    if warnings:
        print(f"⚠️  {len(warnings)} avertissement(s) :")
        for w in warnings:
            print(f"   • {w}")
    if not errors and not warnings:
        print("✅ Tout est OK — tu peux lancer l'entraînement !")
        print("   py -3.13 main.py --mode train")
    elif not errors:
        print("\n✅ Aucune erreur bloquante.")
        print("   py -3.13 main.py --mode train")
    print("="*55 + "\n")


# ------------------------------------------------------------------ #
#  Menu interactif                                                     #
# ------------------------------------------------------------------ #

def show_menu() -> str:
    """Affiche le menu et retourne le choix de l'utilisateur."""
    print("\n" + "="*55)
    print("  SmashRL — Menu principal")
    print("="*55)
    print("  [1] 🔍 Scanner la mémoire (trouver les adresses)")
    print("  [2] 🧪 Tester le projet (diagnostic)")
    print("  [3] 🚀 Lancer l'entraînement")
    print("  [4] 🎮 Évaluer le meilleur modèle")
    print("  [0] ❌ Quitter")
    print("="*55)

    choice = input("Choix : ").strip()
    return choice


# ------------------------------------------------------------------ #
#  Point d'entrée                                                     #
# ------------------------------------------------------------------ #

if __name__ == "__main__":

    _ensure_single_instance()

    parser = argparse.ArgumentParser(description="SmashRL")
    parser.add_argument(
        "--mode",
        choices=["train", "scan", "eval", "test", "monitor"],
        default=None,
        help="Mode de lancement direct (sans menu)"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/default.yaml",
        help="Chemin vers le fichier de configuration YAML"
    )
    parser.add_argument(
        "--stochastic",
        action="store_true",
        help="Mode eval uniquement : échantillonne les actions au lieu de "
             "prendre l'argmax/la moyenne — style de jeu varié plutôt "
             "qu'un score de benchmark reproductible (backlog "
             "\"diversité stylistique\", 2026-08-14)."
    )
    args = parser.parse_args()

    # ------------------------------------------------------------------ #
    #  Garde-fou anti-fermeture : si la console a été lancée par
    #  double-clic (et pas depuis un terminal déjà ouvert), Windows la
    #  ferme instantanément dès que le process Python se termine — qu'il
    #  se termine normalement OU à cause d'une exception. Ce bloc capture
    #  TOUTE exception non gérée, affiche la stack trace en clair, puis
    #  force une pause avant de rendre la main à Windows.
    # ------------------------------------------------------------------ #
    exit_code = 0
    try:
        # Lancement direct via argument
        if args.mode == "train":
            mode_train(args.config)

        elif args.mode == "scan":
            mode_scan()

        elif args.mode == "eval":
            mode_eval(args.config, stochastic=args.stochastic)

        elif args.mode == "test":
            mode_test(args.config)

        elif args.mode == "monitor":
            mode_monitor()

        # Menu interactif
        else:
            while True:
                choice = show_menu()

                if choice == "1":
                    mode_scan()
                elif choice == "2":
                    mode_test(args.config)
                elif choice == "3":
                    mode_train(args.config)
                    if arret.demande():
                        break   # « Arrêter » de FSmashRL : pas de retour au menu
                elif choice == "4":
                    sub = input(
                        "  Mode : [d] déterministe (score, défaut) "
                        "ou [s] stochastique (style varié) ? "
                    ).strip().lower()
                    mode_eval(args.config, stochastic=(sub == "s"))
                elif choice == "0":
                    print("À bientôt !")
                    break
                else:
                    print("Choix invalide, réessaie.")

    except KeyboardInterrupt:
        print("\n\n⏹️  Interrompu par l'utilisateur (Ctrl+C).")

    except Exception:
        import traceback
        print("\n" + "="*60)
        print("❌ ERREUR FATALE — le programme s'est arrêté de façon inattendue")
        print("="*60)
        traceback.print_exc()
        print("="*60)
        exit_code = 1

    finally:
        # Pause systématique : qu'on arrive ici suite à un succès, un
        # Ctrl+C, ou une exception, la fenêtre console ne se ferme JAMAIS
        # toute seule. Sauf si FSmashRL a demandé l'arrêt : personne
        # n'est là pour appuyer sur Entrée.
        if not arret.demande():
            print("\n" + "-"*60)
            input("Appuie sur [Entrée] pour fermer cette fenêtre... ")

    sys.exit(exit_code)
