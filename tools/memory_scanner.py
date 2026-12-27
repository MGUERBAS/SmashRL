"""
SmashRL - Memory Scanner
========================
Script interactif pour trouver automatiquement les adresses mémoire
de Super Smash Bros Ultimate dans le processus Ryujinx.

Comment ça marche :
    1. S'attache au processus Ryujinx
    2. Trouve la base address de la RAM Switch émulée (~4 Go)
    3. Scanne la mémoire pour trouver les offsets des valeurs du jeu
    4. Sauvegarde les résultats dans un fichier YAML

Utilisation :
    Lance une partie dans Ryujinx AVANT de lancer ce script.
    Le script te guidera étape par étape.

    py -3.13 tools/memory_scanner.py

⚠️  Ce script doit tourner en ADMINISTRATEUR sur Windows
    (nécessaire pour lire la mémoire d'un autre processus).
"""

import os
import sys
import struct
import time
import ctypes
import yaml
import pymem
import pymem.process
import pymem.memory
from pathlib import Path
from typing import Optional, List, Tuple

# Ajoute la racine du projet au path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.logger import get_logger

logger = get_logger(__name__, level="DEBUG")

# Nom du processus Ryujinx dans le gestionnaire des tâches
RYUJINX_PROCESS = "Ryujinx.exe"

# Taille minimale d'une région mémoire pour être considérée comme la RAM Switch
# La Switch a 4 Go de RAM → on cherche une région d'au moins 1 Go
MIN_SWITCH_RAM_SIZE = 0x40000000  # 1 Go en bytes

# Taille de chunk pour lire la mémoire par morceaux (évite les OOM)
CHUNK_SIZE = 0x1000000  # 16 Mo par chunk

# Fichier de sortie
OUTPUT_FILE = "config/memory_addresses.yaml"

# ------------------------------------------------------------------ #
#  IDs des action states documentés (source : Smashboards)            #
#  Communs à tous les personnages de Smash Bros                       #
# ------------------------------------------------------------------ #
ACTION_STATE_IDS = {
    # Morts
    0x0000: "DeadDown",
    0x0001: "DeadLeft",
    0x0002: "DeadRight",
    0x0003: "DeadUp",
    0x0004: "DeadUpStar",
    # Spawn
    0x000C: "Rebirth",
    0x000D: "RebirthWait",
    # Déplacements au sol
    0x000E: "Wait",          # Immobile debout ← état de référence pour le scan
    0x000F: "WalkSlow",
    0x0010: "WalkMiddle",
    0x0011: "WalkFast",
    0x0012: "Turn",
    0x0013: "TurnRun",
    0x0014: "Dash",
    0x0015: "Run",
    0x0016: "RunDirect",
    0x0017: "RunBrake",
    # Sauts
    0x0018: "KneeBend",      # Début d'animation de saut
    0x0019: "JumpF",         # Premier saut vers l'avant
    0x001A: "JumpB",         # Premier saut vers l'arrière
    0x001B: "JumpAerialF",   # Double saut avant
    0x001C: "JumpAerialB",   # Double saut arrière
    # Chutes
    0x001D: "Fall",
    0x001E: "FallF",
    0x001F: "FallB",
    0x0020: "FallAerial",
    # Landing
    0x0025: "LandLight",
    0x0026: "LandHeavy",
    0x0027: "LandNoAtk",
    # Accroupi
    0x0028: "SquatDown",
    0x0029: "Squat",
    0x002A: "SquatUp",
    # Attaques
    0x0036: "Attack11",      # Jab 1
    0x0037: "Attack12",      # Jab 2
    0x0038: "Attack13",      # Jab 3
    0x003C: "AttackS3Hi",    # F-tilt haut
    0x003D: "AttackS3",      # F-tilt
    0x003E: "AttackS3Lw",    # F-tilt bas
    0x003F: "AttackHi3",     # U-tilt
    0x0040: "AttackLw3",     # D-tilt
    0x0041: "AttackS4Hi",    # F-smash haut
    0x0042: "AttackS4",      # F-smash
    0x0043: "AttackS4Lw",    # F-smash bas
    0x0044: "AttackHi4",     # U-smash
    0x0045: "AttackLw4",     # D-smash
    # Aériens
    0x0052: "AttackAirN",    # Nair
    0x0053: "AttackAirF",    # Fair
    0x0054: "AttackAirB",    # Bair
    0x0055: "AttackAirHi",   # Uair
    0x0056: "AttackAirLw",   # Dair
    # Bouclier / esquives
    0x00B3: "GuardOn",       # Activation bouclier
    0x00B4: "Guard",         # Bouclier actif
    0x00B5: "GuardOff",      # Désactivation bouclier
    0x00B6: "GuardSetOff",
    0x00BD: "EscapeF",       # Roulade avant
    0x00BE: "EscapeB",       # Roulade arrière
    0x00BF: "EscapeAir",     # Air dodge
    0x00BC: "Escape",        # Spot dodge
    # Grab
    0x00D4: "Catch",         # Grab
    0x00D6: "CatchWait",     # Holding
    # Hitstun
    0x004B: "DamageFly",     # En l'air après un coup
    0x004C: "DamageFlyRoll",
    # Spécials communs
    0x00B1: "SpecialN",
    0x00B2: "SpecialS",
}

# IDs utiles pour le scan (états faciles à reproduire volontairement)
SCAN_STATES = {
    "Wait":       0x000E,  # Immobile debout
    "WalkSlow":   0x000F,
    "WalkMiddle": 0x0010,
    "WalkFast":   0x0011,
    "Dash":       0x0014,
    "KneeBend":   0x0018,
    "JumpF":      0x0019,
    "Fall":       0x001D,
    "Guard":      0x00B4,
}


# ------------------------------------------------------------------ #
#  Structures Windows pour VirtualQueryEx                             #
#  Nécessaires pour lister les régions mémoire du processus          #
# ------------------------------------------------------------------ #

class MEMORY_BASIC_INFORMATION(ctypes.Structure):
    """Structure Windows pour VirtualQueryEx."""
    _fields_ = [
        ("BaseAddress",       ctypes.c_ulonglong),
        ("AllocationBase",    ctypes.c_ulonglong),
        ("AllocationProtect", ctypes.c_ulong),
        ("RegionSize",        ctypes.c_ulonglong),
        ("State",             ctypes.c_ulong),
        ("Protect",           ctypes.c_ulong),
        ("Type",              ctypes.c_ulong),
    ]

MEM_COMMIT  = 0x1000   # Région mémoire allouée
PAGE_READWRITE = 0x04  # Lisible et writable


class MemoryScanner:
    """
    Scanner de mémoire interactif pour trouver les adresses Smash Bros.

    Processus complet :
        scanner = MemoryScanner()
        scanner.attach()
        scanner.find_switch_ram_base()
        scanner.scan_value("p1_damage", expected_value=0.0, value_type="float")
        # → Prends un coup dans le jeu (12%)
        scanner.narrow_scan("p1_damage", new_value=12.0)
        scanner.save_results()
    """

    def __init__(self):
        self._pm: Optional[pymem.Pymem] = None
        self._process_handle = None
        self._switch_ram_base: int = 0
        self._switch_ram_size: int = 0

        # Dictionnaire : nom_valeur → liste d'adresses candidates
        # Au début du scan, il y a des milliers de candidats
        # Après plusieurs narrow_scan, il en reste 1 ou 2
        self._candidates: dict = {}

        # Résultats finaux : nom_valeur → offset depuis la base
        self._found_offsets: dict = {}

    # ------------------------------------------------------------------ #
    #  Attachement au processus                                           #
    # ------------------------------------------------------------------ #

    def attach(self) -> bool:
        """
        S'attache au processus Ryujinx.

        Returns:
            True si l'attachement a réussi
        """
        # Vérifie les droits administrateur
        if not self._is_admin():
            logger.error("❌ Ce script doit être lancé en ADMINISTRATEUR !")
            logger.error("   Clic droit sur le terminal → 'Exécuter en tant qu'administrateur'")
            return False

        try:
            self._pm = pymem.Pymem(RYUJINX_PROCESS)
            self._process_handle = self._pm.process_handle
            logger.info(f"✅ Attaché à {RYUJINX_PROCESS} (PID: {self._pm.process_id})")
            return True

        except pymem.exception.ProcessNotFound:
            logger.error(f"❌ {RYUJINX_PROCESS} introuvable.")
            logger.error("   Lance Ryujinx avec une partie en cours, puis relance ce script.")
            return False
        except Exception as e:
            logger.error(f"❌ Erreur d'attachement : {e}")
            return False

    # ------------------------------------------------------------------ #
    #  Trouver la base address de la RAM Switch                          #
    # ------------------------------------------------------------------ #

    def find_switch_ram_base(self) -> bool:
        """
        Trouve l'adresse de base de la RAM Switch émulée dans Ryujinx.

        Ryujinx alloue un grand bloc mémoire continu pour émuler la RAM
        de la Switch (~4 Go). On cherche la plus grande région mémoire
        accessible en lecture/écriture dans le processus.

        Returns:
            True si la base address a été trouvée
        """
        logger.info("🔍 Recherche de la base address de la RAM Switch...")

        regions = self._enumerate_memory_regions()
        logger.info(f"   {len(regions)} régions mémoire trouvées dans Ryujinx")

        # Cherche les grandes régions contiguës
        # La RAM Switch est typiquement la plus grande région RW du processus
        large_regions = [
            (base, size) for base, size in regions
            if size >= MIN_SWITCH_RAM_SIZE
        ]

        if not large_regions:
            logger.error("❌ Aucune grande région mémoire trouvée.")
            logger.error("   Ryujinx est-il en train de faire tourner le jeu ?")
            return False

        logger.info(f"   {len(large_regions)} grande(s) région(s) trouvée(s) :")
        for i, (base, size) in enumerate(large_regions):
            logger.info(f"   [{i}] Base: 0x{base:016X} | Taille: {size / (1024**3):.2f} Go")

        if len(large_regions) == 1:
            self._switch_ram_base = large_regions[0][0]
            self._switch_ram_size = large_regions[0][1]
        else:
            # Si plusieurs grandes régions, prendre la plus grande
            large_regions.sort(key=lambda x: x[1], reverse=True)
            self._switch_ram_base = large_regions[0][0]
            self._switch_ram_size = large_regions[0][1]
            logger.info(f"   → Sélection automatique de la plus grande région")

        logger.info(
            f"✅ Base address trouvée : 0x{self._switch_ram_base:016X} "
            f"({self._switch_ram_size / (1024**3):.2f} Go)"
        )
        return True

    # ------------------------------------------------------------------ #
    #  Scan initial d'une valeur                                         #
    # ------------------------------------------------------------------ #

    def scan_value(self, name: str, expected_value: float,
                   value_type: str = "float",
                   tolerance: float = None) -> int:
        """
        Scan initial : cherche toutes les adresses contenant la valeur donnée.

        Args:
            name           : Nom de la valeur (ex: "p1_damage")
            expected_value : Valeur attendue (ex: 24.5)
            value_type     : "float" ou "int"
            tolerance      : Marge d'erreur pour les floats.
                             None = valeur par défaut selon le type :
                               - positions  → 5.0  (valeurs qui bougent vite)
                               - autres     → 0.05 (valeurs stables en pause)

        Returns:
            Nombre d'adresses candidates trouvées
        """
        if tolerance is None:
            tolerance = 5.0 if "pos" in name else 0.05

        MAX_CANDIDATES = 500_000

        logger.info(
            f"🔍 Scan initial de '{name}' = {expected_value} "
            f"({value_type}, tolérance ±{tolerance})..."
        )

        candidates = []
        total_chunks = self._switch_ram_size // CHUNK_SIZE

        for chunk_idx in range(total_chunks):

            if len(candidates) >= MAX_CANDIDATES:
                logger.warning(
                    f"   ⚠️  Trop de candidats ({len(candidates):,}), scan tronqué. "
                    f"Les narrow_scan réduiront ça."
                )
                break

            offset  = chunk_idx * CHUNK_SIZE
            address = self._switch_ram_base + offset

            try:
                data = self._pm.read_bytes(address, CHUNK_SIZE)
            except Exception:
                continue

            step = 4
            for i in range(0, len(data) - step, step):
                raw = data[i:i + step]
                try:
                    if value_type == "float":
                        val = struct.unpack("<f", raw)[0]
                        if abs(val - expected_value) < tolerance:
                            candidates.append(address + i)
                    elif value_type == "int":
                        val = struct.unpack("<i", raw)[0]
                        if val == int(expected_value):
                            candidates.append(address + i)
                except struct.error:
                    continue

            if chunk_idx % 10 == 0:
                print(
                    f"\r   Progression : {(chunk_idx/total_chunks)*100:.0f}% "
                    f"| Candidats : {len(candidates):,}",
                    end="", flush=True
                )

        print()
        self._candidates[name] = candidates
        logger.info(f"   {len(candidates):,} adresses candidates pour '{name}'")
        return len(candidates)

    # ------------------------------------------------------------------ #
    #  Rétrécissement des candidats                                       #
    # ------------------------------------------------------------------ #

    def narrow_scan(self, name: str, new_value: float,
                    value_type: str = "float",
                    tolerance: float = None) -> int:
        """
        Réduit les candidats en gardant uniquement ceux qui ont la nouvelle valeur.

        Args:
            name       : Nom de la valeur
            new_value  : Nouvelle valeur dans le jeu
            value_type : "float" ou "int"
            tolerance  : Marge d'erreur. None = auto selon le nom :
                           - positions → 2.0
                           - autres    → 0.1

        Returns:
            Nombre de candidats restants
        """
        if tolerance is None:
            tolerance = 2.0 if "pos" in name else 0.1

        if name not in self._candidates:
            logger.error(f"'{name}' n'a pas encore été scanné. Lance scan_value() d'abord.")
            return 0

        old_candidates = self._candidates[name]
        new_candidates = []

        logger.info(
            f"🔍 Rétrécissement de '{name}' : "
            f"{len(old_candidates)} candidats → cherche {new_value} "
            f"(tolérance ±{tolerance})..."
        )

        for address in old_candidates:
            try:
                raw = self._pm.read_bytes(address, 4)
                if value_type == "float":
                    val = struct.unpack("<f", raw)[0]
                    if abs(val - new_value) < tolerance:
                        new_candidates.append(address)
                elif value_type == "int":
                    val = struct.unpack("<i", raw)[0]
                    if val == int(new_value):
                        new_candidates.append(address)
            except Exception:
                continue

        self._candidates[name] = new_candidates
        logger.info(f"   {len(new_candidates)} candidats restants pour '{name}'")

        if len(new_candidates) == 1:
            address = new_candidates[0]
            offset  = address - self._switch_ram_base
            self._found_offsets[name] = offset
            logger.info(f"✅ '{name}' trouvé ! Adresse: 0x{address:016X} | Offset: 0x{offset:08X}")

        return len(new_candidates)

    def confirm_address(self, name: str, candidate_index: int = 0):
        """
        Confirme manuellement un candidat quand plusieurs restent.

        Args:
            name            : Nom de la valeur
            candidate_index : Index du bon candidat dans la liste
        """
        if name not in self._candidates or not self._candidates[name]:
            logger.error(f"Aucun candidat pour '{name}'")
            return

        address = self._candidates[name][candidate_index]
        offset  = address - self._switch_ram_base
        self._found_offsets[name] = offset
        logger.info(f"✅ '{name}' confirmé | Offset: 0x{offset:08X}")

    # ------------------------------------------------------------------ #
    #  Lecture en temps réel (pour vérifier)                              #
    # ------------------------------------------------------------------ #

    def read_live(self, name: str, value_type: str = "float"):
        """
        Lit la valeur en temps réel pour vérifier qu'elle est correcte.

        Args:
            name       : Nom de la valeur (doit être dans _found_offsets)
            value_type : "float" ou "int"
        """
        if name not in self._found_offsets:
            logger.error(f"'{name}' pas encore trouvé.")
            return

        offset  = self._found_offsets[name]
        address = self._switch_ram_base + offset

        try:
            raw = self._pm.read_bytes(address, 4)
            if value_type == "float":
                val = struct.unpack("<f", raw)[0]
            else:
                val = struct.unpack("<i", raw)[0]
            logger.info(f"[LIVE] {name} = {val}")
            return val
        except Exception as e:
            logger.error(f"Erreur de lecture : {e}")
            return None

    def monitor_live(self, names_types: dict, duration: float = 10.0):
        """
        Affiche les valeurs en temps réel pendant N secondes.

        Args:
            names_types : Dict {"nom": "type"} ex: {"p1_damage": "float"}
            duration    : Durée de monitoring en secondes
        """
        logger.info(f"📺 Monitoring en temps réel ({duration}s) — appuie Ctrl+C pour arrêter")
        start = time.time()
        try:
            while time.time() - start < duration:
                values = {}
                for name, vtype in names_types.items():
                    if name in self._found_offsets:
                        val = self.read_live(name, vtype)
                        if val is not None:
                            values[name] = val
                if values:
                    print("\r" + " | ".join(f"{k}={v:.1f}" for k, v in values.items()), end="")
                time.sleep(1 / 60)  # 60 Hz
        except KeyboardInterrupt:
            pass
        print()

    # ------------------------------------------------------------------ #
    #  Sauvegarde des résultats                                           #
    # ------------------------------------------------------------------ #

    def save_results(self, output_path: str = OUTPUT_FILE):
        """
        Sauvegarde les offsets trouvés dans un fichier YAML.

        On ne sauvegarde que les ANCRES (p1_damage, p1_stocks, p2_stocks)
        — les champs dérivés (facing, pos_x, pos_y, p2_damage...) sont
        recalculés automatiquement par memory_reader.py à chaque chargement
        via le pattern fixe de la structure mémoire SSBU.

        Champs dérivés automatiquement depuis p1_damage :
            p1_facing = p1_damage - 0x10
            p1_pos_x  = p1_damage - 0x30
            p1_pos_y  = p1_damage + 0x14
            p2_*      = p1_* + 0x60
        """
        if not self._found_offsets:
            logger.warning("Aucun offset trouvé à sauvegarder.")
            return

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Champs dérivés — jamais sauvegardés, toujours recalculés
        DERIVED = {
            "p1_facing", "p1_pos_x", "p1_pos_y",
            "p2_damage", "p2_facing", "p2_pos_x", "p2_pos_y",
        }

        anchors_only = {
            name: offset
            for name, offset in self._found_offsets.items()
            if name not in DERIVED
        }

        data = {
            "offsets": {
                name: hex(offset)
                for name, offset in anchors_only.items()
            }
        }

        with open(output_path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)

        logger.info(f"💾 Résultats sauvegardés dans {output_path}")
        logger.info(f"   {len(anchors_only)} ancre(s) sauvegardée(s) :")
        for name, offset in anchors_only.items():
            logger.info(f"   {name:20s} → 0x{offset:08X}")
        if DERIVED & set(self._found_offsets):
            logger.info(f"   (champs dérivés non sauvegardés — recalculés au chargement)")

    # ------------------------------------------------------------------ #
    #  Exploration du voisinage d'une adresse connue                      #
    # ------------------------------------------------------------------ #

    def explore_neighborhood(self, anchor_name: str,
                             window: int = 0x800,
                             value_type: str = "float",
                             value_range: Tuple[float, float] = (-300.0, 400.0)) -> dict:
        """
        Explore les octets autour d'une adresse déjà connue pour trouver
        d'autres valeurs du jeu dans la même structure mémoire.

        C'est l'approche recommandée dès qu'on connaît déjà UNE adresse
        fiable d'un joueur (typiquement p{n}_damage) : toutes les autres
        valeurs de ce joueur (position, facing, action_state, bouclier...)
        vivent dans la même structure mémoire, donc à proximité immédiate.
        Explorer ce voisinage évite de scanner toute la RAM (qui contient
        des centaines de milliers de faux positifs pour des valeurs aussi
        communes que 1.0, -1.0, ou un petit entier comme 14).

        Stratégie :
          1. Part de l'offset d'anchor_name (ex: p1_damage)
          2. Lit tous les floats OU ints dans ±window octets autour
          3. Filtre ceux qui tombent dans value_range (plausibilité)
          4. Retourne les candidats pour narrowing ultérieur

        Args:
            anchor_name : Nom d'une adresse déjà trouvée (ex: "p1_damage")
            window      : Nombre d'octets à explorer de chaque côté
            value_type  : "float" ou "int" — type à interpréter à chaque offset
            value_range : (min, max) plausibles pour filtrer le bruit

        Returns:
            Dict {offset_relatif: valeur} des candidats trouvés
        """
        if anchor_name not in self._found_offsets:
            logger.error(f"'{anchor_name}' n'est pas encore trouvé.")
            return {}

        anchor_offset  = self._found_offsets[anchor_name]
        anchor_address = self._switch_ram_base + anchor_offset

        # Plage à lire autour de l'ancre
        start_addr = anchor_address - window
        end_addr   = anchor_address + window
        size       = end_addr - start_addr

        logger.info(
            f"🔎 Exploration du voisinage de '{anchor_name}' "
            f"(±0x{window:X} octets = {size} bytes, type={value_type})..."
        )

        try:
            data = self._pm.read_bytes(start_addr, size)
        except Exception as e:
            logger.error(f"Impossible de lire le voisinage : {e}")
            return {}

        candidates = {}
        val_min, val_max = value_range
        fmt = "<f" if value_type == "float" else "<i"

        # Scan octet par octet (pas d'alignement forcé)
        for i in range(0, len(data) - 4):
            raw = data[i:i + 4]
            try:
                val = struct.unpack(fmt, raw)[0]
            except struct.error:
                continue

            if value_type == "float" and val != val:  # NaN check
                continue

            # Filtre les valeurs hors de la plage plausible
            if not (val_min <= val <= val_max):
                continue

            # Calcule l'offset relatif par rapport à l'ancre
            rel_offset = (start_addr + i) - anchor_address
            candidates[rel_offset] = val

        logger.info(f"   {len(candidates)} valeurs dans la plage plausible trouvées")
        return candidates


    def explore_known_neighborhoods(self, anchor_names: List[str], window: int = 0x1000,
                                    value_type: str = "float",
                                    value_range: Tuple[float, float] = (0.0, 60.0)) -> dict:
        """
        Lit la mémoire autour de CHAQUE ancre connue et fusionne les résultats.

        Clé = adresse absolue → si deux ancres couvrent la même adresse,
        on garde la valeur (pas de doublon). Pas d'alignement forcé : on
        scanne octet par octet pour ne rater aucun champ.

        Args:
            anchor_names : Noms des ancres déjà trouvées (ex: ["p1_damage", "p1_pos_x"])
            window       : Octets explorés de chaque côté de chaque ancre
            value_type   : "float" ou "int"
            value_range  : (min, max) pour filtrer le bruit

        Returns:
            Dict {adresse_absolue: valeur} — union de tous les voisinages
        """
        valid_anchors = [a for a in anchor_names if a in self._found_offsets]
        if not valid_anchors:
            return {}

        merged: dict[int, float] = {}
        fmt = "<f" if value_type == "float" else "<i"
        val_min, val_max = value_range

        for anchor_name in valid_anchors:
            anchor_addr = self._switch_ram_base + self._found_offsets[anchor_name]
            start_addr  = anchor_addr - window
            size        = window * 2

            try:
                data = self._pm.read_bytes(start_addr, size)
            except Exception as e:
                logger.debug(f"   Lecture voisinage '{anchor_name}' échouée : {e}")
                continue

            # Scan octet par octet — pas d'alignement forcé
            for i in range(0, len(data) - 4):
                raw = data[i:i + 4]
                try:
                    val = struct.unpack(fmt, raw)[0]
                except struct.error:
                    continue

                # Filtre NaN pour les floats
                if value_type == "float" and val != val:
                    continue

                if val_min <= val <= val_max:
                    abs_addr = start_addr + i
                    merged[abs_addr] = val

        logger.debug(
            f"   explore_known_neighborhoods({[a.split('_',1)[1] for a in valid_anchors]}, "
            f"±0x{window:X}) → {len(merged)} candidats"
        )
        return merged



    def _countdown(self, seconds: int, message: str = "Démarrage dans"):
        """
        Countdown non-bloquant à l'écran — remplace input() pour les phases
        où l'utilisateur doit garder une touche/bouton enfoncé en continu
        (ex: tenir le bouclier) sans pouvoir lâcher pour valider au clavier.

        Args:
            seconds : Nombre de secondes à décompter
            message : Texte affiché avant le compteur
        """
        for i in range(seconds, 0, -1):
            print(f"\r  {message} {i}s...   ", end="", flush=True)
            time.sleep(1)
        print("\r  GO ! Capture en cours...        ")

    def _ask_current_value(self, prompt: str) -> float:
        """Demande la valeur RÉELLE affichée en jeu (au lieu de la supposer)."""
        return _ask_float(prompt)



    def _monitor_until_decrease(self, candidates: dict[int, float],
                                value_type: str = "float",
                                duration: float = 4.0,
                                poll_interval: float = 1/30,
                                epsilon: float = 0.01) -> dict[int, float]:
        """
        Surveille des candidats EN TEMPS RÉEL (jeu non pausé) et garde
        uniquement ceux dont la valeur a strictement baissé entre le début
        et la fin de la fenêtre d'observation.

        Pourquoi pas de pause : certaines valeurs (comme la santé du
        bouclier) ne varient QUE pendant que le jeu tourne — les comparer
        entre deux instants où le jeu est en pause ne montre jamais de
        changement, peu importe ce qui s'est passé avant la pause. Il faut
        donc lire en continu pendant que l'action se déroule réellement.

        Args:
            candidates    : Dict {adresse_absolue: valeur_initiale}
            value_type    : "float" ou "int"
            duration      : Durée totale de surveillance en secondes
            poll_interval : Intervalle entre deux lectures
            epsilon       : Baisse minimale pour compter comme "a diminué"

        Returns:
            Dict {adresse_absolue: dernière_valeur_lue} des survivants
        """
        fmt = "<f" if value_type == "float" else "<i"
        min_seen: dict[int, float] = dict(candidates)
        last_seen: dict[int, float] = dict(candidates)

        start = time.time()
        while time.time() - start < duration:
            for address in list(last_seen.keys()):
                try:
                    raw = self._pm.read_bytes(address, 4)
                    val = struct.unpack(fmt, raw)[0]
                except Exception:
                    continue
                last_seen[address] = val
                if val < min_seen[address]:
                    min_seen[address] = val
            time.sleep(poll_interval)

        # Survit si la valeur minimale observée a baissé sous la valeur
        # initiale d'au moins epsilon — peu importe le timing exact
        survivors = {
            addr: last_seen[addr]
            for addr, initial_val in candidates.items()
            if min_seen[addr] < initial_val - epsilon
        }
        return survivors

    def find_positions_from_anchor(self, player: int = 1):
        """
        Trouve les positions X/Y d'un joueur via monitoring live du voisinage
        de son adresse de dégâts, avec des mouvements contrôlés.

        Stratégie en deux passes :
          Passe 1 — Trouver X :
            - Immobilise le perso
            - Snapshot de référence
            - Marche UNIQUEMENT vers la droite
            - Compare → les offsets qui augmentent fortement = candidats X

          Passe 2 — Trouver Y :
            - Même chose mais UNIQUEMENT saut vertical
            - Compare → les offsets qui augmentent = candidats Y

          Puis monitoring live pour confirmer visuellement.

        Args:
            player : 1 ou 2
        """
        anchor = f"p{player}_damage"
        if anchor not in self._found_offsets:
            logger.error(f"Trouve d'abord '{anchor}' avant les positions.")
            return

        name_x = f"p{player}_pos_x"
        name_y = f"p{player}_pos_y"
        need_x = name_x not in self._found_offsets
        need_y = name_y not in self._found_offsets

        if not need_x and not need_y:
            logger.info(f"[SKIP] '{name_x}' et '{name_y}' déjà trouvés — rien à faire.")
            return

        # ---------------------------------------------------------------- #
        #  PASSE 1 — Trouver X (mouvement horizontal contrôlé)             #
        # ---------------------------------------------------------------- #
        if need_x:
            print(f"\n  ═══ PASSE 1 : Recherche de pos_x pour P{player} ═══")
            print(f"  Mets P{player} IMMOBILE (CPU en pause ou perso figé).")
            print(f"  Ryujinx doit être en PAUSE.")
            input("  Prêt ? [Entrée]")

            snap_still = self.explore_neighborhood(anchor, window=0x1000)

            print(f"\n  Maintenant : dépauses, fais marcher P{player} UNIQUEMENT vers la droite")
            print(f"  pendant 1-2 secondes, puis repauses.")
            print(f"  ⚠️  Ne pas sauter — uniquement marcher à droite.")
            input("  En pause ? [Entrée]")

            snap_moved_x = self.explore_neighborhood(anchor, window=0x1000)

            # Candidats X : valeurs qui ont augmenté (marche droite = X croissant)
            candidates_x = {}
            for rel_off, val_still in snap_still.items():
                if rel_off in snap_moved_x:
                    val_after = snap_moved_x[rel_off]
                    delta = val_after - val_still  # Signé : on veut une augmentation
                    if delta > 2.0:  # A augmenté d'au moins 2 unités
                        candidates_x[rel_off] = (val_still, val_after, delta)

            if not candidates_x:
                print("  ❌ Aucun candidat X trouvé. Le perso s'est-il bien déplacé vers la droite ?")
                rel_off_x = None
            else:
                # Affiche les candidats triés par delta décroissant
                sorted_x = sorted(candidates_x.items(), key=lambda x: x[1][2], reverse=True)
                print(f"\n  {len(sorted_x)} candidat(s) X (ont augmenté lors du déplacement droite) :")
                print(f"  {'':>4} {'Offset rel.':>12} | {'Immobile':>10} | {'Après droite':>12} | {'Delta':>8}")
                print(f"  {'-'*4}-{'-'*12}-+-{'-'*10}-+-{'-'*12}-+-{'-'*8}")
                for i, (rel_off, (v1, v2, delta)) in enumerate(sorted_x[:15]):
                    print(f"  [{i:2d}] {rel_off:>+12} | {v1:>10.3f} | {v2:>12.3f} | {delta:>+8.3f}")

                # Validation de l'index
                while True:
                    try:
                        idx_x = int(input(f"\n  Index de X (0-{min(14, len(sorted_x)-1)}) ? : "))
                        if 0 <= idx_x < len(sorted_x):
                            break
                        print(f"  ⚠️  Entre un index entre 0 et {len(sorted_x)-1}")
                    except ValueError:
                        print("  ⚠️  Entre un nombre entier")

                rel_off_x = sorted_x[idx_x][0]
                abs_off_x = self._found_offsets[anchor] + rel_off_x
                self._found_offsets[name_x] = abs_off_x
                logger.info(f"✅ {name_x} → offset relatif {rel_off_x:+d} | absolu 0x{abs_off_x:08X}")
                self.save_results()
        else:
            logger.info(f"[SKIP] '{name_x}' déjà trouvé → 0x{self._found_offsets[name_x]:08X}")
            rel_off_x = self._found_offsets[name_x] - self._found_offsets[anchor]

        # ---------------------------------------------------------------- #
        #  PASSE 2 — Trouver Y (mouvement vertical contrôlé)               #
        # ---------------------------------------------------------------- #
        if need_y:
            print(f"\n  ═══ PASSE 2 : Recherche de pos_y pour P{player} ═══")
            print(f"  Remets P{player} IMMOBILE au sol. Ryujinx en PAUSE.")
            input("  Prêt ? [Entrée]")

            snap_grounded = self.explore_neighborhood(anchor, window=0x1000)

            print(f"\n  Maintenant : dépauses, fais SAUTER P{player} verticalement")
            print(f"  (sans se déplacer latéralement si possible), puis repauses en l'air.")
            print(f"  ⚠️  Ne pas marcher — uniquement sauter.")
            input("  En pause en l'air ? [Entrée]")

            snap_airborne = self.explore_neighborhood(anchor, window=0x1000)

            # Candidats Y : valeurs qui ont augmenté (saut = Y croissant)
            candidates_y = {}
            for rel_off, val_ground in snap_grounded.items():
                if rel_off in snap_airborne:
                    val_air = snap_airborne[rel_off]
                    delta = val_air - val_ground
                    if delta > 2.0:
                        candidates_y[rel_off] = (val_ground, val_air, delta)

            if not candidates_y:
                print("  ❌ Aucun candidat Y trouvé. Le perso a-t-il bien sauté ?")
                rel_off_y = None
            else:
                sorted_y = sorted(candidates_y.items(), key=lambda x: x[1][2], reverse=True)
                print(f"\n  {len(sorted_y)} candidat(s) Y (ont augmenté lors du saut) :")
                print(f"  {'':>4} {'Offset rel.':>12} | {'Au sol':>10} | {'En l air':>12} | {'Delta':>8}")
                print(f"  {'-'*4}-{'-'*12}-+-{'-'*10}-+-{'-'*12}-+-{'-'*8}")
                for i, (rel_off, (v1, v2, delta)) in enumerate(sorted_y[:15]):
                    print(f"  [{i:2d}] {rel_off:>+12} | {v1:>10.3f} | {v2:>12.3f} | {delta:>+8.3f}")

                while True:
                    try:
                        idx_y = int(input(f"\n  Index de Y (0-{min(14, len(sorted_y)-1)}) ? : "))
                        if 0 <= idx_y < len(sorted_y):
                            break
                        print(f"  ⚠️  Entre un index entre 0 et {len(sorted_y)-1}")
                    except ValueError:
                        print("  ⚠️  Entre un nombre entier")

                rel_off_y = sorted_y[idx_y][0]
                abs_off_y = self._found_offsets[anchor] + rel_off_y
                self._found_offsets[name_y] = abs_off_y
                logger.info(f"✅ {name_y} → offset relatif {rel_off_y:+d} | absolu 0x{abs_off_y:08X}")
                self.save_results()
        else:
            logger.info(f"[SKIP] '{name_y}' déjà trouvé → 0x{self._found_offsets[name_y]:08X}")
            rel_off_y = self._found_offsets[name_y] - self._found_offsets[anchor]

        # ---------------------------------------------------------------- #
        #  Monitoring live pour confirmer                                   #
        # ---------------------------------------------------------------- #
        monitor_fields = {}
        if rel_off_x is not None:
            monitor_fields[name_x] = rel_off_x
        if rel_off_y is not None:
            monitor_fields[name_y] = rel_off_y

        if monitor_fields:
            print(f"\n  ✅ Positions P{player} trouvées !")
            print(f"  Monitoring live 10 secondes pour confirmer...")
            print(f"  Dépauses et fais bouger P{player} dans tous les sens.")
            input("  [Entrée]")

            self._monitor_offsets_live(
                anchor_name=anchor,
                offsets=monitor_fields,
                duration=10.0
            )

        self.save_results()

    def find_extra_fields_from_anchor(self, player: int = 1):
        """
        Trouve facing, shield_health et action_state d'un joueur.

        Stratégie commune à tous les champs :
          1. Voisinage multi-ancres (union de tous les champs déjà connus
             du joueur) — fenêtre progressive 0x1000 → 0x80000
          2. Si vide même au max : fallback scan complet de la RAM
          3. Narrow par comportement live (sans aucune pause) :
               - shield_health : on détecte la baisse pendant qu'on tient ZL
               - facing        : deux snapshots en pause (simple flip ±1.0)
               - action_state  : snapshots en pause Wait→Walk→Jump
          4. Si plusieurs survivants : affiche la liste, choix manuel

        Shield health : valeur max documentée = 50 HP (SmashWiki, ssbwiki.com/Shield).
            On cherche les floats ≈50.0 (±2.0) dans le voisinage multi-ancres,
            puis on détecte la baisse en live pendant que ZL est enfoncé.

        Args:
            player : 1 ou 2
        """
        anchor = f"p{player}_damage"
        if anchor not in self._found_offsets:
            logger.error(f"Trouve d'abord '{anchor}' avant les champs supplémentaires.")
            return

        name_facing = f"p{player}_facing"
        name_shield = f"p{player}_shield_health"
        name_state  = f"p{player}_action_state"

        need_facing = name_facing not in self._found_offsets
        need_shield = name_shield not in self._found_offsets
        need_state  = name_state  not in self._found_offsets

        if not (need_facing or need_shield or need_state):
            logger.info(
                f"[SKIP] '{name_facing}', '{name_shield}' et '{name_state}' "
                f"déjà trouvés — rien à faire."
            )
            return

        print(f"\n  ═══ Champs supplémentaires P{player} ═══")

        # Helper : toutes les ancres connues de ce joueur à l'instant T
        def player_anchors() -> List[str]:
            candidates = [
                anchor,
                f"p{player}_pos_x", f"p{player}_pos_y",
                f"p{player}_facing",
            ]
            return [n for n in candidates if n in self._found_offsets]

        # Helper générique : voisinage multi-ancres avec élargissement progressif,
        # puis fallback scan RAM si rien n'est trouvé.
        def gather_candidates(
            field_name: str,
            target_val,           # float ou int selon value_type
            tolerance: float,     # marge autour de target_val
            value_range: Tuple,   # plage plausible pour filtrer le bruit
            value_type: str,
        ) -> dict:                # {adresse_absolue: valeur}
            anchors = player_anchors()
            window  = 0x1000

            while window <= 0x80000:
                merged = self.explore_known_neighborhoods(
                    anchors, window=window,
                    value_type=value_type, value_range=value_range
                )
                found = {
                    addr: val for addr, val in merged.items()
                    if abs(val - target_val) <= tolerance
                }
                logger.info(
                    f"   [{field_name}] voisinage ±0x{window:X} → "
                    f"{len(merged)} dans la plage, {len(found)} à ≈{target_val}"
                )
                if found:
                    return found
                window *= 4

            # Fallback : scan complet de la RAM
            logger.warning(
                f"   [{field_name}] rien dans le voisinage (même à ±0x80000) — "
                f"fallback scan RAM complet."
            )
            self.scan_value(
                field_name, expected_value=float(target_val),
                value_type=value_type, tolerance=tolerance
            )
            return {addr: float(target_val) for addr in self._candidates.get(field_name, [])}

        # Helper : sélection manuelle dans une liste de survivants
        def manual_pick(survivors: dict, field_name: str) -> Optional[int]:
            sorted_s = sorted(survivors.items())
            print(f"\n  {len(sorted_s)} candidat(s) restants pour '{field_name}' :")
            print(f"  {'':>4} {'Offset absolu':>12} | {'Valeur':>10}")
            print(f"  {'-'*4}-{'-'*12}-+-{'-'*10}")
            for i, (abs_addr, val) in enumerate(sorted_s[:20]):
                offset = abs_addr - self._switch_ram_base
                if isinstance(val, float):
                    val_str = f"{val:.3f}"
                else:
                    val_str = str(int(val))
                print(f"  [{i:2d}] 0x{offset:08X}   | {val_str:>10}")
            while True:
                try:
                    idx = int(input(f"  Index du bon candidat (0-{min(19, len(sorted_s)-1)}) ? : "))
                    if 0 <= idx < len(sorted_s):
                        return sorted_s[idx][0]
                    print(f"  ⚠️  Entre un index entre 0 et {min(19, len(sorted_s)-1)}")
                except ValueError:
                    print("  ⚠️  Entre un nombre entier")

        # ---------------------------------------------------------------- #
        #  1. Facing (-1.0 ou 1.0)                                          #
        # ---------------------------------------------------------------- #
        while need_facing:
            print(f"\n  [1/3] facing — direction du personnage (1.0=droite, -1.0=gauche)")
            print(f"  Mets la partie en PAUSE.")
            direction = input(f"  P{player} regarde à droite ou à gauche ? (d/g) : ").strip().lower()
            facing_val = 1.0 if direction != "g" else -1.0

            facing_candidates = gather_candidates(
                name_facing, facing_val, tolerance=0.05,
                value_range=(-1.5, 1.5), value_type="float"
            )

            if not facing_candidates:
                print("  ❌ Aucun candidat facing trouvé. On passe.")
                break
            else:
                print(f"\n  {len(facing_candidates)} candidat(s) — "
                      f"dépauses, retourne P{player} dans l'autre sens, repauses.")
                input("  En pause (autre direction) ? [Entrée]")

                new_facing = -facing_val
                anchors = player_anchors()
                snap_after = self.explore_known_neighborhoods(
                    anchors, window=0x80000,
                    value_type="float", value_range=(-1.5, 1.5)
                )
                survivors = {
                    addr: val for addr, val in facing_candidates.items()
                    if addr in snap_after and abs(snap_after[addr] - new_facing) < 0.05
                }

                if len(survivors) == 1:
                    abs_addr = next(iter(survivors))
                    offset = abs_addr - self._switch_ram_base
                    self._found_offsets[name_facing] = offset
                    logger.info(f"✅ {name_facing} → offset 0x{offset:08X}")
                elif len(survivors) > 1:
                    abs_addr = manual_pick(survivors, name_facing)
                    if abs_addr:
                        offset = abs_addr - self._switch_ram_base
                        self._found_offsets[name_facing] = offset
                        logger.info(f"✅ {name_facing} confirmé → offset 0x{offset:08X}")
                else:
                    print("  ❌ Aucun candidat n'a basculé correctement. Facing non trouvé.")
                    break

            if name_facing in self._found_offsets:
                self.save_results()
                # Vérification live — retourne False si l'utilisateur rejette
                print(f"  Conseil : retourne P{player} dans les deux sens pour voir ±1.0.")
                confirmed = self._verify_field_live(name_facing, value_type="float", duration=10.0)
                if confirmed:
                    need_facing = False  # Sort de la boucle
                # Si rejeté, _verify_field_live a déjà supprimé l'offset → on reboucle

        # ---------------------------------------------------------------- #
        #  2. Shield health — monitoring LIVE, sans aucune pause           #
        #                                                                   #
        #  Valeur documentée (SmashWiki) : 50 HP max dans SSBU.            #
        #  Tolérance ±2.0 pour les arrondis internes Ryujinx.              #
        # ---------------------------------------------------------------- #
        while need_shield:
            print(f"\n  [2/3] shield_health — santé du bouclier")
            print(f"  Valeur documentée (SmashWiki) : 50 HP au repos dans SSBU.")
            print(f"  On cherche les floats proches de 50.0 dans le voisinage")
            print(f"  de toutes les adresses déjà connues du joueur.")
            print(f"  Mets la partie en PAUSE, bouclier P{player} non activé.")
            input("  Prêt ? [Entrée]")
            # Valeur de repos confirmée : 50 HP (SmashWiki / ssbwiki.com/Shield)
            # Tolérance ±2.0 pour capturer d'éventuelles variations d'arrondi
            # interne de Ryujinx (ex: 50.0, 49.8, 50.3...).
            rest_val     = 50.0
            SHIELD_TOL   = 2.0
            SHIELD_RANGE = (46.0, 54.0)

            initial_candidates = gather_candidates(
                name_shield, rest_val, tolerance=SHIELD_TOL,
                value_range=SHIELD_RANGE, value_type="float"
            )

            if not initial_candidates:
                print("  ❌ Aucun candidat shield trouvé, même avec fallback RAM.")
                break
            else:
                print(f"\n  {len(initial_candidates)} candidat(s) shield à ≈{rest_val:.1f}.")
                print(f"")
                print(f"  IMPORTANT — le bouclier NE BAISSE QUE pendant que le jeu tourne.")
                print(f"  Stratégie :")
                print(f"    1. Dépauses le jeu")
                print(f"    2. Tiens ZL (bouclier) enfoncé pendant 5s SANS relâcher")
                print(f"    3. On lit la mémoire en continu — pas besoin de repauser")
                print(f"")
                print(f"  Prêt ? Appuie [Entrée] ici, PUIS dépauses immédiatement et tiens ZL.")
                input("  [Entrée]")

                survivors = initial_candidates
                for attempt in range(4):
                    print(f"  Capture {attempt+1}/4 — tiens ZL maintenant (5s)...")
                    new_survivors = self._monitor_until_decrease(
                        survivors, value_type="float", duration=5.0, epsilon=0.05
                    )

                    if len(new_survivors) == 1:
                        abs_addr = next(iter(new_survivors))
                        offset = abs_addr - self._switch_ram_base
                        self._found_offsets[name_shield] = offset
                        logger.info(f"✅ {name_shield} → offset 0x{offset:08X}")
                        break
                    elif len(new_survivors) == 0:
                        print(f"  Aucune baisse détectée. Assure-toi que le jeu tourne "
                              f"et que ZL est bien enfoncé (essai {attempt+1}/4).")
                        if attempt < 3:
                            print(f"  Relâche ZL pour recharger le bouclier, puis retiens-le.")
                            input("  Prêt pour un nouvel essai ? [Entrée]")
                    else:
                        print(f"  {len(new_survivors)} candidats restants après l'essai {attempt+1}.")
                        survivors = new_survivors
                        if attempt < 3:
                            print(f"  Relâche ZL, laisse le bouclier se recharger, puis retiens-le.")
                            input("  Prêt pour resserrer ? [Entrée]")
                else:
                    # Après 4 essais, si survivors > 1 : choix manuel
                    if name_shield not in self._found_offsets and len(survivors) > 1:
                        abs_addr = manual_pick(survivors, name_shield)
                        if abs_addr:
                            offset = abs_addr - self._switch_ram_base
                            self._found_offsets[name_shield] = offset
                            logger.info(f"✅ {name_shield} confirmé → offset 0x{offset:08X}")

            if name_shield in self._found_offsets:
                self.save_results()
                # Vérification live — l'utilisateur tient ZL pour voir descendre,
                # relâche pour voir remonter.
                print(f"  Conseil : tiens ZL pour voir descendre, relâche pour voir remonter vers 50.")
                confirmed = self._verify_field_live(name_shield, value_type="float", duration=10.0)
                if confirmed:
                    need_shield = False  # Sort de la boucle
                # Si rejeté, _verify_field_live a supprimé l'offset → on reboucle
            else:
                break  # Aucun candidat ou scan échoué → abandon propre


        # ---------------------------------------------------------------- #
        #  3. Action state — snapshots en pause Wait → Walk → Jump         #
        # ---------------------------------------------------------------- #
        while need_state:
            print(f"\n  [3/3] action_state — état interne du personnage")
            print(f"  Mets P{player} IMMOBILE debout (état 'Wait' = ID 14).")
            input("  En pause ? [Entrée]")

            WAIT_ID    = 14
            AS_RANGE   = (0, 600)

            state_candidates = gather_candidates(
                name_state, WAIT_ID, tolerance=0,
                value_range=AS_RANGE, value_type="int"
            )

            if not state_candidates:
                print(f"  ❌ Aucun candidat à l'état Wait(14), même avec fallback RAM.")
                break
            else:
                print(f"\n  {len(state_candidates)} candidat(s) à Wait(14).")
                print(f"  Dépauses, fais MARCHER P{player} lentement, repauses.")
                input("  En pause en train de marcher ? [Entrée]")

                anchors = player_anchors()
                snap_walk = self.explore_known_neighborhoods(
                    anchors, window=0x80000, value_type="int", value_range=AS_RANGE
                )
                # WalkSlow(15), WalkMiddle(16), WalkFast(17)
                survivors = {
                    addr: snap_walk[addr] for addr in state_candidates
                    if addr in snap_walk and snap_walk[addr] in (15, 16, 17)
                }

                if len(survivors) > 1:
                    print(f"  {len(survivors)} candidats. Dépauses, fais SAUTER P{player}, repauses.")
                    input("  En pause en l'air ? [Entrée]")
                    snap_jump = self.explore_known_neighborhoods(
                        anchors, window=0x80000, value_type="int", value_range=AS_RANGE
                    )
                    # JumpF(25=0x19), JumpB(26=0x1A), KneeBend(24=0x18)
                    jump_surv = {
                        addr: snap_jump[addr] for addr in survivors
                        if addr in snap_jump and snap_jump[addr] in (24, 25, 26)
                    }
                    if jump_surv:
                        survivors = jump_surv

                if len(survivors) == 1:
                    abs_addr = next(iter(survivors))
                    offset = abs_addr - self._switch_ram_base
                    self._found_offsets[name_state] = offset
                    logger.info(f"✅ {name_state} → offset 0x{offset:08X}")
                elif len(survivors) > 1:
                    abs_addr = manual_pick(survivors, name_state)
                    if abs_addr:
                        offset = abs_addr - self._switch_ram_base
                        self._found_offsets[name_state] = offset
                        logger.info(f"✅ {name_state} confirmé → offset 0x{offset:08X}")
                else:
                    print("  ❌ Aucun candidat n'a suivi Walk/Jump. action_state non trouvé.")
                    break

            if name_state in self._found_offsets:
                self.save_results()
                # Vérification live : en int, affiche l'ID en decimal ET hex
                # pour que l'utilisateur puisse vérifier (Wait=14, JumpF=25, etc.)
                print(f"  Conseil : bouge P{player} — immobile=14, marche=15/16/17, saut=25/26.")
                confirmed = self._verify_field_live(name_state, value_type="int", duration=10.0)
                if confirmed:
                    need_state = False  # Sort de la boucle
                # Si rejeté, _verify_field_live a supprimé l'offset → on reboucle
            else:
                break  # Scan échoué → abandon propre

        # ---------------------------------------------------------------- #
        #  Monitoring combiné final (optionnel — les champs ont déjà été   #
        #  vérifiés individuellement ci-dessus)                            #
        # ---------------------------------------------------------------- #
        found = self._found_offsets
        monitor_fields = {}
        for field in [name_facing, name_shield, name_state]:
            if field in found and anchor in found:
                rel_off = found[field] - found[anchor]
                monitor_fields[field] = rel_off

        if monitor_fields:
            answer = input(f"\n  Veux-tu un monitoring combiné final des {len(monitor_fields)} champs P{player} ? (o/n) : ").strip().lower()
            if answer == "o":
                print(f"  Dépauses, bouge le perso, active le bouclier, retourne-toi.")
                input("  [Entrée]")
                self._monitor_offsets_live(anchor_name=anchor, offsets=monitor_fields, duration=15.0)

    def _verify_field_live(self, field_name: str, value_type: str = "float",
                           duration: float = 10.0) -> bool:
        """
        Affiche la valeur d'un champ en temps réel pendant N secondes,
        puis demande à l'utilisateur de confirmer qu'elle est correcte.

        Si l'utilisateur répond non, l'offset est supprimé de _found_offsets
        pour permettre de relancer le scan depuis zéro.

        Args:
            field_name  : Nom du champ (doit être dans _found_offsets)
            value_type  : "float" ou "int" — pour l'affichage
            duration    : Durée du monitoring en secondes

        Returns:
            True si l'utilisateur confirme que la valeur est correcte,
            False si elle est invalide (offset supprimé dans ce cas).
        """
        if field_name not in self._found_offsets:
            return False

        offset  = self._found_offsets[field_name]
        address = self._switch_ram_base + offset
        fmt     = "<f" if value_type == "float" else "<i"

        print(f"\n  ── Vérification live de '{field_name}' ({duration:.0f}s) ──")
        print(f"  Offset : 0x{offset:08X}")
        print(f"  Dépauses le jeu et interagis pour voir la valeur changer.")
        input("  [Entrée pour démarrer]")

        start = time.time()
        try:
            while time.time() - start < duration:
                try:
                    raw = self._pm.read_bytes(address, 4)
                    val = struct.unpack(fmt, raw)[0]
                    if value_type == "float":
                        display = f"{val:+.3f}"
                    else:
                        display = f"{int(val):d}  (0x{int(val):04X})"
                    print(f"\r  {field_name} = {display}    ", end="", flush=True)
                except Exception as e:
                    print(f"\r  ERREUR lecture : {e}    ", end="", flush=True)
                time.sleep(1 / 30)
        except KeyboardInterrupt:
            pass
        print()

        answer = input(f"  La valeur de '{field_name}' semble-t-elle correcte ? (o/n) : ").strip().lower()
        if answer == "o":
            logger.info(f"✅ '{field_name}' confirmé par l'utilisateur.")
            return True
        else:
            logger.warning(f"❌ '{field_name}' rejeté — offset supprimé, on relance le scan.")
            del self._found_offsets[field_name]
            # Supprime aussi du YAML immédiatement pour ne pas polluer le fichier
            self.save_results()
            return False

    def _monitor_offsets_live(self, anchor_name: str,
                               offsets: dict, duration: float = 10.0):
        """
        Affiche en temps réel les valeurs à des offsets relatifs donnés.

        Args:
            anchor_name : Nom de l'ancre (ex: "p1_damage")
            offsets     : Dict {nom: offset_relatif}
            duration    : Durée en secondes
        """
        anchor_offset  = self._found_offsets[anchor_name]
        anchor_address = self._switch_ram_base + anchor_offset

        addresses = {
            name: anchor_address + rel_off
            for name, rel_off in offsets.items()
        }

        start = time.time()
        try:
            while time.time() - start < duration:
                parts = []
                for name, address in addresses.items():
                    try:
                        raw = self._pm.read_bytes(address, 4)
                        val = struct.unpack("<f", raw)[0]
                        parts.append(f"{name}={val:+.2f}")
                    except Exception:
                        parts.append(f"{name}=ERR")
                print("\r  " + " | ".join(parts) + "    ", end="", flush=True)
                time.sleep(1 / 30)
        except KeyboardInterrupt:
            pass
        print()

    # ------------------------------------------------------------------ #
    #  Méthodes privées                                                    #
    # ------------------------------------------------------------------ #

    def _enumerate_memory_regions(self) -> List[Tuple[int, int]]:
        """
        Liste toutes les régions mémoire accessibles du processus Ryujinx.

        Utilise VirtualQueryEx (API Windows) pour parcourir l'espace mémoire.

        Returns:
            Liste de (base_address, size) pour chaque région RW committée
        """
        regions = []
        address = 0
        mbi     = MEMORY_BASIC_INFORMATION()
        mbi_size = ctypes.sizeof(mbi)

        while True:
            result = ctypes.windll.kernel32.VirtualQueryEx(
                self._process_handle,
                ctypes.c_ulonglong(address),
                ctypes.byref(mbi),
                mbi_size,
            )

            if not result:
                break

            # Garde uniquement les régions committées et lisibles/writables
            if mbi.State == MEM_COMMIT and mbi.Protect == PAGE_READWRITE:
                regions.append((mbi.BaseAddress, mbi.RegionSize))

            # Passe à la région suivante
            address = mbi.BaseAddress + mbi.RegionSize

            # Limite à l'espace adressable 64 bits
            if address >= 0x7FFFFFFFFFFF:
                break

        return regions

    def _is_admin(self) -> bool:
        """Vérifie si le script tourne avec les droits administrateur."""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except Exception:
            return False


# ------------------------------------------------------------------ #
#  Script interactif                                                   #
# ------------------------------------------------------------------ #

def _ask_float(prompt: str) -> float:
    """Demande un float à l'utilisateur avec validation."""
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("   ⚠️  Entre un nombre valide (ex: 24.5)")


def _narrow_until_found(scanner: MemoryScanner, name: str,
                        value: float, value_type: str = "float",
                        max_rounds: int = 5) -> bool:
    """
    Rétrécit les candidats jusqu'à en trouver un seul.

    Si après max_rounds il en reste plusieurs, affiche la liste complète
    avec adresse et valeur lue, et demande à l'utilisateur de choisir.

    Returns:
        True si l'adresse a été trouvée
    """
    count = scanner.narrow_scan(name, new_value=value, value_type=value_type)

    round_num = 1
    while count > 1 and round_num < max_rounds:
        print(f"   {count} candidats restants — il faut changer la valeur dans le jeu.")

        if value_type == "float":
            print("   Laisse la partie avancer quelques secondes puis repause.")
            new_val = _ask_float(f"   Nouvelle valeur de '{name}' ? : ")
        else:
            new_val = float(input(f"   Nouvelle valeur de '{name}' (entier) ? : "))

        count = scanner.narrow_scan(name, new_value=new_val, value_type=value_type)
        round_num += 1

    if count == 0:
        print(f"   ❌ Aucun candidat pour '{name}' — valeur peut-être mal lue.")
        return False

    elif count > 1:
        # Affiche tous les candidats restants avec leur valeur lue en live
        print(f"\n   ⚠️  {count} candidats restants après {max_rounds} rounds.")
        print(f"   Voici la liste — choisis celle qui correspond à '{name}' :")
        print(f"\n   {'':>4} {'Adresse':>18} | {'Offset':>10} | {'Valeur lue':>14}")
        print(f"   {'-'*4}-{'-'*18}-+-{'-'*10}-+-{'-'*14}")

        candidates = scanner._candidates[name]
        readable = []

        for addr in candidates:
            try:
                raw = scanner._pm.read_bytes(addr, 4)
                if value_type == "float":
                    val = struct.unpack("<f", raw)[0]
                    val_str = f"{val:.4f}"
                else:
                    val = struct.unpack("<i", raw)[0]
                    val_str = str(val)
                offset = addr - scanner._switch_ram_base
                readable.append((addr, offset, val_str))
            except Exception:
                readable.append((addr, addr - scanner._switch_ram_base, "ERR"))

        for i, (addr, offset, val_str) in enumerate(readable):
            print(f"   [{i:2d}] 0x{addr:016X} | 0x{offset:08X} | {val_str:>14}")

        # Validation de l'index
        while True:
            try:
                idx = int(input(f"\n   Index du bon candidat (0-{len(readable)-1}) ? : "))
                if 0 <= idx < len(readable):
                    break
                print(f"   ⚠️  Entre un index entre 0 et {len(readable)-1}")
            except ValueError:
                print("   ⚠️  Entre un nombre entier")

        scanner.confirm_address(name, candidate_index=idx)

    return True


def run_interactive_scan():
    """
    Guide interactif complet pour trouver TOUTES les adresses nécessaires.

    Stratégie améliorée :
    - On commence avec des valeurs NON NULLES (moins de faux positifs)
    - On enchaîne tous les scans en une seule session
    - On narrow_scan jusqu'à trouver exactement 1 candidat
    - Sauvegarde automatique à chaque adresse trouvée (résistant aux crashes)

    Adresses trouvées :
        p1_damage, p2_damage, p1_stocks, p2_stocks,
        p1_pos_x, p1_pos_y, p2_pos_x, p2_pos_y
    """

    print("\n" + "="*60)
    print("  SmashRL — Scanner de mémoire interactif (complet)")
    print("="*60)
    print("\nAvant de commencer :")
    print("  1. Lance Ryujinx")
    print("  2. Lance un match CPU vs CPU (Final Destination, 3 stocks)")
    print("  3. Laisse les CPUs jouer jusqu'à ce que P1 ait ~20-30%")
    print("  4. Mets en PAUSE et note les % affichés à l'écran")
    print("  5. Reviens ici")
    input("\nPrêt ? [Entrée]")

    scanner = MemoryScanner()

    if not scanner.attach():
        sys.exit(1)

    if not scanner.find_switch_ram_base():
        sys.exit(1)

    # ------------------------------------------------------------------ #
    #  Chargement des adresses déjà trouvées                              #
    #  Si le YAML existe, on charge les offsets déjà connus et on        #
    #  saute les scans correspondants                                     #
    # ------------------------------------------------------------------ #
    # Charge uniquement les OFFSETS depuis le YAML.
    # La base address n'est jamais sauvegardée car elle change à chaque
    # lancement de Ryujinx. Elle vient d'être retrouvée dynamiquement
    # via find_switch_ram_base() juste au-dessus.
    already_found = set()
    if Path(OUTPUT_FILE).exists():
        try:
            with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
                existing = yaml.safe_load(f)
            offsets = existing.get("offsets", {})
            for name, offset_str in offsets.items():
                scanner._found_offsets[name] = int(offset_str, 16)
                already_found.add(name)
            if already_found:
                print(f"\n✅ {len(already_found)} offset(s) chargés depuis {OUTPUT_FILE} :")
                for name in already_found:
                    print(f"   • {name} → 0x{scanner._found_offsets[name]:08X}")
                print(f"   Base address actuelle : 0x{scanner._switch_ram_base:016X}")
                print("   Ces adresses seront ignorées dans le scan.\n")
        except Exception as e:
            print(f"⚠️  Impossible de charger le YAML existant : {e}")

    def need_scan(name: str) -> bool:
        """Retourne True si cette adresse n'a pas encore été trouvée."""
        if name in already_found:
            print(f"\n[SKIP] '{name}' déjà trouvé → 0x{scanner._found_offsets[name]:08X}")
            return False
        return True

    # ------------------------------------------------------------------ #
    #  PHASE 1 — Dégâts (valeurs non nulles = moins de candidats)        #
    # ------------------------------------------------------------------ #
    need_phase1 = need_scan("p1_damage") or need_scan("p2_damage")

    if need_phase1:
        print("\n" + "-"*60)
        print("PHASE 1 — Dégâts P1 et P2")
        print("  La partie doit être en PAUSE avec des % non nuls")
        print("-"*60)

    if need_scan("p1_damage"):
        dmg_p1 = _ask_float("Quel est le % de dégâts de P1 affiché ? (ex: 24.5) : ")
        print("\n[1/8] Scan p1_damage...")
        scanner.scan_value("p1_damage", expected_value=dmg_p1, value_type="float")
        _narrow_until_found(scanner, "p1_damage", dmg_p1)
        scanner.save_results()

    if need_scan("p2_damage"):
        dmg_p2 = _ask_float("Quel est le % de dégâts de P2 affiché ? (ex: 12.0) : ")
        print("\n[2/8] Scan p2_damage...")
        scanner.scan_value("p2_damage", expected_value=dmg_p2, value_type="float")
        _narrow_until_found(scanner, "p2_damage", dmg_p2)
        scanner.save_results()

    # ------------------------------------------------------------------ #
    #  PHASE 2 — Stocks                                                   #
    # ------------------------------------------------------------------ #
    need_phase2 = need_scan("p1_stocks") or need_scan("p2_stocks")

    if need_phase2:
        print("\n" + "-"*60)
        print("PHASE 2 — Stocks (vies)")
        print("  On scan avec 3 stocks d'abord, puis on narrow après une mort")
        print("-"*60)

        if need_scan("p1_stocks"):
            print("\n[3/8] Scan p1_stocks (valeur = 3)...")
            scanner.scan_value("p1_stocks", expected_value=3, value_type="int")

        if need_scan("p2_stocks"):
            print("\n[4/8] Scan p2_stocks (valeur = 3)...")
            scanner.scan_value("p2_stocks", expected_value=3, value_type="int")

        print("\n   Laisse la partie avancer jusqu'à ce qu'un joueur perde un stock.")
        print("   Remets en PAUSE dès qu'une mort se produit.")
        input("   Un joueur est mort ? [Entrée]")

        p1_stocks_now = int(input("   Combien de stocks a P1 maintenant ? (2 ou 3) : "))
        p2_stocks_now = int(input("   Combien de stocks a P2 maintenant ? (2 ou 3) : "))

        if "p1_stocks" not in already_found:
            _narrow_until_found(scanner, "p1_stocks", float(p1_stocks_now), value_type="int")
            scanner.save_results()

        if "p2_stocks" not in already_found:
            _narrow_until_found(scanner, "p2_stocks", float(p2_stocks_now), value_type="int")
            scanner.save_results()

    # ------------------------------------------------------------------ #
    #  PHASE 3 — Positions X et Y                                        #
    # ------------------------------------------------------------------ #
    need_phase3 = any(need_scan(n) for n in
                      ["p1_pos_x", "p1_pos_y", "p2_pos_x", "p2_pos_y"])

    if need_phase3:
        print("\n" + "-"*60)
        print("PHASE 3 — Positions des joueurs (via exploration du voisinage)")
        print("  On part de l'adresse de p{1,2}_damage déjà trouvée, et on")
        print("  explore les octets autour pour repérer les floats qui bougent.")
        print("  Final Destination : X entre -180 et +180, Y = 0.0 au sol")
        print("-"*60)

    # --- P1 : position X et Y trouvées ensemble via find_positions_from_anchor ---
    if need_scan("p1_pos_x") or need_scan("p1_pos_y"):
        print("\n[5/8] Recherche des positions de P1 (voisinage de p1_damage)...")
        scanner.find_positions_from_anchor(player=1)
        # find_positions_from_anchor sauvegarde déjà via save_results()

    # --- P2 : même principe, autour de p2_damage ---
    if need_scan("p2_pos_x") or need_scan("p2_pos_y"):
        print("\n[6/8] Recherche des positions de P2 (voisinage de p2_damage)...")
        scanner.find_positions_from_anchor(player=2)

    # ------------------------------------------------------------------ #
    #  PHASE 4 — Champs supplémentaires (facing, shield, action_state)   #
    # ------------------------------------------------------------------ #
    need_phase4 = any(need_scan(n) for n in [
        "p1_facing", "p1_shield_health", "p1_action_state",
        "p2_facing", "p2_shield_health", "p2_action_state",
    ])

    if need_phase4:
        print("\n" + "-"*60)
        print("PHASE 4 — Champs supplémentaires (facing, shield, action_state)")
        print("  On explore le voisinage des adresses déjà trouvées.")
        print("-"*60)

    if any(need_scan(n) for n in ["p1_facing", "p1_shield_health", "p1_action_state"]):
        print("\n[7/10] Champs supplémentaires de P1...")
        scanner.find_extra_fields_from_anchor(player=1)

    if any(need_scan(n) for n in ["p2_facing", "p2_shield_health", "p2_action_state"]):
        print("\n[8/10] Champs supplémentaires de P2...")
        scanner.find_extra_fields_from_anchor(player=2)

    # ------------------------------------------------------------------ #
    #  PHASE 5 — État du match (match_state, winner)                     #
    # ------------------------------------------------------------------ #
    need_phase5 = need_scan("match_state") or need_scan("winner")

    if need_phase5:
        print("\n" + "-"*60)
        print("PHASE 5 — État du match")
        print("  match_state = 1 pendant un match, 0 au menu")
        print("  winner = 0 si P1 gagne, 1 si P2 gagne, -1 en cours")
        print("-"*60)

    if need_scan("match_state"):
        print("\n[9/10] Scan match_state (valeur = 1 pendant un match)...")
        scanner.scan_value("match_state", expected_value=1, value_type="int")
        print("  Retourne au menu principal de Ryujinx, puis repause.")
        input("  Au menu ? [Entrée]")
        _narrow_until_found(scanner, "match_state", 0.0, value_type="int")
        scanner.save_results()

    if need_scan("winner"):
        print("\n[10/10] Scan winner...")
        print("  Le winner vaut -1 en cours de match.")
        scanner.scan_value("winner", expected_value=-1, value_type="int")
        print("  Laisse un joueur gagner le match, puis repause.")
        winner_val = int(input("  Qui a gagné ? (0 = P1, 1 = P2) : "))
        _narrow_until_found(scanner, "winner", float(winner_val), value_type="int")
        scanner.save_results()

    # ------------------------------------------------------------------ #
    #  VÉRIFICATION FINALE                                                #
    # ------------------------------------------------------------------ #
    print("\n" + "-"*60)
    print("VÉRIFICATION — Monitoring en temps réel (30 secondes)")
    print("  Laisse la partie tourner et vérifie que les valeurs bougent.")
    print("-"*60)
    input("Dépauses et appuie sur [Entrée]")

    found = scanner._found_offsets
    monitor_dict = {}
    for name in ["p1_damage", "p2_damage", "p1_stocks", "p2_stocks",
                 "p1_pos_x", "p1_pos_y", "p1_facing", "p1_shield_health"]:
        if name in found:
            vtype = "int" if "stocks" in name else "float"
            monitor_dict[name] = vtype

    scanner.monitor_live(monitor_dict, duration=30.0)

    scanner.save_results()

    print("\n" + "="*60)
    print("✅ Scan complet terminé !")
    print(f"   {len(scanner._found_offsets)} adresses trouvées")
    print(f"   Résultats dans : {OUTPUT_FILE}")
    print("="*60)


if __name__ == "__main__":
    run_interactive_scan()
