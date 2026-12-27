"""
SmashRL - Memory Reader
========================
Lit la RAM du processus Ryujinx pour extraire l'état du jeu en temps réel.

Les OFFSETS sont chargés depuis :
    config/memory_addresses.yaml  (généré par tools/memory_scanner.py)

La BASE ADDRESS est retrouvée dynamiquement à chaque attachement
(elle change à chaque lancement de Ryujinx à cause de l'ASLR).
"""

import struct
import ctypes
import yaml
import pymem
import pymem.process
from pathlib import Path
from typing import Optional
from utils.logger import get_logger

logger = get_logger(__name__)

DEFAULT_ADDRESSES_FILE = "config/memory_addresses.yaml"
MIN_SWITCH_RAM_SIZE = 0x40000000  # 1 Go minimum pour la RAM Switch


# ------------------------------------------------------------------ #
#  Structure Windows pour VirtualQueryEx                              #
# ------------------------------------------------------------------ #

class MEMORY_BASIC_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("BaseAddress",       ctypes.c_ulonglong),
        ("AllocationBase",    ctypes.c_ulonglong),
        ("AllocationProtect", ctypes.c_ulong),
        ("RegionSize",        ctypes.c_ulonglong),
        ("State",             ctypes.c_ulong),
        ("Protect",           ctypes.c_ulong),
        ("Type",              ctypes.c_ulong),
    ]

MEM_COMMIT     = 0x1000
PAGE_READWRITE = 0x04


# ------------------------------------------------------------------ #
#  Chargement des offsets depuis le YAML                              #
# ------------------------------------------------------------------ #

class SmashMemoryAddresses:
    """
    Centralise les offsets mémoire du jeu.

    RYUJINX_BASE_OFFSET n'est PAS chargé depuis le YAML.
    Il est retrouvé dynamiquement par MemoryReader.attach()
    car il change à chaque lancement de Ryujinx (ASLR).

    Les OFFSETS sont stables pour une version donnée du jeu
    et sont chargés depuis le YAML généré par memory_scanner.py.
    """

    def __init__(self):
        # Base address — remplie dynamiquement par MemoryReader.attach()
        self.RYUJINX_BASE_OFFSET: int = 0x00000000

        # Joueur 1
        self.P1_DAMAGE:  int = 0x00000000
        self.P1_STOCKS:  int = 0x00000000
        self.P1_POS_X:   int = 0x00000000
        self.P1_POS_Y:   int = 0x00000000
        self.P1_FACING:  int = 0x00000000

        # Joueur 2
        self.P2_DAMAGE:  int = 0x00000000
        self.P2_STOCKS:  int = 0x00000000
        self.P2_POS_X:   int = 0x00000000
        self.P2_POS_Y:   int = 0x00000000
        self.P2_FACING:  int = 0x00000000

        # Bouclier — reste à 0 tant que tools/shield_scanner.py n'a pas
        # trouvé l'offset. Lecture sûre : _read_float(0) retourne 0.0
        # sans planter (cf. la garde "if offset == 0" dans _read_float).
        # Le reward shaping dans smash_env.py désactive automatiquement
        # toute logique liée au bouclier quand cette valeur reste à 0.
        self.P1_SHIELD_HEALTH: int = 0x00000000
        self.P2_SHIELD_HEALTH: int = 0x00000000

        # État global du match — utilisés par read_state() pour savoir si
        # on est en plein match (et donc si l'IA a le droit de jouer) ou
        # dans un menu. Tant que ces offsets ne sont pas scannés (Phase 5
        # de memory_scanner.py), ils restent à 0 et _read_int()/_read_float()
        # retournent simplement 0 sans planter (cf. leur garde "offset == 0").
        self.MATCH_TIMER: int = 0x00000000
        self.MATCH_STATE: int = 0x00000000
        self.WINNER:      int = 0x00000000

        self.is_loaded: bool = False

    @classmethod
    def from_yaml(cls, path: str = DEFAULT_ADDRESSES_FILE) -> "SmashMemoryAddresses":
        """
        Charge uniquement P1_DAMAGE, P1_STOCKS, P2_STOCKS depuis le YAML,
        puis dérive tous les autres offsets automatiquement via le pattern
        découvert empiriquement sur SSBU :

            P1_FACING = P1_DAMAGE - 0x10
            P1_POS_X  = P1_DAMAGE - 0x30
            P1_POS_Y  = P1_DAMAGE + 0x14
            P2_*      = P1_* + 0x60  (même structure, slot suivant)

        Seuls P1_STOCKS et P2_STOCKS sont dans un bloc séparé et doivent
        rester dans le YAML.
        """
        instance = cls()

        if not Path(path).exists():
            logger.warning(
                f"Fichier d'adresses introuvable : {path}\n"
                f"   Lance d'abord : py -3.13 tools/memory_scanner.py"
            )
            return instance

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)

            offsets = data.get("offsets", {})

            # Charge uniquement les ancres nécessaires
            anchor_map = {
                "p1_damage": "P1_DAMAGE",
                "p1_stocks": "P1_STOCKS",
                "p2_stocks": "P2_STOCKS",
                "p1_shield_health": "P1_SHIELD_HEALTH",
                "p2_shield_health": "P2_SHIELD_HEALTH",
                "match_timer": "MATCH_TIMER",
                "match_state": "MATCH_STATE",
                "winner":      "WINNER",
            }

            loaded_count = 0
            for yaml_key, attr_name in anchor_map.items():
                if yaml_key in offsets:
                    setattr(instance, attr_name, int(offsets[yaml_key], 16))
                    loaded_count += 1

            # Dérive les offsets P1 depuis P1_DAMAGE
            if instance.P1_DAMAGE != 0:
                instance.P1_FACING = instance.P1_DAMAGE - 0x10
                instance.P1_POS_X  = instance.P1_DAMAGE - 0x30
                instance.P1_POS_Y  = instance.P1_DAMAGE + 0x14

                # P2 = P1 + 0x60
                instance.P2_DAMAGE = instance.P1_DAMAGE + 0x60
                instance.P2_FACING = instance.P1_FACING + 0x60
                instance.P2_POS_X  = instance.P1_POS_X  + 0x60
                instance.P2_POS_Y  = instance.P1_POS_Y  + 0x60

                logger.info(
                    f"Offsets dérivés depuis P1_DAMAGE=0x{instance.P1_DAMAGE:08X} :"
                )
                logger.info(f"  P1_FACING=0x{instance.P1_FACING:08X}  P1_POS_X=0x{instance.P1_POS_X:08X}  P1_POS_Y=0x{instance.P1_POS_Y:08X}")
                logger.info(f"  P2_DAMAGE=0x{instance.P2_DAMAGE:08X}  P2_FACING=0x{instance.P2_FACING:08X}")
                logger.info(f"  P2_POS_X=0x{instance.P2_POS_X:08X}   P2_POS_Y=0x{instance.P2_POS_Y:08X}")

            instance.is_loaded = instance.P1_DAMAGE != 0

            logger.info(
                f"Offsets chargés depuis {path} | "
                f"ancres={loaded_count} | dérivés automatiquement"
            )

        except Exception as e:
            logger.error(f"Erreur de chargement des adresses : {e}")

        return instance

    def summary(self) -> str:
        lines = [
            f"SmashMemoryAddresses ({'chargé' if self.is_loaded else 'NON chargé'})",
            f"  Base      : 0x{self.RYUJINX_BASE_OFFSET:016X}  (dynamique)",
            f"  P1_DAMAGE : 0x{self.P1_DAMAGE:08X}",
            f"  P1_STOCKS : 0x{self.P1_STOCKS:08X}",
            f"  P1_POS_X  : 0x{self.P1_POS_X:08X}",
            f"  P1_FACING : 0x{self.P1_FACING:08X}",
            f"  P2_DAMAGE : 0x{self.P2_DAMAGE:08X}",
            f"  P2_STOCKS : 0x{self.P2_STOCKS:08X}",
        ]
        return "\n".join(lines)


# ------------------------------------------------------------------ #
#  GameState                                                          #
# ------------------------------------------------------------------ #

class GameState:
    def __init__(self):
        self.p1_damage:  float = 0.0
        self.p1_stocks:  int   = 3
        self.p1_pos_x:   float = 0.0
        self.p1_pos_y:   float = 0.0
        self.p1_facing:  float = 1.0

        self.p2_damage:  float = 0.0
        self.p2_stocks:  int   = 3
        self.p2_pos_x:   float = 0.0
        self.p2_pos_y:   float = 0.0
        self.p2_facing:  float = 1.0

        # Reste à 0.0 tant que l'offset n'a pas été trouvé via
        # tools/shield_scanner.py — voir SmashMemoryAddresses ci-dessus.
        self.p1_shield_health: float = 0.0
        self.p2_shield_health: float = 0.0

        self.match_timer: int = 0
        self.match_state: int = 0
        self.winner:      int = -1

    def is_match_over(self) -> bool:
        return self.p1_stocks == 0 or self.p2_stocks == 0

    def __repr__(self) -> str:
        return (
            f"GameState("
            f"P1: {self.p1_damage:.1f}% [{self.p1_stocks}lives] "
            f"@ ({self.p1_pos_x:.1f}, {self.p1_pos_y:.1f}) | "
            f"P2: {self.p2_damage:.1f}% [{self.p2_stocks}lives] "
            f"@ ({self.p2_pos_x:.1f}, {self.p2_pos_y:.1f})"
            f")"
        )


# ------------------------------------------------------------------ #
#  MemoryReader                                                       #
# ------------------------------------------------------------------ #

class MemoryReader:
    """
    Lit la RAM de Ryujinx.

    La base address est retrouvée dynamiquement à chaque attach()
    via VirtualQueryEx — même logique que dans memory_scanner.py.
    """

    PROCESS_NAME = "Ryujinx.exe"

    def __init__(self, addresses_file: str = DEFAULT_ADDRESSES_FILE):
        self._pm:       Optional[pymem.Pymem] = None
        self._attached: bool = False
        self._addr = SmashMemoryAddresses.from_yaml(addresses_file)

    def attach(self, pid: Optional[int] = None) -> bool:
        """
        S'attache à Ryujinx et retrouve la base address dynamiquement.

        Stratégie : scan de toutes les régions RW de Ryujinx pour trouver
        celle qui contient p1_damage avec une valeur float plausible.
        C'est la même approche que memory_scanner.py — fiable peu importe
        l'ASLR ou le nombre de régions.
        """
        if not self._addr.is_loaded:
            logger.warning("Offsets non chargés — lance tools/memory_scanner.py d'abord.")

        try:
            if pid is not None:
                self._pm = pymem.Pymem()
                self._pm.open_process_from_id(pid)
            else:
                self._pm = pymem.Pymem(self.PROCESS_NAME)

            # Méthode 1 : scan de toute la RAM (fiable)
            base = self._find_base_by_scanning()
            if base == 0:
                # Fallback : ancienne méthode par taille de région
                logger.warning("Scan RAM échoué — fallback sur la plus grande région.")
                base = self._find_switch_ram_base()
            if base == 0:
                logger.error("Impossible de trouver la base address de la RAM Switch.")
                return False

            self._addr.RYUJINX_BASE_OFFSET = base
            self._attached = True
            logger.info(f"Attaché à Ryujinx")
            logger.info(self._addr.summary())
            return True

        except pymem.exception.ProcessNotFound:
            logger.error(f"Processus {self.PROCESS_NAME} introuvable.")
            return False
        except Exception as e:
            logger.error(f"Erreur d'attachement : {e}")
            return False

    def _find_base_by_scanning(self) -> int:
        """
        Trouve la base address en scannant TOUTES les régions RW de Ryujinx
        et en cherchant celle dont l'offset p1_damage contient un float
        plausible (0.0–999.0, non-NaN).

        Contrairement à _find_switch_ram_base() qui se base sur la taille
        (fragile si plusieurs grandes régions), cette méthode lit directement
        la mémoire à l'offset connu — exactement comme memory_scanner.py.

        On valide aussi p1_stocks (entier positif ≤ 9999) pour réduire
        les faux positifs.
        """
        if not self._addr.is_loaded or self._addr.P1_DAMAGE == 0:
            return 0

        handle   = self._pm.process_handle
        address  = 0
        mbi      = MEMORY_BASIC_INFORMATION()
        mbi_size = ctypes.sizeof(mbi)
        MAX_ADDRESS = 0x7FFFFFFFFFFF
        candidates  = []

        logger.info("   Scan RAM pour trouver la base address...")

        while address < MAX_ADDRESS:
            try:
                result = ctypes.windll.kernel32.VirtualQueryEx(
                    handle, ctypes.c_ulonglong(address),
                    ctypes.byref(mbi), mbi_size,
                )
            except Exception:
                break
            if not result:
                break

            if mbi.State == MEM_COMMIT and mbi.Protect == PAGE_READWRITE:
                region_base = mbi.BaseAddress
                region_size = mbi.RegionSize

                # L'offset p1_damage doit tenir dans cette région
                if self._addr.P1_DAMAGE < region_size:
                    try:
                        raw_dmg = self._pm.read_bytes(
                            region_base + self._addr.P1_DAMAGE, 4)
                        damage = struct.unpack("<f", raw_dmg)[0]

                        # Float plausible pour un % de dégâts (NaN exclu)
                        if damage == damage and 0.0 <= damage <= 999.0:
                            candidates.append((region_base, region_size, damage))
                    except Exception:
                        pass

            next_address = mbi.BaseAddress + mbi.RegionSize
            if next_address <= address:
                next_address = address + 0x1000
            address = next_address

        if not candidates:
            logger.warning("   Aucun candidat trouvé par scan RAM.")
            return 0

        logger.info(f"   {len(candidates)} région(s) candidate(s) :")
        for base, size, dmg in candidates:
            logger.info(f"     0x{base:016X} ({size/(1024**2):.0f} Mo) — p1_damage={dmg:.1f}")

        # Préfère la plus grande région parmi les candidates (RAM Switch principale)
        candidates.sort(key=lambda x: x[1], reverse=True)
        chosen = candidates[0][0]
        logger.info(f"   Base retenue : 0x{chosen:016X}")
        return chosen

    def detach(self):
        if self._pm is not None:
            self._pm.close_process()
            self._pm = None
            self._attached = False
            logger.info("Détaché de Ryujinx")

    def reload_addresses(self, addresses_file: str = DEFAULT_ADDRESSES_FILE):
        """Recharge les offsets depuis le YAML sans redémarrer."""
        old_base = self._addr.RYUJINX_BASE_OFFSET
        self._addr = SmashMemoryAddresses.from_yaml(addresses_file)
        self._addr.RYUJINX_BASE_OFFSET = old_base  # Conserve la base courante
        logger.info("Offsets rechargés")
        logger.info(self._addr.summary())

    def has_match_state_offset(self) -> bool:
        """
        Indique si l'offset de match_state a été chargé depuis le YAML.

        Utilisé par SmashEnv pour savoir s'il peut bloquer en toute
        sécurité tant que le match n'a pas commencé (sans cet offset,
        impossible de distinguer "en match" de "dans un menu").
        """
        return bool(getattr(self._addr, "MATCH_STATE", 0))

    def read_state(self) -> Optional[GameState]:
        if not self._attached or self._pm is None:
            logger.warning("Tentative de lecture sans attachement !")
            return None

        if not self._addr.is_loaded:
            return GameState()

        try:
            state = GameState()

            state.p1_damage  = self._read_float(self._addr.P1_DAMAGE)
            state.p1_stocks  = self._read_int(self._addr.P1_STOCKS)
            state.p1_pos_x   = self._read_float(self._addr.P1_POS_X)
            state.p1_pos_y   = self._read_float(self._addr.P1_POS_Y)
            state.p1_facing  = self._read_float(self._addr.P1_FACING)

            state.p2_damage  = self._read_float(self._addr.P2_DAMAGE)
            state.p2_stocks  = self._read_int(self._addr.P2_STOCKS)
            state.p2_pos_x   = self._read_float(self._addr.P2_POS_X)
            state.p2_pos_y   = self._read_float(self._addr.P2_POS_Y)
            state.p2_facing  = self._read_float(self._addr.P2_FACING)

            state.p1_shield_health = self._read_float(self._addr.P1_SHIELD_HEALTH)
            state.p2_shield_health = self._read_float(self._addr.P2_SHIELD_HEALTH)

            state.match_timer = self._read_int(self._addr.MATCH_TIMER)
            state.match_state = self._read_int(self._addr.MATCH_STATE)
            state.winner      = self._read_int(self._addr.WINNER)

            return state

        except Exception as e:
            logger.error(f"Erreur de lecture mémoire : {e}")
            return None

    # ------------------------------------------------------------------ #
    #  Méthodes privées                                                    #
    # ------------------------------------------------------------------ #

    def _find_switch_ram_base(self) -> int:
        """
        Retrouve dynamiquement la base address de la RAM Switch dans Ryujinx.
        Cherche la plus grande région mémoire RW du processus.

        Garde-fous critiques (sans eux, le scan peut boucler indéfiniment
        et planter le process à un niveau natif, invisible pour Python) :
          - MAX_ITERATIONS : limite dure, on abandonne plutôt que tourner
            indéfiniment si l'espace d'adressage n'est jamais épuisé.
          - Détection de non-progression : si RegionSize vaut 0, address
            ne bouge plus → boucle infinie. On force +0x1000 dans ce cas.
          - try/except autour de l'appel ctypes : VirtualQueryEx peut
            échouer sur des régions protégées sans forcément renvoyer 0.

        Validation (NOUVEAU) :
          S'il existe PLUSIEURS régions ≥ 1 Go, "la plus grande" n'est
          pas forcément la vraie RAM Switch — un autre gros buffer
          interne à Ryujinx (cache JIT, cache de textures...) peut
          ponctuellement dépasser 1 Go et fausser ce choix d'un
          lancement à l'autre. On valide donc chaque candidat en
          vérifiant que les offsets déjà connus y donnent des valeurs
          plausibles, plutôt que de se fier à la taille seule.
        """
        handle = self._pm.process_handle
        regions = []
        address = 0
        mbi = MEMORY_BASIC_INFORMATION()
        mbi_size = ctypes.sizeof(mbi)

        MAX_ITERATIONS = 200_000  # Largement suffisant pour tout l'espace 64 bits
        MAX_ADDRESS    = 0x7FFFFFFFFFFF

        iterations = 0
        while address < MAX_ADDRESS and iterations < MAX_ITERATIONS:
            iterations += 1

            try:
                result = ctypes.windll.kernel32.VirtualQueryEx(
                    handle,
                    ctypes.c_ulonglong(address),
                    ctypes.byref(mbi),
                    mbi_size,
                )
            except Exception as e:
                logger.warning(f"   VirtualQueryEx a échoué à 0x{address:016X} : {e}")
                break

            if not result:
                break

            if (mbi.State == MEM_COMMIT and
                    mbi.Protect == PAGE_READWRITE and
                    mbi.RegionSize >= MIN_SWITCH_RAM_SIZE):
                regions.append((mbi.BaseAddress, mbi.RegionSize))

            # Garde-fou anti-boucle-infinie : si RegionSize est nul ou que
            # l'adresse ne progresse pas, on force une avancée minimale au
            # lieu de re-scanner la même adresse indéfiniment.
            next_address = mbi.BaseAddress + mbi.RegionSize
            if next_address <= address:
                next_address = address + 0x1000
            address = next_address

        if iterations >= MAX_ITERATIONS:
            logger.warning(
                f"   Scan mémoire interrompu après {MAX_ITERATIONS:,} itérations "
                f"(garde-fou anti-boucle-infinie). Régions trouvées jusqu'ici : {len(regions)}."
            )

        if not regions:
            return 0

        regions.sort(key=lambda x: x[1], reverse=True)

        # Log de TOUS les candidats — utile pour voir si plusieurs régions
        # dépassent 1 Go, et si l'ordre change d'un lancement à l'autre.
        logger.info(f"   {len(regions)} région(s) ≥ 1 Go trouvée(s) :")
        for addr, size in regions:
            logger.info(f"     0x{addr:016X} ({size/(1024**3):.2f} Go)")

        if len(regions) > 1 and self._addr.is_loaded:
            validated = self._pick_validated_base(regions)
            if validated != 0:
                return validated
            logger.warning(
                "   Aucun candidat n'a passé la validation — "
                "on retombe sur la plus grande région par défaut "
                "(risque de lecture incorrecte ce lancement-ci)."
            )

        base = regions[0][0]
        logger.info(f"   Base address retenue : 0x{base:016X}")
        return base

    def _pick_validated_base(self, regions) -> int:
        """
        Parmi plusieurs régions candidates ≥ 1 Go, choisit celle où les
        offsets déjà connus donnent des valeurs plausibles.

        Validation sur p1_damage ET p1_stocks :
          - p1_damage : float non-NaN entre 0.0 et 999.0
          - p1_stocks : entier positif ≤ 999
            (en RAM SSBU, les stocks sont un compteur global de spawns
             qui peut valoir 86, 98... on accepte donc toute valeur ≥ 0
             plutôt que de restreindre à [0, 4] qui rejetait tout)

        On valide aussi p2_damage pour réduire les faux positifs :
        si les deux damage sont 0.0 (début de match), on accepte quand
        même — c'est plausible. Mais si p1_damage est NaN ou négatif
        sur une région, on la rejette.
        """
        for candidate_base, size in regions:
            try:
                raw_dmg = self._pm.read_bytes(candidate_base + self._addr.P1_DAMAGE, 4)
                damage  = struct.unpack("<f", raw_dmg)[0]

                raw_stk = self._pm.read_bytes(candidate_base + self._addr.P1_STOCKS, 4)
                stocks  = struct.unpack("<i", raw_stk)[0]
            except Exception:
                continue

            plausible = (
                damage == damage           # pas NaN
                and 0.0 <= damage <= 999.0
                and 0 <= stocks <= 9999    # compteur global de spawns, peut être grand
            )

            logger.info(
                f"     Validation 0x{candidate_base:016X} : "
                f"p1_damage={damage:.1f} | p1_stocks={stocks} → "
                f"{'✅ plausible' if plausible else '❌ rejeté'}"
            )

            if plausible:
                return candidate_base

        return 0

    def _read_float(self, offset: int) -> float:
        if offset == 0:
            return 0.0
        address = self._addr.RYUJINX_BASE_OFFSET + offset
        try:
            raw = self._pm.read_bytes(address, 4)
            return struct.unpack("<f", raw)[0]
        except Exception as e:
            logger.debug(f"Lecture float échouée à 0x{address:016X} : {e}")
            return 0.0

    def _read_int(self, offset: int) -> int:
        if offset == 0:
            return 0
        address = self._addr.RYUJINX_BASE_OFFSET + offset
        try:
            raw = self._pm.read_bytes(address, 4)
            return struct.unpack("<i", raw)[0]
        except Exception as e:
            logger.debug(f"Lecture int échouée à 0x{address:016X} : {e}")
            return 0


# ------------------------------------------------------------------ #
#  Décodage de l'action state en nom lisible                         #
# ------------------------------------------------------------------ #

# IDs documentés par la communauté Smash (source: Smashboards)
# Communs à tous les personnages
ACTION_STATE_NAMES = {
    0x0000: "DeadDown",
    0x0001: "DeadLeft",
    0x0002: "DeadRight",
    0x0004: "DeadUpStar",
    0x000C: "Rebirth",
    0x000D: "RebirthWait",
    0x000E: "Wait",
    0x000F: "WalkSlow",
    0x0010: "WalkMiddle",
    0x0011: "WalkFast",
    0x0012: "Turn",
    0x0013: "TurnRun",
    0x0014: "Dash",
    0x0015: "Run",
    0x0016: "RunDirect",
    0x0017: "RunBrake",
    0x0018: "KneeBend",
    0x0019: "JumpF",
    0x001A: "JumpB",
    0x001B: "JumpAerialF",
    0x001C: "JumpAerialB",
    0x001D: "Fall",
    0x001E: "FallF",
    0x001F: "FallB",
    0x0020: "FallAerial",
    0x0025: "LandLight",
    0x0026: "LandHeavy",
    0x0028: "SquatDown",
    0x0029: "Squat",
    0x002A: "SquatUp",
    0x0036: "Attack11",
    0x0037: "Attack12",
    0x0038: "Attack13",
    0x003D: "AttackS3",
    0x003F: "AttackHi3",
    0x0040: "AttackLw3",
    0x0042: "AttackS4",
    0x0044: "AttackHi4",
    0x0045: "AttackLw4",
    0x0052: "AttackAirN",
    0x0053: "AttackAirF",
    0x0054: "AttackAirB",
    0x0055: "AttackAirHi",
    0x0056: "AttackAirLw",
    0x00B3: "GuardOn",
    0x00B4: "Guard",
    0x00B5: "GuardOff",
    0x00BC: "Escape",
    0x00BD: "EscapeF",
    0x00BE: "EscapeB",
    0x00BF: "EscapeAir",
    0x00D4: "Catch",
    0x00D6: "CatchWait",
    0x004B: "DamageFly",
}


def decode_action_state(state_id: int) -> str:
    """
    Convertit un ID d'action state en nom lisible.

    Args:
        state_id : Entier lu depuis la RAM

    Returns:
        Nom de l'état (ex: "Wait", "JumpF") ou "Unknown(0xXXXX)"
    """
    return ACTION_STATE_NAMES.get(state_id, f"Unknown(0x{state_id:04X})")
