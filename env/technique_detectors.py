"""
SmashRL - Détecteurs de techniques "Smashtuces" (2026-12-21)
===========================================================
Traduit les smashtuces (config/smashtuces_techniques.yaml, texte pour
humains) en DÉTECTEURS déclaratifs lus dans config/technique_detectors.yaml.
Un détecteur = une séquence d'étapes (conditions sur status, flags, frame
data, hitbox, position, événements) ; quand la séquence aboutit (et que
le résultat attendu est confirmé), P1 reçoit un petit bonus.

Règles anti-exploit (communes) :
  1. on ne paie que des RÉSULTATS (coup qui touche, dégâts évités, stock
     pris), jamais l'exécution seule d'un input ;
  2. rendement décroissant dans l'épisode (decay ** n) + max_per_episode ;
  3. x échelle de déclin propre aux techniques (anneal, voir plus bas) ;
  4. groupe exclusif : un même coup ne paie qu'un détecteur du groupe.

Déclin (anneal) : PROPRE aux techniques, pas _knowledge_scale. Raison :
knowledge_anneal_episodes (3000) est déjà dépassé dans l'entraînement en
cours (épisode ~4700), donc _knowledge_scale vaut 0 et des détecteurs
branchés dessus ne paieraient jamais rien. anneal.start_episode: auto =
l'épisode où les détecteurs ont été vus pour la première fois, mémorisé
dans config/technique_detectors_state.yaml (comme stage_ledges.yaml)
pour que le déclin reprenne où il en était après un redémarrage.

Valeurs de status : UNIQUEMENT celles vérifiées dans skyline-smash@258a566
src/lua_const.rs (même révision que le crate local). Un nom inconnu dans
le YAML = erreur explicite au chargement, jamais une valeur devinée.

Syntaxe d'une condition (toutes les clés doivent être vraies) :
  me / opp / prev_me / prev_opp :   {prédicats sur ce combattant}
      status_in: [NOMS]       status_not_in: [NOMS]
      entered: [NOMS]         (status dans la liste, et pas au step d'avant ;
                               me / opp seulement)
      offstage: bool          (hors du bord mesuré, ou sous le bas de stage)
      short_hop: bool         (me seulement : saut en cours lancé par SHORT_HOP)
      shield_drop_lt: x       (me seulement : baisse du bouclier depuis le step d'avant)
      hitbox_angle_in: [a,b]  (une hitbox active de CE combattant, qui chevauche
                               l'autre si possible, a un angle dans [a, b])
      <champ booléen du mod>: bool   (in_hitstun, on_ground, in_air, in_endlag,
                               landing, on_ledge, can_act, actionable,
                               is_attacking, hitbox_active, shield_active)
  event: nom | [noms]   hit_opp, got_hit, no_damage_taken, opp_lost_stock,
                        me_lost_stock
  distance_lt / distance_gt: x     (distance P1-P2, unités du jeu)
  any: [conditions]                (au moins une vraie)
  not: condition
"""

from __future__ import annotations

import math
import threading
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import yaml

from utils.logger import get_logger

logger = get_logger(__name__)

_ROOT = Path(__file__).resolve().parent.parent
DETECTORS_PATH = _ROOT / "config" / "technique_detectors.yaml"
STATE_PATH = _ROOT / "config" / "technique_detectors_state.yaml"
_STATE_LOCK = threading.Lock()

# FIGHTER_STATUS_KIND_* vérifiés dans skyline-smash@258a566 src/lua_const.rs
# (2026-12-21). Cohérents avec les valeurs déjà confirmées en jeu
# (CLIFF_WAIT 0x77 = 119, FALL_SPECIAL 0x10, PASSIVE 0x67-0x6B).
STATUS: Dict[str, int] = {
    "WAIT": 0x0, "WALK": 0x1, "DASH": 0x3, "RUN": 0x4, "TURN": 0x6,
    "TURN_DASH": 0x7, "TURN_RUN": 0x8, "SQUAT": 0x11,
    "JUMP_SQUAT": 0xA, "JUMP": 0xB, "JUMP_AERIAL": 0xC,
    "FALL": 0xE, "FALL_AERIAL": 0xF, "FALL_SPECIAL": 0x10,
    "LANDING": 0x16, "LANDING_LIGHT": 0x17, "LANDING_ATTACK_AIR": 0x18,
    "LANDING_FALL_SPECIAL": 0x19, "LANDING_DAMAGE_LIGHT": 0x1A,
    "GUARD_ON": 0x1B, "GUARD": 0x1C, "GUARD_OFF": 0x1D, "GUARD_DAMAGE": 0x1E,
    "ESCAPE": 0x1F, "ESCAPE_F": 0x20, "ESCAPE_B": 0x21,
    "ESCAPE_AIR": 0x22, "ESCAPE_AIR_SLIDE": 0x23,
    "ATTACK": 0x27, "ATTACK_DASH": 0x29, "ATTACK_S3": 0x2A, "ATTACK_HI3": 0x2B,
    "ATTACK_LW3": 0x2C, "ATTACK_S4": 0x2F, "ATTACK_LW4": 0x32, "ATTACK_HI4": 0x35,
    "ATTACK_AIR": 0x36,
    "CATCH": 0x37, "CATCH_PULL": 0x38, "CATCH_DASH": 0x39, "CATCH_TURN": 0x3B,
    "CATCH_WAIT": 0x3C,
    "CAPTURE_PULLED": 0x41, "CAPTURE_WAIT": 0x42, "CAPTURE_DAMAGE": 0x43, "THROWN": 0x46,
    "DAMAGE_FLY_METEOR": 0x4B,
    "DOWN": 0x50, "DOWN_SPOT": 0x51, "DOWN_CONTINUE": 0x52, "DOWN_WAIT": 0x53,
    "DOWN_WAIT_CONTINUE": 0x54, "DOWN_EAT": 0x55, "DOWN_STAND": 0x57,
    "DOWN_STAND_FB": 0x58, "DOWN_STAND_ATTACK": 0x59, "DOWN_DAMAGE": 0x5A,
    "DOWN_REFLECT_LR": 0x5B,
    "PASSIVE": 0x67, "PASSIVE_FB": 0x68, "PASSIVE_WALL": 0x69,
    "PASSIVE_WALL_JUMP": 0x6A, "PASSIVE_CEIL": 0x6B,
    "CLIFF_CATCH": 0x76, "CLIFF_WAIT": 0x77, "CLIFF_ATTACK": 0x78,
    "CLIFF_CLIMB": 0x79, "CLIFF_ESCAPE": 0x7A, "CLIFF_JUMP1": 0x7B,
    "CLIFF_JUMP2": 0x7C, "CLIFF_JUMP3": 0x7D,
    "DEAD": 0xB5, "REBIRTH": 0xB6,
    "SPECIAL_N": 0x1DC, "SPECIAL_S": 0x1DD, "SPECIAL_HI": 0x1DE, "SPECIAL_LW": 0x1DF,
}

_BOOL_FIELDS = frozenset({
    "in_hitstun", "on_ground", "in_air", "in_endlag", "landing", "on_ledge",
    "can_act", "actionable", "is_attacking", "hitbox_active", "shield_active",
    "fastfalling", "invincible",
})
_EVENTS = frozenset({"hit_opp", "got_hit", "no_damage_taken", "opp_lost_stock", "me_lost_stock"})
_FIGHTER_KEYS = ("me", "opp", "prev_me", "prev_opp")


def _resolve_statuses(names, where: str) -> frozenset:
    if isinstance(names, str):
        names = [names]
    out = set()
    for n in names:
        if isinstance(n, int):
            out.add(n)
            continue
        key = str(n).upper()
        if key not in STATUS:
            raise ValueError(f"{where} : status inconnu '{n}' (valeurs connues : voir STATUS "
                             f"dans env/technique_detectors.py, vérifiées dans lua_const.rs)")
        out.add(STATUS[key])
    return frozenset(out)


def _compile_cond(c, where: str) -> dict:
    """Valide et pré-résout une condition (noms de status -> entiers)."""
    if c is None:
        return {}
    if not isinstance(c, dict):
        raise ValueError(f"{where} : condition attendue (dict), reçu {c!r}")
    out = {}
    for k, v in c.items():
        if k in _FIGHTER_KEYS:
            preds = {}
            for pk, pv in (v or {}).items():
                if pk in ("status_in", "status_not_in", "entered"):
                    if pk == "entered" and k.startswith("prev_"):
                        raise ValueError(f"{where} : 'entered' n'a pas de sens sur {k}")
                    preds[pk] = _resolve_statuses(pv, f"{where}.{k}.{pk}")
                elif pk in ("short_hop", "shield_drop_lt") and k != "me":
                    raise ValueError(f"{where} : '{pk}' n'existe que pour me")
                elif pk == "hitbox_angle_in":
                    lo, hi = float(pv[0]), float(pv[1])
                    preds[pk] = (lo, hi)
                elif pk in ("offstage", "short_hop") or pk in _BOOL_FIELDS:
                    preds[pk] = bool(pv)
                elif pk == "shield_drop_lt":
                    preds[pk] = float(pv)
                else:
                    raise ValueError(f"{where}.{k} : prédicat inconnu '{pk}'")
            out[k] = preds
        elif k == "event":
            evs = [v] if isinstance(v, str) else list(v)
            for e in evs:
                if e not in _EVENTS:
                    raise ValueError(f"{where} : événement inconnu '{e}' ({sorted(_EVENTS)})")
            out[k] = tuple(evs)
        elif k in ("distance_lt", "distance_gt"):
            out[k] = float(v)
        elif k == "any":
            out[k] = [_compile_cond(x, f"{where}.any[{i}]") for i, x in enumerate(v)]
        elif k == "not":
            out[k] = _compile_cond(v, f"{where}.not")
        else:
            raise ValueError(f"{where} : clé inconnue '{k}'")
    return out


class _Ctx:
    """Tout ce qu'une condition peut lire pour UN step d'env."""

    def __init__(self, state, prev, frames: int, edges: Tuple[float, float, float],
                 short_hop: bool, gap_fn: Optional[Callable]):
        self.state, self.prev = state, prev
        self.f = {"me": state.p1, "opp": state.p2, "prev_me": prev.p1, "prev_opp": prev.p2}
        self.frames = frames
        self.edge_left, self.edge_right, self.bottom = edges
        self.short_hop = short_hop
        self.gap_fn = gap_fn
        p1, p2, q1, q2 = state.p1, state.p2, prev.p1, prev.p2
        self.events = {
            "hit_opp": p2.damage > q2.damage + 1e-3,
            "got_hit": p1.damage > q1.damage + 1e-3,
            "opp_lost_stock": p2.death_count > q2.death_count,
            "me_lost_stock": p1.death_count > q1.death_count,
        }
        self.events["no_damage_taken"] = not self.events["got_hit"]
        self.distance = math.hypot(p1.pos_x - p2.pos_x, p1.pos_y - p2.pos_y)
        self.shield_drop = float(q1.shield_health) - float(p1.shield_health)

    def offstage(self, f) -> bool:
        return (f.pos_x < self.edge_left or f.pos_x > self.edge_right
                or f.pos_y < self.bottom + 20)

    def hitbox_angle_in(self, key: str, lo: float, hi: float) -> bool:
        """Angle d'une hitbox active du combattant `key` (maintenant ou au
        step d'avant : la hitbox peut avoir disparu au step du coup).
        Angles 0-360 seulement (361 = Sakurai, >361 = autolink exclus).
        Priorité aux hitbox qui chevauchent l'autre combattant."""
        is_me = key in ("me", "prev_me")
        cands = []
        for st in (self.state, self.prev):
            att, tgt = (st.p1, st.p2) if is_me else (st.p2, st.p1)
            n = min(int(getattr(att, "n_hitboxes", 0)), len(att.hitboxes))
            for j in range(n):
                h = att.hitboxes[j]
                if not h.active or h.angle > 360:
                    continue
                touching = False
                if self.gap_fn is not None:
                    try:
                        touching = self.gap_fn(h, tgt)[0] < 0.5
                    except Exception:
                        touching = False
                cands.append((touching, h.angle))
        touching = [a for t, a in cands if t]
        pool = touching if touching else [a for _, a in cands]
        return any(lo <= a <= hi for a in pool)

    def check(self, c: dict) -> bool:
        for k, v in c.items():
            if k in _FIGHTER_KEYS:
                f = self.f[k]
                for pk, pv in v.items():
                    if pk == "status_in":
                        if f.status not in pv:
                            return False
                    elif pk == "status_not_in":
                        if f.status in pv:
                            return False
                    elif pk == "entered":
                        pf = self.f["prev_" + k]
                        if f.status not in pv or pf.status in pv:
                            return False
                    elif pk == "offstage":
                        if self.offstage(f) != pv:
                            return False
                    elif pk == "short_hop":
                        if self.short_hop != pv:
                            return False
                    elif pk == "shield_drop_lt":
                        if not self.shield_drop < pv:
                            return False
                    elif pk == "hitbox_angle_in":
                        if not self.hitbox_angle_in(k, *pv):
                            return False
                    else:
                        if bool(getattr(f, pk, 0)) != pv:
                            return False
            elif k == "event":
                if not all(self.events[e] for e in v):
                    return False
            elif k == "distance_lt":
                if not self.distance < v:
                    return False
            elif k == "distance_gt":
                if not self.distance > v:
                    return False
            elif k == "any":
                if not any(self.check(x) for x in v):
                    return False
            elif k == "not":
                if self.check(v):
                    return False
        return True


class _Detector:
    def __init__(self, name: str, d: dict, defaults: dict):
        w = f"technique_detectors.yaml:{name}"
        self.name = name
        self.label = d.get("label", name)
        self.reward = float(d.get("reward", 0.0))
        self.decay = float(d.get("decay", defaults.get("decay", 0.5)))
        self.max_per_episode = int(d.get("max_per_episode", defaults.get("max_per_episode", 5)))
        self.group = d.get("group")
        steps = d.get("sequence") or []
        if not steps:
            raise ValueError(f"{w} : 'sequence' vide")
        self.steps = []
        for i, s in enumerate(steps):
            s = dict(s)
            within = int(s.pop("within_frames", 0 if i == 0 else 30))
            refresh = bool(s.pop("refresh", True))
            self.steps.append((_compile_cond(s, f"{w}.sequence[{i}]"), within, refresh))
        self.abort_if = _compile_cond(d.get("abort_if"), f"{w}.abort_if")
        oc = d.get("outcome") or {}
        self.outcome_frames = int(oc.get("frames", 0))
        self.outcome_fail = _compile_cond(oc.get("fail_if"), f"{w}.outcome.fail_if")
        self.reset()

    def reset(self) -> None:
        self.stage = 0
        self.since = 0           # frames depuis que l'étape précédente était vraie
        self.pending = -1        # >= 0 : séquence aboutie, résultat en observation
        self.paid = 0
        self.fired = 0           # séquences abouties (payées ou non : diag)

    def update(self, ctx: _Ctx) -> bool:
        """True si le détecteur ABOUTIT à ce step (résultat confirmé)."""
        if self.pending >= 0:
            if self.outcome_fail and ctx.check(self.outcome_fail):
                self.pending = -1
                return False
            self.pending += ctx.frames
            if self.pending >= self.outcome_frames:
                self.pending = -1
                return True
            return False

        cond, within, _ = self.steps[self.stage]
        # Condition de l'étape AVANT abort_if : au step d'une mort, la
        # position est déjà celle du respawn (sur scène) et déclencherait
        # l'abandon de l'edgeguard.
        if self.stage > 0 and self.abort_if and not ctx.check(cond) and ctx.check(self.abort_if):
            self.stage = 0
            return False
        if ctx.check(cond):
            self.stage += 1
            self.since = 0
            if self.stage >= len(self.steps):
                self.stage = 0
                if self.outcome_frames > 0:
                    self.pending = 0
                    return False
                return True
            return False
        if self.stage > 0:
            prev_cond, _, refresh = self.steps[self.stage - 1]
            if refresh and ctx.check(prev_cond):
                self.since = 0
            else:
                self.since += ctx.frames
                if self.since > within:
                    self.stage = 0
        return False


class TechniqueDetectors:
    """Moteur appelé par SmashEnv à chaque step (perspective P1)."""

    def __init__(self, path: Path = DETECTORS_PATH, gap_fn: Optional[Callable] = None):
        self.gap_fn = gap_fn
        self.detectors: List[_Detector] = []
        self.enabled = False
        self.scale = 1.0
        self.anneal_episodes = 0
        self.anneal_min = 0.0
        self.anneal_start: Optional[int] = None
        self._anneal_auto = False
        self._short_hop = False
        self.last_fired: List[str] = []
        try:
            with open(path, "r", encoding="utf-8") as f:
                raw = yaml.safe_load(f) or {}
        except FileNotFoundError:
            logger.info(f"technique_detectors : {path.name} absent, détecteurs désactivés")
            return
        settings = raw.get("settings") or {}
        self.enabled = bool(settings.get("enabled", True))
        defaults = {"decay": settings.get("decay", 0.5),
                    "max_per_episode": settings.get("max_per_episode", 5)}
        an = settings.get("anneal") or {}
        self.anneal_episodes = int(an.get("episodes", 3000))
        self.anneal_min = float(an.get("min_scale", 0.0))
        start = an.get("start_episode", "auto")
        if start in (None, "auto"):
            self._anneal_auto = True
            self.anneal_start = self._load_state_start()
        else:
            self.anneal_start = int(start)
        for name, d in (raw.get("detectors") or {}).items():
            if not d or not d.get("enabled", True):
                continue
            self.detectors.append(_Detector(name, d, defaults))
        logger.info(f"technique_detectors : {len(self.detectors)} détecteur(s) actif(s) "
                    f"({', '.join(x.name for x in self.detectors)})")

    # ---- déclin ------------------------------------------------------
    @staticmethod
    def _load_state_start() -> Optional[int]:
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as f:
                v = (yaml.safe_load(f) or {}).get("anneal_start_episode")
            return None if v is None else int(v)
        except FileNotFoundError:
            return None
        except Exception as e:
            logger.warning(f"technique_detectors_state.yaml illisible ({e})")
            return None

    def set_progress(self, episode: int) -> None:
        if self.anneal_start is None:
            with _STATE_LOCK:
                self.anneal_start = self._load_state_start()
                if self.anneal_start is None:
                    self.anneal_start = int(max(episode, 0))
                    if self._anneal_auto:
                        try:
                            with open(STATE_PATH, "w", encoding="utf-8") as f:
                                yaml.safe_dump({"anneal_start_episode": self.anneal_start}, f)
                            logger.info(f"technique_detectors : déclin démarré à l'épisode "
                                        f"{self.anneal_start} (config/{STATE_PATH.name})")
                        except Exception as e:
                            logger.warning(f"technique_detectors : état non sauvegardé ({e})")
        if self.anneal_episodes <= 0:
            self.scale = 1.0
            return
        t = min(max(episode - self.anneal_start, 0) / self.anneal_episodes, 1.0)
        self.scale = 1.0 - t * (1.0 - self.anneal_min)

    # ---- épisode -----------------------------------------------------
    def has(self, name: str) -> bool:
        return any(d.name == name for d in self.detectors)

    def reset(self) -> None:
        for d in self.detectors:
            d.reset()
        self._short_hop = False
        self.last_fired = []

    def counts(self) -> Dict[str, int]:
        return {d.name: d.fired for d in self.detectors}

    def _track_short_hop(self, p1, q1, short_hop_pressed: bool) -> None:
        squat, jump = STATUS["JUMP_SQUAT"], STATUS["JUMP"]
        if p1.status == squat and q1.status != squat:
            self._short_hop = short_hop_pressed
        elif p1.status == jump and q1.status not in (squat, jump):
            self._short_hop = short_hop_pressed   # jump squat sauté (frame skip)
        elif p1.status == squat and short_hop_pressed:
            self._short_hop = True
        elif p1.on_ground and p1.status not in (squat, jump):
            self._short_hop = False

    def update(self, state, prev, frames: int, edges: Tuple[float, float, float],
               short_hop_pressed: bool = False) -> float:
        """Bonus du step (déjà x decay x scale). self.last_fired = noms
        des détecteurs aboutis à ce step (payés ou non)."""
        self.last_fired = []
        if not self.enabled or not self.detectors or prev is None:
            return 0.0
        self._track_short_hop(state.p1, prev.p1, short_hop_pressed)
        ctx = _Ctx(state, prev, frames, edges, self._short_hop, self.gap_fn)
        bonus = 0.0
        groups_paid = set()
        for d in self.detectors:
            if not d.update(ctx):
                continue
            d.fired += 1
            self.last_fired.append(d.name)
            if d.group and d.group in groups_paid:
                continue
            if d.paid >= d.max_per_episode:
                continue
            gain = d.reward * (d.decay ** d.paid) * self.scale
            d.paid += 1
            if d.group:
                groups_paid.add(d.group)
            bonus += gain
            logger.debug(f"🎯 {d.label} (+{gain:.3f}, n°{d.paid}, frame {state.frame})")
        return bonus
