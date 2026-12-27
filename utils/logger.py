#SmashRL - Logger
# /utils/logger.py
#================
#Système de logs centralisé pour tout le projet.#

###En Python, le module `logging` est l'équivalent de Console.WriteLine() en C#,
#mais avec des niveaux (DEBUG, INFO, WARNING, ERROR) et des couleurs.

import logging
import os
from datetime import datetime
import colorlog  # Logs colorés dans le terminal


def get_logger(name: str, log_dir: str = "logs/", level: str = "INFO") -> logging.Logger:
    """
    Crée et retourne un logger configuré pour un module donné.

    En C# tu ferais : private static readonly ILogger _logger = ...
    Ici c'est la même idée mais en Python.

    Args:
        name    : Nom du logger (généralement __name__ du module)
        log_dir : Dossier où sauvegarder les logs
        level   : Niveau minimum affiché ("DEBUG", "INFO", "WARNING", "ERROR")

    Returns:
        Un logger configuré avec affichage console + fichier

    Exemple:
        logger = get_logger(__name__)
        logger.info("Démarrage de l'entraînement")
        logger.warning("Mémoire faible")
        logger.error("Erreur critique !")
    """

    # Crée le dossier logs/ s'il n'existe pas
    os.makedirs(log_dir, exist_ok=True)

    # Récupère ou crée le logger avec ce nom
    logger = logging.getLogger(name)

    # Évite d'ajouter des handlers en double si le logger existe déjà
    if logger.handlers:
        return logger

    # Convertit la string "INFO" en constante logging.INFO
    log_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(log_level)

    # --- Handler 1 : Affichage coloré dans le terminal ---
    console_handler = colorlog.StreamHandler()
    console_handler.setLevel(log_level)
    console_format = colorlog.ColoredFormatter(
        "%(log_color)s[%(asctime)s] [%(name)s] [%(levelname)s]%(reset)s %(message)s",
        datefmt="%H:%M:%S",
        log_colors={
            "DEBUG":    "cyan",
            "INFO":     "green",
            "WARNING":  "yellow",
            "ERROR":    "red",
            "CRITICAL": "bold_red",
        }
    )
    console_handler.setFormatter(console_format)

    # --- Handler 2 : Écriture dans un fichier horodaté ---
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(log_dir, f"smashrl_{timestamp}.log")
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)  # Tout sauvegarder dans le fichier
    file_format = logging.Formatter(
        "[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(file_format)

    # Attache les deux handlers au logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger