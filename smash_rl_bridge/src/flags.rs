/// smash_rl_bridge — flags.rs
/// ============================
/// Interrupteurs RUNTIME (2026-12-21), lus UNE fois au chargement du mod
/// dans sd:/smashrl/bridge_flags.txt (Ryujinx : %APPDATA%\Ryujinx\sdcard\
/// smashrl\bridge_flags.txt). Pas de fichier = tout activé (comportement
/// normal, entraînement inchangé).
///
/// POURQUOI : certains replays se désynchronisent ("Impossible de lire la
/// vidéo") avec Skyline + smashline + smash_rl_bridge, mais pas sans mods.
/// Si c'est notre mod, une de ses lectures a un effet de bord sur la
/// simulation (suspect n°1 : ModelModule::joint_global_position*, dont le
/// dernier bool pourrait forcer une mise à jour du squelette en plein
/// frame). Ces interrupteurs permettent de trouver le coupable sans
/// recompiler à chaque essai : on édite le fichier et on relance Ryujinx.
///
/// Format : une clé par ligne, "cle=0" ou "cle=1", '#' = commentaire.
///   all=0          coupe TOUTE lecture (le hook tourne mais ne lit rien)
///   inputs=0       ControlModule (pad_*)
///   hitboxes=0     AttackModule + os des hitbox + hip + HitModule
///   hurtboxes=0    os des hurtbox
///   projectiles=0  scan des battle objects (projectiles/items)
///   framedata=0    frame data live v19 (actionable, end/cancel frame, stun)
///   joint_update=0 passe `false` au lieu de `true` en dernier argument
///                  des joint_global_position* (sens non documenté)
/// Un champ coupé reste à zéro / valeur par défaut : layout inchangé.

pub struct Flags {
    pub all: bool,
    pub inputs: bool,
    pub hitboxes: bool,
    pub hurtboxes: bool,
    pub projectiles: bool,
    pub joint_update: bool,
    pub framedata: bool,
}

pub static mut FLAGS: Flags = Flags {
    all: true, inputs: true, hitboxes: true, hurtboxes: true,
    projectiles: true, joint_update: true, framedata: true,
};

pub const FLAGS_PATH: &str = "sd:/smashrl/bridge_flags.txt";

pub unsafe fn load() {
    let text = match std::fs::read_to_string(FLAGS_PATH) {
        Ok(t) => t,
        Err(_) => return,
    };
    let f = &mut *(&raw mut FLAGS);
    for line in text.lines() {
        let line = line.split('#').next().unwrap_or("").trim();
        let mut it = line.splitn(2, '=');
        let key = it.next().unwrap_or("").trim().to_ascii_lowercase();
        let val = match it.next().map(|v| v.trim()) {
            Some("0") | Some("false") | Some("off") => false,
            Some(_) => true,
            None => continue,
        };
        match key.as_str() {
            "all" => f.all = val,
            "inputs" => f.inputs = val,
            "hitboxes" => f.hitboxes = val,
            "hurtboxes" => f.hurtboxes = val,
            "projectiles" => f.projectiles = val,
            "joint_update" => f.joint_update = val,
            "framedata" => f.framedata = val,
            _ => {}
        }
    }
}

#[inline]
pub fn get() -> &'static Flags {
    unsafe { &*(&raw const FLAGS) }
}
