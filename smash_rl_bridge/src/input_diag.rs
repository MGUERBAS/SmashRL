/// smash_rl_bridge — input_diag.rs
/// =================================
/// DIAGNOSTIC TEMPORAIRE (2026-12-20) — étape 1 du chantier "apprendre
/// des replays Ultimate".
///
/// Question à trancher EN JEU avant de toucher au protocole :
///   Quand le jeu RELIT un replay, est-ce que ControlModule renvoie les
///   inputs enregistrés des joueurs (boutons + stick) ? Si oui, on peut
///   transformer n'importe quel replay .bin en données d'imitation sans
///   jamais décoder le format du fichier.
///
/// Un replay Ultimate ne stocke que les inputs de chaque humain + la
/// graine RNG + les règles ; le jeu recalcule le match à la lecture
/// (ssbwiki.com/Replay). Les inputs doivent donc forcément repasser par
/// la couche contrôleur du fighter — mais c'est ce qu'on vérifie ici.
///
/// POURQUOI UN BLOC SÉPARÉ (magic "SMIN", version 1) : RL_BRIDGE (v16)
/// n'est PAS modifié — layout identique, PROTOCOL_VERSION inchangé,
/// l'entraînement et tous les scripts existants marchent avec ce .nro.
/// Même schéma que hitbox_diag.rs (SMHD).
///
/// BUFFER CIRCULAIRE : Python ne lit pas forcément chaque frame (pymem
/// ~2 ms/lecture, Windows peut dormir plus longtemps). Pour ne rater
/// AUCUNE frame d'input, chaque frame est poussée dans un anneau de
/// INPUT_RING_LEN entrées ; Python lit `write_count` et rattrape tout
/// ce qu'il n'a pas encore vu.
///
/// ORDRE DES HOOKS : on ne sait pas si le hook de P1 passe avant celui
/// de P2 dans une frame. On garde donc un échantillon "courant" par
/// joueur, et c'est le hook de P1 (slot 0) qui POUSSE dans l'anneau la
/// paire {P1, P2} la plus récente AVANT de relire P1. Chaque échantillon
/// porte `seq` (= compteur de frame du bloc au moment de sa lecture),
/// donc Python voit le décalage éventuel d'une frame pour P2.
///
/// API utilisées — toutes vérifiées dans skyline-smash@258a566 (cpp.rs,
/// module ControlModule) :
///   get_button(boma) -> i32            masque brut (sémantique à confirmer)
///   check_button_on(boma, c_int) -> bool   par CONTROL_PAD_BUTTON_*
///   get_stick_x / get_stick_y(boma) -> f32          [-1, 1]
///   get_sub_stick_x / get_sub_stick_y(boma) -> f32  stick C
///   get_command_flag_cat(boma, c_int) -> i32        catégories 0..3
/// Constantes CONTROL_PAD_BUTTON_* (lua_const.rs@258a566) : ATTACK=0x0,
/// SPECIAL=0x1, JUMP=0x2, GUARD=0x3, SMASH=0x4, APPEAL_HI..S_R=0x5..0x8,
/// CATCH=0x9, JUMP_MINI=0xA, CSTICK_ON=0xB, FLICK_JUMP=0xC,
/// STOCK_SHARE=0xD, ATTACK_RAW=0xE, SPECIAL_RAW=0xF, GUARD_HOLD=0x10,
/// SPECIAL_RAW2=0x11, TERM=0x12. On teste les ids 0..0x11 un par un.

use smash::app::BattleObjectModuleAccessor;
use smash::app::lua_bind::*;

pub const INPUT_RING_LEN: usize = 256;     // ~4 s à 60 fps de marge
const N_PAD_BUTTONS: i32 = 0x12;           // CONTROL_PAD_BUTTON_TERM

#[repr(C)]
#[derive(Copy, Clone)]
pub struct InputSample {
    pub seq: u32,              // RL_INPUT_DIAG.frame au moment de la lecture
    pub valid: u32,            // 1 si ce joueur a déjà été lu au moins une fois
    pub button_raw: i32,       // ControlModule::get_button
    pub button_on_mask: u32,   // bit b = check_button_on(b), b = 0..0x11
    pub cmd_cat: [i32; 4],     // get_command_flag_cat(0..3)
    pub stick_x: f32,
    pub stick_y: f32,
    pub sub_x: f32,
    pub sub_y: f32,
    pub pos_x: f32,            // PostureModule — sert à aligner live/replay
    pub pos_y: f32,
    pub status: i32,
    pub _pad: i32,
}

impl InputSample {
    pub const fn new() -> Self {
        Self {
            seq: 0, valid: 0, button_raw: 0, button_on_mask: 0,
            cmd_cat: [0; 4],
            stick_x: 0.0, stick_y: 0.0, sub_x: 0.0, sub_y: 0.0,
            pos_x: 0.0, pos_y: 0.0, status: -1, _pad: 0,
        }
    }
}

#[repr(C)]
#[derive(Copy, Clone)]
pub struct InputFrame {
    pub frame: u32,
    pub stage_id: i32,
    pub p: [InputSample; 2],
}

impl InputFrame {
    pub const fn new() -> Self {
        Self { frame: 0, stage_id: -1, p: [InputSample::new(); 2] }
    }
}

#[repr(C)]
pub struct RLInputDiag {
    /// 0x534D494E = "SMIN". Python scanne b'\x4E\x49\x4D\x53' + version.
    pub magic: u32,
    pub version: u32,
    /// Incrémente chaque frame (même offset 8 que RL_BRIDGE : le test de
    /// "vivacité" de mod_bridge.py fonctionne tel quel).
    pub frame: u32,
    /// Nombre total d'entrées poussées. Entrée la plus récente =
    /// ring[(write_count - 1) % INPUT_RING_LEN].
    pub write_count: u32,
    pub ring: [InputFrame; INPUT_RING_LEN],
    /// Échantillons courants (pas encore poussés). Non lus par Python.
    pub cur: [InputSample; 2],
}

pub const INPUT_DIAG_MAGIC: u32 = 0x534D_494E;
pub const INPUT_DIAG_VERSION: u32 = 1;

#[no_mangle]
pub static mut RL_INPUT_DIAG: RLInputDiag = RLInputDiag {
    magic: 0, version: 0, frame: 0, write_count: 0,
    ring: [InputFrame::new(); INPUT_RING_LEN],
    cur: [InputSample::new(); 2],
};

pub unsafe fn init() {
    RL_INPUT_DIAG.magic = INPUT_DIAG_MAGIC;
    RL_INPUT_DIAG.version = INPUT_DIAG_VERSION;
    RL_INPUT_DIAG.frame = 0;
    RL_INPUT_DIAG.write_count = 0;
}

unsafe fn sample(boma: *mut BattleObjectModuleAccessor, seq: u32) -> InputSample {
    let mut s = InputSample::new();
    s.seq = seq;
    s.valid = 1;
    s.button_raw = ControlModule::get_button(boma);
    let mut mask: u32 = 0;
    for b in 0..N_PAD_BUTTONS {
        if ControlModule::check_button_on(boma, b) {
            mask |= 1u32 << b;
        }
    }
    s.button_on_mask = mask;
    for c in 0..4 {
        s.cmd_cat[c] = ControlModule::get_command_flag_cat(boma, c as i32);
    }
    s.stick_x = ControlModule::get_stick_x(boma);
    s.stick_y = ControlModule::get_stick_y(boma);
    s.sub_x = ControlModule::get_sub_stick_x(boma);
    s.sub_y = ControlModule::get_sub_stick_y(boma);
    s.pos_x = PostureModule::pos_x(boma);
    s.pos_y = PostureModule::pos_y(boma);
    s.status = StatusModule::status_kind(boma) as i32;
    s
}

/// Appelé depuis fighter_common_main, pour P1 (slot 0) et P2 (slot 1).
pub unsafe fn read(boma: *mut BattleObjectModuleAccessor, slot: usize) {
    let d = &mut *(&raw mut RL_INPUT_DIAG);
    if slot == 0 {
        // Pousse la paire la plus récente avant de relire P1 (voir en-tête).
        if d.cur[0].valid != 0 {
            let idx = (d.write_count as usize) % INPUT_RING_LEN;
            d.ring[idx] = InputFrame {
                frame: d.frame,
                stage_id: smash::app::sv_information::stage_id(),
                p: d.cur,
            };
            // L'entrée est complète AVANT que write_count ne la publie.
            core::sync::atomic::fence(core::sync::atomic::Ordering::Release);
            d.write_count = d.write_count.wrapping_add(1);
        }
        d.frame = d.frame.wrapping_add(1);
        d.cur[0] = sample(boma, d.frame);
    } else if slot == 1 {
        d.cur[1] = sample(boma, d.frame);
    }
}

const _: () = assert!(core::mem::size_of::<InputSample>() == 64);
const _: () = assert!(core::mem::size_of::<InputFrame>() == 136);
const _: () = assert!(core::mem::size_of::<RLInputDiag>() == 16 + 136 * INPUT_RING_LEN + 128);
