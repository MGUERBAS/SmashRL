/// smash_rl_bridge — hitbox_diag.rs
/// ==================================
/// DIAGNOSTIC TEMPORAIRE (2026-12-20) — étape 1 du chantier "hitbox dans
/// les observations".
///
/// Question à trancher EN JEU avant de toucher au protocole :
///   AttackData.x/y/z (renvoyé par AttackModule::attack_data) est-il
///   un offset LOCAL relatif à l'os `node`, ou déjà une position MONDE ?
///
/// Indice (non vérifié en jeu) : le hitbox visualizer du Training
/// Modpack (jugeeya/UltimateTrainingModpack, src/hitbox_visualizer/mod.rs)
/// passe attack_data.x/y/z comme offset d'un effet ATTACHÉ à l'os
/// `attack_data.node` (EffectModule::req_follow) — ce qui suggère un
/// offset local. On écrit donc ici les DEUX : la valeur brute ET la
/// conversion monde via ModelModule::joint_global_position_with_offset
/// (avec ses deux valeurs du bool final, dont le sens n'est pas
/// documenté). Le script diag_hitbox.py compare tout ça à la position
/// du perso pour qu'on puisse décider sur pièces.
///
/// POURQUOI UN BLOC SÉPARÉ (magic "SMHD", version 1) : RL_BRIDGE (v11)
/// n'est PAS modifié — layout identique, PROTOCOL_VERSION inchangé,
/// l'entraînement et tous les scripts existants continuent de marcher
/// avec ce .nro. Ce bloc sera supprimé (ou remplacé par les vrais
/// champs de FighterData en v12) une fois la question tranchée.
///
/// API utilisées — toutes vérifiées dans skyline-smash@258a566 (cpp.rs) :
///   AttackModule::is_attack(boma, id: c_int, bool) -> bool
///   AttackModule::attack_data(boma, id: c_int, bool) -> *mut AttackData
///   AttackModule::part_size(boma) -> u64              (sens à confirmer)
///   HitModule::get_total_status(boma, c_int) -> u64   (HIT_STATUS_*)
///   ModelModule::joint_global_position(boma, Hash40, *mut Vector3f, bool)
///   ModelModule::joint_global_position_with_offset(boma, Hash40,
///       *const Vector3f, *mut Vector3f, bool)
/// Le bool de is_attack/attack_data vaut false = hitbox "normales" (true
/// = hitbox absolues de lancer — même usage que le Training Modpack).

use smash::app::BattleObjectModuleAccessor;
use smash::app::lua_bind::*;
use smash::phx::{Hash40, Vector3f};

pub const DIAG_HITBOX_IDS: usize = 8;   // ids 0..7, comme le Training Modpack

/// Lecture des os (top/hip/head). "top" existe chez tous les persos ;
/// "hip" et "head" sont utilisés par les scripts ACMD de la quasi-totalité
/// du roster mais ce N'EST PAS vérifié pour chaque perso. Si Ryujinx
/// plante dès qu'un match commence avec ce .nro, repasser à false,
/// recompiler, et le signaler (c'est en soi une info utile).
const DIAG_READ_BONES: bool = true;

#[repr(C)]
#[derive(Copy, Clone)]
pub struct DiagHitbox {
    pub node: u64,          // hash40 brut de l'os porteur (AttackData.node)
    pub active: i32,        // AttackModule::is_attack(id, false)
    pub data_ok: i32,       // 1 si attack_data a renvoyé un pointeur non nul
    pub raw_x: f32, pub raw_y: f32, pub raw_z: f32,      // AttackData.x/y/z bruts
    pub raw_x2: f32, pub raw_y2: f32, pub raw_z2: f32,   // 2e point (capsule), 0 sinon
    pub power: f32,         // dégâts
    pub size: f32,          // rayon
    pub vector: i32,        // angle (361 = angle Sakurai)
    pub r_eff: i32,         // KBG
    pub r_fix: i32,         // FKB
    pub r_add: i32,         // BKB
    pub w_true: [f32; 3],   // joint_global_position_with_offset(node, raw, .., true)
    pub w_false: [f32; 3],  // idem avec false
    pub w2_true: [f32; 3],  // 2e point de capsule, converti avec true
    pub _pad: i32,
}

impl DiagHitbox {
    pub const fn new() -> Self {
        Self {
            node: 0, active: 0, data_ok: 0,
            raw_x: 0.0, raw_y: 0.0, raw_z: 0.0,
            raw_x2: 0.0, raw_y2: 0.0, raw_z2: 0.0,
            power: 0.0, size: 0.0,
            vector: 0, r_eff: 0, r_fix: 0, r_add: 0,
            w_true: [0.0; 3], w_false: [0.0; 3], w2_true: [0.0; 3],
            _pad: 0,
        }
    }
}

#[repr(C)]
#[derive(Copy, Clone)]
pub struct DiagFighter {
    pub pos_x: f32,
    pub pos_y: f32,
    pub facing: f32,
    pub motion_frame: f32,
    pub status: i32,
    pub hit_total_status: i32,   // HitModule::get_total_status(0) : 0 normal, 1 invincible, 2 intangible, 3 off
    pub part_size: u64,          // AttackModule::part_size
    pub n_active: i32,           // nombre d'ids actifs cette frame
    pub _pad0: i32,
    pub bone_top: [f32; 3],
    pub bone_hip: [f32; 3],
    pub bone_head: [f32; 3],
    pub _pad1: i32,
    pub hitboxes: [DiagHitbox; DIAG_HITBOX_IDS],
}

impl DiagFighter {
    pub const fn new() -> Self {
        Self {
            pos_x: 0.0, pos_y: 0.0, facing: 0.0, motion_frame: 0.0,
            status: -1, hit_total_status: -1, part_size: 0,
            n_active: 0, _pad0: 0,
            bone_top: [0.0; 3], bone_hip: [0.0; 3], bone_head: [0.0; 3],
            _pad1: 0,
            hitboxes: [DiagHitbox::new(); DIAG_HITBOX_IDS],
        }
    }
}

#[repr(C)]
pub struct RLHitboxDiag {
    /// 0x534D4844 = "SMHD". Python scanne b'\x44\x48\x4D\x53' + version.
    pub magic: u32,
    pub version: u32,
    /// Incrémente chaque frame (même offset 8 que RL_BRIDGE : le test de
    /// "vivacité" de mod_bridge.py fonctionne tel quel).
    pub frame: u32,
    pub _pad: u32,
    pub p1: DiagFighter,
    pub p2: DiagFighter,
}

pub const DIAG_MAGIC: u32 = 0x534D_4844;
pub const DIAG_VERSION: u32 = 1;

#[no_mangle]
pub static mut RL_HITBOX_DIAG: RLHitboxDiag = RLHitboxDiag {
    magic: 0, version: 0, frame: 0, _pad: 0,
    p1: DiagFighter::new(),
    p2: DiagFighter::new(),
};

pub unsafe fn init() {
    RL_HITBOX_DIAG.magic = DIAG_MAGIC;
    RL_HITBOX_DIAG.version = DIAG_VERSION;
    RL_HITBOX_DIAG.frame = 0;
}

#[inline]
unsafe fn v3(v: &Vector3f) -> [f32; 3] {
    [v.x, v.y, v.z]
}

unsafe fn bone_pos(boma: *mut BattleObjectModuleAccessor, name: &str) -> [f32; 3] {
    let mut out = Vector3f { x: 0.0, y: 0.0, z: 0.0 };
    ModelModule::joint_global_position(boma, Hash40::new(name), &mut out, true);
    v3(&out)
}

unsafe fn to_world(boma: *mut BattleObjectModuleAccessor, node: u64,
                   x: f32, y: f32, z: f32, flag: bool) -> [f32; 3] {
    let offset = Vector3f { x, y, z };
    let mut out = Vector3f { x: 0.0, y: 0.0, z: 0.0 };
    ModelModule::joint_global_position_with_offset(
        boma, Hash40::new_raw(node), &offset, &mut out, flag,
    );
    v3(&out)
}

/// Appelé depuis fighter_common_main, pour P1 (slot 0) et P2 (slot 1).
pub unsafe fn read(boma: *mut BattleObjectModuleAccessor, slot: usize) {
    let d: &mut DiagFighter = if slot == 0 {
        &mut *(&raw mut RL_HITBOX_DIAG.p1)
    } else {
        &mut *(&raw mut RL_HITBOX_DIAG.p2)
    };

    d.pos_x = PostureModule::pos_x(boma);
    d.pos_y = PostureModule::pos_y(boma);
    d.facing = PostureModule::lr(boma);
    d.motion_frame = MotionModule::frame(boma);
    d.status = StatusModule::status_kind(boma) as i32;
    d.hit_total_status = HitModule::get_total_status(boma, 0) as i32;
    d.part_size = AttackModule::part_size(boma);

    if DIAG_READ_BONES {
        d.bone_top = bone_pos(boma, "top");
        d.bone_hip = bone_pos(boma, "hip");
        d.bone_head = bone_pos(boma, "head");
    }

    let mut n_active = 0;
    for id in 0..DIAG_HITBOX_IDS {
        let h = &mut d.hitboxes[id];
        *h = DiagHitbox::new();
        if !AttackModule::is_attack(boma, id as i32, false) {
            continue;
        }
        h.active = 1;
        n_active += 1;

        let p = AttackModule::attack_data(boma, id as i32, false);
        if p.is_null() {
            continue;
        }
        let a = *p;
        h.data_ok = 1;
        h.node = a.node;
        h.raw_x = a.x;   h.raw_y = a.y;   h.raw_z = a.z;
        h.raw_x2 = a.x2; h.raw_y2 = a.y2; h.raw_z2 = a.z2;
        h.power = a.power;
        h.size = a.size;
        h.vector = a.vector;
        h.r_eff = a.r_eff;
        h.r_fix = a.r_fix;
        h.r_add = a.r_add;
        h.w_true = to_world(boma, a.node, a.x, a.y, a.z, true);
        h.w_false = to_world(boma, a.node, a.x, a.y, a.z, false);
        h.w2_true = to_world(boma, a.node, a.x2, a.y2, a.z2, true);
    }
    d.n_active = n_active;

    if slot == 0 {
        RL_HITBOX_DIAG.frame = RL_HITBOX_DIAG.frame.wrapping_add(1);
    }
}
const _: () = assert!(core::mem::size_of::<DiagHitbox>() == 104);
const _: () = assert!(core::mem::size_of::<DiagFighter>() == 912);
const _: () = assert!(core::mem::size_of::<RLHitboxDiag>() == 1840);
