#SmashRL - /emulator/Launcher
#==================
#Lance et contrôle le processus Ryujinx depuis Python.

#En C# tu ferais : Process.Start("Ryujinx.exe", args)
#Python a le même concept avec le module `subprocess`.

import subprocess
import sys
import time
import os
import pathlib
import threading
import psutil  # Gestion des processus système
from typing import Optional

# Ajoute la racine du projet au chemin Python pour que les imports locaux
# comme `from utils.logger import get_logger` fonctionnent même si le script
# est lancé depuis `emulator/` ou via l'éditeur VS Code.
PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.logger import get_logger
from emulator.input_sender import INSTANCE_ENV_VAR

logger = get_logger(__name__)


class RyujinxLauncher:
    """
    Gère le cycle de vie de l'émulateur Ryujinx.

    Avant de lancer un nouveau process, on vérifie TOUJOURS si un
    Ryujinx.exe tourne déjà sur la machine (peu importe qui l'a ouvert :
    toi à la main, ou une autre exécution du script) et on s'y attache
    plutôt que d'en ouvrir un second.

    Responsabilités :
    - Réutiliser un Ryujinx déjà ouvert s'il existe
    - Sinon, le lancer avec la bonne ROM
    - Vérifier qu'il tourne toujours
    - Le fermer proprement (UNIQUEMENT si c'est nous qui l'avons lancé)
    """

    PROCESS_NAME = "Ryujinx.exe"

    # MULTI-INSTANCES : plusieurs launchers (un par env, chacun dans son
    # thread) cherchent/lancent Ryujinx en même temps. Sans verrou, un
    # Ryujinx tout juste lancé par l'instance 1 (environnement encore
    # illisible) pouvait être "adopté" par l'instance 0 au même moment.
    # Les lancements/adoptions sont donc faits un par un, et un PID déjà
    # pris par un autre launcher n'est jamais adopté une seconde fois.
    _LAUNCH_LOCK = threading.Lock()
    _CLAIMED_PIDS: dict = {}   # pid -> instance_id

    # MULTI-INSTANCES (2026-12-19) : chaque launcher gère UNE instance,
    # identifiée par instance_id. Le Ryujinx qu'il lance reçoit la
    # variable d'environnement SMASHRL_INSTANCE=<instance_id>, qui choisit
    # sa mémoire partagée manette (voir SmashRLGamepad.cs). L'adoption
    # d'un Ryujinx déjà ouvert se fait maintenant par instance (valeur de
    # SMASHRL_INSTANCE du process, absente = 0), plus par simple nom.

    def __init__(self, ryujinx_path: str, rom_path: str,
                 startup_delay: float = 8.0, instance_id: int = 0,
                 data_dir: Optional[str] = None):
        """
        Args:
            ryujinx_path  : Chemin vers Ryujinx.exe
            rom_path      : Chemin vers la ROM (.nsp, .xci, etc.)
            startup_delay : Secondes d'attente après le lancement (pour le chargement)
        """
        self.ryujinx_path  = ryujinx_path
        self.rom_path      = rom_path
        self.startup_delay = startup_delay
        self.instance_id   = int(instance_id)
        # Dossier de données Ryujinx propre à cette instance (option
        # --root-data-dir). Constaté le 2026-12-19 : deux Ryujinx sur le
        # MÊME dossier -> le second échoue (ResultFsTargetLocked sur les
        # sauvegardes) puis se ferme. None = dossier par défaut
        # (%APPDATA%\Ryujinx), réservé à l'instance 0.
        self.data_dir      = data_dir

        # Processus Python qui représente Ryujinx (None = pas lancé par nous)
        self._process: Optional[subprocess.Popen] = None

        # PID d'un Ryujinx "adopté" (déjà ouvert avant nous, par toi ou
        # par une autre exécution du script) plutôt que lancé par nous
        self._adopted_pid: Optional[int] = None

        # True uniquement si CE launcher a fait le subprocess.Popen lui-même.
        # Sert à savoir si on a le droit de le fermer dans close().
        self._owns_process: bool = False

    # ------------------------------------------------------------------ #
    #  Détection d'un Ryujinx déjà ouvert                                 #
    # ------------------------------------------------------------------ #

    @staticmethod
    def instance_of(proc: psutil.Process) -> Optional[int]:
        """Instance SmashRL d'un process Ryujinx (variable SMASHRL_INSTANCE,
        absente/invalide = 0, même règle que le C#). None si illisible."""
        try:
            raw = proc.environ().get(INSTANCE_ENV_VAR, "")
        except (psutil.NoSuchProcess, psutil.AccessDenied, OSError):
            return None
        try:
            value = int(raw)
        except ValueError:
            return 0
        return value if value > 0 else 0

    @classmethod
    def list_instances(cls) -> list:
        """[(pid, instance_id ou None)] de tous les Ryujinx.exe ouverts."""
        found = []
        for proc in psutil.process_iter(["pid", "name"]):
            try:
                if proc.info["name"] and proc.info["name"].lower() == cls.PROCESS_NAME.lower():
                    found.append((proc.info["pid"], cls.instance_of(proc)))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return found

    def _find_existing_pid(self) -> Optional[int]:
        """
        Cherche un Ryujinx.exe déjà ouvert pour CETTE instance.

        Avant (une seule instance) : le premier Ryujinx.exe trouvé. Avec
        plusieurs Ryujinx ouverts, ça faisait adopter le même process à
        tous les envs. On compare donc SMASHRL_INSTANCE du process.
        Repli : si l'environnement d'un process est illisible (None) et
        qu'il est le SEUL Ryujinx ouvert, l'instance 0 l'adopte quand
        même (comportement historique).
        """
        procs = [(pid, inst) for pid, inst in self.list_instances()
                 if self._CLAIMED_PIDS.get(pid, self.instance_id) == self.instance_id]
        for pid, inst in procs:
            if inst == self.instance_id:
                return pid
        if (self.instance_id == 0 and not self._CLAIMED_PIDS
                and len(procs) == 1 and procs[0][1] is None):
            return procs[0][0]
        return None

    # ------------------------------------------------------------------ #
    #  Méthodes publiques                                                  #
    # ------------------------------------------------------------------ #

    def launch(self) -> bool:
        """
        Lance Ryujinx — ou réutilise une instance déjà ouverte si elle existe.
        Un seul launcher à la fois (voir _LAUNCH_LOCK).

        Returns:
            True si Ryujinx est disponible (lancé ou adopté), False sinon
        """
        with self._LAUNCH_LOCK:
            ok = self._launch_locked()
            pid = self.get_pid()
            if ok and pid is not None:
                self._CLAIMED_PIDS[pid] = self.instance_id
            return ok

    def _launch_locked(self) -> bool:
        # --- 1. Un Ryujinx tourne déjà ? On le réutilise, point final. ---
        existing_pid = self._find_existing_pid()
        if existing_pid is not None:
            logger.info(
                f"🔁 Ryujinx instance {self.instance_id} déjà ouvert (PID {existing_pid}) — "
                f"réutilisation au lieu d'en relancer un second."
            )
            self._adopted_pid  = existing_pid
            self._process      = None
            self._owns_process = False
            return True

        # --- 2. Sinon, on en lance un nouveau (comportement original) ---
        if not os.path.exists(self.ryujinx_path):
            logger.error(f"Ryujinx introuvable : {self.ryujinx_path}")
            return False

        if not os.path.exists(self.rom_path):
            logger.error(f"ROM introuvable : {self.rom_path}")
            return False

        logger.info(f"🎮 Lancement de Ryujinx (instance {self.instance_id})...")
        logger.info(f"   Exécutable : {self.ryujinx_path}")
        logger.info(f"   ROM        : {self.rom_path}")
        if self.data_dir:
            logger.info(f"   Données    : {self.data_dir}")
            if not os.path.isdir(self.data_dir):
                logger.error(
                    f"Dossier de données introuvable : {self.data_dir} — lance "
                    f"preparer_instances.bat pour créer la copie de l'instance "
                    f"{self.instance_id}."
                )
                return False

        try:
            # Lance Ryujinx en tant que sous-processus indépendant
            env = os.environ.copy()
            env[INSTANCE_ENV_VAR] = str(self.instance_id)
            self._process = subprocess.Popen(
                [self.ryujinx_path]
                + (["--root-data-dir", self.data_dir] if self.data_dir else [])
                + [self.rom_path],
                # 2026-12-19 : chaque Ryujinx a SA PROPRE console. Avant, il
                # héritait de celle de main.py (le terminal PowerShell), et
                # Ryujinx masque "sa" console au démarrage (option Afficher
                # la console) -> c'est le terminal de main.py qui
                # disparaissait. Sa nouvelle console suit cette option.
                creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0),
                env=env,
            )
            self._owns_process = True
            self._adopted_pid  = None

            logger.info(f"   PID : {self._process.pid}")
            logger.info(f"⏳ Attente du chargement ({self.startup_delay}s)...")
            time.sleep(self.startup_delay)

            # Vérifie que le processus n'a pas crashé pendant le chargement
            if not self.is_running():
                logger.error("❌ Ryujinx a crashé pendant le chargement !")
                return False

            logger.info("✅ Ryujinx démarré avec succès !")
            return True

        except FileNotFoundError:
            logger.error(f"Impossible de lancer {self.ryujinx_path}")
            return False
        except Exception as e:
            logger.error(f"Erreur inattendue au lancement : {e}")
            return False

    def close(self):
        """
        Ferme Ryujinx — UNIQUEMENT si c'est nous qui l'avons lancé.

        Un Ryujinx adopté (déjà ouvert avant nous) n'est JAMAIS fermé
        automatiquement : c'est toi qui décides quand le fermer, pour
        éviter de couper une partie que tu avais lancée à la main.
        """
        pid = self.get_pid()
        if pid is not None:
            self._CLAIMED_PIDS.pop(pid, None)
        if self._owns_process and self._process is not None:
            logger.info("🔴 Fermeture de Ryujinx...")
            try:
                self._process.terminate()    # Envoie SIGTERM (fermeture propre)
                self._process.wait(timeout=5)  # Attend max 5 secondes
                logger.info("✅ Ryujinx fermé proprement.")
            except subprocess.TimeoutExpired:
                logger.warning("Ryujinx ne répond pas, forçage de la fermeture...")
                self._process.kill()  # Force SIGKILL
                self._process.wait()
            except Exception as e:
                logger.error(f"Erreur lors de la fermeture : {e}")
            finally:
                self._process = None
                self._owns_process = False
        elif self._adopted_pid is not None:
            logger.info("ℹ️  Ryujinx adopté laissé ouvert — ferme-le toi-même si besoin.")
            self._adopted_pid = None

    def is_running(self) -> bool:
        """Vérifie si Ryujinx tourne encore (lancé par nous OU adopté)."""
        if self._process is not None:
            if self._process.poll() is None:
                return True
            # Le process qu'on avait lancé est mort : on nettoie la référence
            self._process = None
            self._owns_process = False

        if self._adopted_pid is not None:
            return psutil.pid_exists(self._adopted_pid)

        return False

    def restart(self) -> bool:
        """Redémarre Ryujinx (utile après un crash)."""
        logger.info("🔄 Redémarrage de Ryujinx...")
        self.close()
        time.sleep(2)  # Petit délai pour laisser le système libérer les ressources
        return self.launch()

    def get_pid(self) -> Optional[int]:
        """Retourne le PID du processus Ryujinx (lancé par nous ou adopté)."""
        if self._process is not None:
            return self._process.pid
        return self._adopted_pid

    def get_memory_usage_mb(self) -> float:
        """Retourne la RAM utilisée par Ryujinx en mégaoctets."""
        pid = self.get_pid()
        if pid is None:
            return 0.0
        try:
            process = psutil.Process(pid)
            # rss = Resident Set Size (mémoire physique réellement utilisée)
            return process.memory_info().rss / (1024 * 1024)
        except psutil.NoSuchProcess:
            return 0.0
