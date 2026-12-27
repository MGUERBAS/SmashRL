"""
SmashRL - Arrêt propre demandé par FSmashRL
===========================================
Le bouton « Arrêter » de FSmashRL tuait Python d'un coup : le bloc
`except KeyboardInterrupt` de ai/train.py (qui sauvegarde le checkpoint)
ne s'exécutait jamais et on perdait tout depuis la dernière sauvegarde
périodique, jusqu'à ~1 h d'entraînement (constaté le 2026-12-21).

FSmashRL donne maintenant au script un chemin de fichier dans la variable
d'environnement SMASHRL_STOP_FILE :
  - <chemin>.pret : créé ici quand l'entraînement sait sauvegarder à
    l'arrêt. Absent -> FSmashRL tue le script comme avant.
  - <chemin>      : créé par FSmashRL pour demander l'arrêt.

Sans cette variable (lancement depuis un terminal) tout est inactif et
Ctrl+C marche comme d'habitude.
"""

import os
import time
from pathlib import Path

STOP_FILE_ENV_VAR = "SMASHRL_STOP_FILE"

# Le fichier n'est relu que toutes les 0,2 s : verifier() est appelé à
# chaque step de chaque env.
_INTERVALLE_S = 0.2

_chemin = os.environ.get(STOP_FILE_ENV_VAR, "")
_demande = False
_prochaine_lecture = 0.0


class ArretDemande(KeyboardInterrupt):
    """Même chemin que Ctrl+C : sauvegarde puis fermeture des envs."""


def activer() -> None:
    """Signale à FSmashRL qu'un arrêt demandé maintenant sera sauvegardé."""
    if _chemin:
        Path(_chemin + ".pret").touch()


def desactiver() -> None:
    """Il n'y a plus rien à sauvegarder : FSmashRL peut tuer le script."""
    if _chemin:
        Path(_chemin + ".pret").unlink(missing_ok=True)


def demande() -> bool:
    """True dès que FSmashRL a demandé l'arrêt."""
    global _demande, _prochaine_lecture
    if _demande or not _chemin:
        return _demande
    maintenant = time.monotonic()
    if maintenant >= _prochaine_lecture:
        _prochaine_lecture = maintenant + _INTERVALLE_S
        _demande = os.path.exists(_chemin)
    return _demande


def verifier() -> None:
    """Lève ArretDemande si l'arrêt a été demandé."""
    if demande():
        raise ArretDemande()
