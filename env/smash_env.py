"""
SmashRL — SmashEnv v4
======================
Source UNIQUE de données : le mod Rust (ModBridge). Plus de pymem
pour lire le jeu — pymem ne sert qu'à ouvrir le handle du process
Ryujinx (obligatoire pour que ModBridge puisse lire sa structure).

Observation :
  P1 (44 + one-hot perso) + P2 (44 + one-hot perso) + projectiles (41)
  + méta (10) — voir OBS_SIZE plus bas pour la valeur exacte, qui
  dépend de N_CHARACTER_SLOTS (character_knowledge.py).

Polyvalence stage/stocks :
  • stage_id vient du mod chaque frame → blastzones dynamiques
  • max_stocks lu depuis default.yaml → stocks_diff normalisé dessus
  → le réseau généralise au lieu d'apprendre "Final Destination only"

Polyvalence personnage (backlog point 5) :
  • character_kind vient du mod chaque frame, encodé en one-hot par
    joueur via character_index_from_kind() (character_knowledge.py)
  • un seul modèle peut ainsi apprendre à jouer TOUS les personnages
    au lieu d'halluciner être Mario en permanence
"""

import math
import os
import time
import ctypes
import random
import threading
from collections import deque
import numpy as np
import gymnasium as gym
import pymem
from gymnasium import spaces
from typing import Optional, Tuple, Dict
from pathlib import Path
import yaml

from emulator.launcher     import RyujinxLauncher
from utils.pannes          import JeuPerdu
from emulator.input_sender import (
    InputSender, N_BUTTON_ACTIONS, NONE_BUTTON_ID, BUTTON,
    HOLD_BUTTONS, CONTINUOUS_HOLD_BUTTONS,
)
from emulator.mod_bridge   import ModBridge, RLBridgeData
from ai.character_knowledge import (
    load_active_character, load_character_profile, character_key_from_kind,
    character_index_from_kind, N_CHARACTER_SLOTS, CharacterProfile,
    move_trait_features, N_MOVE_TRAIT_FEATURES,
    move_timing_features, N_MOVE_TIMING_FEATURES,
    move_slot_name,
    N_PHYSICS_FEATURES, N_HABIT_FEATURES, OBS_SIZE,
    N_HITBOX_SLOTS, N_HITBOX_SLOT_FEATURES, N_HITBOX_FEATURES,
    N_HURTBOX_FEATURES,
    N_PROJECTILE_HITBOX_FEATURES, N_PROJECTILE_SLOTS, N_UPCOMING_HITBOX_FEATURES,
    N_FRAME_DATA_FEATURES, MOVE_SLOT_NAMES,
)
from ai.move_sheet import move_sheet_features, special_motion
from utils.logger import get_logger
from utils import arret
from env.self_play import PadController, ComboMeta, SwappedState
from env.technique_detectors import TechniqueDetectors

logger = get_logger(__name__)

# ------------------------------------------------------------------ #
#  Stages connus — mappe stage_id (lu par le mod) → blastzones.       #
#  IMPORTANT : ces IDs sont une première estimation. Lance chaque     #
#  stage une fois, regarde la valeur de mod_state.stage_id affichée   #
#  par mode_test/diagnostic, et corrige le mapping ici si besoin.     #
# ------------------------------------------------------------------ #

_STAGE_BLASTZONES = {
    # stage_id: (nom, left, right, top, bottom)
    # IDs confirmés empiriquement par l'utilisateur (juillet 2026).
    #
    # Valeurs de blastzones mises à jour depuis Kurogane Hammer
    # (kuroganehammer.com/Ultimate/Stages — tableau "STAGE BLASTZONE
    # DATA LIST", source communautaire fiable, chiffres réels du jeu).
    # 8 des 11 stages sont couverts par cette source. Les 2 restants
    # (Yoshi's Story id=44, Dream Land 64 id=17) N'Y FIGURENT PAS —
    # cette page ne liste que "Yoshi's Island: Brawl", qui est un
    # STAGE DIFFÉRENT de "Yoshi's Story" dans Ultimate. Utiliser ses
    # chiffres pour id=44 serait une fausse précision : ces deux-là
    # restent des estimations à vérifier (diag_live_mod.py).
    #
    # Confirmé par l'utilisateur : aléas de stage désactivés = TOUTES
    # les plateformes sont statiques, y compris Lylat Cruise et
    # Fontaine des Rêves. Seul Ville & Centre-Ville garde des
    # plateformes mobiles → gardé dans cette table pour la détection
    # de blastzones, mais À EXCLURE de la sélection aléatoire de stage
    # côté config (voir default.yaml).
    257: ("town_and_city",       -230.0, 230.0, 195.0, -118.0),   # ✅ Kurogane Hammer — EXCLU de la rotation (plateformes mobiles)
    107: ("pokemon_stadium_2",   -250.0, 250.0, 180.0, -125.0),   # ✅ Kurogane Hammer
    44:  ("yoshis_story",        -173.6, 173.6, 168.0, -111.0),   # ⚠️ NON couvert (seul "Yoshi's Island: Brawl" y figure, stage différent) — estimation à vérifier
    95:  ("smashville",          -229.0, 230.0, 190.0, -115.0),   # ✅ Kurogane Hammer
    17:  ("dream_land_64",       -255.0, 255.0, 200.0, -150.0),   # ⚠️ NON couvert par cette source — estimation à vérifier
    0:   ("battlefield",         -240.0, 240.0, 192.0, -140.0),   # ✅ Kurogane Hammer
    68:  ("pokemon_stadium",     -250.0, 250.0, 179.95, -149.9),  # ✅ Kurogane Hammer
    89:  ("lylat_cruise",        -230.0, 230.0, 180.0, -125.0),   # ✅ Kurogane Hammer
    50:  ("fountain_of_dreams",  -198.0, 198.0, 180.0, -145.0),   # ⚠️ non retrouvé sur cette page, valeur précédente conservée
    3:   ("final_destination",   -240.0, 240.0, 180.0, -140.0),   # ✅ Kurogane Hammer
    242: ("kalos_pokemon_league",-245.0, 245.0, 192.0, -118.0),   # ✅ Kurogane Hammer
    -1:  ("inconnu",             -230.0, 230.0, 180.0, -140.0),   # fallback si stage_id non reconnu
}
_N_STAGES = len(_STAGE_BLASTZONES)

# ------------------------------------------------------------------ #
#  Bords de stage (AUDIT P0 n°3, 2026-12-19)                          #
# ------------------------------------------------------------------ #
# Avant, "hors-scène" = à moins de 15 unités de la BLASTZONE, soit
# ~150 unités au-delà du vrai bord : un perso en plein recovery
# n'était presque jamais "offstage". Les positions de bord ne sont
# pas devinées : elles sont MESURÉES en jeu. Chaque fois qu'un des
# deux persos est accroché au rebord (status 119 = CLIFF_WAIT,
# confirmé par Mehdi), sa pos_x est enregistrée pour ce stage et ce
# côté. On garde la valeur la plus proche du centre (le perso pend
# légèrement à l'extérieur du bord, de façon variable selon le perso).
# Sauvegardé dans config/stage_ledges.yaml. Tant qu'un côté n'est pas
# mesuré, l'ancien critère (blastzone ± 15) sert de repli.
_LEDGE_HANG_STATUS = 119

# Status kinds pour les bonus "Smashtuces" (2026-12-19). VÉRIFIÉS dans
# skyline-smash@258a566 src/lua_const.rs (même révision que le crate
# local, cf. FALL_SPECIAL=0x10, CLIFF_CATCH=0x76, CLIFF_WAIT=0x77 qui
# y correspondent aux valeurs déjà confirmées en jeu) :
#   PASSIVE=0x67 (tech sur place), PASSIVE_FB=0x68 (tech roulade),
#   PASSIVE_WALL=0x69, PASSIVE_WALL_JUMP=0x6A, PASSIVE_CEIL=0x6B.
_TECH_STATUSES = frozenset({0x67, 0x68, 0x69, 0x6A, 0x6B})
_LEDGE_CATCH_STATUSES = frozenset({0x76, 0x77})   # CLIFF_CATCH / CLIFF_WAIT
_STAGE_LEDGES_PATH = Path(__file__).resolve().parent.parent / "config" / "stage_ledges.yaml"
_STAGE_LEDGES_LOCK = threading.Lock()   # plusieurs envs en parallèle (threads)


def _load_stage_ledges() -> Dict[int, Dict[str, float]]:
    try:
        with open(_STAGE_LEDGES_PATH, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}
        return {int(k): {s: float(v) for s, v in d.items() if s in ("left", "right")}
                for k, d in raw.items() if isinstance(d, dict)}
    except FileNotFoundError:
        return {}
    except Exception as e:
        logger.warning(f"⚠️ stage_ledges.yaml illisible ({e}) — bords à re-mesurer")
        return {}


def _nearest_platform(pos_x: float, pos_y: float, stage_id: int, tolerance: float = 3.0):
    """
    Retourne (on_platform, dx_normalisé, dy_normalisé) vers la
    plateforme la plus proche du stage courant.

    on_platform = 1.0 si le joueur est actuellement sur le dessus
    d'une plateforme (dans sa largeur, à sa hauteur ± tolérance).

    dx/dy pointent vers le CENTRE de la plateforme la plus proche
    (par distance euclidienne), utile même quand le joueur n'est pas
    dessus (pour apprendre à viser une plateforme en l'air).

    Si le stage n'a aucune plateforme (Final Destination, Lylat,
    Dream Land 64...), retourne (0.0, 0.0, 0.0) — le réseau apprendra
    que ces features sont non informatives pour ces stages.
    """
    platforms = _STAGE_PLATFORMS.get(stage_id, [])
    if not platforms:
        return 0.0, 0.0, 0.0

    best_dist = float("inf")
    best_dx, best_dy = 0.0, 0.0
    on_platform = 0.0

    for cx, cy, half_width in platforms:
        dx = cx - pos_x
        dy = cy - pos_y
        dist = math.hypot(dx, dy)
        if dist < best_dist:
            best_dist = dist
            best_dx, best_dy = dx, dy
        if (cx - half_width) <= pos_x <= (cx + half_width) and abs(pos_y - cy) < tolerance:
            on_platform = 1.0

    return on_platform, best_dx / _MAX_DIST, best_dy / _MAX_DIST

# ------------------------------------------------------------------ #
#  Plateformes par stage — (center_x, y, half_width)                 #
#  Liste vide = stage sans plateforme flottante (sol plat uniquement) #
#  ⚠️ Approximations pour les stages à mouvement intrinsèque          #
#  (Smashville, Lylat, Fontaine des Rêves) — voir avertissement en    #
#  tête de fichier. Fiables pour les autres (aléas désactivés).       #
# ------------------------------------------------------------------ #

_STAGE_PLATFORMS = {
    # Confirmé par l'utilisateur : avec les aléas de stage désactivés,
    # TOUTES les plateformes sont statiques sur tous ces stages — y
    # compris Lylat Cruise (pas d'inclinaison) et Fontaine des Rêves
    # (pas de dérive). Seul Ville & Centre-Ville garde des plateformes
    # mobiles même aléas désactivés → EXCLU de la rotation de stages
    # (voir default.yaml / logique de sélection de stage).
    0:   [(-42.1055, 24.129, 16.356), (0, 47.199, 16.356), (42.1055 ,24.129, 16.356)],   # Battlefield : gauche, droite, haut
    
    44:  [(-53.125, 28.490, 18.165), (0, 51.007, 19.04), (53.125, 28.490, 18.165)],      # Yoshi's Story : 3 plateformes un peu plus larges que la moyenne
    
    95:  [(0, 28.808, 23.378)],                                               # Smashville : 1 plateforme (statique, aléas off)
    
    107: [(-40.645, 27.085, 14.524), (40.645, 27.085, 14.524)],                         # Stade Pokémon 2, forme neutre (aléas off)
    
    68:  [(-39.9955, 25.010, 14.1715), (39.9955, 25.010, 14.1715)],                         # Stade Pokémon 1, forme neutre (aléas off)
    
    50:  [(46.9965, 25.012, 15.231), (-46.9965, 25.012, 15.231), (0, 51.331, 16.962)],      # Fontaine des Rêves (statique, aléas off)
    
    257: [(-52.0, 27.0, 25.0), (52.0, 27.0, 25.0)],                         # Ville & Centre-Ville — MOBILES même aléas off, exclu de la rotation
    
    17:  [(-47.367 , 27.019, 15.569), (47.367 , 27.019, 15.569), (0, 51.435, 18.908)],   # Dream Land 64 — 3 plateformes comme battlefield
    
    89:  [(-51.500 , 22.198, 12.7955), (51.500 , 22.198, 12.7955), (0, 28.410, 12.890)],      # Lylat Cruise — pas de plateforme, pas d'inclinaison (aléas off)
    3:   [],   # Final Destination — pas de plateforme
    
    242: [(-80, 30.01, 17.3975), (80, 30.01, 17.3975)],   # Kalos — 2 plateformes situées une au dessus de chaque ledge, une a droite, une a gauche
    
    -1:  [],
}

# ------------------------------------------------------------------ #
#  Normalisation                                                     #
# ------------------------------------------------------------------ #

_MAX_POS_X   = 260.0
_MAX_POS_Y   = 200.0
_MAX_VEL     = 25.0
_MAX_ACCEL   = 8.0
_MAX_DMG     = 999.0
_MAX_STATUS  = 500.0
_MAX_JUMPS   = 5.0
_MAX_HSTUN   = 60.0
_MAX_SHIELD  = 50.0
_MAX_DIST    = 500.0
_MAX_BZONE   = 300.0
_MAX_FRAME   = 21600.0   # 6 minutes à 60fps
_MAX_COMBO   = 20.0
_MAX_STOCKS_SETTING = 8.0  # borne haute raisonnable pour normaliser max_stocks

# ------------------------------------------------------------------ #
#  Hitbox (protocole v12, 2026-12-20) — voir character_knowledge.py   #
# ------------------------------------------------------------------ #
_MAX_HB_DIST  = 60.0    # distance hitbox <-> corps adverse (unités jeu)
_MAX_HB_SIZE  = 15.0    # rayon (les plus gros hitbox normaux ~10-12)
_MAX_HB_DMG   = 30.0    # dégâts
_MAX_HB_KB    = 300.0   # BKB + KBG + FKB, simple indicateur de puissance
_HIP_MAX_OFFSET = 40.0  # au-delà, l'os "hip" est jugé invalide (perso sans cet os ?)
_HIP_FALLBACK_DY = 8.0  # centre approximatif du corps si "hip" invalide


def _body_center(f) -> tuple:
    """Centre du corps (os "hip" lu par le mod), avec repli sur pos+8 en y
    si l'os est absent/aberrant. "hip" validé en jeu sur Mario et un
    adversaire (2026-12-20), PAS sur tout le roster."""
    if (f.hip_x != 0.0 or f.hip_y != 0.0) and \
            math.hypot(f.hip_x - f.pos_x, f.hip_y - f.pos_y) < _HIP_MAX_OFFSET:
        return f.hip_x, f.hip_y
    return f.pos_x, f.pos_y + _HIP_FALLBACK_DY


def _closest_on_segment(px, py, x1, y1, x2, y2) -> tuple:
    vx, vy = x2 - x1, y2 - y1
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return x1, y1
    t = max(0.0, min(1.0, ((px - x1) * vx + (py - y1) * vy) / l2))
    return x1 + t * vx, y1 + t * vy


def _seg_seg_closest(a1x, a1y, a2x, a2y, b1x, b1y, b2x, b2y) -> tuple:
    """Points les plus proches entre deux segments 2D -> (dist, pa, pb)."""
    best = None
    for (px, py), (s1x, s1y, s2x, s2y), on_a in (
        ((a1x, a1y), (b1x, b1y, b2x, b2y), True), ((a2x, a2y), (b1x, b1y, b2x, b2y), True),
        ((b1x, b1y), (a1x, a1y, a2x, a2y), False), ((b2x, b2y), (a1x, a1y, a2x, a2y), False),
    ):
        qx, qy = _closest_on_segment(px, py, s1x, s1y, s2x, s2y)
        d = math.hypot(px - qx, py - qy)
        if best is None or d < best[0]:
            best = (d, (px, py), (qx, qy)) if on_a else (d, (qx, qy), (px, py))
    # Segments qui se croisent : distance 0 (test d'intersection propre).
    def orient(ax, ay, bx, by, cx, cy):
        return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    o1 = orient(a1x, a1y, a2x, a2y, b1x, b1y); o2 = orient(a1x, a1y, a2x, a2y, b2x, b2y)
    o3 = orient(b1x, b1y, b2x, b2y, a1x, a1y); o4 = orient(b1x, b1y, b2x, b2y, a2x, a2y)
    if o1 * o2 < 0 and o3 * o4 < 0:
        t = o1 / (o1 - o2)
        ix, iy = b1x + t * (b2x - b1x), b1y + t * (b2y - b1y)
        return 0.0, (ix, iy), (ix, iy)
    return best


def _hit_gap(h, target) -> tuple:
    """
    Écart entre la hitbox h et le corps de `target` -> (gap, ref_x, ref_y,
    hit_x, hit_y). gap < 0 = les volumes se chevauchent (le coup touche).
    v13 : si target a des hurtbox (vl.prc), vraie distance capsule-capsule
    (min sur toutes ses hurtbox, moins les deux rayons). Sinon repli v12 :
    distance au centre du corps (os hip), moins le rayon de la hitbox.
    """
    if target.n_hurtboxes > 0:
        best = None
        for j in range(target.n_hurtboxes):
            hb = target.hurtboxes[j]
            d, pa, pb = _seg_seg_closest(h.x1, h.y1, h.x2, h.y2, hb.x1, hb.y1, hb.x2, hb.y2)
            gap = d - h.size - hb.size
            if best is None or gap < best[0]:
                best = (gap, pb[0], pb[1], pa[0], pa[1])
        return best
    tx, ty = _body_center(target)
    cx, cy = _closest_on_segment(tx, ty, h.x1, h.y1, h.x2, h.y2)
    return math.hypot(cx - tx, cy - ty) - h.size, tx, ty, cx, cy


def _hurtbox_features(f) -> list:
    """
    N_HURTBOX_FEATURES valeurs : boîte englobante des hurtbox de f
    (rayons inclus), relative à sa position : gauche, droite, bas, haut
    / _MAX_HB_DIST, puis 1.0 si les hurtbox de ce perso sont connues
    (perso extrait par extract_hurtboxes.py), 0.0 sinon (zéros partout).
    """
    if f.n_hurtboxes <= 0:
        return [0.0] * N_HURTBOX_FEATURES
    xs_min = ys_min = float("inf"); xs_max = ys_max = float("-inf")
    for j in range(f.n_hurtboxes):
        hb = f.hurtboxes[j]
        xs_min = min(xs_min, hb.x1 - hb.size, hb.x2 - hb.size)
        xs_max = max(xs_max, hb.x1 + hb.size, hb.x2 + hb.size)
        ys_min = min(ys_min, hb.y1 - hb.size, hb.y2 - hb.size)
        ys_max = max(ys_max, hb.y1 + hb.size, hb.y2 + hb.size)
    return [
        (xs_min - f.pos_x) / _MAX_HB_DIST, (xs_max - f.pos_x) / _MAX_HB_DIST,
        (ys_min - f.pos_y) / _MAX_HB_DIST, (ys_max - f.pos_y) / _MAX_HB_DIST,
        1.0,
    ]


def _hitbox_features(att, target) -> list:
    """
    N_HITBOX_FEATURES valeurs pour le joueur `att` :
      - N_HITBOX_SLOTS hitbox actives de att, triées par écart au corps
        de `target` (le plus menaçant d'abord), chacune :
          actif, dx, dy (point de la hitbox le plus proche du corps adverse,
          relatif au point du corps le plus proche — v13 : hurtbox réelles
          si connues, sinon os hip), rayon, dégâts, cos/sin de l'angle d'éjection
          dans le repère MONDE (angle x facing ; 0/0 pour 361 Sakurai et
          les angles spéciaux >361), puissance (BKB+KBG+FKB).
        Slot vide -> zéros (actif=0).
      - résumé : intangible, invincible (HitModule, état RÉEL — roulades,
        esquives...), nb de hitbox actives / 8, écart mini / _MAX_HB_DIST
        (négatif = la hitbox touche déjà le corps ; 1.0 si aucune).
    Coordonnées MONDE (mod v12) ; le reste de l'obs utilise aussi des
    dx/dy monde non retournés selon facing — même convention.
    """
    items = []
    for h in att.hitboxes:
        if not h.active:
            continue
        gap, rx, ry, cx, cy = _hit_gap(h, target)
        items.append((gap, h, cx - rx, cy - ry))
    items.sort(key=lambda it: it[0])

    feats: list = []
    for i in range(N_HITBOX_SLOTS):
        if i < len(items):
            _, h, ddx, ddy = items[i]
            if 0 <= h.angle <= 360:
                rad = math.radians(h.angle)
                c, sn = math.cos(rad) * (1.0 if att.facing >= 0 else -1.0), math.sin(rad)
            else:
                c, sn = 0.0, 0.0
            feats += [
                1.0,
                ddx / _MAX_HB_DIST, ddy / _MAX_HB_DIST,
                h.size / _MAX_HB_SIZE, h.power / _MAX_HB_DMG,
                c, sn,
                (h.bkb + h.kbg + h.fkb) / _MAX_HB_KB,
            ]
        else:
            feats += [0.0] * N_HITBOX_SLOT_FEATURES

    min_gap = items[0][0] / _MAX_HB_DIST if items else 1.0
    feats += [
        float(att.hit_status == 2),
        float(att.hit_status == 1),
        att.n_hitboxes / 8.0,
        max(-1.0, min(1.0, min_gap)),
    ]
    return feats

def _projectile_hitbox_features(state) -> list:
    """
    v16 : N_PROJECTILE_SLOTS x N_PROJECTILE_HITBOX_FEATURES valeurs. Par slot :
    a une hitbox active, écart mini au corps de P1 / _MAX_HB_DIST, écart mini
    au corps de P2, dégâts max / _MAX_HB_DMG. Le propriétaire du projectile
    reste inconnu (owner=-1) : les deux écarts + la vitesse (bloc projectiles
    existant) laissent l'IA déduire qui est menacé. Slot vide : [0, 1, 1, 0].
    """
    feats: list = []
    for i in range(N_PROJECTILE_SLOTS):
        proj = state.projectiles[i] if i < state.projectile_count else None
        n = getattr(proj, "n_hitboxes", 0) if proj is not None else 0
        if n <= 0:
            feats += [0.0, 1.0, 1.0, 0.0]
            continue
        g1 = g2 = float("inf"); dmg = 0.0
        for j in range(min(n, len(proj.hitboxes))):
            h = proj.hitboxes[j]
            if not h.active:
                continue
            g1 = min(g1, _hit_gap(h, state.p1)[0])
            g2 = min(g2, _hit_gap(h, state.p2)[0])
            dmg = max(dmg, h.power)
        if g1 == float("inf"):
            feats += [0.0, 1.0, 1.0, 0.0]
            continue
        feats += [
            1.0,
            max(-1.0, min(1.0, g1 / _MAX_HB_DIST)),
            max(-1.0, min(1.0, g2 / _MAX_HB_DIST)),
            min(dmg / _MAX_HB_DMG, 1.0),
        ]
    return feats


# ------------------------------------------------------------------ #
#  Hitbox À VENIR (2026-12-20) — dump ACMD                             #
# ------------------------------------------------------------------ #
# config/acmd_hitboxes.json (extract_acmd_hitboxes.py, depuis
# WuBoytH/SSBU-Dumped-Scripts + SSBU-Dumped-Motion-Lists) :
#   {"<FIGHTER_KIND>": {"name": .., "motions": {"0x<hash40>": [
#       [start_mf, end_mf (-1 = jamais effacée), dmg, size, angle, kb,
#        top (1 = os "top" -> x/y/z relatifs au perso), x, y, z], ...]}}}
# start/end sont en motion_frame (= frame ACMD - 1, validé en jeu sur
# Mario : jab ON à motion_frame 1, fsmash à 14). Branches "else" du
# script ignorées, ATTACK_ABS (lancers) ignorés. Les motion rate
# (FT_MOTION_RATE) ne sont pas appliqués : l'écart est en frames
# d'animation, pas en frames réelles (approximation assumée).
# Fichier absent -> features neutres (coup inconnu), aucun crash.
ACMD_HITBOXES_FILE = "config/acmd_hitboxes.json"
_T_UPCOMING = 30.0   # normalisation des délais (frames)
_ACMD_TABLE = None


def _acmd_table() -> dict:
    """Charge le dump une seule fois -> {kind: {hash40 (int): [events]}}."""
    global _ACMD_TABLE
    if _ACMD_TABLE is None:
        _ACMD_TABLE = {}
        try:
            import json
            with open(ACMD_HITBOXES_FILE, encoding="utf-8") as fh:
                raw = json.load(fh)
            for kind, entry in raw.items():
                _ACMD_TABLE[int(kind)] = {
                    int(h, 16): [tuple(ev) for ev in evs]
                    for h, evs in entry.get("motions", {}).items()
                }
            logger.info(f"Hitbox ACMD chargées : {len(_ACMD_TABLE)} persos ({ACMD_HITBOXES_FILE})")
        except (OSError, ValueError) as exc:
            logger.warning(f"⚠️  {ACMD_HITBOXES_FILE} illisible ({exc}) — hitbox à venir désactivées")
    return _ACMD_TABLE


def _upcoming_hitbox_features(f) -> list:
    """
    N_UPCOMING_HITBOX_FEATURES valeurs pour le fighter f, depuis le dump
    ACMD du coup en cours (character_kind + motion_kind_hash + motion_frame) :
      coup connu (1 si l'animation a des hitbox dans le dump),
      frames avant la PROCHAINE hitbox / 30 (1 si aucune à venir),
      ses dégâts max / 30, son rayon max / 15,
      position connue (1 si portée par l'os "top"), portée avant max
      (z + rayon, dans le sens où le perso regarde) / 30, hauteur max / 30,
      frames avant la fin de la fenêtre active EN COURS / 30 (0 si aucune,
      1 si la hitbox n'est jamais effacée par le script).
    """
    neutral = [0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    moves = _acmd_table().get(int(f.character_kind))
    if not moves:
        return neutral
    evs = moves.get(int(f.motion_kind_hash) & 0xFFFFFFFFFF)
    if not evs:
        return neutral
    mf = float(f.motion_frame)

    future = [ev for ev in evs if ev[0] > mf]
    if future:
        t0 = min(ev[0] for ev in future)
        group = [ev for ev in future if ev[0] == t0]
        dmg = max(ev[2] for ev in group)
        size = max(ev[3] for ev in group)
        top = [ev for ev in group if ev[6]]
        nxt = [
            min((t0 - mf) / _T_UPCOMING, 1.0),
            min(dmg / _MAX_HB_DMG, 1.0), min(size / _MAX_HB_SIZE, 1.0),
            1.0 if top else 0.0,
            max(ev[9] + ev[3] for ev in top) / _T_UPCOMING if top else 0.0,
            max(ev[8] for ev in top) / _T_UPCOMING if top else 0.0,
        ]
    else:
        nxt = [1.0, 0.0, 0.0, 0.0, 0.0, 0.0]

    active = [ev for ev in evs if ev[0] <= mf and (ev[1] < 0 or mf < ev[1])]
    if not active:
        t_end = 0.0
    elif any(ev[1] < 0 for ev in active):
        t_end = 1.0
    else:
        t_end = min((max(ev[1] for ev in active) - mf) / _T_UPCOMING, 1.0)
    return [1.0] + nxt + [t_end]


# ------------------------------------------------------------------ #
#  Frame data LIVE du coup en cours (protocole v19, 2026-12-21)        #
# ------------------------------------------------------------------ #
# Ce qu'un joueur sait de la frame data : quand chacun pourra agir, et si
# le coup en cours est punissable sur bouclier. Sources :
#   - mod v19 (types.rs) : actionable (test du Training Modpack),
#     motion_end_frame, motion_rate, cancel_frame, hitstun_left,
#     shieldstun_left — lus en direct, donc valables pour TOUS les persos
#     et tous les coups (landing lag, specials, FT_MOTION_RATE compris).
#   - dump ACMD (config/acmd_hitboxes.json) : frame et dégâts du dernier
#     coup du move, pour l'avantage sur bouclier AVANT que le coup touche.
# Shieldstun Ultimate (SmashWiki "Shieldstun") : floor(0.8 x d x t + 2),
# t = 0.725 smash, 0.33 aérien, 1 sinon ; plafonné à 60 (depuis 9.0.0).
# Le multiplicateur propre au coup (m, rare) n'est pas dans le dump : m = 1.
# Avantage bouclier = shieldstun - (frame annulable - frame du coup) + 1, en
# frames d'animation (même convention que les hitbox à venir ; Mario jab 1 :
# 3 - (19 - 1) + 1 = -14, comme ultimateframedata.com).
_T_FRAME_LEFT = 60.0   # normalisation "frames avant d'agir"
_T_FRAME_ADV = 30.0    # normalisation avantage de frames live
_T_SHIELD_ADV = 20.0   # normalisation avantage sur bouclier
# Heuristique (pas une donnée du jeu) : en dessous de -5 sur bouclier, la
# plupart des persos ont une option hors bouclier (saut + aérien, up-B,
# grab) assez rapide pour punir. Réglable ici.
_PUNISH_SHIELD_ADV = -5
_SMASH_SLOTS = {MOVE_SLOT_NAMES.index(n) for n in ("forward_smash", "up_smash", "down_smash")}
_AERIAL_SLOTS = {MOVE_SLOT_NAMES.index(n) for n in (
    "neutral_aerial", "forward_aerial", "back_aerial", "up_aerial", "down_aerial")}


def _shieldstun(dmg: float, slot: int) -> int:
    t = 0.725 if slot in _SMASH_SLOTS else 0.33 if slot in _AERIAL_SLOTS else 1.0
    return min(int(math.floor(0.8 * dmg * t + 2.0)), 60)


def _frames_until_actionable(f) -> float:
    """Frames RÉELLES avant que f puisse agir (0 s'il peut agir)."""
    if getattr(f, "actionable", 1):
        return 0.0
    if f.shieldstun_left > 0:
        return float(f.shieldstun_left)
    if f.in_hitstun and f.hitstun_left > 0:
        return float(f.hitstun_left)
    mf = float(f.motion_frame)
    target = f.cancel_frame if f.cancel_frame > mf else f.motion_end_frame
    rate = f.motion_rate if f.motion_rate > 0.05 else 1.0
    return max(0.0, (target - mf) / rate)


def _move_shield_advantage(f):
    """Avantage sur bouclier du coup en cours (frames), ou None si inconnu :
    coup absent du dump, ou aérien (dépend du landing lag, connu seulement à
    l'atterrissage : l'avantage live le donne alors). Reste affiché pendant
    tout le coup, endlag compris (c'est là que l'adversaire décide de punir)."""
    if f.current_move_slot in _AERIAL_SLOTS:
        return None
    moves = _acmd_table().get(int(f.character_kind))
    evs = moves.get(int(f.motion_kind_hash) & 0xFFFFFFFFFF) if moves else None
    if not evs:
        return None
    hit_mf = max(ev[0] for ev in evs)     # dernier coup du move (multi-hits)
    faf = f.cancel_frame if f.cancel_frame > 0 else f.motion_end_frame
    if faf <= hit_mf:
        return None
    dmg = max(ev[2] for ev in evs if ev[0] == hit_mf)
    # +1 : convention UFD (avantage = shieldstun - (frames totales - startup)),
    # avec frame d'animation = frame du jeu - 1 et cancel_frame = FAF - 1.
    # Mario jab 1 (hit mf 1, FAF 20, 2.2 %) -> 3 - 18 + 1 = -14 = UFD.
    return _shieldstun(dmg, f.current_move_slot) - (faf - hit_mf) + 1


def _frame_data_features(me, opp) -> list:
    """
    N_FRAME_DATA_FEATURES valeurs pour `me` (opp = l'adversaire) :
      peut agir maintenant (0/1),
      frames avant de pouvoir agir / 60,
      avantage de frames live (frames avant que opp agisse - les miennes) / 30
        -> après un coup sur bouclier, c'est l'avantage bouclier réel,
      avantage sur bouclier du coup en cours / 20 (0 si inconnu),
      coup punissable sur bouclier (avantage < -5),
      avantage bouclier connu (0/1).
    """
    me_left = _frames_until_actionable(me)
    opp_left = _frames_until_actionable(opp)
    adv = _move_shield_advantage(me)
    return [
        float(bool(getattr(me, "actionable", 1))),
        min(me_left / _T_FRAME_LEFT, 1.0),
        max(-1.0, min(1.0, (opp_left - me_left) / _T_FRAME_ADV)),
        max(-1.0, min(1.0, adv / _T_SHIELD_ADV)) if adv is not None else 0.0,
        float(adv is not None and adv < _PUNISH_SHIELD_ADV),
        float(adv is not None),
    ]


# ------------------------------------------------------------------ #
#  Physics dans l'observation (2026-07-20) — voir CharacterPhysics    #
#  dans character_knowledge.py. Sous-ensemble volontairement réduit   #
#  aux stats de MOUVEMENT (pas les frame data de dodge/roll, moins    #
#  directement utiles à une politique) : vitesse sol/air, gravité,    #
#  hauteurs de saut, poids. Bornes de normalisation ESTIMÉES depuis   #
#  la plage de valeurs observée dans characters.yaml (roster complet  #
#  peuplé en physics) — pas une borne dure garantie exacte pour       #
#  chaque nouveau perso DLC, à élargir si un jour une valeur clippe.  #
# ------------------------------------------------------------------ #

_MAX_WALK_SPEED      = 2.0
_MAX_RUN_SPEED        = 4.0     # Sonic ≈ 3.85, marge de sécurité
_MAX_AIR_SPEED        = 1.5
_MAX_AIR_ACCEL_MAX    = 0.15    # Jigglypuff ≈ 0.13
_MAX_GRAVITY          = 0.25    # Fox ≈ 0.23
_MAX_FALL_SPEED       = 2.2     # Fox ≈ 2.1
_MAX_FAST_FALL_SPEED  = 3.5     # Fox ≈ 3.36
_MAX_SH_HEIGHT        = 25.0
_MAX_FH_HEIGHT        = 55.0    # Falco ≈ 50.51
_MAX_AIR_JUMP_HEIGHT  = 60.0    # Mewtwo ≈ 57.35
_MAX_WEIGHT           = 140.0   # Bowser ≈ 135

# N_PHYSICS_FEATURES, N_HABIT_FEATURES et OBS_SIZE sont maintenant
# importés depuis ai.character_knowledge (source unique, 2026-08-14) —
# voir ce fichier pour le détail complet de la formule et l'historique
# du bug que cette centralisation corrige (désynchronisation avec
# network.py). Ne PAS les redéfinir ici.


def _character_one_hot(character_kind: int) -> list:
    """
    Encode l'identité d'un personnage en vecteur one-hot de taille
    N_CHARACTER_SLOTS. Utilise character_index_from_kind() — retombe
    proprement sur le slot "inconnu" si character_kind vaut -1 (jamais
    lu) ou toute valeur non encore grep-confirmée, plutôt que de
    planter ou de mal encoder silencieusement.
    """
    vec = [0.0] * N_CHARACTER_SLOTS
    vec[character_index_from_kind(character_kind)] = 1.0
    return vec


def _physics_features(profile: CharacterProfile) -> list:
    """
    Extrait un sous-ensemble normalisé de CharacterPhysics (+ le poids,
    qui est un champ top-level de CharacterProfile, pas de physics).
    Un perso jamais peuplé dans characters.yaml retombe sur un profil
    minimal (CharacterPhysics() = tout à zéro) — signal neutre, pas une
    valeur fausse qui induirait le réseau en erreur.
    """
    p = profile.physics
    return [
        p.walk_speed / _MAX_WALK_SPEED,
        p.run_speed / _MAX_RUN_SPEED,
        p.air_speed / _MAX_AIR_SPEED,
        p.air_acceleration_max / _MAX_AIR_ACCEL_MAX,
        p.gravity / _MAX_GRAVITY,
        p.fall_speed / _MAX_FALL_SPEED,
        p.fast_fall_speed / _MAX_FAST_FALL_SPEED,
        p.short_hop_height / _MAX_SH_HEIGHT,
        p.full_hop_height / _MAX_FH_HEIGHT,
        p.air_jump_height / _MAX_AIR_JUMP_HEIGHT,
        profile.weight / _MAX_WEIGHT,
    ]


class SmashEnv(gym.Env):
    """
    Environnement Gymnasium pour SSBU.
    Nécessite que smash_rl_bridge.nro soit chargé dans Ryujinx —
    aucun fallback pymem n'existe : si le mod n'est pas détecté,
    reset() lève une RuntimeError explicite.
    """

    metadata = {"render_modes": ["human"]}

    def __init__(self, config: dict, instance_id: Optional[int] = None):
        super().__init__()
        self.config = config
        # MULTI-INSTANCES (2026-12-19) : quel Ryujinx cet env pilote (et
        # donc quelle mémoire partagée manette + quel process lu par le
        # ModBridge). None = env.instance_id de la config, 0 par défaut
        # (comportement historique, une seule instance).
        if instance_id is None:
            instance_id = config.get("env", {}).get("instance_id", 0)
        self.instance_id = int(instance_id)
        game_cfg = config.get("game", {})

        self.character: CharacterProfile = load_active_character(config)
        logger.info(f"🎮 Personnage : {self.character.name}")

        # Profil de l'ADVERSAIRE (P2) — nécessaire depuis l'ajout des
        # features physics à l'observation (2026-07-20) : le réseau a
        # besoin des stats de mouvement des DEUX joueurs, pas juste du
        # sien. Pas de résolution manuelle YAML possible ici (pas de
        # config "adversaire" — il change de partie en partie) : reste
        # au profil minimal (physics à zéro) tant que character_key_from_kind()
        # n'a pas résolu state.p2.character_kind au premier reset().
        self.opponent_character: CharacterProfile = CharacterProfile(key="unknown")

        self._max_stocks = int(game_cfg.get("stock_count", 3))
        logger.info(f"🏟️  Stocks configurés : {self._max_stocks} (l'IA généralise à toute valeur)")

        # --- Mode de jeu ---
        # "stock" | "time" | "stamina". Le mod ne sait pas sous quelles
        # règles la partie tourne (confirmé empiriquement : en mode
        # Endurance, p1.dmg part bien de 0 et MONTE comme en mode
        # pourcentage classique — c'est juste l'écran qui l'affiche
        # comme "PV restants = max_hp - dégâts"). Conséquence :
        #   - reward et détection de mort fonctionnent DÉJÀ à
        #     l'identique dans les 3 modes, aucun changement requis —
        #     une mort déclenche toujours la même transition
        #     FIGHTER_STATUS_KIND_DEAD, que ce soit par envoi hors
        #     écran (stock/temps) ou par PV à 0 (endurance).
        #   - SEULE la normalisation de l'observation doit s'adapter :
        #     diviser par 999 en mode endurance à 100 PV écraserait le
        #     signal dans une plage 0-0.1, alors que la mort survient
        #     bien avant 999.
        self._game_mode = game_cfg.get("mode", "stock").lower()
        # Vitesse (2026-12-21) : frames de jeu par step() et intervalle de
        # polling du compteur de frame du mod. Voir default.yaml (game).
        self._frame_skip = max(1, int(game_cfg.get("frame_skip", 1)))
        self._frame_poll_s = max(0.0, float(game_cfg.get("frame_poll_interval_ms", 0.5))) / 1000.0
        self._frames_this_step = 1      # frames de jeu écoulées pendant le step() en cours
        # Lockstep (2026-12-21, mod v18 + SmashRLGamepad v2) : le jeu
        # attend Python. Voir ModBridge.lockstep_advance().
        self._lockstep = bool(game_cfg.get("lockstep", False))
        self._lockstep_timeout_ms = int(game_cfg.get("lockstep_timeout_ms", 60000))
        self._ack_timeout_s = float(game_cfg.get("input_ack_timeout_ms", 50)) / 1000.0
        # Pause du jeu pendant l'update PPO (2026-12-21) : voir pause_game().
        self._pause_during_update = bool(game_cfg.get("pause_during_update", True))
        self._game_paused = False
        self._pause_warned = False
        self._last_ack_s = 0.0
        self._ack_misses = 0
        self._last_commit_frame: Optional[int] = None
        # Profilage (2026-12-21) : temps passé à ATTENDRE le jeu dans le
        # step() courant (le reste du step = calcul Python).
        self._last_wait_s = 0.0
        if self._game_mode not in ("stock", "time", "stamina"):
            logger.warning(f"Mode de jeu inconnu '{self._game_mode}' — repli sur 'stock'.")
            self._game_mode = "stock"

        if self._game_mode == "stamina":
            self._stamina_max_hp = float(game_cfg.get("stamina_max_hp", 100.0))
            self._max_damage_norm = self._stamina_max_hp
            logger.info(f"🩸 Mode Endurance | PV configurés : {self._stamina_max_hp:.0f}")
        else:
            self._stamina_max_hp = None
            self._max_damage_norm = _MAX_DMG  # 999.0, mode pourcentage classique

        logger.info(f"🎯 Mode de jeu : {self._game_mode}")

        emu = config.get("emulator", {})
        self._launcher = RyujinxLauncher(
            ryujinx_path=emu.get("ryujinx_path", ""),
            rom_path=emu.get("rom_path", ""),
            startup_delay=emu.get("startup_delay", 8.0),
            instance_id=self.instance_id,
            data_dir=self._instance_data_dir(emu),
        )
        # AJOUTÉ (2026-08-15) : permet de désactiver complètement l'envoi
        # d'input (InputSender en mode lecture seule) — utilisé par
        # record_human_play.py, où un humain contrôle directement via son
        # propre clavier configuré dans Ryujinx. Défaut False partout
        # ailleurs (RL normal inchangé).
        disable_sender = config.get("env", {}).get("disable_input_sender", False)
        self._sender = InputSender(disabled=disable_sender, instance_id=self.instance_id)

        # SELF-PLAY (2026-12-20) : P2 joué par l'IA (version actuelle ou
        # passée, voir env/self_play.py) sur la 2e manette virtuelle
        # (mémoire "..._P2"). Actif seulement si self_play.enabled ET si
        # cette instance est dans self_play.instances (défaut [1] :
        # instance 0 contre le CPU, instance 1 en self-play — choix de
        # Mehdi). Le chemin P1 ci-dessous n'est PAS modifié.
        sp_cfg = config.get("self_play", {}) or {}
        sp_instances = [int(i) for i in (sp_cfg.get("instances", [1]) or [])]
        self.self_play = bool(sp_cfg.get("enabled", False)) and self.instance_id in sp_instances
        self._opponent = None          # OpponentAgent, branché par train.py (attach_opponent)
        self._opp_obs: Optional[np.ndarray] = None
        self._opp_combo = ComboMeta()
        self._opp_pad: Optional[PadController] = None
        self._opp_connected = False
        if self.self_play:
            self._opp_pad = PadController(
                InputSender(disabled=disable_sender, instance_id=self.instance_id, player=2),
                config.get("human_behavior", {}),
            )
            logger.info(f"🤖 Self-play ACTIVÉ sur l'instance {self.instance_id} — P2 = IA "
                        f"(Ryujinx : 'SmashRL Virtual Gamepad P2' en Joueur 2, P2 en joueur humain).")
        self._bridge = ModBridge()
        self._pm: Optional[pymem.Pymem] = None
        self._lockstep = bool(game_cfg.get("lockstep", False))
        if self._lockstep and not (hasattr(self._bridge, "lockstep_advance")
                                   and hasattr(self._sender, "wait_ack")):
            logger.warning("⚠️ game.lockstep=true mais mod_bridge.py/input_sender.py "
                           "sans lockstep (phase 2 non installée) — jeu libre.")
            self._lockstep = False

        rwd = config.get("reward", {})
        self._w_dmg_dealt    = rwd.get("damage_dealt_weight",       1.0)
        # Dégâts SYMÉTRIQUES (2026-12-21, Mehdi : "l'IA se fait bodied, elle
        # se protège pas") : damage_taken_weight absent ou null = l'opposé
        # exact de damage_dealt_weight (chaque % reçu coûte autant qu'un %
        # infligé rapporte, comme Phillip pour Melee).
        _taken = rwd.get("damage_taken_weight")
        self._w_dmg_taken    = -abs(self._w_dmg_dealt) if _taken is None else _taken
        self._p_stock_lost   = rwd.get("stock_lost_penalty",       -5.0)
        self._r_stock_taken  = rwd.get("stock_taken_reward",        5.0)
        self._r_win          = rwd.get("win_reward",               10.0)
        self._p_lose         = rwd.get("lose_penalty",            -10.0)
        self._r_combo_hit    = rwd.get("combo_hit_reward",          0.5)
        # Pendant défensif du bonus de combo (2026-12-21) : se faire
        # enchaîner coûte autant que d'enchaîner rapporte. Avant, le bonus
        # combo (jusqu'à +0.5 par touche = 5 % de dégâts) n'existait que
        # dans un sens et gonflait le bucket dmg_dealt. null = -combo_hit_reward.
        _ct = rwd.get("combo_taken_penalty")
        self._p_combo_taken  = -abs(self._r_combo_hit) if _ct is None else _ct
        self._p2_combo_counter = 0
        self._p2_last_hit_ago  = 9999
        self._p2_last_hit_inst = None
        self._p_offstage     = rwd.get("offstage_no_recovery",     -0.05)
        # Fenêtre de grâce après une tentative de recovery (2026-08-15,
        # correction d'un bug — voir _compute_reward). Un vrai recovery
        # dans Smash prend 1-5 secondes selon le perso/la distance
        # (confirmé par Mehdi) — 90 frames (1.5s) laisse le temps qu'un
        # up-B ou un saut se déroule sans repunir chaque frame suivante.
        self._recovery_grace_frames = int(rwd.get("recovery_grace_frames", 90))
        self._r_shield_block = rwd.get("shield_block_reward",       0.3)
        # Défense réussie (2026-12-21) : petit bonus UNIQUEMENT quand un coup
        # adverse est réellement neutralisé, une fois par fenêtre de hitbox
        # adverse (voir _defense_bonus). Jamais pour tenir le bouclier.
        self._r_dodge_success = rwd.get("dodge_success_reward",     0.3)
        self._defense_window_rewarded = False
        # Contrôle de terrain + edge-guard (backlog point 10). Poids
        # volontairement petits comparés à win/lose (±10) — même logique
        # que whiff/repeat : éviter que l'IA optimise ces bonus plutôt
        # que de réellement chercher à gagner (reward hacking).
        self._w_center_control = rwd.get("center_control_weight",   0.01)
        self._w_approach = rwd.get("approach_opponent_weight", 0.02)
        self._r_edgeguard_kill = rwd.get("edgeguard_kill_bonus",     2.0)
        # Anti-spam (backlog point 4) : pénalise une attaque qui se
        # termine sans avoir jamais touché (whiff), et pénalise la
        # répétition prolongée de la même action d'affilée. NONE est
        # exclu du malus de répétition — rester immobile est un choix
        # tactique, pas du spam.
        self._w_whiff          = rwd.get("whiff_attack_penalty",    -0.1)
        self._repeat_threshold = int(rwd.get("repeat_action_threshold", 4))
        self._w_repeat         = rwd.get("repeat_action_penalty",   -0.02)
        # AJOUTÉ (2026-08-14) : distinct de whiff/repeat — cible
        # spécifiquement le comportement observé par Mehdi en jeu ("l'IA
        # spam les inputs au lieu d'attendre la fin du lag de son
        # dernier coup"). Économiquement significatif (comparé à
        # dmg_dealt_weight=1.0/% et à l'ancien malus repeat, -0.02
        # seulement au-delà de 4 répétitions) — presser un bouton
        # non-NONE alors que can_act==False ne peut RIEN faire dans le
        # jeu (input bufferisé au mieux, gaspillé au pire) et biaise
        # fortement vers le ré-enchaînement automatique du MÊME coup dès
        # que le lag se termine, empêchant toute exploration d'autres
        # options (smash, esquive, déplacement) pendant cette fenêtre.
        self._w_premature_input = rwd.get("premature_input_penalty", -0.05)
        # Saut inutile (2026-12-21, Mehdi : "elle saute beaucoup", JUMP +
        # SHORT_HOP = 34 % des boutons) : sauter ne coûtait rien alors que
        # les aériennes rapportent gros en dmg_dealt. Petit malus par saut
        # (au sol ou en l'air) payé À L'ATTERRISSAGE si, depuis ce saut,
        # l'IA n'a rien touché (ni dégâts, ni bouclier adverse). Exemptés :
        # saut hors-scène ou au rebord (recovery), saut dans la seconde
        # qui suit un coup reçu (s'échapper), saut puis coup reçu (déjà
        # puni par dmg_taken). Même ordre de grandeur que whiff (-0.1) /
        # repeat (-0.02) : petit devant win/lose (±10) et mort (-15).
        self._w_useless_jump = rwd.get("useless_jump_penalty", -0.03)

        # ------------------------------------------------------------ #
        #  Délai de réaction "humain" (2026-08-14)                      #
        # ------------------------------------------------------------ #
        #
        # Objectif : l'IA ne doit pas réagir en 0 frame à un changement
        # d'état (punir la frame EXACTE où l'adversaire redevient
        # vulnérable, dasher un projectile au pixel près, etc.) — un
        # comportement inatteignable pour un humain, même au niveau
        # MKLeo. Implémenté comme un délai entre la DÉCISION du réseau
        # (basée sur l'observation de CETTE frame, le LSTM voit donc
        # tout normalement) et le moment où cette décision est
        # RÉELLEMENT envoyée au jeu — pas un simple post-traitement
        # cosmétique à l'inférence, injecté ICI pendant l'entraînement
        # lui-même pour que la politique apprenne à jouer AVEC cette
        # contrainte (anticiper au lieu de réagir instantanément),
        # plutôt que d'apprendre un jeu frame-parfait puis de faire
        # semblant d'être lente après coup.
        #
        # Bornes MIN/MAX (pas une valeur fixe) : un délai constant
        # deviendrait lui-même un pattern parfaitement prévisible et
        # compensable par la politique — la variance fait partie du
        # réalisme (un humain ne réagit pas avec une latence identique
        # à la frame près à chaque fois).
        #
        # Défaut 0/0 = DÉSACTIVÉ (rétrocompatible) — fonctionnalité
        # expérimentale, à activer explicitement dans default.yaml.
        human_cfg = config.get("human_behavior", {})
        self._reaction_delay_min = int(human_cfg.get("reaction_delay_frames_min", 0))
        self._reaction_delay_max = int(human_cfg.get("reaction_delay_frames_max", 0))
        if self._reaction_delay_min > self._reaction_delay_max:
            raise ValueError(
                f"human_behavior.reaction_delay_frames_min ({self._reaction_delay_min}) "
                f"> reaction_delay_frames_max ({self._reaction_delay_max}) — config invalide."
            )
        # (button, stick, frame_cible) — target_frame = frame de jeu à
        # partir de laquelle cette décision doit être envoyée.
        self._action_queue: "deque[Tuple[int, np.ndarray, int]]" = deque()

        # Durée d'engagement minimale (2026-08-15, round 2) — voir
        # step() pour le détail complet. Défaut 6-15 frames (~100-250ms
        # à 60fps) : même fourchette que le délai de réaction, mais un
        # concept DIFFÉRENT — le délai de réaction retarde l'EFFET d'une
        # décision, la durée d'engagement empêche une décision d'être
        # remplacée trop vite une fois en vigueur. Contrairement au
        # délai de réaction, ACTIF PAR DÉFAUT (pas 0/0) : le spam de
        # stick frame par frame n'est jamais un comportement désiré,
        # même en tout début d'expérimentation.
        commit_cfg = config.get("human_behavior", {})
        self._commit_frames_min = int(commit_cfg.get("commit_frames_min", 6))
        self._commit_frames_max = int(commit_cfg.get("commit_frames_max", 15))
        if self._commit_frames_min > self._commit_frames_max:
            raise ValueError(
                f"human_behavior.commit_frames_min ({self._commit_frames_min}) "
                f"> commit_frames_max ({self._commit_frames_max}) — config invalide."
            )
        self._commit_frames_left = 0

        # Sémantique d'appui (2026-12-19) — voir HOLD_BUTTONS dans
        # input_sender.py et _physical_button() ci-dessous.
        self._press_frames = max(1, int(commit_cfg.get("press_frames", 2)))
        self._decision_age = 0
        self._decision_gap = 0
        self._physical_sent_button = NONE_BUTTON_ID
        self._decision_accepted = False

        # Bords de stage mesurés en jeu — voir _STAGE_LEDGES_PATH.
        self._stage_ledges = _load_stage_ledges()
        self._stage_ledges_dirty = False

        # Diagnostic can_act (2026-08-15) — voir step(). Désactivé par
        # défaut (spam de logs sinon) — activer via
        # env.debug_can_act_transitions: true dans la config pour une
        # session de diagnostic ciblée.
        self._debug_can_act = config.get("env", {}).get("debug_can_act_transitions", False)
        self._debug_last_can_act: Optional[bool] = None
        self._debug_can_act_frames_left = 0
        # Suivi FONCTIONNEL (pas juste diagnostic) de can_act, pour le
        # court-circuit du compteur d'engagement — voir step().
        # TOUJOURS actif, indépendant de self._debug_can_act.
        self._last_can_act_for_commit: Optional[bool] = None

        self._prev_state: Optional[RLBridgeData] = None
        # Remplace l'ancien _last_action (int unique) — l'action est
        # maintenant hybride (bouton discret + stick continu, refonte DI
        # 2026-07-16). _last_stick initialisé à (0,0) = neutre.
        self._last_button: Optional[int] = None
        self._last_stick: np.ndarray = np.zeros(2, dtype=np.float32)
        self._combo_active  = False
        self._combo_counter = 0
        self._last_hit_ago  = 9999
        self._last_dmg_dealt = 0.0
        self._prev_p1_shield = 50.0
        # Bug multi-hits : un coup dont la hitbox reste active plusieurs
        # frames (up-B, fair multi-hit, etc.) incrémentait _combo_counter
        # à chaque frame où delta_p2 > 0 — comptant une seule attaque
        # comme 3-4 maillons de combo. Correction : on détecte le front
        # montant de is_attacking (False→True = nouvelle attaque) et on
        # n'autorise qu'UN SEUL incrément de combo par fenêtre d'attaque.
        # Les dégâts bruts (delta_p2 * weight) restent comptés normalement
        # frame par frame — seul le compteur de CHAÎNE est protégé.
        self._current_attack_hit_registered = False
        # Suivi de répétition pour le malus anti-spam : porte UNIQUEMENT
        # sur le BOUTON (le stick varie en continu par nature — DI/mash
        # incluent, ce n'est PAS du spam à pénaliser, contrairement à un
        # bouton d'attaque martelé). _prev_button garde le bouton du step
        # PRÉCÉDENT (distinct de _last_button, qui sert ailleurs pour la
        # détection de recovery et représente le step COURANT).
        self._prev_button: Optional[int] = None
        self._repeat_streak = 0
        self._premature_input = False   # voir step() — input pressé pendant can_act=False
        self._pending_jumps = 0          # sauts pas encore "justifiés" (voir _compute_reward)
        self._pending_jump_airborne = False
        self._frames_since_hit_for_jump = 9999

        # Tracking de progression des combos (2026-08-14) — P1 (l'agent
        # entraîné) uniquement. Voir _update_combo_tracking().
        self._combo_progress: Dict[str, int] = {}     # nom combo -> index dans sequence
        self._combo_last_frame: Dict[str, int] = {}   # nom combo -> frame du dernier step matché
        # REDESIGN 2026-12-19 : détection par TOUCHE (voir
        # _update_combo_tracking) — instance de coup = (slot, animation).
        self._p1_move_instance = 0
        self._p1_last_slot_seen: int = -1
        self._p1_last_motion_frame = 0.0
        self._last_hit_instance = -1          # instance de coup déjà comptée comme touche
        self._last_hit_event_frame = -1
        self._p2_left_hitstun = True          # P2 est sorti du hitstun depuis la dernière touche ?
        self._combo_completions: Dict[str, int] = {}  # nom -> nb de fois complété dans CET épisode
        # Bonus "savoir" (combos connus + Smashtuces), 2026-12-19.
        self._r_combo_link   = rwd.get("combo_link_bonus", 0.5)    # par maillon après le 1er
        self._r_combo_max    = rwd.get("combo_max_bonus", 1.5)     # plafond par combo
        self._r_recovery     = rwd.get("recovery_success_bonus", 0.3)
        self._r_tech         = rwd.get("tech_bonus", 0.2)
        self._r_meteor       = rwd.get("meteor_edgeguard_bonus", 0.3)
        self._knowledge_anneal_episodes = int(rwd.get("knowledge_anneal_episodes", 3000))
        self._knowledge_min_scale = float(rwd.get("knowledge_min_scale", 0.0))
        self._knowledge_scale = 1.0           # mis à jour par set_knowledge_progress()
        self._frames_since_p1_hit = 9999
        self._recovery_pending = False
        self._meteor_watch_frames = 0
        self._meteor_hit_y = 0.0
        # Détecteurs de techniques déclaratifs (2026-12-21) :
        # config/technique_detectors.yaml, voir env/technique_detectors.py.
        self._tech_detectors = TechniqueDetectors(gap_fn=_hit_gap)
        self._last_reward_breakdown: Dict[str, float] = {}
        # Frames depuis la dernière vraie tentative de recovery (saut ou
        # up-B) — voir _compute_reward. Grande valeur initiale = pas de
        # grâce tant qu'aucune tentative n'a encore eu lieu ce match.
        self._frames_since_recovery_attempt = 9999
        # Hold-gating (2026-08-15) — voir step(). None = rien envoyé
        # encore ce match, la toute première décision passe toujours.
        self._last_sent_button: Optional[int] = None
        self._last_sent_stick: Optional[np.ndarray] = None

        # ------------------------------------------------------------ #
        #  Exploitation des habitudes adverses (2026-08-14)             #
        # ------------------------------------------------------------ #
        #
        # habit_features (shield_rate, ledge_rate, aggression_rate,
        # hit_land_rate, avg_dmg_per_hit) sont DÉJÀ dans l'observation
        # depuis le 2026-07-27, donc le réseau pourrait en principe
        # apprendre seul à les exploiter. En pratique, un bonus EXPLICITE
        # accélère et fiabilise cet apprentissage — même logique que le
        # reward de blocage au bouclier déjà en place, qui existe pour
        # la même raison plutôt que de compter uniquement sur la
        # découverte spontanée. Réutilise des signaux DÉJÀ fiables
        # (dégâts infligés, blocage au bouclier) plutôt que d'inventer
        # une détection d'événement séparée et fragile.
        #
        # Grab vs adversaire qui bloque souvent : un adversaire au
        # shield_rate élevé "mérite" une préférence pour la saisie
        # (qui passe au travers du bouclier) — bonus proportionnel au
        # shield_rate de P2 quand une saisie/pummel/projection connecte.
        self._w_habit_grab_vs_shield = rwd.get("habit_grab_vs_shield_weight", 0.5)

        # Bouclier vs adversaire agressif : un blocage réussi contre un
        # adversaire au aggression_rate élevé "confirme" une lecture
        # payante plus nettement que contre un adversaire passif —
        # multiplicateur additionnel sur le reward de blocage déjà en
        # place (self._r_shield_block), pas un nouveau mécanisme.
        self._w_habit_shield_vs_aggro = rwd.get("habit_shield_vs_aggression_bonus", 0.3)

        # Slots universels considérés comme "a attrapé l'adversaire"
        # pour le bonus grab-vs-shield — grab lui-même (0 dégât typique)
        # ET ses suites (pummel, les 4 projections), n'importe laquelle
        # peut être celle qui inflige les dégâts détectés.
        self._GRAB_FAMILY_SLOTS = frozenset({
            "grab", "pummel", "forward_throw", "back_throw", "up_throw", "down_throw",
        })

        # death_count ne se réinitialise JAMAIS côté mod (il compte les
        # morts depuis le lancement du process Ryujinx, pas depuis le
        # début du match courant). Sans ces baselines, un death_count
        # déjà élevé à cause de matchs/tests précédents ferait calculer
        # des stocks à 0 dès le premier step de chaque nouvel épisode —
        # symptôme observé : défaite instantanée en 1 step, en boucle.
        # reset() les met à jour avec la valeur ACTUELLE de death_count,
        # et _stocks() ne compte que les morts survenues DEPUIS.
        self._p1_death_baseline = 0
        self._p2_death_baseline = 0

        # Baseline de DÉBUT DE MATCH (distincte de death_baseline ci-dessus,
        # qui elle se remet à jour à CHAQUE stock perdu). Sert UNIQUEMENT à
        # compter le nombre TOTAL de KOs marqués par chaque joueur depuis le
        # vrai début du match réel — nécessaire pour départager un match qui
        # se termine par expiration du timer (mode Temps) SANS mort à cet
        # instant précis, où "plus de KOs marqués = gagnant" est le critère
        # retenu (voir step(), détection stage_id==310 indépendante des morts).
        # Mise à jour uniquement quand un vrai nouveau match démarre
        # (is_new_match=True dans reset()), jamais à un simple respawn.
        self._p1_match_start_deaths = 0
        self._p2_match_start_deaths = 0

        # Flag posé par step() dès que stage_id==310 (écran de victoire)
        # est observé, ne serait-ce qu'UNE SEULE frame — remplace toute
        # la logique de polling/attente qui vivait auparavant dans
        # reset() (voir historique dans reset()). Décision de Mehdi
        # (2026-07-26) : pas besoin d'attendre, de vérifier une sortie de
        # l'écran, ni de faire quoi que ce soit d'autre — juste détecter
        # et arrêter le match, c'est tout.
        self._pending_new_match = False

        # Suivi des HABITUDES DE JEU (backlog point 2, décision de Mehdi
        # du 2026-07-27 : features handcraftées EN PLUS du LSTM, pas à sa
        # place). Compteurs bruts cumulés depuis le VRAI DÉBUT DU MATCH
        # (remis à zéro uniquement quand is_new_match=True dans reset() —
        # ne fonctionne correctement que grâce au fix is_new_match de
        # cette même session). Un jeu de compteurs par joueur, construits
        # UNIQUEMENT à partir de données déjà validées ailleurs dans ce
        # projet (shield_active, on_ledge, is_attacking, delta de
        # dégâts) — aucune nouvelle constante Rust à deviner. Convertis
        # en 5 features normalisées par joueur dans _build_obs() :
        # shield_rate, ledge_rate, aggression_rate, hit_land_rate,
        # avg_dmg_per_hit. Voir _update_habit_stats().
        self._p1_habit_frames = 0
        self._p1_habit_shield_frames = 0
        self._p1_habit_ledge_frames = 0
        self._p1_habit_attacking_frames = 0
        self._p1_habit_attack_attempts = 0
        self._p1_habit_attack_hits = 0
        self._p1_habit_damage_dealt = 0.0
        self._p1_habit_was_attacking = False
        self._p1_habit_current_attack_hit = False

        self._p2_habit_frames = 0
        self._p2_habit_shield_frames = 0
        self._p2_habit_ledge_frames = 0
        self._p2_habit_attacking_frames = 0
        self._p2_habit_attack_attempts = 0
        self._p2_habit_attack_hits = 0
        self._p2_habit_damage_dealt = 0.0
        self._p2_habit_was_attacking = False
        self._p2_habit_current_attack_hit = False

        # Espace d'actions hybride (refonte DI, 2026-07-16) : bouton
        # discret (NONE/ATTACK/SPECIAL/JUMP/SHIELD/GRAB) + stick continu
        # (x, y dans [-1, 1]) — remplace l'ancien Discrete(25) à
        # combinaisons figées. Voir input_sender.py / network.py.
        self.action_space = spaces.Dict({
            "button": spaces.Discrete(N_BUTTON_ACTIONS),
            "stick":  spaces.Box(low=-1.0, high=1.0, shape=(2,), dtype=np.float32),
        })
        self.observation_space = spaces.Box(low=-1.0, high=1.0, shape=(OBS_SIZE,), dtype=np.float32)

        logger.info(
            f"SmashEnv v5 | obs={OBS_SIZE} | boutons={N_BUTTON_ACTIONS} + stick continu "
            f"| source=mod uniquement"
        )

    def _stocks(self, fighter, baseline: int) -> int:
        """
        Le mod ne peut pas lire les stocks directement (voir BUILD.md
        section "stocks"). À la place, le mod compte les morts en continu
        depuis son lancement (death_count, jamais remis à zéro). Pour
        obtenir les stocks de L'ÉPISODE COURANT, on ne compte que les
        morts survenues depuis le reset() (voir _p1/_p2_death_baseline).
        """
        return max(0, self._max_stocks - (fighter.death_count - baseline))

    def _resolve_character_profile(
        self, raw_kind: int, current: CharacterProfile, label: str
    ) -> CharacterProfile:
        """
        Résout le profil personnage réel depuis character_kind (fourni par
        le mod chaque frame), pour N'IMPORTE QUEL joueur (P1 ou P2 — label
        sert juste à des logs clairs). Factorisé depuis l'ancienne logique
        P1-only (2026-07-14) lors de l'ajout des features physics
        (2026-07-20), qui a besoin du profil de l'adversaire aussi.

        Retourne `current` inchangé si rien de nouveau à résoudre — ne
        RECHARGE le profil que si la clé détectée diffère de la clé
        actuellement chargée (évite un reload YAML à chaque reset()).
        """
        detected_key = character_key_from_kind(raw_kind)

        if detected_key is not None and detected_key != current.key:
            logger.info(
                f"🔄 Personnage {label} détecté : '{detected_key}' "
                f"(différent du profil actuel '{current.key}') "
                f"— rechargement."
            )
            return load_character_profile(detected_key)

        if detected_key is None and raw_kind != -1:
            # character_kind a bien été lu par le mod (≠ -1, valeur par
            # défaut de FighterData côté Rust avant toute lecture), mais
            # CHARACTER_KIND_MAP n'a pas d'entrée pour cette valeur — cas
            # des DLC récents encore commentés. SANS cet avertissement,
            # l'environnement continuerait silencieusement d'utiliser le
            # profil déjà chargé — trompeur si on ne le remarque pas.
            logger.warning(
                f"⚠️  {label} : character_kind={raw_kind} (0x{raw_kind:X}) "
                f"non reconnu dans CHARACTER_KIND_MAP — profil '{current.key}' "
                f"conservé PAR DÉFAUT, probablement INCORRECT. Vérifie cette "
                f"valeur avec diag_live_mod.py et ajoute-la à CHARACTER_KIND_MAP "
                f"dans character_knowledge.py une fois confirmée."
            )

        return current

    # ---------------------------------------------------------------- #
    #  Gymnasium API                                                     #
    # ---------------------------------------------------------------- #

    def reset(self, seed=None, options=None) -> Tuple[np.ndarray, Dict]:
        super().reset(seed=seed)
        logger.debug("🔄 Reset de l'environnement...")
        # Bords de stage mesurés pendant l'épisode précédent (P0 n°3).
        self._save_stage_ledges()

        # BUG CORRIGÉ (2026-07-20) : avec input_sender v3 (mémoire
        # partagée), bouton+stick restent maintenus TELS QUELS jusqu'au
        # prochain send_action() — ce n'est plus un pulse ponctuel comme
        # avec l'ancien clavier/vgamepad. reset() n'appelait jamais
        # release_all(), donc le dernier stick envoyé avant la fin de
        # l'épisode restait figé pendant toute la durée de reset(). Symptôme
        # observé par Mehdi : le perso semblait "pousser le stick dans une
        # direction sans rien faire d'autre" pendant les transitions de match.
        # Ne fait rien si _sender n'est pas encore connecté (tout premier
        # reset() de la session).
        if self._sender is not None:
            # Lockstep : jeu libre pendant reset() (respawn, écran de
            # résultats, attente du match suivant) ; step() le réactive.
            self.set_lockstep_paused(False)
            try:
                self._sender.release_all()
            except Exception as e:
                # DIAGNOSTIC (2026-07-26) : loggé au lieu d'être avalé
                # silencieusement — si release_all() échoue ICI sans que
                # ça n'apparaisse jamais dans les logs, le dernier input
                # resterait figé. Si ce warning n'apparaît JAMAIS mais que
                # le problème persiste, il n'est pas ici mais côté lecture
                # C# (SmashRLGamepad.cs, hors de ce fichier).
                logger.warning(f"⚠️ release_all() a échoué en tête de reset() : {e}")
        if self._opp_pad is not None:
            self._opp_pad.release()

        is_new_match = True  # valeur par défaut sûre (voir cas ci-dessous)

        # Jeu perdu en cours d'entraînement : ne PAS relancer Ryujinx ici.
        # Un jeu neuf reste au menu, et le mod n'est détecté qu'en match :
        # la recherche échouait après 300 s et arrêtait tout (2026-12-22).
        self._verifier_jeu()

        if not self._launcher.is_running():
            if not self._launcher.launch():
                raise RuntimeError("Impossible de lancer Ryujinx !")

            # Seule utilisation de pymem dans tout le projet : ouvrir
            # le handle process. Aucune lecture d'offset n'a lieu ici.
            self._pm = pymem.Pymem()
            self._pm.open_process_from_id(self._launcher.get_pid())
            self._sender.connect()

            # launcher.launch() attend déjà startup_delay (8s par défaut,
            # config emulator.startup_delay) pour que Ryujinx démarre,
            # mais ça ne garantit pas que le .nro a fini de s'exécuter.
            # 300s : chaque scan peut parcourir plusieurs Go de RAM
            # émulée (borné à 90s/tentative en interne), donc le budget
            # global doit rester généreux plutôt que trop serré.
            if not self._bridge.connect(self._pm, timeout_s=300.0):
                raise RuntimeError(
                    "Le mod smash_rl_bridge.nro n'est pas détecté après 300s.\n"
                    "Vérifie qu'il est dans le dossier plugins Skyline, que\n"
                    "les mods sont activés, et regarde le FICHIER de log Ryujinx\n"
                    "(pas juste la fenêtre console) pour 'SmashRL Bridge'."
                )
            # Premier lancement de la session -> forcément un nouveau match
            # (is_new_match reste True, valeur par défaut ci-dessus).
        else:
            # BUG CORRIGÉ (2026-07-20) : la toute première version se
            # basait sur state.match_active — confirmé empiriquement FAUX
            # par Mehdi (match_active ne redescend jamais à 0 après le
            # premier match de la session).
            #
            # HISTORIQUE (2026-07-22 à 2026-07-26) : plusieurs approches
            # intermédiaires ont essayé de DEVINER ou d'ATTENDRE la fin de
            # match depuis reset() (seuil sur game.stock_count, baseline de
            # match, polling bloquant de stage_id==310 avec fast-path
            # respawn, exigence d'un vrai stage suivant...). Toutes se sont
            # révélées soit invalides sur des règles custom, soit trop
            # lentes, soit source d'interférence (l'IA continuait d'envoyer
            # des inputs pendant les écrans de transition/résultats).
            #
            # Solution retenue (2026-07-26, décision de Mehdi) : la
            # détection est déplacée dans step(), qui vérifie stage_id À
            # CHAQUE FRAME, sans condition. Dès que stage_id==310 est vu
            # ne serait-ce qu'UNE FOIS, step() marque le match comme
            # terminé (self._pending_new_match=True) et termine
            # l'épisode immédiatement — aucune attente, aucune tentative
            # de faire avancer l'écran de résultats, aucune vérification
            # que le match suivant a réellement chargé. reset() n'a plus
            # qu'à consommer ce flag, déjà déterminé par step().
            is_new_match = self._pending_new_match
            self._pending_new_match = False  # consommé, remis à False

            # BUG CORRIGÉ (2026-07-27) : sans attente ici, stage_id reste
            # à 310 pendant TOUTE la durée où Mehdi n'a pas encore validé
            # l'écran de résultats à la main — chaque step() SUIVANT
            # redétectait donc 310 comme une "NOUVELLE" fin de match,
            # redéclenchant reset() en boucle serrée (jusqu'à 2000+ FPS
            # observés, rollouts d'1 seul step, des centaines d'updates
            # PPO inutiles par seconde sur des données quasi vides,
            # jusqu'à ce que Mehdi appuie enfin sur A). Fix minimal : on
            # bloque ICI jusqu'à ce que stage_id sorte de 310 — pas de
            # tentative de faire avancer l'écran, pas de vérification
            # qu'un vrai stage de combat a rechargé (retiré exprès plus
            # tôt, cf. historique ci-dessus) — juste "différent de 310"
            # suffit à casser la boucle. Timeout long (5 min) en filet de
            # sécurité seulement, pas une attente normale attendue.

            if is_new_match:
                wait_start = time.time()
                stuck_on_310 = True
                while time.time() - wait_start < 300.0:
                    arret.verifier()
                    peek = self._bridge.read()
                    if peek is None:
                        self._verifier_jeu()
                    if peek is None or peek.stage_id != self._VICTORY_SCREEN_STAGE_ID:
                        stuck_on_310 = False
                        break
                    time.sleep(0.1)
                if stuck_on_310:
                    logger.warning(
                        "⚠️  Toujours sur stage_id=310 après 5 min d'attente "
                        "— on continue quand même (filet de sécurité)."
                    )

        self._wait_for_match()

        self._prev_state    = None
        self._combo_active  = False
        self._combo_counter = 0
        self._p2_combo_counter = 0
        self._p2_last_hit_ago  = 9999
        self._p2_last_hit_inst = None
        self._defense_window_rewarded = False
        self._last_hit_ago  = 9999
        self._last_dmg_dealt = 0.0
        self._prev_p1_shield = 50.0
        self._current_attack_hit_registered = False
        self._prev_button   = None
        self._last_button   = None
        self._last_stick    = np.zeros(2, dtype=np.float32)
        self._repeat_streak = 0
        self._premature_input = False
        self._pending_jumps = 0
        self._pending_jump_airborne = False
        self._frames_since_hit_for_jump = 9999
        self._combo_progress = {}
        self._combo_last_frame = {}
        self._p1_move_instance = 0
        self._p1_last_slot_seen = -1
        self._p1_last_motion_frame = 0.0
        self._last_hit_instance = -1
        self._last_hit_event_frame = -1
        self._p2_left_hitstun = True
        self._combo_completions = {}
        self._frames_since_p1_hit = 9999
        self._recovery_pending = False
        self._meteor_watch_frames = 0
        self._tech_detectors.reset()
        self._action_queue.clear()
        self._frames_since_recovery_attempt = 9999
        self._last_sent_button = None
        self._last_sent_stick = None
        self._commit_frames_left = 0
        self._last_can_act_for_commit = None
        self._last_commit_frame = None
        self._frames_this_step = 1
        self._decision_age = 0
        self._decision_gap = 0
        self._physical_sent_button = NONE_BUTTON_ID
        # Self-play : même remise à zéro pour la manette P2 et sa méta combo.
        if self._opp_pad is not None:
            self._opp_pad.reset()
        self._opp_combo.reset()

        # BUG CORRIGÉ (2026-08-15) : cette lecture avait disparu (perdue
        # lors d'une édition précédente de cette même zone de reset()
        # plus tôt dans la session) alors que tout le reste de la
        # fonction utilise `state` en dessous (avec de bons gardes
        # `if state:`/`else` déjà en place — seule la lecture elle-même
        # manquait). Confirmé par le NameError exact remonté par Mehdi.
        state = self._bridge.read()

        # Re-résolution automatique du personnage via character_kind
        # (fourni par le mod chaque frame). S'active automatiquement dès
        # qu'une entrée est ajoutée à CHARACTER_KIND_MAP (voir
        # character_knowledge.py), sans autre changement de code
        # nécessaire ici. Appliquée aux DEUX joueurs depuis l'ajout des
        # features physics (2026-07-20) — avant cette date, seul P1
        # était résolu car characters.yaml n'était jamais lu par l'obs.
        if state:
            self.character = self._resolve_character_profile(
                state.p1.character_kind, self.character, "P1"
            )
            self.opponent_character = self._resolve_character_profile(
                state.p2.character_kind, self.opponent_character, "P2 (adversaire)"
            )

        # Point de référence pour CET épisode : les morts déjà comptées
        # avant ce reset() (matchs précédents, tests manuels, etc.) ne
        # doivent pas compter contre le nouvel épisode qui démarre.
        if state:
            self._p1_death_baseline = state.p1.death_count
            self._p2_death_baseline = state.p2.death_count
        else:
            self._p1_death_baseline = 0
            self._p2_death_baseline = 0

        # Baseline de DÉBUT DE MATCH — capturée UNIQUEMENT au vrai début
        # d'un match (jamais à un simple respawn intermédiaire), pour que
        # step() puisse compter les KOs cumulés depuis ce point de départ
        # si le match se termine par expiration du timer (voir step()).
        if is_new_match:
            if state:
                self._p1_match_start_deaths = state.p1.death_count
                self._p2_match_start_deaths = state.p2.death_count
            else:
                self._p1_match_start_deaths = 0
                self._p2_match_start_deaths = 0

            # Compteurs d'habitudes (voir __init__) — remis à zéro UNIQUEMENT
            # au vrai début de match, jamais à un simple respawn, pour que
            # les features reflètent bien le comportement sur TOUT le match.
            self._p1_habit_frames = 0
            self._p1_habit_shield_frames = 0
            self._p1_habit_ledge_frames = 0
            self._p1_habit_attacking_frames = 0
            self._p1_habit_attack_attempts = 0
            self._p1_habit_attack_hits = 0
            self._p1_habit_damage_dealt = 0.0
            self._p1_habit_was_attacking = False
            self._p1_habit_current_attack_hit = False

            self._p2_habit_frames = 0
            self._p2_habit_shield_frames = 0
            self._p2_habit_ledge_frames = 0
            self._p2_habit_attacking_frames = 0
            self._p2_habit_attack_attempts = 0
            self._p2_habit_attack_hits = 0
            self._p2_habit_damage_dealt = 0.0
            self._p2_habit_was_attacking = False
            self._p2_habit_current_attack_hit = False

        obs = self._build_obs(state) if state else np.zeros(OBS_SIZE, np.float32)
        if self.self_play:
            if not self._opp_connected:
                self._opp_connected = self._opp_pad.sender.connect()
            self._opp_obs = (self._build_obs(state, perspective=2) if state
                             else np.zeros(OBS_SIZE, np.float32))
            if is_new_match and self._opponent is not None:
                self._opponent.on_new_match()
        self._prev_state = state
        return obs, {"is_new_match": is_new_match}

    def attach_opponent(self, agent) -> None:
        """SELF-PLAY : branche l'OpponentAgent qui joue P2 (train.py)."""
        self._opponent = agent

    def _update_stage_ledges(self, state) -> None:
        """Enregistre la pos_x d'un perso accroché au rebord (voir
        _STAGE_LEDGES_PATH). Garde la valeur la plus proche du centre."""
        bz = _STAGE_BLASTZONES.get(state.stage_id)
        if bz is None or state.stage_id == self._VICTORY_SCREEN_STAGE_ID:
            return
        center = (bz[1] + bz[2]) / 2.0
        for p in (state.p1, state.p2):
            if p.status != _LEDGE_HANG_STATUS:
                continue
            side = "left" if p.pos_x < center else "right"
            ledges = self._stage_ledges.setdefault(int(state.stage_id), {})
            old = ledges.get(side)
            x = float(p.pos_x)
            closer = old is None or abs(x - center) < abs(old - center) - 0.1
            if closer:
                ledges[side] = round(x, 2)
                self._stage_ledges_dirty = True
                logger.info(
                    f"📏 Bord {side} mesuré pour stage {state.stage_id} "
                    f"({bz[0]}) : x={x:+.2f}"
                )

    def _instance_data_dir(self, emu: dict) -> Optional[str]:
        """Dossier de données Ryujinx de cette instance (2026-12-19).
        Instance 0 : dossier par défaut de Ryujinx (None). Instance N :
        emulator.instance_data_dir avec {n} remplacé par N, par défaut
        %APPDATA%/Ryujinx_SmashRL_{n} (créé par preparer_instances.bat).
        Deux Ryujinx ne peuvent PAS partager le même dossier (sauvegardes
        verrouillées par le premier -> le second plante)."""
        if self.instance_id == 0:
            return None
        template = emu.get("instance_data_dir") or os.path.join(
            os.environ.get("APPDATA", ""), "Ryujinx_SmashRL_{n}")
        return os.path.expandvars(template).replace("{n}", str(self.instance_id))

    def _save_stage_ledges(self) -> None:
        if not self._stage_ledges_dirty:
            return
        # MULTI-INSTANCES (2026-12-19) : plusieurs envs (threads) écrivent
        # le même fichier. Sans verrou ni fusion, le dernier qui écrit
        # effaçait les bords mesurés par les autres. On relit donc le
        # fichier sous verrou et on garde, par côté, la valeur la plus
        # proche du centre du stage (même règle que _update_stage_ledges).
        with _STAGE_LEDGES_LOCK:
            for stage_id, sides in _load_stage_ledges().items():
                bz = _STAGE_BLASTZONES.get(stage_id)
                center = (bz[1] + bz[2]) / 2.0 if bz else 0.0
                mine = self._stage_ledges.setdefault(stage_id, {})
                for side, x in sides.items():
                    old = mine.get(side)
                    if old is None or abs(x - center) < abs(old - center):
                        mine[side] = x
            self._write_stage_ledges()

    def _write_stage_ledges(self) -> None:
        try:
            with open(_STAGE_LEDGES_PATH, "w", encoding="utf-8") as f:
                f.write("# Bords de stage MESURÉS en jeu par smash_env.py (perso\n"
                        "# accroché au rebord, status 119). Ne pas deviner de valeurs.\n")
                yaml.safe_dump(
                    {k: dict(v) for k, v in sorted(self._stage_ledges.items())},
                    f, sort_keys=True,
                )
            self._stage_ledges_dirty = False
        except Exception as e:
            logger.warning(f"⚠️ Échec d'écriture de stage_ledges.yaml : {e}")

    def _stage_edges(self, stage_id: int, left_bz: float, right_bz: float) -> Tuple[float, float]:
        """Bords gauche/droit du stage : mesurés si connus, sinon repli
        sur l'ancien critère blastzone ± 15."""
        ledges = self._stage_ledges.get(int(stage_id), {})
        return ledges.get("left", left_bz + 15), ledges.get("right", right_bz - 15)

    def _physical_button(self, button: int) -> int:
        """Bouton réellement enfoncé à cette frame pour la décision en cours.

        Âge 0..gap-1 : relâché (ré-appui). Ensuite HOLD_BUTTONS restent
        enfoncés toute la décision, les autres seulement `press_frames`
        frames. Voir HOLD_BUTTONS dans input_sender.py.
        """
        if button == NONE_BUTTON_ID:
            return NONE_BUTTON_ID
        age = self._decision_age - self._decision_gap
        if age < 0:
            return NONE_BUTTON_ID
        if button in HOLD_BUTTONS or age < self._press_frames:
            return button
        return NONE_BUTTON_ID

    def _frames_until_phys_change(self, button: int) -> int:
        """Nombre de frames avant que _physical_button(button) change
        (fin du relâchement de ré-appui, ou fin de press_frames)."""
        if button == NONE_BUTTON_ID:
            return 1 << 30
        age = self._decision_age - self._decision_gap
        if age < 0:
            return -age
        if button in HOLD_BUTTONS or age >= self._press_frames:
            return 1 << 30
        return self._press_frames - age

    def _send_and_wait_frames(self, button: int, stick: np.ndarray, frame_before: int,
                              with_opp: bool = False, anchor_frame: Optional[int] = None):
        """Laisse passer frame_skip frames de jeu après l'envoi de l'action.

        L'action (déjà envoyée par step()) reste tenue pendant toute la
        fenêtre ; seul l'appui PHYSIQUE est mis à jour à la frame exacte
        où il doit changer (fin de press_frames, ré-appui) — sans ça un
        bouton "appuyé 2 frames" resterait enfoncé frame_skip frames.
        _decision_age avance du nombre de frames RÉELLEMENT écoulées.
        À frame_skip=1 : identique à l'ancien wait_for_frame_advance().
        """
        # FRAMES RATÉES (2026-12-21, 9 % -> 19 % des steps) : la cible était
        # comptée depuis la frame lue au DÉBUT de step(). Entre la fin du
        # step précédent et cette lecture, Python passe ~4 ms (réseau
        # 2,4 ms + obs/reward 1,6 ms, threads des 2 envs qui se partagent
        # le GIL) pour une frame de 5,7 ms à 176 FPS : dès qu'une frame
        # passait pendant ce trou, le step durait frame_skip+1 frames.
        # On compte maintenant depuis la frame où le step précédent s'est
        # arrêté (anchor_frame) : le trou est absorbé, 1 step = frame_skip
        # frames tant que Python a moins de frame_skip frames de retard.
        base = int(frame_before)
        if anchor_frame is not None and 0 <= base - int(anchor_frame) < self._frame_skip:
            base = int(anchor_frame)
        target = base + self._frame_skip
        cur = int(frame_before)
        state = None
        t0 = time.perf_counter()
        ack_s = 0.0
        while True:
            n = min(target - cur, self._frames_until_phys_change(button))
            if with_opp and self._opp_pad is not None:
                n = min(n, self._opp_pad.frames_until_change())
            n = max(n, 1)
            if self._lockstep:
                # Jeu en pause : on s'assure que Ryujinx a bien pris
                # l'input avant de le laisser avancer de n frames.
                ta = time.perf_counter()
                ok = self._sender.wait_ack(self._ack_timeout_s)
                if with_opp and self._opp_pad is not None:
                    ok = self._opp_pad.sender.wait_ack(self._ack_timeout_s) and ok
                ack_s += time.perf_counter() - ta
                if not ok:
                    self._ack_misses += 1
                new = self._bridge.lockstep_advance(
                    cur + n, timeout_s=0.5, poll_interval_s=self._frame_poll_s,
                    timeout_ms=self._lockstep_timeout_ms,
                )
            else:
                new = self._bridge.wait_for_frame_advance(
                    cur + n - 1, timeout_s=0.5, poll_interval_s=self._frame_poll_s
                )
            if new is None:
                break
            state = new
            adv = int(new.frame) - cur
            if adv <= 0:
                break                      # timeout sans avancer (jeu figé)
            cur = int(new.frame)
            self._decision_age += adv
            if with_opp and self._opp_pad is not None:
                self._opp_pad.advance(adv)
            if cur >= target or adv < n:
                break                      # fenêtre finie (ou timeout partiel)
            physical = self._physical_button(button)
            if physical != self._physical_sent_button:
                self._physical_sent_button = physical
                self._sender.send_action(physical, stick)
        self._last_wait_s = time.perf_counter() - t0
        self._last_ack_s = ack_s
        return state

    # Au-delà de ce nombre de frames de jeu passées sans l'IA entre deux
    # rollouts, le stock en cours n'est plus exploitable (0.5 s de jeu).
    _MAX_UNPLAYED_FRAMES = 30

    def pause_game(self) -> None:
        """Fige le jeu entre deux rollouts (appelé par ppo.py).

        BUG CORRIGÉ (2026-12-21, "elle stagne contre le CPU 3") : le jeu
        continuait pendant l'update PPO (~4 s, soit ~12 s de jeu à 177
        frames/s) avec les manettes relâchées. Contre le CPU, l'IA restait
        immobile et perdait un stock à presque chaque update : 335 des
        1076 stocks du log du 21/12 au soir, gagnés à 2 % seulement contre
        42 % pour les autres. Ces défaites étaient en plus apprises."""
        if self._lockstep or not self._pause_during_update:
            return        # lockstep : le jeu attend déjà Python
        if not hasattr(self._bridge, "pause"):
            return
        self._game_paused = True
        if not self._bridge.pause(self._lockstep_timeout_ms) and not self._pause_warned:
            self._pause_warned = True
            logger.warning(
                "⚠️ Le jeu n'a pas confirmé la pause pendant l'update PPO. "
                "Si ça continue, les stocks en cours seront ignorés à la reprise."
            )

    def resume_game(self) -> bool:
        """Relance le jeu au début d'un rollout. Retourne False si le jeu a
        continué sans l'IA (pause désactivée, refusée ou expirée) : le
        stock en cours ne compte alors ni pour l'apprentissage ni pour
        les statistiques, l'appelant doit faire reset()."""
        state = self._bridge.read()
        if self._game_paused:
            self._bridge.resume()
            self._game_paused = False
        prev = self._prev_state
        if state is None or prev is None:
            return True
        return 0 <= int(state.frame) - int(prev.frame) <= self._MAX_UNPLAYED_FRAMES

    def set_lockstep_paused(self, enabled: bool) -> None:
        """Lockstep on/off côté mod (no-op si lockstep non configuré).
        Off = jeu libre : reset(), fermeture."""
        if self._lockstep:
            self._bridge.set_lockstep(enabled, self._lockstep_timeout_ms)

    def release_inputs(self) -> None:
        """Relâche P1 (et P2 en self-play). Appelé par train.py avant
        update() : le jeu continue pendant l'entraînement PPO, autant
        que l'IA ne reste pas bloquée sur un bouton/stick."""
        self._sender.release_all()
        self._physical_sent_button = NONE_BUTTON_ID
        if self._opp_pad is not None:
            self._opp_pad.release()

    def step(self, action: Dict) -> Tuple[np.ndarray, float, bool, bool, Dict]:
        """
        action : {"button": int, "stick": np.ndarray(2,)} — voir
        action_space (spaces.Dict) défini dans __init__.
        """
        button = int(action["button"])
        stick  = np.asarray(action["stick"], dtype=np.float32)

        state = self._bridge.read()
        if state is None:
            # Avant, un plantage de Ryujinx comptait comme un stock perdu.
            self._verifier_jeu()
        if state is None or state.match_active == 0:
            self._sender.release_all()
            if self._opp_pad is not None:
                self._opp_pad.release()
            return np.zeros(OBS_SIZE, np.float32), 0.0, True, False, {"match_active": False, "decision_accepted": False}

        # ------------------------------------------------------------ #
        #  Délai de réaction "humain" — voir __init__ pour le détail.   #
        # ------------------------------------------------------------ #
        #
        # La décision fraîche (button, stick) que le réseau vient de
        # produire à partir de L'OBSERVATION DE CETTE FRAME est mise en
        # file avec une frame cible d'envoi. Ce qui est RÉELLEMENT
        # envoyé au jeu (et utilisé pour tout le reste de step() —
        # tracking de répétition, pénalité d'input prématuré, etc.) est
        # une décision plus ANCIENNE, décidée reaction_delay frames plus
        # tôt — jamais la décision de cette frame elle-même, tant que le
        # délai est activé.
        if self._reaction_delay_max > 0:
            delay = random.randint(self._reaction_delay_min, self._reaction_delay_max)
            self._action_queue.append((button, stick, state.frame + delay))

            # BUG CORRIGÉ (2026-08-14) : dépiler TOUTES les entrées dues
            # et ne garder que la dernière perdait silencieusement les
            # autres — confirmé par test unitaire (22 actions envoyées
            # sur 50 frames au lieu de ~47 attendues). Cause : un délai
            # VARIABLE peut faire qu'une décision récente (délai court)
            # devienne due en même temps qu'une décision plus ancienne
            # (délai long), créant un embouteillage. Fix : ne dépiler
            # QU'UNE SEULE entrée par frame, en FIFO strict — aucune
            # décision n'est jamais perdue, au pire une entrée attend
            # une frame de plus en cas d'embouteillage (acceptable : un
            # humain n'agit de toute façon qu'une fois par frame).
            if self._action_queue and self._action_queue[0][2] <= state.frame:
                due_button, due_stick, _ = self._action_queue.popleft()
            else:
                due_button, due_stick = None, None

            if due_button is None:
                # Rien n'est encore "dû" (tout début d'épisode, le
                # tampon de délai se remplit) — le personnage ne fait
                # rien plutôt que d'agir avec une décision qui n'existe
                # pas encore, cohérent avec "un humain n'a pas encore
                # réagi dans les toutes premières frames".
                button, stick = NONE_BUTTON_ID, np.zeros(2, dtype=np.float32)
            else:
                button, stick = due_button, due_stick
        # Si reaction_delay_max == 0 (défaut), button/stick restent la
        # décision fraîche de cette frame — comportement inchangé,
        # rétrocompatible.
        _fresh_button, _fresh_stick = button, stick  # avant hold-gating, pour diag_can_act_transitions

        # ------------------------------------------------------------ #
        #  Durée d'engagement minimale (2026-08-15, round 2)            #
        # ------------------------------------------------------------ #
        #
        # ÉLARGI suite au retour de Mehdi : le hold-gating précédent ne
        # couvrait que can_act=False (hitstun/endlag/mort/respawn) —
        # minoritaire dans une partie. Le reste du temps (marche, saut,
        # début d'attaque), le réseau choisissait une NOUVELLE valeur de
        # stick à CHAQUE frame (60x/seconde) — aucun humain ne redécide
        # son angle de stick à cette fréquence. Confirmé par Mehdi en
        # observant l'overlay manette de Ryujinx : le stick "bouge dans
        # tous les sens frame par frame" même quand le perso PEUT agir.
        #
        # Fix : une décision (bouton+stick), une fois acceptée, reste
        # engagée pour une durée MINIMALE avant qu'une nouvelle décision
        # puisse la remplacer — variable (pas fixe, même logique que le
        # délai de réaction : une durée constante serait un pattern
        # prévisible/exploitable), dans une fourchette qui imite un
        # rythme de décision humain plausible plutôt qu'un input à 60Hz.
        # Une nouvelle décision n'est acceptée que quand CETTE fenêtre
        # ET can_act sont vrais tous les deux — jamais forcé d'accepter
        # une nouvelle décision pendant que le personnage est
        # structurellement incapable d'agir.
        #
        # RESPAWN (REBIRTH) EXEMPTÉ (2026-08-15) : Mehdi signale que
        # l'IA semble "lâcher la manette" au respawn alors qu'elle
        # devrait pouvoir agir à ce moment (dérive sur la plateforme de
        # réapparition, contrôlable dans le vrai jeu même si can_act=0
        # côté mod pendant l'invincibilité). can_act=False PENDANT TOUT
        # le REBIRTH bloquait le hold sur le dernier input d'AVANT la
        # mort (souvent NONE ou une action de combat sans rapport) pour
        # toute la durée du respawn. Exemption : pendant REBIRTH
        # spécifiquement, le compteur d'engagement continue de tourner
        # normalement (nouvelles décisions acceptées à la cadence
        # habituelle), sans attendre can_act.
        # DÉRIVATION VÉRIFIÉE (2026-08-15), pas une constante devinée :
        # reader.rs définit invincible = (REBIRTH OU on_ledge) — les
        # deux champs sont exposés séparément côté Python, donc
        # "invincible ET PAS on_ledge" isole exactement REBIRTH sans
        # avoir besoin de la valeur numérique brute du status (résolue
        # par macro côté Rust, non disponible ici sans deviner).
        is_respawning = bool(state.p1.invincible) and not bool(state.p1.on_ledge)

        # BUG CORRIGÉ (2026-08-15, round 3) : le compteur d'engagement
        # décomptait indépendamment du hitstun. Sur un hitstun COURT
        # (plus court que la fenêtre d'engagement encore active au
        # moment du coup), une fois can_act redevenu vrai, le code
        # continuait à tenir la décision D'AVANT LE COUP jusqu'à ce que
        # ce compteur sans rapport arrive à zéro — retardant
        # artificiellement la réaction alors que le personnage pouvait
        # déjà agir. Signalé par Mehdi : "elle reprend le contrôle trop
        # tard". Fix : dès que can_act passe de FAUX à VRAI (fin de
        # hitstun/endlag), court-circuite le compteur — ce moment
        # mérite une décision fraîche IMMÉDIATE, pas d'attendre un timer
        # fixé avant même que le coup n'arrive. Suivi séparément du
        # diagnostic (_debug_last_can_act, qui peut être désactivé) —
        # cette correction fonctionnelle doit TOUJOURS être active.
        just_regained_control = (
            self._last_can_act_for_commit is False and bool(state.p1.can_act) is True
        )
        self._last_can_act_for_commit = bool(state.p1.can_act)
        if just_regained_control:
            self._commit_frames_left = 0

        # 2026-12-21 : décompte en FRAMES de jeu réellement écoulées
        # depuis le step() précédent (frame_skip, ou Python en retard),
        # plus en steps — la durée d'engagement reste 6–15 frames quelle
        # que soit la vitesse du jeu. 1 par step à frame_skip=1 sans retard.
        if self._last_commit_frame is None:
            commit_elapsed = 1
        else:
            commit_elapsed = min(max(int(state.frame - self._last_commit_frame), 1), 600)
        self._last_commit_frame = int(state.frame)
        if self._commit_frames_left > 0:
            self._commit_frames_left -= commit_elapsed

        can_accept_new_decision = (
            self._commit_frames_left <= 0
            and (state.p1.can_act or is_respawning)
        )

        # Audit P0 n°1 (2026-12-19) : ppo.py n'entraîne la politique
        # QUE sur les steps où la décision fraîche du réseau est
        # réellement appliquée. Avant, il apprenait aussi sur les
        # steps où l'env rejouait l'ancienne décision (86 % des steps
        # du log du 20/08) : log_prob d'une action jamais jouée.
        self._decision_accepted = bool(
            can_accept_new_decision or self._last_sent_button is None
        )
        if self._decision_accepted:
            self._last_sent_button, self._last_sent_stick = button, stick
            self._commit_frames_left = random.randint(
                self._commit_frames_min, self._commit_frames_max
            )
            # Nouvelle décision : 1 frame relâchée si ce bouton est
            # encore physiquement enfoncé, sinon le jeu ne voit pas
            # de nouvel appui. SHIELD re-choisi reste tenu.
            self._decision_age = 0
            # Même durée que l'appui (2026-12-25) : Ryujinx ne lit la manette
            # que toutes les ~3 images, 1 seule image relâchée était perdue
            # 7 fois sur 10 (double saut jamais déclenché).
            self._decision_gap = self._press_frames if (
                button != NONE_BUTTON_ID
                and button == self._physical_sent_button
                and button not in CONTINUOUS_HOLD_BUTTONS
            ) else 0
        else:
            button, stick = self._last_sent_button, self._last_sent_stick
            # _decision_age avance en frames dans _send_and_wait_frames()

        # ------------------------------------------------------------ #
        #  Diagnostic can_act (2026-08-15) — voir config debug ci-dessous #
        # ------------------------------------------------------------ #
        #
        # Objectif : vérifier avec de VRAIES données si "l'IA lâche la
        # manette après un hitstun" (signalé par Mehdi) est un bug
        # mécanique (le hold-gating ne laisse pas passer de nouvelle
        # décision au bon moment) ou un manque d'apprentissage (une
        # nouvelle décision EST bien acceptée, mais c'est une décision
        # passive/inefficace — le réseau n'a pas encore appris quoi
        # faire juste après avoir regagné le contrôle). Logue la
        # transition can_act FAUX->VRAI (fin de hitstun/endlag) et les
        # N frames suivantes : décision FRAÎCHE du réseau vs décision
        # RÉELLEMENT envoyée (post hold-gating), pour voir si les deux
        # divergent (bug mécanique) ou si elles concordent mais restent
        # passives (manque d'apprentissage).
        if self._debug_can_act:
            prev_can_act = self._debug_last_can_act
            just_regained_control = (prev_can_act is False and bool(state.p1.can_act) is True)
            self._debug_last_can_act = bool(state.p1.can_act)

            if just_regained_control:
                self._debug_can_act_frames_left = 15  # logue cette frame + les 14 suivantes

            if self._debug_can_act_frames_left > 0:
                marker = " <<< VIENT DE REGAGNER LE CONTRÔLE" if just_regained_control else ""
                logger.info(
                    f"[debug_can_act] frame={state.frame} can_act={bool(state.p1.can_act)} "
                    f"status={state.p1.status} in_air={bool(state.p1.in_air)} "
                    f"fraîche=(bouton={_fresh_button}, stick=[{_fresh_stick[0]:+.2f},{_fresh_stick[1]:+.2f}]) "
                    f"envoyée=(bouton={button}, stick=[{stick[0]:+.2f},{stick[1]:+.2f}]){marker}"
                )
                self._debug_can_act_frames_left -= 1

        # Suivi de répétition pour le malus anti-spam : compare le BOUTON
        # de CE step à celui du step PRÉCÉDENT (capturé avant d'être
        # écrasé par self._last_button ci-dessous). Porte uniquement sur
        # le bouton — le stick varie en continu par nature (DI/mash),
        # ce n'est pas du spam à pénaliser. NONE exclu — voir commentaire
        # sur NONE_BUTTON_ID dans input_sender.py.
        #
        # BUG CORRIGÉ (2026-08-14) : le streak comptait CHAQUE step où le
        # bouton restait identique, y compris pendant que can_act==False
        # (le joueur ne pouvait de toute façon pas choisir autre chose de
        # façon significative — tenir ATTACK pendant qu'UN SEUL coup se
        # déroule sur ~20-30 frames déclenchait déjà le malus, conflant
        # "tenir un input pendant l'exécution normale d'un coup" (pas du
        # spam) avec "re-choisir délibérément le même bouton alors qu'on
        # pouvait agir" (le vrai spam). Ne compte maintenant que les
        # répétitions survenues quand can_act ÉTAIT vrai à CE step — un
        # vrai choix répété, pas juste un input qui traîne pendant
        # l'animation. L'input "prématuré" (pressé pendant can_act=False)
        # a sa PROPRE pénalité séparée ci-dessous, plus significative.
        #
        # BUG CORRIGÉ (2026-12-19, run réel de Mehdi) : avec la fenêtre
        # d'engagement, `button` reste la MÊME décision pendant 6-15
        # frames. Le streak montait donc à chaque frame d'une seule
        # décision : au-delà de 4 frames, malus jusqu'à -0.2/frame, soit
        # ~-1.3 pour UN SEUL coup tenu 15 frames, NONE exempté. Résultat
        # observé : NONE 23 % -> 74 % en 12 updates, entropie 3.31 -> 2.36.
        # Le streak ne compte plus que les DÉCISIONS acceptées
        # consécutives identiques (un vrai choix répété).
        if self._decision_accepted:
            prev_button_for_repeat = self._prev_button
            if (prev_button_for_repeat is not None
                    and button == prev_button_for_repeat
                    and button != NONE_BUTTON_ID):
                self._repeat_streak += 1
            else:
                self._repeat_streak = 0
            self._prev_button = button

        # Pénalité d'input prématuré (2026-08-14, cible directe du
        # comportement "spam au lieu d'attendre la fin du lag" observé
        # par Mehdi) : presser un bouton non-NONE alors que can_act est
        # faux ne peut avoir aucun effet utile immédiat — au mieux
        # bufferisé, au pire gaspillé — et pousse vers le ré-enchaînement
        # automatique du même coup. Appliquée ICI (au moment de l'input),
        # pas dans _compute_reward (qui juge l'état APRÈS action), pour
        # rester au plus près du moment de la décision fautive.
        #
        # BUG CORRIGÉ (2026-12-19) : appliqué à CHAQUE frame où la décision
        # tenue n'était pas NONE et can_act=False, donc pendant tout le
        # hitstun reçu (décision verrouillée, l'IA n'y peut rien) :
        # -0.05/frame qui poussait vers NONE. Ne porte plus que sur une
        # décision FRAÎCHE (hors respawn). Comme le hold-gating n'accepte
        # déjà de décision que si can_act, ce malus ne se déclenche
        # quasiment plus : gardé comme garde-fou si le gating change.
        self._premature_input = bool(
            self._decision_accepted
            and not is_respawning
            and button != NONE_BUTTON_ID
            and not state.p1.can_act
        )

        # Frame moteur AVANT l'action — sert de référence pour la synchro
        # frame-perfect ci-dessous (backlog point 11). Capturé ici plutôt
        # que sur le premier `state` du haut de step() : entre les deux,
        # rien ne change côté jeu, donc c'est équivalent, mais garde
        # l'intention explicite au bon endroit dans la lecture du code.
        frame_before = state.frame

        # SELF-PLAY : décision de P2 à partir de SON obs (vue de P2) de la
        # même frame que celle de P1 — calculée avant l'envoi pour que les
        # deux manettes soient écrites coup sur coup.
        opp_action = None
        if self.self_play and self._opponent is not None and self._opp_obs is not None:
            opp_action = self._opponent.act(self._opp_obs)

        # `button` reste la DÉCISION logique (récompenses, anti-spam,
        # logs) ; seul le bouton physique envoyé au jeu suit la
        # sémantique d'appui.
        physical_button = self._physical_button(button)
        self._physical_sent_button = physical_button
        self._sender.send_action(physical_button, stick)
        if opp_action is not None:
            self._opp_pad.apply(opp_action[0], opp_action[1], state.p2, state.frame,
                                elapsed=commit_elapsed)
        self._last_button = button
        self._last_stick  = stick

        # NOUVEAU (point 11) : synchronise la fin du step() sur une frame
        # moteur RÉELLEMENT écoulée plutôt que sur le sleep() en temps réel
        # d'input_sender.py. Voir le docstring de wait_for_frame_advance()
        # dans mod_bridge.py pour le détail du problème que ça corrige —
        # distinct du sujet FPS/vitesse déjà tranché et abandonné.
        # 2026-12-21 : attend frame_skip frames (au lieu d'une seule), en
        # mettant à jour l'appui physique frame par frame si besoin.
        state = self._send_and_wait_frames(
            button, stick, frame_before, with_opp=opp_action is not None,
            anchor_frame=self._prev_state.frame if self._prev_state is not None else None,
        ) or self._prev_state
        _prev = self._prev_state
        self._frames_this_step = (
            min(max(int(state.frame - _prev.frame), 1), 600) if _prev is not None else 1
        )
        # Bonus "savoir" (combos connus + Smashtuces) : calculés AVANT
        # _compute_reward (qui ne modifie pas _prev_state), exposés dans
        # leur propre bucket "knowledge" du reward_breakdown.
        knowledge_bonus = (self._update_combo_tracking(state)
                           + self._update_technique_bonuses(state))
        reward = self._compute_reward(state) + knowledge_bonus
        self._last_reward_breakdown["knowledge"] = knowledge_bonus
        if self.self_play and self._prev_state is not None and state is not None:
            self._opp_combo.update(state.p2, state.p1, self._prev_state.p2, self._prev_state.p1)

        # Nombre de NOUVELLES morts depuis le reset() de CET épisode
        # (indépendant de l'historique du vrai match en cours — voir
        # explication détaillée dans reset()).
        p1_new_deaths = state.p1.death_count - self._p1_death_baseline
        p2_new_deaths = state.p2.death_count - self._p2_death_baseline

        logger.debug(
            f"step | match_active={state.match_active} "
            f"p1_new_deaths={p1_new_deaths} p2_new_deaths={p2_new_deaths} | "
            f"p1.status={state.p1.status} p1.dmg={state.p1.damage:.1f}"
        )

        # *** REDÉFINITION DE L'ÉPISODE ***
        # Un épisode = UN SEUL échange de stock, pas un match complet à
        # max_stocks. Raison : match_active reste à 1 en continu pendant
        # TOUTE la durée d'un vrai match Smash (les fighters existent du
        # début à la fin, y compris entre chaque respawn) — il ne
        # redevient jamais 0 entre deux pertes de stock. Un reset()
        # Python ne correspond donc PAS au début d'un match frais à
        # max_stocks : c'est un point arbitraire au milieu d'un match
        # réel déjà entamé, dont l'historique est inconnu. Essayer de
        # calculer "stocks restants" à partir de max_stocks - deaths
        # produit un décalage systématique (confirmé empiriquement :
        # baseline capturée à 1 au lieu de 0, un stock "fantôme" compté
        # en trop). Traiter chaque stock perdu comme la fin d'un épisode
        # élimine le problème : peu importe l'historique du match réel,
        # "une nouvelle mort vient de se produire" est toujours vrai ou
        # faux sans ambiguïté, sans avoir besoin de connaître le nombre
        # de stocks restants dans l'absolu.
        terminated = p1_new_deaths >= 1 or p2_new_deaths >= 1
        reward_before_terminal = reward
        if terminated:
            if p2_new_deaths >= 1 and p1_new_deaths == 0:
                reward += self._r_win
                logger.info(f"🏆 Stock gagné ! Reward final : {reward:+.2f}")
            else:
                reward += self._p_lose
                logger.info(f"💀 Stock perdu. Reward final : {reward:+.2f}")
            if self.self_play and self._opponent is not None:
                self._opponent.on_stock_end(p1_won=(p2_new_deaths >= 1 and p1_new_deaths == 0))


        # *** FIN DE MATCH RÉELLE : stage_id==310, À CHAQUE FRAME ***
        # Décision de Mehdi (2026-07-26) : pas besoin d'attendre, de
        # vérifier une sortie de l'écran, ni de faire quoi que ce soit
        # d'autre — dès que stage_id==310 est vu ne serait-ce qu'UNE
        # SEULE fois, le match est considéré terminé. Remplace toute la
        # logique de polling qui vivait auparavant dans reset() (voir
        # historique dans reset()). Vérifié sur CHAQUE step(), pas
        # seulement quand une mort vient d'avoir lieu — un stock perdu et
        # le passage à stage_id==310 n'arrivent quasiment jamais à la
        # même frame (transition mesurée à 3-6s), donc cette détection se
        # déclenche généralement plusieurs steps APRÈS le dernier stock
        # perdu, sur un step() sans mort simultanée.
        match_confirmed_ended = state.stage_id == self._VICTORY_SCREEN_STAGE_ID
        if match_confirmed_ended:
            self._pending_new_match = True

            # BUG CORRIGÉ (2026-07-30) : sans ça, le dernier bouton/stick
            # envoyé par send_action() plus haut dans CE step() restait
            # maintenu tel quel (input_sender v3 = état persistant, pas un
            # pulse) pendant TOUT le temps où reset() reste bloqué sur
            # stage_id==310 (jusqu'à 300s, le temps que Mehdi valide l'écran
            # de résultats à la main) — le seul release_all() existant était
            # en tête de reset(), donc jamais atteint avant ce blocage.
            # Symptôme observé : input figé (stick poussé dans une
            # direction, ou bouton maintenu) pendant la transition de fin
            # de match. Fix : relâcher IMMÉDIATEMENT dès que la fin de
            # match est détectée, sans attendre le prochain reset().
            self._sender.release_all()
            if self._opp_pad is not None:
                self._opp_pad.release()

            if not terminated and self._game_mode != "time":
                # AUDIT P0 n°4 (2026-12-19, v2) : en mode stock/endurance,
                # le match finit forcément sur un dernier stock perdu, qui
                # a DÉJÀ reçu son ±10 au step de la mort. Le départage aux
                # KOs ci-dessous le redonnait une 2e fois (log du 19/12 :
                # "Stock perdu -15.24" puis "P1 perd par KOs -11.23").
                # On termine sans récompense. Pas de dépendance à
                # game.stock_count : la v1 s'arrêtait sur le nombre de
                # morts de la config, faux si le match en jeu a plus de
                # stocks (l'IA s'arrêtait en plein match).
                terminated = True
                logger.info(
                    "🏁 Fin de match (écran de résultats) — dernier stock déjà "
                    "récompensé, pas de départage."
                )
            elif not terminated:
                # Mode Temps. Pas de mort à CETTE frame précise (typiquement mode
                # Temps, ou la mort qui a réellement causé cette fin de
                # match a eu lieu plusieurs steps plus tôt et a déjà donné
                # son propre reward de stock à ce moment-là). Départage
                # par KOs marqués depuis le VRAI début du match (voir
                # _p1/_p2_match_start_deaths dans reset()) — décision de
                # Mehdi : plus de KOs marqués = gagnant.
                terminated = True
                p1_kos_scored = state.p2.death_count - self._p2_match_start_deaths
                p2_kos_scored = state.p1.death_count - self._p1_match_start_deaths

                if p1_kos_scored > p2_kos_scored:
                    reward += self._r_win
                    logger.info(
                        f"🏆 Match terminé — P1 gagne par KOs "
                        f"({p1_kos_scored} vs {p2_kos_scored}) | Reward final : {reward:+.2f}"
                    )
                elif p2_kos_scored > p1_kos_scored:
                    reward += self._p_lose
                    logger.info(
                        f"💀 Match terminé — P1 perd par KOs "
                        f"({p1_kos_scored} vs {p2_kos_scored}) | Reward final : {reward:+.2f}"
                    )
                else:
                    logger.info(
                        f"🤝 Match terminé — égalité de KOs "
                        f"({p1_kos_scored} vs {p2_kos_scored}), aucun bonus/malus appliqué."
                    )

        obs = self._build_obs(state)
        if self.self_play:
            self._opp_obs = self._build_obs(state, perspective=2)
            self._opp_combo.tick(self._frames_this_step)

        # Frames moteur écoulées depuis le step précédent (2026-12-19,
        # diagnostic vitesse). 1 = Python suit le jeu frame par frame ;
        # > 1 = des frames sont passées sans décision (jeu accéléré ou
        # PC saturé). Les durées comptées en steps (press_frames,
        # engagement) durent alors plus longtemps en frames de jeu.
        prev = self._prev_state
        frames_elapsed = int(state.frame - prev.frame) if prev is not None else 1

        self._prev_state      = state
        self._prev_p1_shield  = state.p1.shield_health
        self._last_hit_ago   += self._frames_this_step
        self._p2_last_hit_ago += self._frames_this_step

        info = {
            "p1_damage": state.p1.damage, "p2_damage": state.p2.damage,
            "p1_new_deaths": p1_new_deaths, "p2_new_deaths": p2_new_deaths,
            "p1_death_count_total": state.p1.death_count,
            "p2_death_count_total": state.p2.death_count,
            "combo": self._combo_counter, "frame": state.frame,
            "stage_id": state.stage_id,
            "match_confirmed_ended": match_confirmed_ended,
            # Décomposition du reward (2026-08-15, diagnostic) — voir
            # _compute_reward() pour le détail des 3 buckets.
            # 2026-12-21 : win/lose (±10) de fin de stock ajouté au bucket
            # "stock" (avant, absent du breakdown : la somme des buckets ne
            # montrait pas le plus gros poste du reward).
            "reward_breakdown": self._breakdown_with_terminal(reward - reward_before_terminal),
            # True = la décision fraîche de CE step a été appliquée.
            # Avec reaction_delay > 0, l'action jouée reste une
            # décision plus ancienne : approximation (voir __init__).
            "decision_accepted": self._decision_accepted,
            "frames_elapsed": frames_elapsed,
            "frame_skip": self._frame_skip,
            "t_wait_s": self._last_wait_s,
            "t_ack_s": self._last_ack_s,
            "ack_misses": self._ack_misses,
            # Self-play : version de l'IA qui joue P2 (None = CPU/humain).
            "opponent": self._opponent.tag if (self.self_play and self._opponent is not None) else None,
            # Détecteurs de techniques aboutis à ce step (2026-12-21).
            "techniques": list(self._tech_detectors.last_fired),
        }
        return obs, reward, terminated, False, info

    def release_inputs(self) -> None:
        """Relâche manette + stick (appelé par ppo.py pendant l'update
        quand un rollout est coupé en plein match)."""
        if self._sender is not None:
            self._sender.release_all()
        self._physical_sent_button = NONE_BUTTON_ID
        if self._opp_pad is not None:
            self._opp_pad.release()

    def close(self):
        self._save_stage_ledges()
        try:
            self.set_lockstep_paused(False)   # ne jamais laisser Ryujinx figé
            if self._game_paused:
                self._bridge.resume()
                self._game_paused = False
        except Exception:
            pass
        logger.info("Fermeture de SmashEnv...")
        self._sender.disconnect()
        if self._opp_pad is not None:
            self._opp_pad.sender.disconnect()
        if self._pm:
            self._pm.close_process()
        self._launcher.close()

    # ---------------------------------------------------------------- #
    #  Attente automatique du match (le mod fournit match_active)      #
    # ---------------------------------------------------------------- #

    def _verifier_jeu(self) -> None:
        """Lève JeuPerdu si le mod avait été trouvé et n'est plus lisible.

        ModBridge.read() ne redevient jamais valide après une lecture
        ratée : attendre ne sert à rien. On ne se fie pas à is_running(),
        car un Ryujinx qui plante garde son PID quelques secondes (rapport
        d'erreur Windows), ce qui a fait perdre 5 min le 2026-12-22."""
        if self._pm is not None and not self._bridge.is_connected():
            raise JeuPerdu(self.instance_id)

    def _wait_for_match(self, timeout: float = 300.0):
        logger.debug("⏳ En attente du match (match_active fourni par le mod)...")
        start = time.time()
        while time.time() - start < timeout:
            arret.verifier()
            state = self._bridge.read()
            if state is None:
                self._verifier_jeu()
            if state is not None and state.match_active == 1:
                stage_name = _STAGE_BLASTZONES.get(state.stage_id, ("?",))[0]
                logger.debug(f"✅ Match détecté | stage={stage_name} (id={state.stage_id})")
                return
            elapsed = time.time() - start
            time.sleep(0.1)
        logger.warning("⚠️ Timeout — démarre quand même.")

    # ID de stage observé pendant l'animation de victoire qui suit la fin
    # d'un match réel — CONFIRMÉ EMPIRIQUEMENT par Mehdi le 2026-07-20
    # (diag_live_mod.py, animation de victoire du gagnant). Vrai signal de
    # fin de match, contrairement à match_active qui ne redescend jamais
    # à 0 après le tout premier match de la session (voir reset()).
    _VICTORY_SCREEN_STAGE_ID = 310

    # ---------------------------------------------------------------- #
    #  Suivi des habitudes de jeu (backlog point 2)                      #
    # ---------------------------------------------------------------- #

    def _update_habit_stats(self, state: RLBridgeData, prev: RLBridgeData):
        """
        Met à jour les compteurs bruts de suivi des habitudes (backlog
        point 2). Symétrique pour P1 et P2 — la même logique tourne pour
        les deux, même si seules les stats de l'ADVERSAIRE sont utiles à
        la politique de chaque joueur (ex: dans l'observation de P1, ce
        sont les stats de P2 qui comptent comme "habitudes adverses", et
        inversement — voir _build_obs()).

        Détection front montant de is_attacking répliquée ici (pas
        réutilisée depuis le tracking whiff/combo P1-only existant plus
        bas dans _compute_reward) pour ne pas risquer de perturber cette
        logique déjà validée — code dupliqué en connaissance de cause,
        volontairement isolé.
        """
        for pid, p, opp_prev, opp_now in (
            ("p1", state.p1, prev.p2, state.p2),
            ("p2", state.p2, prev.p1, state.p1),
        ):
            frames_attr        = f"_{pid}_habit_frames"
            shield_attr        = f"_{pid}_habit_shield_frames"
            ledge_attr         = f"_{pid}_habit_ledge_frames"
            attacking_attr     = f"_{pid}_habit_attacking_frames"
            attempts_attr      = f"_{pid}_habit_attack_attempts"
            hits_attr          = f"_{pid}_habit_attack_hits"
            dmg_attr           = f"_{pid}_habit_damage_dealt"
            was_attacking_attr = f"_{pid}_habit_was_attacking"
            hit_registered_attr = f"_{pid}_habit_current_attack_hit"

            setattr(self, frames_attr, getattr(self, frames_attr) + 1)
            if p.shield_active:
                setattr(self, shield_attr, getattr(self, shield_attr) + 1)
            if p.on_ledge:
                setattr(self, ledge_attr, getattr(self, ledge_attr) + 1)

            is_attacking_now = bool(p.is_attacking)
            was_attacking = getattr(self, was_attacking_attr)

            if is_attacking_now:
                setattr(self, attacking_attr, getattr(self, attacking_attr) + 1)

            if is_attacking_now and not was_attacking:
                # Nouvelle attaque (front montant) — nouvelle tentative,
                # remet le flag "a touché" à zéro pour cette fenêtre.
                setattr(self, attempts_attr, getattr(self, attempts_attr) + 1)
                setattr(self, hit_registered_attr, False)

            # Dégâts infligés à L'ADVERSAIRE par CE joueur, entre la
            # frame précédente et maintenant — même signal delta déjà
            # validé ailleurs (whiff/combo P1) pour détecter un coup qui
            # touche, appliqué ici symétriquement aux deux joueurs.
            dmg_delta = opp_now.damage - opp_prev.damage
            if dmg_delta > 0:
                setattr(self, dmg_attr, getattr(self, dmg_attr) + dmg_delta)
                if is_attacking_now and not getattr(self, hit_registered_attr):
                    setattr(self, hits_attr, getattr(self, hits_attr) + 1)
                    setattr(self, hit_registered_attr, True)

            setattr(self, was_attacking_attr, is_attacking_now)

    def _habit_features(self, pid: str) -> list:
        """
        Convertit les compteurs bruts en 5 features normalisées [0,1] :
        shield_rate, ledge_rate, aggression_rate, hit_land_rate,
        avg_dmg_per_hit. pid = 'p1' ou 'p2'. Retourne des zéros neutres
        si aucune frame n'a encore été comptée (tout début de match).
        """
        frames = getattr(self, f"_{pid}_habit_frames")
        if frames == 0:
            return [0.0, 0.0, 0.0, 0.0, 0.0]

        shield_rate = getattr(self, f"_{pid}_habit_shield_frames") / frames
        ledge_rate = getattr(self, f"_{pid}_habit_ledge_frames") / frames
        aggression_rate = getattr(self, f"_{pid}_habit_attacking_frames") / frames

        attempts = getattr(self, f"_{pid}_habit_attack_attempts")
        hits = getattr(self, f"_{pid}_habit_attack_hits")
        hit_land_rate = (hits / attempts) if attempts > 0 else 0.0

        dmg_total = getattr(self, f"_{pid}_habit_damage_dealt")
        avg_dmg_per_hit = (dmg_total / hits / 50.0) if hits > 0 else 0.0
        avg_dmg_per_hit = min(avg_dmg_per_hit, 1.0)

        return [shield_rate, ledge_rate, aggression_rate, hit_land_rate, avg_dmg_per_hit]

    # ---------------------------------------------------------------- #
    #  Suivi de progression des combos (2026-08-14)                     #
    # ---------------------------------------------------------------- #

    def set_knowledge_progress(self, episode: int) -> None:
        """Déclin linéaire des bonus "savoir" (combos + Smashtuces) :
        1.0 à l'épisode 0 -> knowledge_min_scale à
        knowledge_anneal_episodes. Appelé par train.py après chaque
        rollout avec le compteur d'épisodes (persisté dans les
        checkpoints, donc le déclin reprend où il en était après un
        redémarrage). knowledge_anneal_episodes <= 0 = pas de déclin.
        Raison : ces bonus servent à DÉMARRER plus vite (guider
        l'exploration vers des séquences connues), pas à fixer la
        politique finale — à terme seuls dégâts/stocks doivent compter."""
        self._tech_progress(episode)
        if self._knowledge_anneal_episodes <= 0:
            self._knowledge_scale = 1.0
            return
        # 2026-12-21 (Mehdi) : le déclin repart du même épisode que les
        # détecteurs de techniques (config/technique_detectors_state.yaml),
        # pas de l'épisode 0 : l'entraînement en cours avait dépassé les
        # 3000 épisodes et combos/retour/tech ne rapportaient plus rien.
        # Supprimer ce fichier relance les deux déclins à 100 %.
        start = self._tech_detectors.anneal_start or 0
        t = min(max(episode - start, 0) / self._knowledge_anneal_episodes, 1.0)
        self._knowledge_scale = 1.0 - t * (1.0 - self._knowledge_min_scale)

    def _tech_progress(self, episode: int) -> None:
        # Déclin propre aux détecteurs de techniques (voir technique_detectors.py).
        self._tech_detectors.set_progress(episode)

    def _update_combo_tracking(self, state: RLBridgeData) -> float:
        """
        REDESIGN 2026-12-19 — suit la progression de P1 dans les combos
        connus de son perso (self.character.combos) à partir des TOUCHES,
        plus des seules transitions de current_move_slot. Corrige deux
        défauts relevés par l'audit :

        1. Bonus sans vérifier le hit : l'ancienne version récompensait
           une séquence de coups dans le vide (farmable). Maintenant une
           étape ne compte que si P2 prend des dégâts pendant ce coup.
        2. Même slot deux fois d'affilée invisible (jab1->jab2,
           utilt->utilt) : sans passage par -1, current_move_slot ne
           change pas. Une nouvelle INSTANCE de coup est maintenant
           détectée aussi quand motion_frame repart en arrière (nouvelle
           animation, ex: attack_11 -> attack_12).

        Vrai combo : P2 doit rester en hitstun (in_hitstun du mod, qui
        inclut aussi tumble/DOWN_WAIT côté reader.rs — légèrement
        permissif) entre deux touches. Fenêtre : wait_frames +
        tolerance_frames = écart MAX entre la touche de l'étape
        précédente et celle de cette étape.

        Bonus à la complétion : combo_link_bonus x (nb_étapes - 1),
        plafonné à combo_max_bonus, divisé par 2 à chaque nouvelle
        complétion du MÊME combo dans l'épisode (anti-farm), puis
        multiplié par _knowledge_scale (déclin progressif).
        """
        prev = self._prev_state
        if prev is None:
            return 0.0
        frame = state.frame
        slot = state.p1.current_move_slot
        mf = float(state.p1.motion_frame)

        # Nouvelle instance de coup : slot différent, ou même slot mais
        # animation relancée (motion_frame qui recule).
        if slot != self._p1_last_slot_seen or (slot != -1 and mf + 0.5 < self._p1_last_motion_frame):
            self._p1_move_instance += 1
        self._p1_last_slot_seen = slot
        self._p1_last_motion_frame = mf

        # P1 touché ou P2 mort/respawn : toute progression est cassée.
        if (state.p1.damage > prev.p1.damage
                or state.p2.death_count != prev.p2.death_count):
            self._combo_progress.clear()
            self._p2_left_hitstun = True
            return 0.0

        # Sortie du hitstun de P2 depuis la dernière touche (petite
        # marge de 2 frames : in_hitstun peut n'apparaître qu'une frame
        # après la prise de dégâts).
        if (self._last_hit_event_frame >= 0 and frame > self._last_hit_event_frame + 2
                and not state.p2.in_hitstun):
            self._p2_left_hitstun = True

        hit_now = (state.p2.damage > prev.p2.damage
                   and self._p1_move_instance != self._last_hit_instance)
        if not hit_now:
            return 0.0
        self._last_hit_instance = self._p1_move_instance

        slot_name = move_slot_name(slot)
        elapsed = frame - self._last_hit_event_frame if self._last_hit_event_frame >= 0 else 1 << 30
        true_combo = not self._p2_left_hitstun
        self._last_hit_event_frame = frame
        self._p2_left_hitstun = False
        if slot_name is None:
            # Touche non attribuable (projectile, coup hors table) :
            # ni progression ni remise à zéro.
            return 0.0

        bonus = 0.0
        for combo in self.character.combos:
            seq = combo.sequence
            if len(seq) < 2:
                continue
            progress = self._combo_progress.get(combo.name, 0)
            advanced = False
            if progress > 0:
                step_def = seq[progress]
                window = step_def.wait_frames + step_def.tolerance_frames
                if slot_name == step_def.move_slot and true_combo and elapsed <= window:
                    progress += 1
                    advanced = True
                    if progress >= len(seq):
                        n_done = self._combo_completions.get(combo.name, 0)
                        raw = min(self._r_combo_link * (len(seq) - 1), self._r_combo_max)
                        gain = raw * (0.5 ** n_done) * self._knowledge_scale
                        bonus += gain
                        self._combo_completions[combo.name] = n_done + 1
                        progress = 0
                        logger.info(
                            f"🎯 Combo réussi : {combo.name} (P1, frame {frame}, "
                            f"+{gain:.2f}, {n_done + 1}x cet épisode)"
                        )
            if not advanced:
                # Raté ou pas encore commencé : cette touche peut
                # (re)démarrer le combo à l'étape 1.
                progress = 1 if slot_name == seq[0].move_slot else 0
            self._combo_progress[combo.name] = progress
        return bonus

    def _update_technique_bonuses(self, state: RLBridgeData) -> float:
        """
        Bonus "Smashtuces" (config/smashtuces_techniques.yaml, 2026-12-19)
        — uniquement les techniques DÉTECTABLES avec l'état actuel du
        mod ; les autres fiches sont du texte pour humains.

        - Rétablissement / Rattrapage de rebord : P1 éjecté hors-scène
          (touché dans les 120 dernières frames) qui rattrape le rebord
          (CLIFF_CATCH/WAIT) ou reprend pied sur la scène. Une fois par
          sortie ; exiger un coup reçu empêche de farmer en sautant
          soi-même du bord.
        - Rattrapage (tech) : P1 entre dans un status PASSIVE* (tech au
          sol/mur/plafond). Ne peut arriver qu'après une éjection.
        - Smash météore en edgeguard : touche sur P2 hors-scène (en x)
          suivie, dans les 45 frames (hitlag compris), d'une chute de
          P2 en hitstun d'au moins 30 unités sous sa hauteur au moment
          du coup. HEURISTIQUE positionnelle : les traits meteor_spike
          scrapés ne couvrent que 4 persos, inutilisables ici.
        Tous multipliés par _knowledge_scale.
        """
        prev = self._prev_state
        if prev is None:
            return 0.0
        bonus = 0.0
        bz = _STAGE_BLASTZONES.get(state.stage_id, _STAGE_BLASTZONES[-1])
        _, left, right, top, bottom = bz
        edge_left, edge_right = self._stage_edges(state.stage_id, left, right)

        # Retour sur scène après éjection
        # Armé par un coup reçu, consommé à la première sortie : une
        # seule récompense par éjection (sinon re-déclenché à chaque
        # frame passée accroché au rebord, qui compte comme hors-scène).
        if state.p1.damage > prev.p1.damage:
            self._frames_since_p1_hit = 0
        else:
            self._frames_since_p1_hit += self._frames_this_step
        p1_offstage = (state.p1.pos_x < edge_left or state.p1.pos_x > edge_right
                       or state.p1.pos_y < bottom + 20)
        if (p1_offstage and state.p1.in_air and not self._recovery_pending
                and self._frames_since_p1_hit <= 120):
            self._recovery_pending = True
            self._frames_since_p1_hit = 9999   # désarmé jusqu'au prochain coup reçu
        if self._recovery_pending:
            if state.p1.status in _LEDGE_CATCH_STATUSES or (state.p1.on_ground and not p1_offstage):
                bonus += self._r_recovery * self._knowledge_scale
                self._recovery_pending = False
                logger.debug(f"🧗 Retour sur scène réussi (P1, frame {state.frame})")

        # Tech
        if state.p1.status in _TECH_STATUSES and prev.p1.status not in _TECH_STATUSES:
            bonus += self._r_tech * self._knowledge_scale
            logger.debug(f"🛡️ Tech réussi (P1, status {state.p1.status}, frame {state.frame})")

        # Détecteurs déclaratifs (config/technique_detectors.yaml, 2026-12-21).
        # Leur propre déclin (pas _knowledge_scale, déjà à 0 après 3000 épisodes).
        bonus += self._tech_detectors.update(
            state, prev, self._frames_this_step, (edge_left, edge_right, bottom),
            short_hop_pressed=(self._last_button == BUTTON["SHORT_HOP"]),
        )

        # Météore en edgeguard (ancienne heuristique de position) : remplacée
        # par le détecteur smash_meteore (angle de hitbox) quand il est actif.
        p2_off_x = prev.p2.pos_x < edge_left or prev.p2.pos_x > edge_right
        if self._tech_detectors.has("smash_meteore"):
            pass
        elif state.p2.damage > prev.p2.damage and p2_off_x and prev.p2.in_air:
            self._meteor_watch_frames = 45
            self._meteor_hit_y = prev.p2.pos_y
        elif self._meteor_watch_frames > 0:
            self._meteor_watch_frames -= self._frames_this_step
            if not state.p2.in_hitstun and self._meteor_watch_frames < 25:
                self._meteor_watch_frames = 0   # sorti du hitstun : pas un météore
            elif state.p2.pos_y < self._meteor_hit_y - 30.0:
                bonus += self._r_meteor * self._knowledge_scale
                self._meteor_watch_frames = 0
                logger.info(f"☄️ Smash météore en edgeguard (P1, frame {state.frame})")
        return bonus

    # ---------------------------------------------------------------- #
    #  Reward shaping                                                   #
    # ---------------------------------------------------------------- #

    def _compute_reward(self, state: RLBridgeData) -> float:
        if self._prev_state is None:
            # BUG CORRIGÉ (2026-08-15) : sans ce reset explicite,
            # _last_reward_breakdown gardait les valeurs du DERNIER
            # step de l'épisode PRÉCÉDENT (juste avant la perte de
            # stock) — reportées à nouveau dans info{} pour CE step
            # (reward réel = 0.0 ici), donc comptées deux fois par
            # l'accumulateur de collect_rollout() à chaque frontière
            # d'épisode. Confirmé empiriquement par Mehdi : écart de
            # ~-8.9 par épisode entre la somme des 3 buckets et le
            # mean_reward réel sur 94 épisodes (~-838 au total).
            self._last_reward_breakdown = {"dmg_dealt": 0.0, "dmg_taken": 0.0, "combo": 0.0,
                                           "position": 0.0, "defense": 0.0, "stock": 0.0, "other": 0.0, "jumps": 0.0}
            return 0.0
        reward, prev = 0.0, self._prev_state

        # Décomposition du reward par composante (2026-08-15) — capture
        # des points de contrôle SANS toucher au calcul lui-même
        # (moins risqué que d'instrumenter chaque ligne individuellement
        # dans une fonction déjà dense). Objectif : diagnostiquer QUELLE
        # composante domine un reward total qui stagne/empire, plutôt
        # que de deviner (voir échange avec Mehdi, 2026-08-15 — reward
        # moyen -40 à -46 sur 500 épisodes sans amélioration claire).
        self._rw_checkpoint = reward  # = 0.0 ici, point de départ

        # Suivi des habitudes de jeu (backlog point 2) — indépendant du
        # calcul de reward, mais fait ici car prev/state sont déjà en main.
        self._update_habit_stats(state, prev)

        # Blastzones du stage courant — calculées une seule fois ici et
        # réutilisées par le contrôle de terrain, l'edge-guard, ET le
        # malus offstage existant plus bas (avant : recalculées deux
        # fois dans cette même fonction).
        bz = _STAGE_BLASTZONES.get(state.stage_id, _STAGE_BLASTZONES[-1])
        _, left, right, top, bottom = bz
        self._update_stage_ledges(state)
        edge_left, edge_right = self._stage_edges(state.stage_id, left, right)

        # ── Contrôle du terrain (backlog point 10) ───────────────────────
        # Bonus continu, minuscule, pour rester proche du centre du stage
        # plutôt que de camper en bord — pure orientation de style de jeu,
        # pas un objectif en soi (poids <<< win/lose, voir __init__).
        stage_center_x = (left + right) / 2.0
        half_width = max((right - left) / 2.0, 1.0)
        center_score = 1.0 - min(abs(state.p1.pos_x - stage_center_x) / half_width, 1.0)
        # × frames du step : même bonus par seconde de jeu quel que soit frame_skip
        reward += center_score * self._w_center_control * self._frames_this_step

        # ── Rapprochement de l'adversaire (2026-08-15) ───────────────────
        # Signalé par Mehdi : l'IA n'essaie même pas d'approcher son
        # adversaire. Cohérent avec l'absence de tout incitatif direct —
        # seul damage_dealt_weight récompense indirectement le
        # rapprochement, mais UNIQUEMENT une fois le coup déjà connecté
        # (signal sparse, tardif). Sans incitatif à réduire la distance
        # AVANT de pouvoir frapper, la politique n'a aucune raison
        # d'apprendre à s'approcher (problème classique de l'œuf et la
        # poule sur un reward sparse). Bonus continu et modeste
        # (poids <<< dmg_dealt) proportionnel à la RÉDUCTION de distance
        # entre cette frame et la précédente — encourage la tendance
        # générale à se rapprocher sans dicter un chemin précis ni
        # dominer la stratégie globale.
        prev_dist = abs(prev.p1.pos_x - prev.p2.pos_x)
        curr_dist = abs(state.p1.pos_x - state.p2.pos_x)
        reward += (prev_dist - curr_dist) * self._w_approach

        # 2026-12-21 : centre + rapprochement dans leur propre bucket
        # "position". Avant, ils tombaient dans dmg_dealt (point de contrôle
        # pris avant eux) et gonflaient ce poste à chaque step, même sans
        # aucun coup donné.
        self._rw_position = reward - self._rw_checkpoint
        self._rw_checkpoint = reward

        # ── Détection front montant/descendant de is_attacking ──────────
        # Front montant (False→True) : nouvelle attaque démarrée.
        # Front descendant (True→False) : attaque terminée.
        # Dans les deux cas on autorise à nouveau un incrément de combo
        # pour la prochaine touche — ce qui distingue "même coup qui
        # continue" de "nouvel coup qui connecte".
        was_attacking     = bool(prev.p1.is_attacking)
        is_attacking_now  = bool(state.p1.is_attacking)
        attack_transition = was_attacking != is_attacking_now

        # Pénalité whiff (anti-spam, backlog point 4) : l'attaque qui
        # vient de SE TERMINER (front descendant) n'a jamais touché
        # pendant toute sa fenêtre active. On vérifie le flag AVANT de
        # le réinitialiser juste en dessous, sinon on ne détecterait
        # jamais un raté — il serait toujours remis à False avant d'être
        # lu. Ne se déclenche qu'une fois par attaque (pas par frame),
        # symétrique du garde déjà utilisé pour compter les touches.
        if attack_transition and was_attacking and not self._current_attack_hit_registered:
            reward += self._w_whiff

        if attack_transition:
            self._current_attack_hit_registered = False

        delta_p2 = state.p2.damage - prev.p2.damage
        delta_p1 = state.p1.damage - prev.p1.damage
        # Bucket dmg_dealt = dégâts BRUTS seulement (2026-12-21). Avant, il
        # contenait aussi le bonus combo et le bonus grab-vs-shield, ce qui
        # faisait paraître dmg_dealt 6x plus gros que dmg_taken alors que
        # les deux poids sont égaux. Combo/grab -> bucket "combo".
        rw_combo = 0.0
        if delta_p2 > 0:
            # Dégâts bruts : toujours récompensés, qu'il s'agisse du
            # 1er ou du 5e frame du même coup multi-hit.
            reward += delta_p2 * self._w_dmg_dealt
            reward_before_combo = reward

            # Maillon de combo : UNE SEULE fois par fenêtre d'attaque.
            # Sans ce garde, un up-B qui touche sur 4 frames consécutives
            # comptait comme 4 maillons et gonflait artificiellement le
            # _combo_counter (et le reward associé).
            if not self._current_attack_hit_registered:
                # 2026-12-21 : vrai combo seulement — P2 était encore en
                # hitstun (can_act=0) au step précédent. Avant, n'importe
                # quelle touche moins d'1 s après la précédente comptait,
                # même si P2 aurait pu se défendre entre les deux.
                true_combo = bool(prev.p2.in_hitstun) and not prev.p2.can_act
                if self._last_hit_ago < 60 and true_combo:
                    self._combo_counter += 1
                    self._combo_active = True
                    reward += self._r_combo_hit * min(self._combo_counter / 5.0, 1.0)
                else:
                    self._combo_counter, self._combo_active = 1, True
                self._current_attack_hit_registered = True

            self._last_hit_ago, self._last_dmg_dealt = 0, delta_p2

            # Bonus grab-vs-shield (2026-08-14) : dégâts infligés PAR une
            # saisie/pummel/projection (pas une attaque normale) contre
            # un adversaire dont le shield_rate cumulé est élevé — voir
            # __init__ pour la justification complète. move_slot_name()
            # peut retourner None si le coup n'est pas dans notre table
            # (rare pour la famille grab, très stable/universelle) —
            # dans ce cas, pas de bonus plutôt qu'un faux positif.
            p1_slot_name = move_slot_name(state.p1.current_move_slot)
            if p1_slot_name in self._GRAB_FAMILY_SLOTS:
                p2_shield_rate = self._habit_features("p2")[0]  # index 0 = shield_rate
                reward += self._w_habit_grab_vs_shield * p2_shield_rate

            rw_combo += reward - reward_before_combo

        self._rw_dmg_dealt = reward - self._rw_checkpoint - rw_combo
        self._rw_checkpoint = reward
        rw_combo_taken = 0.0

        if delta_p1 > 0:
            reward += delta_p1 * self._w_dmg_taken
            self._combo_active, self._combo_counter = False, 0
            # Miroir du bonus combo : P1 touché alors qu'il était encore en
            # hitstun = P2 le combote. Une fois par nouvelle touche (P1
            # sorti de hitstun ou nouveau coup après >= 1 step sans dégâts).
            # Nouvelle touche = nouvelle instance du coup de P2 (autre
            # animation, ou motion_frame revenu en arrière) : un multi-hit
            # ne compte qu'une fois, comme côté P1.
            inst = (int(state.p2.motion_kind_hash), float(state.p2.motion_frame))
            last = self._p2_last_hit_inst
            new_hit = last is None or inst[0] != last[0] or inst[1] < last[1]
            self._p2_last_hit_inst = inst
            if new_hit:
                p1_comboed = bool(prev.p1.in_hitstun) and not prev.p1.can_act
                if self._p2_last_hit_ago < 60 and p1_comboed:
                    self._p2_combo_counter += 1
                    pen = self._p_combo_taken * min(self._p2_combo_counter / 5.0, 1.0)
                    reward += pen
                    rw_combo_taken += pen
                else:
                    self._p2_combo_counter = 1
            self._p2_last_hit_ago = 0

        if self._last_hit_ago > 60:
            self._combo_active, self._combo_counter = False, 0

        self._rw_dmg_taken = reward - self._rw_checkpoint - rw_combo_taken
        self._rw_combo = rw_combo + rw_combo_taken
        self._rw_checkpoint = reward

        if self._stocks(state.p1, self._p1_death_baseline) < self._stocks(prev.p1, self._p1_death_baseline):
            reward += self._p_stock_lost
        if self._stocks(state.p2, self._p2_death_baseline) < self._stocks(prev.p2, self._p2_death_baseline):
            reward += self._r_stock_taken

            # Bonus edge-guard (backlog point 10) : on regarde l'état de
            # P2 à la frame PRÉCÉDENTE (prev), pas la frame courante —
            # après une mort, pos_x/pos_y sont déjà réinitialisés au
            # respawn et ne reflètent plus la situation qui a causé la
            # mort. Même logique que le malus offstage_no_recovery
            # appliqué à P1 plus bas, mais du point de vue de P2 : mort
            # hors-stage, en l'air, sans saut restant = kill edge-guard
            # plutôt qu'une mort "gratuite" au centre du stage.
            prev_p2_offstage = (prev.p2.pos_x < edge_left or prev.p2.pos_x > edge_right
                                 or prev.p2.pos_y < bottom + 20)
            if prev_p2_offstage and prev.p2.in_air and prev.p2.jumps_left == 0:
                reward += self._r_edgeguard_kill

        # Pertes/prises de stock + bonus edge-guard -> bucket "stock".
        self._rw_stock = reward - self._rw_checkpoint
        self._rw_checkpoint = reward

        # ── Défense réussie (2026-12-21) — remplace l'ancien bonus ───────
        # BUG de l'ancien code : il exigeait shield_active (GUARD/GUARD_ON/
        # GUARD_OFF) ET une baisse du bouclier > 0.5. Or un coup bloqué fait
        # passer en GUARD_DAMAGE (shield_active = 0 dans reader.rs) : le vrai
        # blocage n'était presque jamais payé. À l'inverse, le bouclier tenu
        # fond tout seul (~0.15/frame) : avec 4+ frames par step la baisse
        # dépassait 0.5 et TENIR le bouclier rapportait +0.3. D'où un
        # bouclier "au hasard" 15-20 % du temps.
        reward += self._defense_bonus(state, prev, delta_p1)
        self._rw_defense = reward - self._rw_checkpoint
        self._rw_checkpoint = reward

        p1_offstage = (state.p1.pos_x < edge_left or state.p1.pos_x > edge_right
                       or state.p1.pos_y < bottom + 20)

        # BUG CORRIGÉ (2026-08-15) : deux problèmes dans l'ancienne
        # logique, trouvés ensemble suite à un signalement de Mehdi
        # (l'IA "perdue" hors-scène, se suicide même après un
        # accrochage au bord) :
        #
        # 1. no_recovery ne regardait que self._last_button/_last_stick
        #    — l'action de la SEULE frame précédente. Un vrai up-B joue
        #    son animation sur 20-40+ frames ; dès la frame suivante,
        #    _last_button change (l'IA choisit une nouvelle action
        #    chaque frame) et le malus se remettait à s'appliquer à
        #    CHAQUE frame suivante du recovery, même après un up-B
        #    parfaitement exécuté. Un recovery complet prend 1-5s selon
        #    le perso/la distance (confirmé par Mehdi) — ce bug punissait
        #    la quasi-totalité d'une tentative réussie.
        # 2. La détection du up-B reposait sur "stick.y > 0 = HAUT",
        #    une convention JAMAIS vérifiée empiriquement (voir
        #    l'avertissement historique dans input_sender.py).
        #
        # Fix : current_move_slot (déjà validé en jeu, phase 3.B) dit
        # directement et fiablement si up_special est EN COURS —
        # plus besoin d'interpréter le signe du stick. Combiné à un
        # compteur de frames depuis la dernière tentative (saut OU
        # up-B), avec une fenêtre de grâce configurable
        # (recovery_grace_frames, 90 par défaut = 1.5s) — le malus ne
        # s'applique que si AUCUNE tentative n'a eu lieu depuis ce
        # délai, pas à chaque frame individuelle.
        p1_attempting_recovery = (
            state.p1.jumps_left < prev.p1.jumps_left  # saut vient d'être consommé
            or move_slot_name(state.p1.current_move_slot) == "up_special"
        )
        if p1_attempting_recovery:
            self._frames_since_recovery_attempt = 0
        else:
            self._frames_since_recovery_attempt += self._frames_this_step

        if p1_offstage and state.p1.in_air:
            no_jumps = state.p1.jumps_left == 0
            no_recovery = self._frames_since_recovery_attempt > self._recovery_grace_frames
            # BUG CORRIGÉ (2026-08-15, round 2) : is_helpless (chute libre
            # après un up-B ou un saut aérien, FIGHTER_STATUS_KIND_FALL_
            # SPECIAL, confirmé empiriquement) n'était utilisé NULLE PART
            # dans ce fichier malgré son intention documentée. Un vrai
            # recovery peut prendre 1-5s (confirmé par Mehdi) — au-delà de
            # recovery_grace_frames (90 = 1.5s), un perso encore helpless
            # (plus de saut, up-B déjà utilisé, RIEN de plus à tenter)
            # recevait quand même le malus, alors qu'il a déjà fait tout
            # ce qui était possible. Exempté explicitement : le malus ne
            # sert à rien une fois qu'il n'y a plus AUCUNE option restante.
            if no_jumps and no_recovery and not state.p1.is_helpless:
                reward += self._p_offstage * self._frames_this_step

        # Pénalité d'input prématuré (2026-08-14, voir step() pour le
        # calcul du flag) : distincte du malus de répétition — cible
        # spécifiquement "presser un bouton alors qu'on ne pouvait pas
        # encore agir", pas "répéter le même choix plusieurs fois de
        # suite quand on le pouvait".
        if self._premature_input:
            reward += self._w_premature_input

        # Pénalité de répétition (anti-spam, backlog point 4) : au-delà
        # du seuil configuré de sélections consécutives de LA MÊME
        # action, chaque répétition supplémentaire coûte un peu plus.
        # Plafonné à 10 répétitions au-delà du seuil pour éviter un
        # reward qui s'effondre sans fond sur une très longue série —
        # même logique de plafond que le bonus de combo plus haut.
        if self._repeat_streak > self._repeat_threshold:
            over = self._repeat_streak - self._repeat_threshold
            reward += self._w_repeat * min(over, 10)

        self._rw_other = reward - self._rw_checkpoint
        self._rw_checkpoint = reward

        # ── Sauts inutiles (2026-12-21) — voir __init__ ───────────────────
        reward += self._useless_jump_cost(state, prev, p1_offstage, delta_p1)
        self._rw_jumps = reward - self._rw_checkpoint

        # Expose les 3 buckets pour que step() les remonte dans info{}
        # (voir step()) — dmg_dealt/dmg_taken isolés (les deux plus gros
        # postes attendus), "other" regroupe stocks/edgeguard/shield/
        # offstage/premature_input/repeat en un seul bucket (suffisant
        # pour un premier diagnostic ; à affiner si "other" domine de
        # façon inattendue).
        self._last_reward_breakdown = {
            "dmg_dealt": self._rw_dmg_dealt,
            "dmg_taken": self._rw_dmg_taken,
            "combo":     self._rw_combo,
            "position":  self._rw_position,
            "defense":   self._rw_defense,
            "stock":     self._rw_stock,
            "other":     self._rw_other,
            "jumps":     self._rw_jumps,
        }

        return reward

    def _breakdown_with_terminal(self, terminal: float) -> Dict[str, float]:
        bd = dict(self._last_reward_breakdown)
        if terminal:
            bd["stock"] = bd.get("stock", 0.0) + terminal
        return bd

    def _p2_threat_overlaps_p1(self, state: RLBridgeData) -> Tuple[bool, bool]:
        """(P2 a une hitbox active, une hitbox active de P2 chevauche les
        hurtbox de P1). Hitbox du COMBATTANT P2 seulement : le propriétaire
        des projectiles n'est pas connu (owner=-1), un projectile de P1
        lui-même passerait pour une menace. Les projectiles bloqués au
        bouclier restent détectés par le shieldstun."""
        p2 = state.p2
        n = min(int(getattr(p2, "n_hitboxes", 0)), len(p2.hitboxes))
        active = overlap = False
        for j in range(n):
            h = p2.hitboxes[j]
            if not h.active:
                continue
            active = True
            if _hit_gap(h, state.p1)[0] < 0.0:
                overlap = True
                break
        return active, overlap

    def _defense_bonus(self, state: RLBridgeData, prev: RLBridgeData,
                       delta_p1: float) -> float:
        """Petit bonus de défense RÉUSSIE (2026-12-21), au plus une fois par
        fenêtre de hitbox active de P2 (un multi-hit bloqué = un bonus) :
          - bouclier : shieldstun_left (mod v19, 0 hors GUARD_DAMAGE) qui
            apparaît ou remonte = un coup (ou projectile) vient d'être pris
            dans le bouclier. Parry compris s'il passe par GUARD_DAMAGE.
          - bouclier/parry sans shieldstun lisible : hitbox de P2 qui
            chevauche les hurtbox de P1 en bouclier, sans dégâts.
          - esquive : P1 intangible (hit_status 2 : esquive au sol, roulade,
            esquive aérienne) hors rebord/respawn, hitbox de P2 qui le
            chevauche, sans dégâts.
        Rien pour tenir le bouclier ou esquiver dans le vide : il faut un
        coup réellement neutralisé, sinon l'IA apprend à camper."""
        p1 = state.p1
        p2_active, overlap = self._p2_threat_overlaps_p1(state)
        ss_now = float(getattr(p1, "shieldstun_left", 0.0))
        ss_prev = float(getattr(prev.p1, "shieldstun_left", 0.0))
        shield_hit = ss_now > 0.0 and ss_now > ss_prev

        if not p2_active and not shield_hit:
            # Fenêtre adverse terminée : le prochain coup pourra rapporter.
            self._defense_window_rewarded = False
            return 0.0
        if self._defense_window_rewarded or delta_p1 > 0:
            return 0.0

        in_shield = bool(p1.shield_active) or ss_now > 0.0
        intangible = (int(getattr(p1, "hit_status", 0)) == 2
                      and not p1.on_ledge and not p1.invincible)
        bonus = 0.0
        if shield_hit or (overlap and in_shield):
            bonus = self._r_shield_block
            if bonus:
                # Bonus shield-vs-aggression (2026-08-14), conservé : un
                # blocage contre un adversaire agressif vaut un peu plus.
                p2_aggression_rate = self._habit_features("p2")[2]
                bonus += self._w_habit_shield_vs_aggro * p2_aggression_rate
        elif overlap and intangible:
            bonus = self._r_dodge_success
        if bonus:
            self._defense_window_rewarded = True
        return bonus

    def _useless_jump_cost(self, state: RLBridgeData, prev: RLBridgeData,
                           p1_offstage: bool, delta_p1: float) -> float:
        """Malus des sauts qui n'ont servi à rien (2026-12-21), payé à
        l'atterrissage. jumps_left = JUMP_COUNT_MAX - JUMP_COUNT (reader.rs) :
        baisse au saut depuis le sol comme au saut aérien."""
        if delta_p1 > 0:
            self._frames_since_hit_for_jump = 0
        else:
            self._frames_since_hit_for_jump += self._frames_this_step
        if self._w_useless_jump == 0.0:
            return 0.0
        used = int(prev.p1.jumps_left) - int(state.p1.jumps_left)
        recovering = p1_offstage or bool(state.p1.on_ledge) or bool(prev.p1.on_ledge)
        if used > 0 and not recovering and self._frames_since_hit_for_jump > 60:
            self._pending_jumps += min(used, 2)
        if not self._pending_jumps:
            return 0.0
        touched = (state.p2.damage > prev.p2.damage
                   or prev.p2.shield_health - state.p2.shield_health > 0.5)
        if touched or delta_p1 > 0 or recovering:
            # Utile (a touché), déjà puni (coup reçu) ou devenu un recovery.
            self._pending_jumps, self._pending_jump_airborne = 0, False
            return 0.0
        if state.p1.in_air:
            self._pending_jump_airborne = True
            return 0.0
        if state.p1.on_ground and self._pending_jump_airborne:
            cost = self._w_useless_jump * self._pending_jumps
            self._pending_jumps, self._pending_jump_airborne = 0, False
            return cost
        return 0.0

    # ---------------------------------------------------------------- #
    #  Observation (133 features)                                       #
    # ---------------------------------------------------------------- #

    def _build_obs(self, state: RLBridgeData, perspective: int = 1) -> np.ndarray:
        """perspective=1 : obs de P1 (inchangée). perspective=2 (self-play) :
        la MÊME obs vue de P2 — p1/p2 inversés partout (SwappedState), ainsi
        que baselines, profils, habitudes et méta combo (ComboMeta de P2).
        Ainsi le même réseau peut jouer l'un ou l'autre port."""
        obs: list = []
        bz = _STAGE_BLASTZONES.get(state.stage_id, _STAGE_BLASTZONES[-1])
        _, bz_l, bz_r, bz_t, bz_b = bz

        if perspective == 2:
            state = SwappedState(state)
            self_base, opp_base = self._p2_death_baseline, self._p1_death_baseline
            players = [
                ("p2", state.p1, state.p2, self_base, self.opponent_character),
                ("p1", state.p2, state.p1, opp_base, self.character),
            ]
            c = self._opp_combo
            combo_meta = (c.active, c.counter, c.last_hit_ago, c.last_dmg)
        else:
            self_base, opp_base = self._p1_death_baseline, self._p2_death_baseline
            players = [
                ("p1", state.p1, state.p2, self_base, self.character),
                ("p2", state.p2, state.p1, opp_base, self.opponent_character),
            ]
            combo_meta = (self._combo_active, self._combo_counter,
                          self._last_hit_ago, self._last_dmg_dealt)

        for pid, p, opp, baseline, char_profile in players:
            accel_x = (p.vel_x - p.prev_vel_x) / _MAX_ACCEL
            accel_y = (p.vel_y - p.prev_vel_y) / _MAX_ACCEL

            dx = (p.pos_x - opp.pos_x) / _MAX_DIST
            dy = (p.pos_y - opp.pos_y) / _MAX_DIST
            dist = math.hypot(p.pos_x - opp.pos_x, p.pos_y - opp.pos_y) / _MAX_DIST
            angle = math.atan2(opp.pos_y - p.pos_y, opp.pos_x - p.pos_x) / math.pi
            vrel_x = (p.vel_x - opp.vel_x) / _MAX_VEL
            vrel_y = (p.vel_y - opp.vel_y) / _MAX_VEL

            bz_left  = (p.pos_x - bz_l) / _MAX_BZONE
            bz_right = (bz_r - p.pos_x) / _MAX_BZONE

            on_plat, plat_dx, plat_dy = _nearest_platform(p.pos_x, p.pos_y, state.stage_id)

            obs += [
                p.pos_x / _MAX_POS_X, p.pos_y / _MAX_POS_Y,
                p.vel_x / _MAX_VEL, p.vel_y / _MAX_VEL, accel_x, accel_y,
                p.damage / self._max_damage_norm, self._stocks(p, baseline) / self._max_stocks,
                p.status / _MAX_STATUS, p.facing,
                float(p.on_ground), float(p.in_air), float(p.on_ledge),
                float(p.fastfalling), float(p.landing), float(p.can_act),
                p.jumps_left / _MAX_JUMPS, float(p.air_dodge_used),
                float(p.is_attacking), float(p.hitbox_active), float(p.in_endlag),
                float(p.shield_active), p.shield_health / _MAX_SHIELD, float(p.invincible),
                float(p.in_hitstun), p.hitstun_frames / _MAX_HSTUN,
                p.resource_1, p.resource_2, p.resource_3,
                dx, dy, dist, angle, vrel_x, vrel_y,
                float(opp.pos_y > p.pos_y + 10.0), float(opp.pos_y < p.pos_y - 10.0),
                float(opp.pos_x < p.pos_x - 10.0), float(opp.pos_x > p.pos_x + 10.0),
                bz_left, bz_right,
                on_plat, plat_dx, plat_dy,
            ]
            # 6+4+6+2+3+3+2+3+10+2+3 = 44 ✓ (+3 features plateforme vs avant)

            obs += _character_one_hot(p.character_kind)
            # 44 + N_CHARACTER_SLOTS (100) = 144 par joueur — backlog point 5

            obs += _physics_features(char_profile)
            # 144 + N_PHYSICS_FEATURES (11) = 155 par joueur (2026-07-20)

            obs += self._habit_features(pid)
            # 155 + N_HABIT_FEATURES (5) = 160 par joueur (2026-07-27)

            obs += move_trait_features(char_profile, p.current_move_slot)
            # 160 + N_MOVE_TRAIT_FEATURES (9) = 169 par joueur (2026-08-13,
            # phase 3.C) — traits du coup ACTIF, voir OBS_SIZE plus haut.

            sm = special_motion(p)
            obs += move_timing_features(char_profile, p.current_move_slot, p.motion_frame,
                                        air=sm.air if sm is not None else None)
            # 169 + N_MOVE_TIMING_FEATURES (4) = 173 par joueur (2026-08-13,
            # phase 3.C round 4) — timing précis (startup/actif/recovery/
            # frames restantes), voir OBS_SIZE plus haut.

        # Projectiles (41)
        obs.append(state.projectile_count / 5.0)
        for i in range(5):
            if i < state.projectile_count:
                proj = state.projectiles[i]
                d_p1 = math.hypot(proj.pos_x - state.p1.pos_x, proj.pos_y - state.p1.pos_y) / _MAX_DIST
                obs += [
                    float(proj.active), (proj.owner + 1) / 2.0,
                    proj.pos_x / _MAX_POS_X, proj.pos_y / _MAX_POS_Y,
                    proj.vel_x / _MAX_VEL, proj.vel_y / _MAX_VEL,
                    proj.category / 2.0, d_p1,
                ]
            else:
                obs += [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        # 1 + 40 = 41 ✓

        # Méta (10) — inclut stage_id et max_stocks pour la polyvalence
        stage_idx = list(_STAGE_BLASTZONES.keys()).index(state.stage_id) \
            if state.stage_id in _STAGE_BLASTZONES else _N_STAGES - 1
        obs += [
            state.frame / _MAX_FRAME,
            float(state.match_active),
            (self._stocks(state.p2, opp_base) - self._stocks(state.p1, self_base)) / self._max_stocks,
            (state.p2.damage - state.p1.damage) / self._max_damage_norm,
            float(combo_meta[0]),
            combo_meta[1] / _MAX_COMBO,
            min(combo_meta[2] / _MAX_FRAME, 1.0),
            combo_meta[3] / 50.0,
            stage_idx / max(_N_STAGES - 1, 1),
            # Borné à 1 (2026-12-19) : Mehdi joue en 99 stocks.
            min(self._max_stocks / _MAX_STOCKS_SETTING, 1.0),
        ]

        # Hitbox v12 (2 x N_HITBOX_FEATURES) — TOUJOURS EN DERNIER : les
        # colonnes précédentes doivent garder leur position pour que la
        # greffe des anciens checkpoints reste valable (voir checkpoint.py).
        obs += _hitbox_features(state.p1, state.p2)
        obs += _hitbox_features(state.p2, state.p1)
        # Hurtbox v13 (2 x N_HURTBOX_FEATURES) — après les hitbox, toujours en fin.
        obs += _hurtbox_features(state.p1)
        obs += _hurtbox_features(state.p2)
        # Projectiles v16 (hitbox) puis hitbox À VENIR (dump ACMD) — en fin.
        obs += _projectile_hitbox_features(state)
        obs += _upcoming_hitbox_features(state.p1)
        obs += _upcoming_hitbox_features(state.p2)
        # Frame data live v19 (2026-12-21) — toujours en fin (greffe).
        obs += _frame_data_features(state.p1, state.p2)
        obs += _frame_data_features(state.p2, state.p1)
        # Fiche du coup en cours (2026-12-25) — toujours en fin (greffe).
        obs += move_sheet_features(state.p1)
        obs += move_sheet_features(state.p2)

        result = np.array(obs, dtype=np.float32)
        assert result.shape == (OBS_SIZE,), f"Obs shape incorrecte : {result.shape} != ({OBS_SIZE},)"
        return np.clip(result, -1.0, 1.0)
