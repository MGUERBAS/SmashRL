/// smash_rl_bridge — reader.rs
/// ==============================
/// Lecture de l'état du jeu via smash::app pour la révision de
/// skyline-smash actuellement résolue par Cargo (commit 258a566).
///
/// ÉTAT DES LIEUX :
///   - Corrigés avec des noms confirmés sémantiquement cohérents
///   - Désactivés (valeur à 0/3) quand la suggestion du compilateur
///     n'avait pas de rapport avec la donnée recherchée — mieux vaut
///     une feature à 0 visible qu'une donnée fausse qui pollue
///     silencieusement l'entraînement. Voir TODO(grep) sur chaque ligne.

use smash::app::BattleObjectModuleAccessor;
use smash::app::lua_bind::*;
use smash::lib::lua_const::*;
use smash::app::utility::get_kind;
use smash::app::sv_battle_object;

use crate::types::{FighterData, HitboxData, HurtboxData, RL_BRIDGE, MAX_PROJECTILES, MAX_HITBOXES, MAX_HURTBOXES};
use crate::hurtbox_table::hurtboxes_for;
use smash::phx::{Hash40, Vector3f};

// ------------------------------------------------------------------ //
//  Décodage motion_kind_hash -> slot de coup universel                //
// ------------------------------------------------------------------ //
//
// Table VÉRIFIÉE (pas devinée) — voir types.rs (current_move_slot)
// pour le détail de la méthode de vérification (comparaison de VRAIS
// dumps motion_list.bin de Mario et Falcon, WuBoytH/SSBU-Dumped-
// Motion-Lists). L'ORDRE de MOVE_SLOT_NAMES est le contrat : l'index
// d'un nom ici == la valeur écrite dans current_move_slot, ET DOIT
// rester synchronisé avec la liste équivalente côté Python
// (character_knowledge.py, MOVE_SLOT_NAMES) pour que le décodage
// retrouve le bon nom de slot.
// Sert de documentation/contrat avec le miroir Python
// (character_knowledge.py, MOVE_SLOT_NAMES) — le décodage réel passe
// par MOVE_SLOT_CANDIDATES ci-dessous, pas par cette liste. Gardée
// pour que l'ordre des slots (le contrat d'index) soit visible et
// vérifiable directement dans ce fichier plutôt que seulement déduit
// des indices dans MOVE_SLOT_CANDIDATES. #[allow(dead_code)] car warning
// cosmétique confirmé (2026-08-10) — rien à corriger, juste non lu
// directement par le compilateur.
#[allow(dead_code)]
pub const MOVE_SLOT_NAMES: [&str; 24] = [
    "neutral_attack", "forward_tilt", "up_tilt", "down_tilt", "dash_attack",
    "forward_smash", "up_smash", "down_smash",
    "neutral_aerial", "forward_aerial", "back_aerial", "up_aerial", "down_aerial",
    "grab", "pummel",
    "forward_throw", "back_throw", "up_throw", "down_throw",
    "neutral_special", "side_special", "up_special", "down_special",
    "final_smash",
];

/// Candidats de noms de motion -> index dans MOVE_SLOT_NAMES. Plusieurs
/// candidats peuvent pointer vers le même slot (angles d'un tilt/smash,
/// phases de charge/tenue/échec/fin d'un special, variantes de grab).
///
/// TABLE COMPLÈTE (2026-08-12, round 3) — régénérée depuis les VRAIES
/// données de motion_list.yml de 94 personnages (roster quasi complet,
/// WuBoytH/SSBU-Dumped-Motion-Lists), pas une extrapolation à partir de
/// 2 persos. 683 entrées au total. Couvre notamment le cas des Mii
/// (special_n1/n2/n3 — motion spécifique car les Mii ont 3 coups
/// sélectionnables par slot special, confirmé après que Mehdi ait
/// signalé 0 détection sur Mii Boxeur : special_n/s/hi/lw "nu"
/// n'existe simplement PAS pour ce perso) et toutes les phases
/// intermédiaires des specials (charge, tenue, échec, fin, chute...)
/// observées sur l'ensemble du roster — volontairement inclusives :
/// n'importe quelle phase d'utilisation d'un special DOIT compter comme
/// "ce slot est actif", pas seulement le frame de hit.
///
/// ALGORITHME hash40 VÉRIFIÉ EMPIRIQUEMENT (2026-08-12) : hash40(nom) =
/// (len(nom) << 32) | crc32_standard(nom) — confirmé en comparant 9
/// hash observés en jeu (via diag_motion_kind.py, Mii Boxeur) contre le
/// calcul Python zlib.crc32(), 9/9 match exact. Permet de générer/
/// vérifier cette table sans recompiler à chaque itération.
///
/// jab/tilts/smashes/aerials/grab/throws : couverture quasi-totale
/// (variantes rares comme attack_s3_arm pour quelques persos avec bras
/// séparés). Specials/Smash Final : couverture large mais PAS garantie
/// exhaustive à 100% — si current_move_slot reste à -1 pendant un
/// special/Final connu, c'est qu'une variante spécifique au perso
/// manque encore ; ajoute-la ici après confirmation empirique.

const MOVE_SLOT_CANDIDATES: &[(&str, usize)] = &[
    // neutral_attack (0) — 11 variante(s) confirmée(s) sur tout le roster
    ("attack_100", 0), ("attack_11", 0), ("attack_110", 0), ("attack_12", 0), ("attack_13", 0), ("attack_14", 0), ("attack_15", 0), ("attack_16", 0), ("attack_17", 0), ("attack_18", 0), ("attack_19", 0),
    // forward_tilt (1) — 14 variante(s) confirmée(s) sur tout le roster
    ("attack_s3", 1), ("attack_s3_end", 1), ("attack_s3_fast", 1), ("attack_s3_hi", 1), ("attack_s3_lw", 1), ("attack_s3_middle", 1), ("attack_s3_s", 1), ("attack_s3_s2", 1), ("attack_s3_s3", 1), ("attack_s3_s_arm", 1), ("attack_s3_s_s", 1), ("attack_s3_s_w", 1), ("attack_s3_slow", 1), ("attack_s3_start", 1),
    // up_tilt (2) — 1 variante(s) confirmée(s) sur tout le roster
    ("attack_hi3", 2),
    // down_tilt (3) — 1 variante(s) confirmée(s) sur tout le roster
    ("attack_lw3", 3),
    // dash_attack (4) — 1 variante(s) confirmée(s) sur tout le roster
    ("attack_dash", 4),
    // forward_smash (5) — 8 variante(s) confirmée(s) sur tout le roster
    ("attack_s4_hi", 5), ("attack_s4_hold", 5), ("attack_s4_lw", 5), ("attack_s4_s", 5), ("attack_s4_s2", 5), ("attack_s4_s_arm", 5), ("attack_s4_s_hit", 5), ("attack_s4_s_transform", 5),
    // up_smash (6) — 10 variante(s) confirmée(s) sur tout le roster
    ("attack_hi4", 6), ("attack_hi4_2", 6), ("attack_hi4_arm", 6), ("attack_hi4_hit", 6), ("attack_hi4_hold", 6), ("attack_hi4_hold_l", 6), ("attack_hi4_hold_r", 6), ("attack_hi4_l", 6), ("attack_hi4_r", 6), ("attack_hi4_transform", 6),
    // down_smash (7) — 4 variante(s) confirmée(s) sur tout le roster
    ("attack_lw4", 7), ("attack_lw4_hit", 7), ("attack_lw4_hold", 7), ("attack_lw4_transform", 7),
    // neutral_aerial (8) — 1 variante(s) confirmée(s) sur tout le roster
    ("attack_air_n", 8),
    // forward_aerial (9) — 1 variante(s) confirmée(s) sur tout le roster
    ("attack_air_f", 9),
    // back_aerial (10) — 1 variante(s) confirmée(s) sur tout le roster
    ("attack_air_b", 10),
    // up_aerial (11) — 1 variante(s) confirmée(s) sur tout le roster
    ("attack_air_hi", 11),
    // down_aerial (12) — 1 variante(s) confirmée(s) sur tout le roster
    ("attack_air_lw", 12),
    // grab (13) — 3 variante(s) confirmée(s) sur tout le roster
    ("catch", 13), ("catch_dash", 13), ("catch_turn", 13),
    // pummel (14) — 1 variante(s) confirmée(s) sur tout le roster
    ("catch_attack", 14),
    // forward_throw (15) — 1 variante(s) confirmée(s) sur tout le roster
    ("throw_f", 15),
    // back_throw (16) — 1 variante(s) confirmée(s) sur tout le roster
    ("throw_b", 16),
    // up_throw (17) — 1 variante(s) confirmée(s) sur tout le roster
    ("throw_hi", 17),
    // down_throw (18) — 1 variante(s) confirmée(s) sur tout le roster
    ("throw_lw", 18),
    // neutral_special (19) — 182 variante(s) confirmée(s) sur tout le roster
    ("special_n", 19), ("special_n1", 19), ("special_n12", 19), ("special_n1_arm", 19), ("special_n1_cancel", 19), ("special_n1_end", 19), ("special_n1_fire", 19), ("special_n1_fire_max", 19), ("special_n1_hold", 19), ("special_n1_start", 19), ("special_n2", 19), ("special_n2_2", 19), ("special_n2_3", 19), ("special_n2_end", 19), ("special_n2_escape_b", 19), ("special_n2_escape_f", 19), ("special_n2_failure", 19), ("special_n2_finish", 19), ("special_n2_finish_miss", 19), ("special_n2_loop", 19), ("special_n2_miss", 19), ("special_n2_start", 19), ("special_n3", 19), ("special_n3_end", 19), ("special_n3_end_max", 19), ("special_n3_end_max_turn", 19), ("special_n3_end_turn", 19), ("special_n3_failure", 19), ("special_n3_landing", 19), ("special_n3_loop", 19), ("special_n3_miss", 19), ("special_n3_start", 19), ("special_n3_turn", 19), ("special_n4", 19), ("special_n_1", 19), ("special_n_2", 19), ("special_n_3", 19), ("special_n_barrage_landing", 19), ("special_n_barrage_lw_landing", 19), ("special_n_bite", 19), ("special_n_bite_end", 19), ("special_n_bite_start", 19), ("special_n_blank", 19), ("special_n_blow", 19), ("special_n_bomb", 19), ("special_n_buster", 19), ("special_n_c", 19), ("special_n_cancel", 19), ("special_n_charge", 19), ("special_n_charge_f", 19), ("special_n_charge_h", 19), ("special_n_charge_start", 19), ("special_n_close", 19), ("special_n_danger", 19), ("special_n_dash", 19), ("special_n_dash_turn", 19), ("special_n_drink", 19), ("special_n_e", 19), ("special_n_eat", 19), ("special_n_eat_fall", 19), ("special_n_eat_jump1", 19), ("special_n_eat_jump2", 19), ("special_n_eat_landing", 19), ("special_n_eat_turn", 19), ("special_n_eat_wait", 19), ("special_n_eat_walk_fast", 19), ("special_n_eat_walk_middle", 19), ("special_n_eat_walk_slow", 19), ("special_n_empty", 19), ("special_n_end", 19), ("special_n_end2", 19), ("special_n_end3", 19), ("special_n_end_1", 19), ("special_n_end_2", 19), ("special_n_end_f", 19), ("special_n_end_h", 19), ("special_n_end_hi", 19), ("special_n_end_lw", 19), ("special_n_end_max", 19), ("special_n_end_max_hi", 19), ("special_n_end_max_lw", 19), ("special_n_end_mdl", 19), ("special_n_end_r", 19), ("special_n_escape_b", 19), ("special_n_escape_f", 19), ("special_n_f", 19), ("special_n_f_max", 19), ("special_n_failure", 19), ("special_n_fire", 19), ("special_n_fire_d", 19), ("special_n_fire_f", 19), ("special_n_fire_h", 19), ("special_n_fire_hi", 19), ("special_n_fire_n", 19), ("special_n_fire_s", 19), ("special_n_fire_u", 19), ("special_n_food", 19), ("special_n_h", 19), ("special_n_hand", 19), ("special_n_hi", 19), ("special_n_hi_to_s", 19), ("special_n_hit", 19), ("special_n_hold", 19), ("special_n_hold_hi", 19), ("special_n_hold_max", 19), ("special_n_hold_s", 19), ("special_n_homing", 19), ("special_n_homing_start", 19), ("special_n_jump", 19), ("special_n_jump_landing", 19), ("special_n_landing", 19), ("special_n_large", 19), ("special_n_lb", 19), ("special_n_legs_jump_squat", 19), ("special_n_legs_landing", 19), ("special_n_legs_walk_b", 19), ("special_n_legs_walk_f", 19), ("special_n_loop", 19), ("special_n_loop_f", 19), ("special_n_loop_h", 19), ("special_n_lw", 19), ("special_n_max", 19), ("special_n_max_dash", 19), ("special_n_max_dash_end", 19), ("special_n_max_dash_turn", 19), ("special_n_max_face", 19), ("special_n_max_shot", 19), ("special_n_open", 19), ("special_n_open_wait", 19), ("special_n_rebound", 19), ("special_n_return", 19), ("special_n_s", 19), ("special_n_s_to_hi", 19), ("special_n_s_to_s", 19), ("special_n_shield", 19), ("special_n_shoot", 19), ("special_n_shoot_b", 19), ("special_n_shoot_end", 19), ("special_n_shoot_f", 19), ("special_n_shoot_fall", 19), ("special_n_shoot_fire", 19), ("special_n_shoot_h", 19), ("special_n_shoot_jump", 19), ("special_n_shoot_jump_aerial_f1", 19), ("special_n_shoot_max", 19), ("special_n_shoot_start", 19), ("special_n_shoot_thunder", 19), ("special_n_shoot_turn", 19), ("special_n_shoot_upper_fire", 19), ("special_n_shoot_upper_wait", 19), ("special_n_shoot_wait", 19), ("special_n_shot", 19), ("special_n_shot_object_hit", 19), ("special_n_shot_object_spit", 19), ("special_n_shot_object_swallow", 19), ("special_n_smash", 19), ("special_n_speed", 19), ("special_n_spin", 19), ("special_n_spit", 19), ("special_n_spit_b", 19), ("special_n_spit_f", 19), ("special_n_spit_hi", 19), ("special_n_start", 19), ("special_n_start_f", 19), ("special_n_start_h", 19), ("special_n_start_r", 19), ("special_n_suction", 19), ("special_n_swallow", 19), ("special_n_swallow_wait", 19), ("special_n_take", 19), ("special_n_throw_fail", 19), ("special_n_throw_hi", 19), ("special_n_throw_lw", 19), ("special_n_throw_m", 19), ("special_n_tron_end", 19), ("special_n_tron_hold", 19), ("special_n_tron_start", 19), ("special_n_turn", 19), ("special_n_turn_empty", 19), ("special_n_use", 19), ("special_n_use_2", 19), ("special_n_wait", 19),
    // side_special (20) — 175 variante(s) confirmée(s) sur tout le roster
    ("special_s", 20), ("special_s1", 20), ("special_s1_blank", 20), ("special_s1_end", 20), ("special_s1_hit", 20), ("special_s1_lb", 20), ("special_s1_start", 20), ("special_s2", 20), ("special_s2_attack", 20), ("special_s2_dash", 20), ("special_s2_end", 20), ("special_s2_hi", 20), ("special_s2_hit", 20), ("special_s2_hit_landing", 20), ("special_s2_hold", 20), ("special_s2_lb", 20), ("special_s2_loop", 20), ("special_s2_lw", 20), ("special_s2_nana", 20), ("special_s2_start", 20), ("special_s3", 20), ("special_s32", 20), ("special_s3_1", 20), ("special_s3_1_hi", 20), ("special_s3_1_lw", 20), ("special_s3_2", 20), ("special_s3_dash", 20), ("special_s3_hi", 20), ("special_s3_lb", 20), ("special_s3_lw", 20), ("special_s3_s", 20), ("special_s3_throw", 20), ("special_s4_hi", 20), ("special_s4_lw", 20), ("special_s4_s", 20), ("special_s_1", 20), ("special_s_1_l", 20), ("special_s_2", 20), ("special_s_2_l", 20), ("special_s_3", 20), ("special_s_3_l", 20), ("special_s_4", 20), ("special_s_4_l", 20), ("special_s_5", 20), ("special_s_5_l", 20), ("special_s_6", 20), ("special_s_6_l", 20), ("special_s_7", 20), ("special_s_7_l", 20), ("special_s_8", 20), ("special_s_8_l", 20), ("special_s_9", 20), ("special_s_9_l", 20), ("special_s_air_catch", 20), ("special_s_air_hold", 20), ("special_s_air_start", 20), ("special_s_appeal", 20), ("special_s_attack", 20), ("special_s_attack_b", 20), ("special_s_attack_b_landing", 20), ("special_s_attack_end", 20), ("special_s_attack_f", 20), ("special_s_attack_f_landing", 20), ("special_s_away", 20), ("special_s_blow_end", 20), ("special_s_blown", 20), ("special_s_bump", 20), ("special_s_cancel", 20), ("special_s_catch", 20), ("special_s_catch_wait", 20), ("special_s_change", 20), ("special_s_charge", 20), ("special_s_cliff_jump", 20), ("special_s_cut", 20), ("special_s_dash", 20), ("special_s_dash_hi", 20), ("special_s_dash_hop", 20), ("special_s_dash_lw", 20), ("special_s_discharge", 20), ("special_s_down", 20), ("special_s_drag", 20), ("special_s_drag_cliff", 20), ("special_s_drag_f", 20), ("special_s_drag_wall", 20), ("special_s_drill", 20), ("special_s_drive", 20), ("special_s_end", 20), ("special_s_end_b", 20), ("special_s_end_f", 20), ("special_s_end_loop", 20), ("special_s_end_start", 20), ("special_s_escape", 20), ("special_s_escape_start", 20), ("special_s_fail", 20), ("special_s_failed", 20), ("special_s_failure", 20), ("special_s_fall", 20), ("special_s_fall_landing", 20), ("special_s_fire", 20), ("special_s_flick", 20), ("special_s_front", 20), ("special_s_front_dash", 20), ("special_s_get", 20), ("special_s_heading", 20), ("special_s_hit", 20), ("special_s_hit_end", 20), ("special_s_hit_reel", 20), ("special_s_hold", 20), ("special_s_hold_end", 20), ("special_s_hold_jump", 20), ("special_s_hold_max", 20), ("special_s_hold_start", 20), ("special_s_hook", 20), ("special_s_item", 20), ("special_s_jump", 20), ("special_s_jump_end", 20), ("special_s_jump_squat", 20), ("special_s_kick_landing", 20), ("special_s_landing", 20), ("special_s_lariat", 20), ("special_s_loop", 20), ("special_s_max", 20), ("special_s_miss", 20), ("special_s_move", 20), ("special_s_operation", 20), ("special_s_over_turn", 20), ("special_s_over_turn_start", 20), ("special_s_rebound", 20), ("special_s_reel", 20), ("special_s_reel_hi", 20), ("special_s_reel_lw", 20), ("special_s_return", 20), ("special_s_ride", 20), ("special_s_ride_loop", 20), ("special_s_run", 20), ("special_s_run_turn", 20), ("special_s_s", 20), ("special_s_search", 20), ("special_s_set", 20), ("special_s_shoot", 20), ("special_s_shoulder", 20), ("special_s_spin", 20), ("special_s_squat", 20), ("special_s_start", 20), ("special_s_start_empty", 20), ("special_s_stick", 20), ("special_s_stick_attack", 20), ("special_s_stick_attack2", 20), ("special_s_stick_jump", 20), ("special_s_stick_jump2", 20), ("special_s_stop_wall", 20), ("special_s_throw", 20), ("special_s_throw_b", 20), ("special_s_throw_f", 20), ("special_s_throw_hi", 20), ("special_s_throw_lw", 20), ("special_s_turn", 20), ("special_s_turn_down", 20), ("special_s_turn_end", 20), ("special_s_turn_loop", 20), ("special_s_turn_start", 20), ("special_s_turn_up", 20), ("special_s_walk", 20), ("special_s_walk_empty", 20), ("special_s_walk_turn", 20), ("special_s_wall", 20), ("special_s_wall_attack_b", 20), ("special_s_wall_attack_f", 20), ("special_s_wall_clash", 20), ("special_s_wall_end", 20), ("special_s_wall_jump", 20), ("special_s_weak", 20), ("special_s_wheelie", 20), ("special_s_wheelie_end", 20), ("special_s_wheelie_start", 20),
    // up_special (21) — 100 variante(s) confirmée(s) sur tout le roster
    ("special_hi", 21), ("special_hi1", 21), ("special_hi1_4", 21), ("special_hi1_end", 21), ("special_hi1_start", 21), ("special_hi2", 21), ("special_hi2_b", 21), ("special_hi2_bound", 21), ("special_hi2_end", 21), ("special_hi2_end_b", 21), ("special_hi2_end_f", 21), ("special_hi2_f", 21), ("special_hi2_fall", 21), ("special_hi2_hold", 21), ("special_hi2_hold_air", 21), ("special_hi2_landing", 21), ("special_hi2_squat", 21), ("special_hi3", 21), ("special_hi3_b", 21), ("special_hi3_f", 21), ("special_hi3_hold", 21), ("special_hi3_start", 21), ("special_hi4", 21), ("special_hi_1", 21), ("special_hi_2", 21), ("special_hi_3", 21), ("special_hi_4", 21), ("special_hi_add", 21), ("special_hi_air_end", 21), ("special_hi_air_end_b", 21), ("special_hi_air_end_f", 21), ("special_hi_attack_landing", 21), ("special_hi_b", 21), ("special_hi_bound", 21), ("special_hi_catch", 21), ("special_hi_ceil_squid_l", 21), ("special_hi_ceil_squid_r", 21), ("special_hi_charge", 21), ("special_hi_charge_b", 21), ("special_hi_charge_f", 21), ("special_hi_close", 21), ("special_hi_command", 21), ("special_hi_cut", 21), ("special_hi_damage_end", 21), ("special_hi_down_bound_d", 21), ("special_hi_down_bound_u", 21), ("special_hi_drop", 21), ("special_hi_empty", 21), ("special_hi_end", 21), ("special_hi_f", 21), ("special_hi_fail", 21), ("special_hi_failure", 21), ("special_hi_fall", 21), ("special_hi_fall_b", 21), ("special_hi_fall_f", 21), ("special_hi_get", 21), ("special_hi_hit", 21), ("special_hi_hit_pose", 21), ("special_hi_hold", 21), ("special_hi_hold_air", 21), ("special_hi_jr_attack", 21), ("special_hi_jr_damage", 21), ("special_hi_jr_escape", 21), ("special_hi_jr_fall", 21), ("special_hi_jr_rise", 21), ("special_hi_jump", 21), ("special_hi_jump_squid_l", 21), ("special_hi_jump_squid_r", 21), ("special_hi_l", 21), ("special_hi_landing", 21), ("special_hi_landing_f", 21), ("special_hi_landing_fall", 21), ("special_hi_landing_l", 21), ("special_hi_landing_lw", 21), ("special_hi_landing_r", 21), ("special_hi_lb", 21), ("special_hi_long", 21), ("special_hi_long_end", 21), ("special_hi_loop", 21), ("special_hi_move", 21), ("special_hi_open", 21), ("special_hi_pull", 21), ("special_hi_pull_2", 21), ("special_hi_r", 21), ("special_hi_rise", 21), ("special_hi_short", 21), ("special_hi_short_end", 21), ("special_hi_squat", 21), ("special_hi_start", 21), ("special_hi_start_l", 21), ("special_hi_start_nana", 21), ("special_hi_start_r", 21), ("special_hi_throw", 21), ("special_hi_throw2", 21), ("special_hi_throw2_cancel", 21), ("special_hi_throw2_nana", 21), ("special_hi_throw_nana", 21), ("special_hi_top_squid_l", 21), ("special_hi_top_squid_r", 21), ("special_hi_wall_damage", 21),
    // down_special (22) — 160 variante(s) confirmée(s) sur tout le roster
    ("special_lw", 22), ("special_lw1", 22), ("special_lw10", 22), ("special_lw10_end", 22), ("special_lw10_start", 22), ("special_lw11", 22), ("special_lw12", 22), ("special_lw13", 22), ("special_lw14", 22), ("special_lw15", 22), ("special_lw15_common", 22), ("special_lw15_negative", 22), ("special_lw15_negative2", 22), ("special_lw15_negative3", 22), ("special_lw15_positive", 22), ("special_lw16_end", 22), ("special_lw16_hi", 22), ("special_lw16_lw", 22), ("special_lw16_start", 22), ("special_lw17", 22), ("special_lw18", 22), ("special_lw19", 22), ("special_lw1_end", 22), ("special_lw1_end_l", 22), ("special_lw1_hit", 22), ("special_lw1_hit_l", 22), ("special_lw1_landing", 22), ("special_lw1_loop", 22), ("special_lw1_loop_l", 22), ("special_lw1_start", 22), ("special_lw1_start_l", 22), ("special_lw2", 22), ("special_lw20", 22), ("special_lw21", 22), ("special_lw2_kick_landing", 22), ("special_lw2_landing", 22), ("special_lw2_start", 22), ("special_lw3", 22), ("special_lw3_catch", 22), ("special_lw3_end", 22), ("special_lw3_end_air", 22), ("special_lw3_hit", 22), ("special_lw3_hold", 22), ("special_lw3_start", 22), ("special_lw3_throw", 22), ("special_lw4", 22), ("special_lw5", 22), ("special_lw6", 22), ("special_lw7", 22), ("special_lw8", 22), ("special_lw9", 22), ("special_lw_attack", 22), ("special_lw_attack_l", 22), ("special_lw_attack_landing", 22), ("special_lw_attack_r", 22), ("special_lw_attack_return", 22), ("special_lw_b", 22), ("special_lw_batwithin", 22), ("special_lw_bite", 22), ("special_lw_blank", 22), ("special_lw_blast", 22), ("special_lw_bound", 22), ("special_lw_break_l", 22), ("special_lw_break_r", 22), ("special_lw_cancel", 22), ("special_lw_capture", 22), ("special_lw_catch", 22), ("special_lw_charge", 22), ("special_lw_counter", 22), ("special_lw_damage", 22), ("special_lw_deforest", 22), ("special_lw_deforest_hit", 22), ("special_lw_empty", 22), ("special_lw_end", 22), ("special_lw_end_air", 22), ("special_lw_end_failure", 22), ("special_lw_end_failure_upper", 22), ("special_lw_end_l", 22), ("special_lw_end_l_no_shield", 22), ("special_lw_end_r", 22), ("special_lw_end_r_no_shield", 22), ("special_lw_end_upper", 22), ("special_lw_enemy", 22), ("special_lw_f", 22), ("special_lw_fail", 22), ("special_lw_failure", 22), ("special_lw_failure_l", 22), ("special_lw_failure_r", 22), ("special_lw_fall", 22), ("special_lw_fall_b", 22), ("special_lw_fall_end", 22), ("special_lw_fall_f", 22), ("special_lw_finish", 22), ("special_lw_fire", 22), ("special_lw_fly_r", 22), ("special_lw_ground", 22), ("special_lw_heavy", 22), ("special_lw_hit", 22), ("special_lw_hit_l", 22), ("special_lw_hit_turn", 22), ("special_lw_hold", 22), ("special_lw_hold_max", 22), ("special_lw_hold_no_shield", 22), ("special_lw_in", 22), ("special_lw_jump", 22), ("special_lw_jump_squat", 22), ("special_lw_kick_landing", 22), ("special_lw_l", 22), ("special_lw_land", 22), ("special_lw_landing", 22), ("special_lw_landing_1", 22), ("special_lw_landing_2", 22), ("special_lw_landing_fly_r", 22), ("special_lw_landing_lr", 22), ("special_lw_light", 22), ("special_lw_loop", 22), ("special_lw_loop_l", 22), ("special_lw_lr", 22), ("special_lw_max", 22), ("special_lw_middle", 22), ("special_lw_min", 22), ("special_lw_miss", 22), ("special_lw_mr", 22), ("special_lw_out", 22), ("special_lw_plant", 22), ("special_lw_plant_failure", 22), ("special_lw_r", 22), ("special_lw_rebound", 22), ("special_lw_reflect", 22), ("special_lw_reflector", 22), ("special_lw_return", 22), ("special_lw_return_landing", 22), ("special_lw_select", 22), ("special_lw_select2", 22), ("special_lw_set", 22), ("special_lw_shoot", 22), ("special_lw_split", 22), ("special_lw_squat_blast", 22), ("special_lw_squat_ground", 22), ("special_lw_squat_start", 22), ("special_lw_sr", 22), ("special_lw_stab", 22), ("special_lw_start", 22), ("special_lw_start_l", 22), ("special_lw_start_l_no_shield", 22), ("special_lw_start_miss", 22), ("special_lw_start_r", 22), ("special_lw_start_r_no_shield", 22), ("special_lw_step_b", 22), ("special_lw_step_f", 22), ("special_lw_success_l", 22), ("special_lw_success_r", 22), ("special_lw_to_air", 22), ("special_lw_to_ground", 22), ("special_lw_turn", 22), ("special_lw_w", 22), ("special_lw_walk", 22), ("special_lw_wall", 22), ("special_lw_wall_end", 22), ("special_lw_water", 22),
    // final_smash (23) — 3 variante(s) confirmée(s) sur tout le roster
    ("final", 23), ("final_air", 23), ("final_start", 23),
];

/// Décode un hash40 brut vers un index MOVE_SLOT_NAMES, ou -1 si aucun
/// candidat connu ne correspond. Recalcule hash40() pour chaque
/// candidat à chaque appel plutôt que de mettre en cache dans une
/// table statique — ~36 hash courts par joueur par frame, coût
/// négligeable (pas de nouvelle dépendance style lazy_static pour
/// rester cohérent avec le minimalisme déjà en place, voir Cargo.toml).
#[inline]
unsafe fn motion_hash_to_slot(hash: u64) -> i32 {
    for (name, slot) in MOVE_SLOT_CANDIDATES {
        if hash == smash::hash40(name) as u64 {
            return *slot as i32;
        }
    }
    -1
}

// ------------------------------------------------------------------ //
//  Détection d'état                                                   //
// ------------------------------------------------------------------ //

#[inline]
unsafe fn is_hitstun_status(s: i32) -> bool {
    // DAMAGE_SONG_WAIT, DAMAGE_BIND, DAMAGE_ICE retirés (introuvables,
    // suggestions sans rapport sémantique). DAMAGE_SONG_FALL existe.
    s == *FIGHTER_STATUS_KIND_DAMAGE        as i32
    || s == *FIGHTER_STATUS_KIND_DAMAGE_FLY        as i32
    || s == *FIGHTER_STATUS_KIND_DAMAGE_FLY_ROLL   as i32
    || s == *FIGHTER_STATUS_KIND_DAMAGE_FLY_METEOR as i32
    || s == *FIGHTER_STATUS_KIND_DAMAGE_FALL       as i32
    || s == *FIGHTER_STATUS_KIND_DAMAGE_SONG       as i32
    || s == *FIGHTER_STATUS_KIND_DAMAGE_SONG_FALL  as i32
    || s == *FIGHTER_STATUS_KIND_DOWN              as i32
    || s == *FIGHTER_STATUS_KIND_DOWN_WAIT         as i32
}

#[inline]
unsafe fn is_ledge_status(s: i32) -> bool {
    // CLIFF_JUMP_1/2 -> CLIFF_JUMP1/2 : accepté, simple absence
    // d'underscore dans cette révision, sens identique confirmé.
    s == *FIGHTER_STATUS_KIND_CLIFF_CATCH      as i32
    || s == *FIGHTER_STATUS_KIND_CLIFF_WAIT    as i32
    || s == *FIGHTER_STATUS_KIND_CLIFF_CLIMB   as i32
    || s == *FIGHTER_STATUS_KIND_CLIFF_ATTACK  as i32
    || s == *FIGHTER_STATUS_KIND_CLIFF_ESCAPE  as i32
    || s == *FIGHTER_STATUS_KIND_CLIFF_JUMP1   as i32
    || s == *FIGHTER_STATUS_KIND_CLIFF_JUMP2   as i32
}

#[inline]
unsafe fn is_hitbox_active(s: i32) -> bool {
    s == *FIGHTER_STATUS_KIND_ATTACK          as i32
    || s == *FIGHTER_STATUS_KIND_ATTACK_S3    as i32
    || s == *FIGHTER_STATUS_KIND_ATTACK_HI3   as i32
    || s == *FIGHTER_STATUS_KIND_ATTACK_LW3   as i32
    || s == *FIGHTER_STATUS_KIND_ATTACK_S4    as i32
    || s == *FIGHTER_STATUS_KIND_ATTACK_HI4   as i32
    || s == *FIGHTER_STATUS_KIND_ATTACK_LW4   as i32
    || s == *FIGHTER_STATUS_KIND_ATTACK_AIR   as i32
    || s == *FIGHTER_STATUS_KIND_CATCH        as i32
    || s == *FIGHTER_STATUS_KIND_SPECIAL_N    as i32
    || s == *FIGHTER_STATUS_KIND_SPECIAL_S    as i32
    || s == *FIGHTER_STATUS_KIND_SPECIAL_HI   as i32
    || s == *FIGHTER_STATUS_KIND_SPECIAL_LW   as i32
}

#[inline]
unsafe fn is_in_endlag(s: i32) -> bool {
    s == *FIGHTER_STATUS_KIND_LANDING               as i32
    || s == *FIGHTER_STATUS_KIND_LANDING_ATTACK_AIR    as i32
    || s == *FIGHTER_STATUS_KIND_LANDING_FALL_SPECIAL  as i32
}

#[inline]
unsafe fn compute_can_act(s: i32) -> i32 {
    // AUDIT P0 n°8 (2026-12-19) : la culbute (DAMAGE_FALL) et le sol
    // après une chute (DOWN_WAIT) restent "in_hitstun" pour l'obs, mais
    // le joueur PEUT agir dans ces deux états (aérien, saut, esquive,
    // spécial en culbute ; relevé, roulade, attaque au sol). Avec
    // can_act=0, le hold-gating de smash_env.py n'acceptait aucune
    // nouvelle décision : l'IA tenait l'input d'avant le coup jusqu'à
    // la mort ("lâche la manette", "ne fait rien au-dessus du vide",
    // Mehdi 2026-08-19). Pas de changement de layout -> pas de bump
    // de protocole.
    if s == *FIGHTER_STATUS_KIND_DAMAGE_FALL as i32
    || s == *FIGHTER_STATUS_KIND_DOWN_WAIT   as i32 {
        return 1;
    }
    if is_hitstun_status(s) { return 0; }
    if is_in_endlag(s) { return 0; }
    // REBIRTH_WAIT retiré (introuvable ; "BURY_WAIT" suggéré par le
    // compilateur n'a AUCUN rapport sémantique - bury = enterré par
    // une attaque, rebirth = invincibilité au respawn). REBIRTH seul
    // suffit pour bloquer can_act pendant le respawn.
    if s == *FIGHTER_STATUS_KIND_REBIRTH as i32
    || s == *FIGHTER_STATUS_KIND_DEAD    as i32 {
        return 0;
    }
    1
}

// ------------------------------------------------------------------ //
//  Ressources personnage                                              //
// ------------------------------------------------------------------ //

unsafe fn read_resources(kind: i32, boma: *mut BattleObjectModuleAccessor, data: &mut FighterData) {
    data.resource_1 = 0.0;
    data.resource_2 = 0.0;
    data.resource_3 = 0.0;

    // Cloud — "LIMIT_GAUGE" accepté : c'est le vrai nom anglais officiel
    // de cette jauge dans Smash Ultimate (le menu en jeu l'appelle
    // "Limit", pas "Brave"). Aucune constante _MAX trouvée -> on utilise
    // 100.0 (valeur connue de la jauge Limit pleine).
    if kind == *FIGHTER_KIND_CLOUD {
        let gauge = WorkModule::get_float(boma, *FIGHTER_CLOUD_INSTANCE_WORK_ID_FLOAT_LIMIT_GAUGE);
        data.resource_1 = (gauge / 100.0).clamp(0.0, 1.0);
        return;
    }

    // Joker, Shulk (partiel), Inkling, Lucario, Steve : DÉSACTIVÉS.
    // Les suggestions du compilateur pointaient vers des constantes
    // d'autres personnages (Pit pour Joker) ou des noms trop génériques
    // (TERM pour Steve, START pour Lucario) - clairement des faux
    // positifs de correspondance textuelle, pas les vraies constantes.
    // TODO(grep) : voir la commande donnée dans le chat.
}

// ------------------------------------------------------------------ //
//  Lecture principale d'un fighter                                    //
// ------------------------------------------------------------------ //

pub unsafe fn read_fighter(boma: *mut BattleObjectModuleAccessor, data: &mut FighterData) {
    data.prev_vel_x = data.vel_x;
    data.prev_vel_y = data.vel_y;

    let kind = get_kind(&mut *boma);
    data.character_kind = kind;

    data.pos_x = PostureModule::pos_x(boma);
    data.pos_y = PostureModule::pos_y(boma);
    data.vel_x = KineticModule::get_sum_speed_x(boma, *KINETIC_ENERGY_RESERVE_ATTRIBUTE_MAIN);
    data.vel_y = KineticModule::get_sum_speed_y(boma, *KINETIC_ENERGY_RESERVE_ATTRIBUTE_MAIN);

    data.damage = DamageModule::damage(boma, 0);

    data.facing = PostureModule::lr(boma);

    // AJOUTÉ (2026-08-09) : hash40 brut du coup/animation en cours —
    // voir types.rs pour l'avertissement complet sur le type de retour
    // non confirmé de motion_kind() et la stratégie de décodage
    // empirique (diag_motion_kind.py). Si cette ligne ne compile pas
    // telle quelle, c'est le signal qu'il faut ajuster le cast (ex:
    // `.hash` si motion_kind() retourne une struct Hash40 plutôt qu'un
    // u64 brut) — grep la signature réelle de motion_kind dans ce
    // crate pour confirmer, même méthode que le reste de ce fichier.
    data.motion_kind_hash = MotionModule::motion_kind(boma) as u64;
    data.current_move_slot = motion_hash_to_slot(data.motion_kind_hash);
    data.motion_frame = MotionModule::frame(boma);

    let s = StatusModule::status_kind(boma) as i32;

    // *** Comptage des stocks par détection de mort, pas par lecture
    // directe *** — FighterManager/FighterInformation::stock_count
    // existent bien dans ce crate mais exigent un pointeur
    // *mut FighterManager qu'aucune fonction publique de ce crate ne
    // fournit (vérifié : ni sv_system, ni sv_battle_object, ni aucun
    // module sv_* n'exposent de "fighter_manager(lua_state)" comme il
    // en existe pour BattleObjectModuleAccessor). Plutôt que de deviner
    // un offset de symbole non documenté, le mod compte lui-même les
    // transitions vers FIGHTER_STATUS_KIND_DEAD (confirmé existant par
    // le compilateur). Python calcule stocks = max_stocks - death_count.
    //
    // Front montant uniquement : on n'incrémente que si le statut
    // PRÉCÉDENT n'était pas déjà DEAD, pour ne pas compter la même
    // mort sur plusieurs frames consécutives (l'état DEAD dure
    // probablement plusieurs frames avant la transition vers REBIRTH).
    let just_died = s == *FIGHTER_STATUS_KIND_DEAD as i32
                  && data.prev_status != *FIGHTER_STATUS_KIND_DEAD as i32;
    if just_died {
        data.death_count += 1;
    }
    data.prev_status = s;
    data.status = s;

    // GROUND_TOUCH_FLAG_GROUND -> GROUND_TOUCH_FLAG_DOWN : accepté,
    // "touch down" = contact avec le sol, sens cohérent.
    data.on_ground = GroundModule::is_touch(boma, *GROUND_TOUCH_FLAG_DOWN as u32) as i32;
    data.on_ledge  = is_ledge_status(s) as i32;
    data.in_air    = (1 - data.on_ground - data.on_ledge).max(0);

    // FAST_FALL introuvable ("RUN_FALL" suggéré = chute après course,
    // mécanique différente). Heuristique vélocité à la place : robuste,
    // indépendante du nommage exact de cette révision.
    data.fastfalling = (data.in_air == 1 && data.vel_y < -3.0) as i32;

    data.landing = is_in_endlag(s) as i32;
    data.can_act = compute_can_act(s);

    // AUDIT P0 n°2 (2026-12-19) : JUMP_COUNT_BOARD n'existe pas, mais
    // FIGHTER_INSTANCE_WORK_ID_INT_JUMP_COUNT (sauts DÉJÀ utilisés,
    // 0x10000002) et ..._JUMP_COUNT_MAX (0x10000003) existent tous les
    // deux dans lua_const.rs de skyline-smash@258a566 (même révision
    // que la tienne). Sauts restants = max - utilisés. Avant : 0 en
    // dur, que Python lisait comme "plus aucun saut".
    let jump_count     = WorkModule::get_int(boma, *FIGHTER_INSTANCE_WORK_ID_INT_JUMP_COUNT);
    let jump_count_max = WorkModule::get_int(boma, *FIGHTER_INSTANCE_WORK_ID_INT_JUMP_COUNT_MAX);
    data.jumps_left = (jump_count_max - jump_count).max(0);

    // FIGHTER_INSTANCE_WORK_ID_FLAG_DISABLE_ESCAPE_AIR (0x20000099,
    // même fichier) : levé après une esquive aérienne, jusqu'à
    // l'atterrissage. À confirmer en jeu avec diag_live_mod.py.
    data.air_dodge_used =
        WorkModule::is_flag(boma, *FIGHTER_INSTANCE_WORK_ID_FLAG_DISABLE_ESCAPE_AIR) as i32;

    data.is_attacking  = is_hitbox_active(s) as i32;
    data.hitbox_active = data.is_attacking;
    data.in_endlag      = is_in_endlag(s) as i32;

    data.shield_active = (s == *FIGHTER_STATUS_KIND_GUARD    as i32
                       || s == *FIGHTER_STATUS_KIND_GUARD_ON  as i32
                       || s == *FIGHTER_STATUS_KIND_GUARD_OFF as i32) as i32;
    data.shield_health = WorkModule::get_float(boma, *FIGHTER_INSTANCE_WORK_ID_FLOAT_GUARD_SHIELD).clamp(0.0, 50.0);

    // REBIRTH_WAIT retiré (cf. compute_can_act plus haut, même raison).
    data.invincible = (s == *FIGHTER_STATUS_KIND_REBIRTH as i32 || data.on_ledge == 1) as i32;

    data.in_hitstun = is_hitstun_status(s) as i32;
    // DAMAGE_FLY_FRAME introuvable ("NO_DAMAGE_SLIP_FRAME" suggéré =
    // frames d'invincibilité après un coup, pas la durée du hitstun
    // lui-même -> sémantique différente). TODO(grep).
    data.hitstun_frames = 0;

    // FIGHTER_STATUS_KIND_FALL_SPECIAL (status=16 / 0x10) — CONFIRMÉ
    // EMPIRIQUEMENT par Mehdi le 2026-07-20 (diag_live_mod.py, reproduit
    // avec Falcon Side-B et Up-B ratés dans le vide). C'est l'état
    // "helpless"/freefall standard de Smash : plus aucune action offensive
    // ou de recovery possible avant l'atterrissage. Remplace l'ancienne
    // heuristique bouton+stick côté Python pour détecter ce cas.
    data.is_helpless = (s == *FIGHTER_STATUS_KIND_FALL_SPECIAL as i32) as i32;

    read_resources(kind, boma, data);

    // Interrupteurs runtime (flags.rs) : un bloc coupé garde ses valeurs
    // par défaut (layout inchangé).
    let fl = crate::flags::get();
    if fl.hitboxes {
        read_hitboxes(boma, data);
    }
    if fl.hurtboxes {
        read_hurtboxes(kind, boma, data);
    }
    if fl.inputs {
        read_inputs(boma, data);
    }
    if fl.framedata {
        read_frame_data(boma, s, data);
    }
}

/// v19 (2026-12-21) — frame data LIVE du coup en cours (voir types.rs).
/// API vérifiées dans skyline-smash@258a566 : WorkModule::is_enable_transition_term
/// (boma, c_int) -> bool, CancelModule::is_enable_cancel(boma) -> bool,
/// MotionModule::end_frame/rate(boma) -> f32, FighterMotionModuleImpl::
/// get_cancel_frame(boma, Hash40, bool) -> f32, WorkModule::get_float/get_int.
/// Toutes en LECTURE seule (aucun effet sur la simulation).
unsafe fn read_frame_data(boma: *mut BattleObjectModuleAccessor, s: i32,
                          data: &mut FighterData) {
    // Test "peut agir" du Training Modpack (src/training/combo.rs,
    // is_actionable) — celui de son affichage Frame Advantage.
    let terms = [
        *FIGHTER_STATUS_TRANSITION_TERM_ID_CONT_ESCAPE_AIR,  // esquive aérienne
        *FIGHTER_STATUS_TRANSITION_TERM_ID_CONT_ATTACK_AIR,  // aérien
        *FIGHTER_STATUS_TRANSITION_TERM_ID_CONT_GUARD_ON,    // bouclier
        *FIGHTER_STATUS_TRANSITION_TERM_ID_CONT_ESCAPE,      // esquive / roulade
        *FIGHTER_STATUS_TRANSITION_TERM_ID_DOWN_STAND,       // relevé
    ];
    let actionable = terms.iter().any(|t| WorkModule::is_enable_transition_term(boma, *t))
        || CancelModule::is_enable_cancel(boma);
    data.actionable = actionable as i32;

    data.motion_end_frame = MotionModule::end_frame(boma);
    data.motion_rate = MotionModule::rate(boma);
    data.cancel_frame = FighterMotionModuleImpl::get_cancel_frame(
        boma, Hash40::new_raw(data.motion_kind_hash), true);

    data.hitstun_left =
        WorkModule::get_float(boma, *FIGHTER_INSTANCE_WORK_ID_FLOAT_DAMAGE_REACTION_FRAME);
    data.shieldstun_left = if s == *FIGHTER_STATUS_KIND_GUARD_DAMAGE as i32 {
        WorkModule::get_int(boma, *FIGHTER_STATUS_GUARD_DAMAGE_WORK_INT_STIFF_FRAME) as f32
    } else {
        0.0
    };
}

/// v17 (2026-12-20) — inputs du joueur, pour convertir un replay en données
/// d'imitation. Mêmes appels que input_diag.rs, VALIDÉS en jeu par Mehdi
/// (identiques à 100 % entre un match live et son replay). API vérifiées
/// dans skyline-smash@258a566 (cpp.rs, ControlModule) : check_button_on
/// (boma, c_int) -> bool, get_stick_x/y, get_sub_stick_x/y -> f32,
/// get_command_flag_cat(boma, c_int) -> i32.
const N_PAD_BUTTONS: i32 = 0x12;   // CONTROL_PAD_BUTTON_TERM

unsafe fn read_inputs(boma: *mut BattleObjectModuleAccessor, data: &mut FighterData) {
    let mut mask: u32 = 0;
    for b in 0..N_PAD_BUTTONS {
        if ControlModule::check_button_on(boma, b) {
            mask |= 1u32 << b;
        }
    }
    data.pad_pressed = mask & !data.pad_buttons;
    data.pad_buttons = mask;
    data.pad_stick_x = ControlModule::get_stick_x(boma);
    data.pad_stick_y = ControlModule::get_stick_y(boma);
    data.pad_sub_x = ControlModule::get_sub_stick_x(boma);
    data.pad_sub_y = ControlModule::get_sub_stick_y(boma);
    data.pad_cmd_cat1 = ControlModule::get_command_flag_cat(boma, 1);
}

/// v13 (2026-12-20) — hurtbox : capsules de hurtbox_table.rs (vl.prc)
/// placées sur les os, en coordonnées monde. Même conversion que les
/// hitbox (joint_global_position_with_offset, validée en jeu le 2026-12-20).
unsafe fn read_hurtboxes(kind: i32, boma: *mut BattleObjectModuleAccessor, data: &mut FighterData) {
    let defs = hurtboxes_for(kind);
    let n = defs.len().min(MAX_HURTBOXES);
    let mut scale_sum = 0.0f32;
    for i in 0..MAX_HURTBOXES {
        data.hurtboxes[i] = HurtboxData::new();
    }
    for i in 0..n {
        let d = &defs[i];
        let node = Hash40::new_raw(d.node);
        let o1 = Vector3f { x: d.o1[0], y: d.o1[1], z: d.o1[2] };
        let o2 = Vector3f { x: d.o2[0], y: d.o2[1], z: d.o2[2] };
        let mut w1 = Vector3f { x: 0.0, y: 0.0, z: 0.0 };
        let mut w2 = Vector3f { x: 0.0, y: 0.0, z: 0.0 };
        ModelModule::joint_global_position_with_offset(boma, node, &o1, &mut w1, crate::flags::get().joint_update);
        ModelModule::joint_global_position_with_offset(boma, node, &o2, &mut w2, crate::flags::get().joint_update);
        // v14 : échelle monde de l'os, mesurée en 3D (pas de biais de
        // projection) en déplaçant o1 d'une unité locale sur x. Le diag
        // Bowser (2026-12-20) montre que la conversion applique cette
        // échelle aux offsets (x0.81) -> on l'applique aussi au rayon
        // pour garder la capsule cohérente.
        let o1x = Vector3f { x: d.o1[0] + 1.0, y: d.o1[1], z: d.o1[2] };
        let mut w1x = Vector3f { x: 0.0, y: 0.0, z: 0.0 };
        ModelModule::joint_global_position_with_offset(boma, node, &o1x, &mut w1x, crate::flags::get().joint_update);
        let (ex, ey, ez) = (w1x.x - w1.x, w1x.y - w1.y, w1x.z - w1.z);
        let mut bone_scale = (ex * ex + ey * ey + ez * ez).sqrt();
        if !(bone_scale > 0.05 && bone_scale < 20.0) {
            bone_scale = 1.0;   // valeur aberrante (os absent ?) -> rayon brut
        }
        scale_sum += bone_scale;
        data.hurtboxes[i] = HurtboxData { x1: w1.x, y1: w1.y, x2: w2.x, y2: w2.y, size: d.size * bone_scale };
    }
    data.n_hurtboxes = n as i32;
    data.hurt_scale = if n > 0 { scale_sum / n as f32 } else { 1.0 };
}

/// v12 (2026-12-20) — vraies hitbox + intangibilité. Voir types.rs
/// (bloc v12) pour ce qui a été validé en jeu avant d'écrire ceci.
unsafe fn read_hitboxes(boma: *mut BattleObjectModuleAccessor, data: &mut FighterData) {
    data.hit_status = HitModule::get_total_status(boma, 0) as i32;

    let mut hip = Vector3f { x: 0.0, y: 0.0, z: 0.0 };
    ModelModule::joint_global_position(boma, Hash40::new("hip"), &mut hip, crate::flags::get().joint_update);
    data.hip_x = hip.x;
    data.hip_y = hip.y;

    data.n_hitboxes = fill_hitboxes(boma, &mut data.hitboxes);
}

/// Remplit `out` avec les hitbox actives du boma (fighter OU projectile),
/// en coordonnées MONDE. Retourne le nombre de hitbox actives. Les ids
/// sont parcourus dans l'ordre 0..MAX_HITBOXES ; pour un tableau plus
/// court que 8 (projectiles), on garde les premières trouvées.
unsafe fn fill_hitboxes(boma: *mut BattleObjectModuleAccessor, out: &mut [HitboxData]) -> i32 {
    for h in out.iter_mut() {
        *h = HitboxData::new();
    }
    let mut n: usize = 0;
    for id in 0..MAX_HITBOXES {
        if n >= out.len() {
            break;
        }
        // false = hitbox normales (true = hitbox absolues de lancer).
        if !AttackModule::is_attack(boma, id as i32, false) {
            continue;
        }
        let p = AttackModule::attack_data(boma, id as i32, false);
        if p.is_null() {
            continue;
        }
        let a = *p;
        let node = Hash40::new_raw(a.node);
        let off1 = Vector3f { x: a.x, y: a.y, z: a.z };
        let mut w1 = Vector3f { x: 0.0, y: 0.0, z: 0.0 };
        ModelModule::joint_global_position_with_offset(boma, node, &off1, &mut w1, crate::flags::get().joint_update);
        let is_capsule = a.x2 != 0.0 || a.y2 != 0.0 || a.z2 != 0.0;
        let w2 = if is_capsule {
            let off2 = Vector3f { x: a.x2, y: a.y2, z: a.z2 };
            let mut w = Vector3f { x: 0.0, y: 0.0, z: 0.0 };
            ModelModule::joint_global_position_with_offset(boma, node, &off2, &mut w, crate::flags::get().joint_update);
            w
        } else {
            Vector3f { x: w1.x, y: w1.y, z: w1.z }
        };
        let h = &mut out[n];
        h.active = 1;
        h.x1 = w1.x; h.y1 = w1.y;
        h.x2 = w2.x; h.y2 = w2.y;
        h.size = a.size;
        h.power = a.power;
        h.angle = a.vector;
        h.kbg = a.r_eff;
        h.fkb = a.r_fix;
        h.bkb = a.r_add;
        n += 1;
    }
    n as i32
}

// ------------------------------------------------------------------ //
//  Projectiles — IMPLÉMENTÉ (2026-07-23), confirmé EMPIRIQUEMENT par  //
//  Mehdi via diag_scan_projectiles.py en DEUX temps :                 //
//    1. Une bombe de Link active a donné sv_battle_object::kind(id)   //
//       == 0x78 == ITEM_KIND_LINKBOMB exactement sur l'ID             //
//       (4 << 28) | 0 — catégorie 4 = items (armes ramassables,       //
//       objets au sol, etc.).                                         //
//    2. Une boule de feu de Mario active a donné kind(id) == 0x15 ==  //
//       WEAPON_KIND_MARIO_FIREBALL exactement sur l'ID (1 << 28) | 0  //
//       — catégorie 1 = armes liées au personnage (specials, etc.).   //
//  Format d'ID confirmé par grep sur cpp.rs : catégorie =              //
//  (battle_object_id >> 28), BATTLE_OBJECT_ID_INVALID = 0x50000000    //
//  (catégorie 0x5, index 0).                                          //
//                                                                      //
//  sv_battle_object N'A TOUJOURS PAS de fonction count() (confirmé    //
//  par lecture complète du module) — on scanne donc une plage         //
//  d'index dans chaque catégorie plutôt que d'itérer un compteur      //
//  exact.                                                              //
// ------------------------------------------------------------------ //

/// Catégorie "arme de personnage" (specials, projectiles offensifs) —
/// CONFIRMÉE empiriquement (boule de feu de Mario, WEAPON_KIND_MARIO_FIREBALL).
const WEAPON_CATEGORY: u32 = 1;

/// v16 (2026-12-20) : lecture des hitbox des projectiles via AttackModule
/// sur leur propre boma. Mettre à false si un projectile fait planter le
/// jeu (n_hitboxes reste alors à 0, Python ignore le bloc).
const PROJECTILE_HITBOXES_ENABLED: bool = true;
/// Catégorie "item" (objets ramassables au sol) — CONFIRMÉE empiriquement
/// (bombe de Link, ITEM_KIND_LINKBOMB). Voir bloc de commentaire ci-dessus.
const ITEM_CATEGORY: u32 = 4;

/// Plage d'index scannée par frame et par catégorie. 0x40 (64) couvre
/// largement le nombre d'objets simultanés réalistes en 1v1 — à
/// agrandir si un objet passe inaperçu en jeu (aucune constante MAX
/// documentée trouvée pour ce compte, grep exhaustif confirmé le
/// 2026-07-23). Tourne CHAQUE FRAME (pas throttlé, contrairement au
/// diagnostic) car l'observation RL a besoin d'une donnée fraîche à
/// chaque step(), pas une fois par seconde.
/// Plage d'index scannée par frame et par catégorie. ÉLARGIE (2026-07-23,
/// round 4) de 0x40 à 0x400 suite aux tests étendus de Mehdi : plusieurs
/// projectiles n'étaient PAS détectés (F.L.U.D.D. de Mario, missiles/bombe
/// de Samus, PK Fire/Up-B de Ness, flèche/boomerang de Link) ou détectés
/// de façon intermittente (boule électrique de Pikachu, ~1 fois sur 5).
/// Hypothèse (à confirmer empiriquement, pas une certitude) : le moteur
/// alloue les index de façon croissante au fil d'une session plutôt que
/// de les réutiliser depuis 0 à chaque nouvel objet — les projectiles
/// créés plus tard dans une session auraient donc des index de plus en
/// plus élevés, sortant d'une fenêtre 0..0x40 trop étroite. Aucune
/// constante MAX documentée trouvée pour ce compte (grep exhaustif
/// confirmé le 2026-07-23) — élargi empiriquement plutôt que deviné une
/// valeur définitive. Tourne CHAQUE FRAME (pas throttlé, contrairement
/// au diagnostic) car l'observation RL a besoin d'une donnée fraîche à
/// chaque step(), pas une fois par seconde — SURVEILLER l'impact sur le
/// framerate en jeu suite à cet élargissement (2 catégories x 0x400 =
/// 2048 appels is_active() par frame, contre 128 avant).
const SCAN_INDEX_RANGE: u32 = 0x400;

/// ÉTAT FINAL (2026-07-23, fin de l'investigation round 6) :
///
/// COUVERTS ET VALIDÉS EN JEU par Mehdi :
///   - Boule de feu de Mario (WEAPON_KIND_MARIO_FIREBALL)
///   - Charge shot de Samus / Samus Sombre (neutral B chargé)
///   - Laser de Fox
///   - Thunder Jolt de Pikachu (neutral B) — détection fiabilisée par
///     l'élargissement de plage (round 4)
///   - PK Flash de Ness (neutral B)
///   - Bombe de Link (ITEM_KIND_LINKBOMB)
///   - Épée équipée de Link (et objets équivalents) désormais EXCLUE à
///     raison par le filtre de vitesse (round 5) — ce n'est pas un
///     projectile, c'est le modèle d'arme au repos.
///
/// NON COUVERTS, cause probable identifiée mais non résolue :
///   - Boomerang de Link : invisible au scan même en plein vol, même
///     avec plage élargie (0x400) et filtre de vitesse désactivé pour
///     test — n'utilise probablement PAS le système sv_battle_object
///     de la même façon que les projectiles ci-dessus (peut-être une
///     hitbox attachée au personnage plutôt qu'un battle object
///     indépendant). Investigation arrêtée ici — creuser plus loin
///     demanderait d'identifier un tout autre système, hors de
///     proportion pour le gain attendu à ce stade.
///   - F.L.U.D.D. (eau) de Mario, missiles/bombe de Samus, PK Fire et
///     Up-B de Ness, flèche de Link : jamais testés jusqu'au bout ou
///     jamais détectés — probablement la même famille de cause que le
///     boomerang, pas creusé davantage pour la même raison.
///
/// Ce sous-système couvre donc une part significative mais PAS
/// exhaustive des projectiles du jeu. Amélioration possible plus tard
/// si un besoin précis se présente (ex: un perso spécifique s'avère
/// important à couvrir), mais pas une priorité pour l'instant.
const WEAPON_ZERO_VELOCITY_FILTER_ENABLED: bool = true;

pub unsafe fn read_projectiles() {
    // &raw mut pour éviter le warning Rust 2024 "mutable reference to
    // mutable static" — comportement identique, juste la syntaxe
    // recommandée pour accéder à un &mut static de façon plus explicite.
    let bridge = &mut *(&raw mut RL_BRIDGE);

    let mut found: usize = 0;

    // BUG CORRIGÉ (2026-07-23, round 5) : l'ancienne version utilisait un
    // SEUL compteur `found` partagé entre les deux catégories, avec un
    // `break 'outer` dès que found >= MAX_PROJECTILES. Comme WEAPON est
    // scannée EN PREMIER et que SCAN_INDEX_RANGE a été élargi à 0x400,
    // les 5 slots pouvaient être entièrement consommés par des objets
    // WEAPON avant même d'atteindre la catégorie ITEM — la bombe de Link
    // n'était alors plus JAMAIS détectée, pas parce qu'elle n'existait
    // plus, mais parce que son tour ne venait jamais (confirmé par
    // Mehdi : régression observée juste après l'élargissement de plage).
    // Fix : quota RÉSERVÉ par catégorie, garantissant que chacune ait sa
    // chance même si l'autre catégorie a beaucoup d'objets actifs.
    const WEAPON_SLOT_QUOTA: usize = 3;
    const ITEM_SLOT_QUOTA: usize = MAX_PROJECTILES - WEAPON_SLOT_QUOTA; // 2

    // (catégorie de battle object, valeur category à écrire dans
    // ProjectileData, quota de slots réservés — voir types.rs :
    // 0=arme de perso (WEAPON), 1=item ramassable (ITEM).)
    let categories_to_scan: [(u32, i32, usize); 2] = [
        (WEAPON_CATEGORY, 0, WEAPON_SLOT_QUOTA),
        (ITEM_CATEGORY, 1, ITEM_SLOT_QUOTA),
    ];

    for (bo_category, proto_category, quota) in categories_to_scan {
        let category_bits = bo_category << 28;
        let mut found_in_category: usize = 0;

        for index in 0..SCAN_INDEX_RANGE {
            if found_in_category >= quota || found >= MAX_PROJECTILES {
                break;
            }
            let id = category_bits | index;
            if sv_battle_object::is_null(id) {
                continue;
            }
            if !sv_battle_object::is_active(id) {
                continue;
            }

            let obj_boma = sv_battle_object::module_accessor(id);
            if obj_boma.is_null() {
                continue;
            }

            let vel_x = KineticModule::get_sum_speed_x(obj_boma, *KINETIC_ENERGY_RESERVE_ATTRIBUTE_MAIN);
            let vel_y = KineticModule::get_sum_speed_y(obj_boma, *KINETIC_ENERGY_RESERVE_ATTRIBUTE_MAIN);

            // FILTRE (round 5) : confirmé empiriquement par Mehdi que
            // l'arme équipée en permanence d'un perso (ex: l'épée de
            // Link, kind=0x1E, catégorie WEAPON) suit sa position
            // exactement mais garde vel=(0,0) EN PERMANENCE — contrairement
            // à un vrai projectile en vol qui a toujours une vitesse
            // propre non nulle. Appliqué UNIQUEMENT à WEAPON : un ITEM
            // immobile au sol reste une info légitime, pas filtré ici.
            if WEAPON_ZERO_VELOCITY_FILTER_ENABLED
                && proto_category == 0 && vel_x == 0.0 && vel_y == 0.0 {
                continue;
            }

            let p = &mut bridge.projectiles[found];
            p.active = 1;
            // owner : NON RÉSOLU (2026-07-23) — deux fonctions confirmées
            // existantes essayées, aucune ne donne la sémantique attendue
            // (0=P1/1=P2/-1=neutre) :
            //   - sv_battle_object::entry_id(id) -> 63 (valeur observée en
            //     jeu par Mehdi pour une bombe de Link, sans rapport évident
            //     avec un index joueur).
            //   - sv_battle_object::get_founder_id(id) -> 0x40000000, soit
            //     EXACTEMENT la catégorie+index de l'item lui-même (item
            //     seul actif à ce moment) — suggère que cette fonction ne
            //     retourne pas non plus un identifiant de propriétaire
            //     exploitable tel quel, ou nécessite un usage différent.
            // Plutôt que d'empiler une troisième supposition non vérifiée,
            // owner reste à -1 (inconnu) — signal neutre, cohérent avec le
            // principe du projet (feature à 0/neutre plutôt que donnée
            // fausse qui pollue l'entraînement). position/vitesse (le
            // signal RL réellement important) sont VALIDÉES et fonctionnent
            // correctement en conditions réelles — ce champ reste un TODO
            // ouvert, pas bloquant.
            p.owner = -1;
            p.pos_x = PostureModule::pos_x(obj_boma);
            p.pos_y = PostureModule::pos_y(obj_boma);
            p.vel_x = vel_x;
            p.vel_y = vel_y;
            p.category = proto_category;
            // kind : WEAPON_KIND_*/ITEM_KIND_* brut selon category — voir
            // types.rs. Permet de distinguer un vrai projectile en vol
            // d'un objet rattaché en permanence au perso (ex: l'arc de
            // Link lui-même, WEAPON_KIND_LINK_BOW = 0x1E, toujours
            // présent que Link tire ou non).
            p.kind = sv_battle_object::kind(id) as i32;
            // lifetime : pas de source confirmée — laissé à 0.
            p.lifetime = 0;
            // v16 : hitbox du projectile (même lecture que pour un fighter).
            if PROJECTILE_HITBOXES_ENABLED {
                p.n_hitboxes = fill_hitboxes(obj_boma, &mut p.hitboxes);
            } else {
                p.n_hitboxes = 0;
                for h in p.hitboxes.iter_mut() { *h = HitboxData::new(); }
            }

            found += 1;
            found_in_category += 1;
        }
    }

    // v16 : vider les slots non remplis ce frame (sinon un projectile
    // disparu restait affiché avec ses anciennes hitbox).
    for i in found..MAX_PROJECTILES {
        bridge.projectiles[i] = crate::types::ProjectileData::new();
    }
    bridge.projectile_count = found as i32;
}

// ------------------------------------------------------------------ //
//  DIAGNOSTIC — IDs réels de battle objects (P1/P2) + scan par        //
//  catégorie                                                          //
// ------------------------------------------------------------------ //
//
// RÉVISÉ (2026-07-23, round 2) : le premier scan (0..0x1000, IDs
// séquentiels simples supposés) n'a rien trouvé — même pas P1/P2, alors
// qu'ils sont forcément des battle objects actifs pendant un match.
// Grep confirmé sur cpp.rs a révélé pourquoi :
//   1. BattleObjectModuleAccessor a un champ PUBLIC `battle_object_id: u32`
//      directement sur la struct (cpp.rs:389) — pas besoin de scanner
//      pour P1/P2, leur ID réel est lisible directement depuis le boma
//      qu'on a déjà entre les mains dans fighter_common_main (lib.rs).
//   2. L'encodage de l'ID est CONFIRMÉ (cpp.rs:1770) :
//      catégorie = (battle_object_id >> 28) as u8 — la catégorie occupe
//      les 4 bits de poids fort, l'index les 28 bits restants.
//      BATTLE_OBJECT_ID_INVALID = 0x50000000 confirme ce format
//      (catégorie 0x5, index 0).
// Donc un scan 0..0x1000 ne pouvait structurellement rien trouver : les
// vrais IDs sont de grands nombres avec un préfixe de catégorie non nul
// dans la plupart des cas, pas des petits entiers séquentiels.
//
// NOUVELLE STRATÉGIE, cohérente avec ce format confirmé (pas une
// nouvelle supposition) : on lit d'abord les VRAIS IDs de P1/P2
// directement (garantis exacts), puis on scanne TOUTES les catégories
// possibles (4 bits = 0..16) x une plage d'index modeste par catégorie,
// plutôt qu'un unique bloc plat. Le total d'appels is_active() reste
// du même ordre de grandeur qu'avant (16 catégories x 256 index = 4096),
// mais correctement DISTRIBUÉ selon le format réel du jeu.
use crate::types::DIAG_BO_MAX;

const DIAG_INDEX_RANGE: u32 = 0x400; // élargi (round 6) pour égaler SCAN_INDEX_RANGE
                                       // de production — dernier test avant de conclure
                                       // que le boomerang de Link n'est pas détectable
                                       // via ce système (voir discussion 2026-07-23).
const DIAG_N_CATEGORIES: u32 = 16;   // 4 bits de catégorie = 16 valeurs possibles

/// Lit le VRAI battle_object_id d'un fighter directement depuis son
/// propre BattleObjectModuleAccessor (champ public confirmé, aucun
/// scan nécessaire) et l'écrit dans RL_BRIDGE.diag_bo_ids[slot].
/// slot=0 pour P1, slot=1 pour P2 (appelé depuis lib.rs, une fois par
/// fighter). Valeur garantie exacte, sert de référence pour interpréter
/// le résultat du scan par catégorie ci-dessous.
pub unsafe fn diag_record_own_battle_object_id(boma: *mut BattleObjectModuleAccessor, slot: usize) {
    if slot >= DIAG_BO_MAX {
        return;
    }
    let bridge = &mut *(&raw mut RL_BRIDGE);
    let id = (*boma).battle_object_id;
    bridge.diag_bo_ids[slot] = id as i32;
}

/// Scan par catégorie x index, throttlé. Remplit les slots 2..(canary_idx)
/// de diag_bo_ids avec les IDs actifs trouvés HORS des slots 0/1 (réservés
/// aux vrais IDs de P1/P2, voir diag_record_own_battle_object_id).
/// Le dernier slot (canary_idx) reste le canari (frame du dernier scan
/// exécuté), inchangé depuis le round précédent.
pub unsafe fn diag_scan_battle_objects(frame: u32, interval: u32) {
    if interval == 0 || frame % interval != 0 {
        return;
    }

    let bridge = &mut *(&raw mut RL_BRIDGE);
    let canary_idx = DIAG_BO_MAX - 1;
    const RESERVED_SLOTS: usize = 2; // 0 et 1 = IDs réels P1/P2, jamais touchés ici

    for slot in bridge.diag_bo_ids.iter_mut().skip(RESERVED_SLOTS).take(canary_idx - RESERVED_SLOTS) {
        *slot = -1;
    }
    for slot in bridge.diag_bo_kinds.iter_mut().skip(RESERVED_SLOTS).take(canary_idx - RESERVED_SLOTS) {
        *slot = -1;
    }

    let mut found_count: i32 = 0;
    'outer: for category in 0..DIAG_N_CATEGORIES {
        let category_bits = category << 28;
        for index in 0..DIAG_INDEX_RANGE {
            let id = category_bits | index;
            if sv_battle_object::is_null(id) {
                continue;
            }
            if !sv_battle_object::is_active(id) {
                continue;
            }
            let slot = RESERVED_SLOTS + found_count as usize;
            if slot < canary_idx {
                bridge.diag_bo_ids[slot] = id as i32;
                // AJOUTÉ (round 3) : kind(id) permet de comparer
                // directement au tableau ITEM_KIND_* (lua_const.rs)
                // plutôt que de deviner par corrélation temporelle
                // manuelle. Type de retour non confirmé formellement
                // (probable i32, cohérent avec le pattern is_active/
                // is_null) — casté tel quel, à valider par les valeurs
                // observées en jeu (ex: 0x78 = ITEM_KIND_LINKBOMB).
                bridge.diag_bo_kinds[slot] = sv_battle_object::kind(id) as i32;
            }
            found_count += 1;
            if RESERVED_SLOTS + found_count as usize >= canary_idx {
                // Slots de résultats pleins — inutile de continuer à
                // scanner, mais found_count continue si on retire ce
                // break (gardé pour rester dans le budget par frame).
                break 'outer;
            }
        }
    }

    bridge.diag_bo_count = found_count;
    bridge.diag_bo_ids[canary_idx] = frame as i32;
}

// ------------------------------------------------------------------ //
//  Stage — get_current_stage_id n'existe pas dans cette révision.    //
//  Renvoie -1 -> Python utilise Final Destination par défaut.        //
// ------------------------------------------------------------------ //

pub unsafe fn read_stage_id() -> i32 {
    // Confirmé par grep sur le code source réel (cpp.rs, module
    // sv_information) : fonction sans argument, contrairement à
    // ce qu'on avait supposé au départ (get_current_stage_id
    // n'existe pas — c'était une invention).
    smash::app::sv_information::stage_id()
}
