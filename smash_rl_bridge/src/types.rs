/// smash_rl_bridge — types.rs
/// ============================
/// Toute l'information du jeu est ici. Python ne fait plus AUCUNE
/// lecture individuelle d'adresse — un seul read_bytes(addr, SIZE)
/// par frame récupère tout d'un coup (P1, P2, projectiles, stage).
///
/// RÈGLE : #[repr(C)], ordre et type des champs identiques à la
/// ctypes.Structure dans mod_bridge.py. Modifier un champ ici =
/// le modifier aussi côté Python.

#[repr(C)]
pub struct FighterData {
    // Position & cinétique
    pub pos_x: f32,
    pub pos_y: f32,
    pub vel_x: f32,
    pub vel_y: f32,
    pub prev_vel_x: f32,
    pub prev_vel_y: f32,

    // Combat
    pub damage: f32,
    // *** stocks n'est PAS fourni directement par le jeu de façon
    // accessible sans un pointeur FighterManager introuvable dans ce
    // crate (voir BUILD.md section "stocks"). À la place, le mod
    // COMPTE les morts lui-même (death_count) et Python calcule
    // stocks_restants = max_stocks - death_count. Zéro dépendance à
    // une API non confirmée. ***
    pub death_count: i32,
    /// Statut de la frame précédente — sert uniquement à détecter la
    /// transition "vient de mourir" (front montant) sans compter deux
    /// fois la même mort sur plusieurs frames consécutives.
    pub prev_status: i32,
    pub status: i32,      // StatusModule::status_kind — entier réel, pas hash40
    pub facing: f32,      // +1.0 droite / -1.0 gauche

    /// ID réel du personnage contrôlé (FIGHTER_KIND_*, ex: FIGHTER_KIND_MARIO).
    /// Lu directement du moteur via utility::get_kind() — plus besoin de
    /// faire confiance à une valeur YAML qui peut devenir fausse si le
    /// joueur change de personnage sans mettre à jour la config. Python
    /// mappe cet entier vers une clé de characters.yaml.
    pub character_kind: i32,

    // Sol / air / rebord
    pub on_ground: i32,
    pub in_air: i32,
    pub on_ledge: i32,
    pub fastfalling: i32,
    pub landing: i32,
    pub can_act: i32,

    // Mobilité
    pub jumps_left: i32,
    pub air_dodge_used: i32,

    // Attaque
    pub is_attacking: i32,
    pub hitbox_active: i32,
    pub in_endlag: i32,

    // Défense
    pub shield_active: i32,
    pub shield_health: f32,
    pub invincible: i32,

    // Hitstun
    pub in_hitstun: i32,
    pub hitstun_frames: i32,

    // Ressources personnage (Cloud=Limit, Steve=wood/iron/gold, etc.)
    // Normalisées 0.0–1.0 directement dans reader.rs
    pub resource_1: f32,
    pub resource_2: f32,
    pub resource_3: f32,

    /// État "helpless"/freefall (FIGHTER_STATUS_KIND_FALL_SPECIAL, status=16,
    /// CONFIRMÉ EMPIRIQUEMENT par Mehdi le 2026-07-20 via diag_live_mod.py —
    /// reproduit avec Falcon Side-B et Up-B dans l'air). Remplace l'ancienne
    /// heuristique bouton+stick côté Python (smash_env.py) pour détecter
    /// qu'un joueur ne peut plus agir avant d'atterrir. Réutilise le champ
    /// _pad réservé — taille de struct inchangée, mais version bumpée quand
    /// même (règle stricte du projet : tout changement de sens d'un champ
    /// doit être versionné, même sans changement de taille).
    pub is_helpless: i32,

    /// AJOUTÉ (2026-08-09) : hash40 brut de l'animation/coup en cours,
    /// via MotionModule::motion_kind(boma) — ex: hash40("attack_air_f")
    /// pour un forward aerial. Objectif : savoir QUEL coup précis un
    /// joueur exécute frame par frame, pour relier ça aux connaissances
    /// déjà scrapées (traits/wiki_notes/frame_data dans characters.yaml).
    ///
    /// MIS À JOUR (2026-08-09, round 2) : décodé maintenant via
    /// current_move_slot ci-dessous — voir ce champ pour la table de
    /// correspondance VÉRIFIÉE (pas devinée, confirmée contre de vrais
    /// dumps motion_list.bin de deux personnages différents).
    ///
    /// ⚠️ TYPE DE RETOUR DE motion_kind() NON CONFIRMÉ — écrit ici avec
    /// un cast `as u64` sur la base d'un usage observé dans des mods
    /// Skyline réels (comparaisons directes `MotionModule::motion_kind(x)
    /// != smash::hash40("nom")`), mais sans documentation officielle du
    /// type exact retourné par cette fonction dans CETTE révision du
    /// crate. Si `cargo build` échoue sur cette ligne, c'est le signal
    /// qu'il faut ajuster le cast (ex: `.hash` si c'est une struct
    /// Hash40, `.0` si c'est un tuple wrapper) — même méthode que le
    /// reste de ce fichier (TODO(grep) résolus par le compilateur).
    pub motion_kind_hash: u64,

    /// AJOUTÉ (2026-08-09, round 2) : décodage de motion_kind_hash vers
    /// un slot de coup UNIVERSEL (index dans MOVE_SLOT_NAMES, voir
    /// reader.rs) — ex: 8 = forward_aerial. -1 = pas de correspondance
    /// connue (coup non-standard, transition, ou variante spécifique à
    /// un perso pas encore couverte).
    ///
    /// TABLE VÉRIFIÉE (pas devinée) : noms de motion confirmés en
    /// comparant les VRAIS motion_list.bin de Mario ET Falcon
    /// (WuBoytH/SSBU-Dumped-Motion-Lists, dépôt communautaire qui
    /// contient les motion_list.bin dumpés et décodés du jeu complet).
    /// Jab/tilts/smashes/aerials/grab/throws confirmés IDENTIQUES entre
    /// les deux personnages testés. Specials (special_s/special_lw) et
    /// Smash Final (final) confirmés NON universels — Mario par exemple
    /// n'a pas de "special_lw" direct (F.L.U.D.D. utilise
    /// "special_lw_start"/"special_lw_hold" à la place). Cette table
    /// couvre donc bien les coups normaux pour TOUS les persos, mais
    /// PAS garantie à 100% pour every special/Smash Final — limitation
    /// connue et documentée, pas un bug caché.
    pub current_move_slot: i32,

    /// AJOUTÉ (2026-08-13, round 4) : frame courante DANS l'animation
    /// active, via MotionModule::frame(boma) — TYPE DE RETOUR CONFIRMÉ
    /// (f32) par la doc officielle ultimate-research.github.io, pas une
    /// supposition cette fois. Combiné à current_move_slot + les champs
    /// numériques de frame_data (startup/activeframes/totalframes,
    /// characters.yaml), permet de savoir en temps réel si un coup est
    /// en startup / actif / en lag de récupération — le "vrai" usage de
    /// frame_data, pas juste les traits binaires (phase 3.C). Voir
    /// character_knowledge.py (move_timing_features()).
    pub motion_frame: f32,

    // ---------------------------------------------------------------- //
    //  AJOUTÉ v12 (2026-12-20) — VRAIES hitbox et vraie intangibilité  //
    // ---------------------------------------------------------------- //
    // Validé en jeu par Mehdi (diag_hitbox.py, 2026-12-20) :
    //   - AttackData.x/y/z sont des offsets LOCAUX à l'os `node` ;
    //     joint_global_position_with_offset les convertit en monde (le
    //     bool final ne change rien, true/false identiques).
    //   - valeurs identiques au dump WuBoytH/SSBU-Dumped-Scripts (jab 1
    //     de Mario : top, 2.2 %, 361, KBG 30, BKB 20, r 1.2).
    //   - pas de frame de retard (hitbox visible dès sa 1re frame).
    //   - os "hip" lisible sans crash (Mario + adversaire testés).
    //   - HitModule::get_total_status = 2 pendant ESCAPE/ESCAPE_F/ESCAPE_B.
    // Les anciens champs hitbox_active / invincible (heuristiques par
    // statut) sont CONSERVÉS tels quels : le reward s'en sert.

    /// HitModule::get_total_status(boma, 0) : 0 normal, 1 invincible,
    /// 2 intangible (HIT_STATUS_XLU), 3 off. -1 = jamais lu.
    pub hit_status: i32,
    /// Nombre d'ids de hitbox actifs cette frame (0..=MAX_HITBOXES).
    pub n_hitboxes: i32,
    /// Position monde de l'os "hip" — centre du corps, sert de cible
    /// pour mesurer la distance hitbox adverse -> ce perso (Python).
    pub hip_x: f32,
    pub hip_y: f32,
    /// hitboxes[id] = hitbox d'id `id` (0..7, comme le Training Modpack).
    pub hitboxes: [HitboxData; MAX_HITBOXES],

    // ---------------------------------------------------------------- //
    //  AJOUTÉ v13 (2026-12-20) — hurtbox (forme du corps)              //
    // ---------------------------------------------------------------- //
    // Formes STATIQUES lues dans fighter/<perso>/param/vl.prc (hit_data),
    // compilées dans hurtbox_table.rs par extract_hurtboxes.py, placées
    // chaque frame sur les os (coordonnées monde). Perso absent de la
    // table -> n_hurtboxes = 0 (Python retombe sur l'os "hip").
    pub n_hurtboxes: i32,
    /// v14 (2026-12-20) : échelle MONDE des os porteurs des hurtbox (moyenne),
    /// mesurée en 3D par le mod. Mario = 1.0, Bowser ~0.81 (diag Mehdi :
    /// les offsets de vl.prc ressortent x0.81 en monde). Les rayons de
    /// hurtboxes[] sont DÉJÀ multipliés par l'échelle de leur os.
    /// Remplace _pad_hurt (même taille ; version bumpée, règle du projet).
    pub hurt_scale: f32,
    pub hurtboxes: [HurtboxData; MAX_HURTBOXES],   // 20 slots depuis v15

    // ---------------------------------------------------------------- //
    //  AJOUTÉ v17 (2026-12-20) — inputs du joueur (ControlModule)      //
    // ---------------------------------------------------------------- //
    // Sert à convertir un REPLAY Ultimate en données d'imitation : à la
    // relecture, ControlModule renvoie exactement les inputs enregistrés
    // (VALIDÉ en jeu par Mehdi via input_diag.rs / diag_replay_inputs.py :
    // live vs replay du même match, 10 585 frames, positions identiques,
    // boutons/stick/command flags identiques à 100 % pour P1 ET le CPU).
    /// bit b = ControlModule::check_button_on(b), b = CONTROL_PAD_BUTTON_*
    /// 0..0x11 (ATTACK=0, SPECIAL=1, JUMP=2, GUARD=3, CATCH=9, JUMP_MINI=0xA,
    /// FLICK_JUMP=0xC = réglage "saut au stick" activé, PAS un appui).
    pub pad_buttons: u32,
    /// Bits de pad_buttons qui viennent de s'allumer (absents à la frame
    /// précédente de CE fighter) — calculé par le mod, pas lu du jeu.
    pub pad_pressed: u32,
    pub pad_stick_x: f32,   // ControlModule::get_stick_x, [-1, 1]
    pub pad_stick_y: f32,
    pub pad_sub_x: f32,     // stick C (get_sub_stick_x/y)
    pub pad_sub_y: f32,
    /// ControlModule::get_command_flag_cat(1) brut (catégorie 2 du jeu :
    /// dash, saisies, esquives...). Gardé pour analyse, non utilisé encore.
    pub pad_cmd_cat1: i32,
    pub _pad_input: i32,

    // ---------------------------------------------------------------- //
    //  AJOUTÉ v19 (2026-12-21) — frame data LIVE du coup en cours      //
    // ---------------------------------------------------------------- //
    // L'équivalent de la frame data qu'un joueur connaît : quand ce perso
    // pourra-t-il agir, et combien de stun lui reste-t-il. Python en tire
    // "frames avant d'agir", l'avantage de frames live et l'avantage sur
    // bouclier du coup en cours (smash_env.py, _frame_data_features()).
    // API vérifiées dans skyline-smash@258a566 (cpp.rs / lua_const.rs).
    /// 1 si le perso peut agir MAINTENANT. Même test que le Training Modpack
    /// (src/training/combo.rs, is_actionable, sert à son affichage "Frame
    /// Advantage") : une des transitions esquive aérienne / aérien /
    /// bouclier / esquive / relevé est autorisée, OU CancelModule::
    /// is_enable_cancel. Contrairement à can_act (heuristique par statut,
    /// =1 pendant ses propres coups), ceci passe à 0 pendant le lag d'un coup.
    pub actionable: i32,
    /// MotionModule::end_frame : dernière frame de l'animation en cours.
    pub motion_end_frame: f32,
    /// MotionModule::rate : vitesse de l'animation (FT_MOTION_RATE inclus).
    pub motion_rate: f32,
    /// FighterMotionModuleImpl::get_cancel_frame(motion_kind, true) :
    /// frame d'animation où le coup devient annulable (FAF - 1 en général).
    /// 0 si l'animation n'en a pas.
    pub cancel_frame: f32,
    /// WorkModule float FIGHTER_INSTANCE_WORK_ID_FLOAT_DAMAGE_REACTION_FRAME :
    /// hitstun RESTANT (sens à confirmer en jeu, diag_frame_data.py).
    pub hitstun_left: f32,
    /// Pendant FIGHTER_STATUS_KIND_GUARD_DAMAGE uniquement : WorkModule int
    /// FIGHTER_STATUS_GUARD_DAMAGE_WORK_INT_STIFF_FRAME (shieldstun ; restant
    /// ou total, à confirmer en jeu). 0 hors shieldstun.
    pub shieldstun_left: f32,
}

pub const MAX_HITBOXES: usize = 8;
pub const MAX_HURTBOXES: usize = 20;   // v15 : 16 -> 20 (Ridley et Min Min en ont 20)

/// Une hurtbox en coordonnées MONDE : capsule (x1,y1)-(x2,y2), rayon size.
#[repr(C)]
#[derive(Copy, Clone)]
pub struct HurtboxData {
    pub x1: f32, pub y1: f32,
    pub x2: f32, pub y2: f32,
    pub size: f32,
}

impl HurtboxData {
    pub const fn new() -> Self {
        Self { x1: 0.0, y1: 0.0, x2: 0.0, y2: 0.0, size: 0.0 }
    }
}

/// Une hitbox active, déjà en coordonnées MONDE (voir reader.rs).
/// Capsule de (x1,y1) à (x2,y2) ; hitbox simple -> (x2,y2) = (x1,y1).
#[repr(C)]
#[derive(Copy, Clone)]
pub struct HitboxData {
    pub active: i32,
    pub x1: f32, pub y1: f32,
    pub x2: f32, pub y2: f32,
    pub size: f32,     // rayon
    pub power: f32,    // dégâts
    pub angle: i32,    // AttackData.vector (361 = Sakurai, >361 = autolink)
    pub kbg: i32,      // r_eff
    pub fkb: i32,      // r_fix
    pub bkb: i32,      // r_add
}

impl HitboxData {
    pub const fn new() -> Self {
        Self { active: 0, x1: 0.0, y1: 0.0, x2: 0.0, y2: 0.0, size: 0.0, power: 0.0,
               angle: 0, kbg: 0, fkb: 0, bkb: 0 }
    }
}

impl FighterData {
    pub const fn new() -> Self {
        Self {
            pos_x: 0.0, pos_y: 0.0, vel_x: 0.0, vel_y: 0.0,
            prev_vel_x: 0.0, prev_vel_y: 0.0,
            damage: 0.0, death_count: 0, prev_status: 0, status: 0, facing: 1.0,
            character_kind: -1,
            on_ground: 1, in_air: 0, on_ledge: 0,
            fastfalling: 0, landing: 0, can_act: 1,
            jumps_left: 2, air_dodge_used: 0,
            is_attacking: 0, hitbox_active: 0, in_endlag: 0,
            shield_active: 0, shield_health: 50.0, invincible: 0,
            in_hitstun: 0, hitstun_frames: 0,
            resource_1: 0.0, resource_2: 0.0, resource_3: 0.0,
            is_helpless: 0,
            motion_kind_hash: 0,
            current_move_slot: -1,
            motion_frame: 0.0,
            hit_status: -1,
            n_hitboxes: 0,
            hip_x: 0.0, hip_y: 0.0,
            hitboxes: [HitboxData::new(); MAX_HITBOXES],
            n_hurtboxes: 0,
            hurt_scale: 1.0,
            hurtboxes: [HurtboxData::new(); MAX_HURTBOXES],
            pad_buttons: 0, pad_pressed: 0,
            pad_stick_x: 0.0, pad_stick_y: 0.0, pad_sub_x: 0.0, pad_sub_y: 0.0,
            pad_cmd_cat1: 0, _pad_input: 0,
            actionable: 1, motion_end_frame: 0.0, motion_rate: 1.0,
            cancel_frame: 0.0, hitstun_left: 0.0, shieldstun_left: 0.0,
        }
    }
}

#[repr(C)]
pub struct ProjectileData {
    pub active: i32,
    pub owner:  i32,   // 0=P1, 1=P2, -1=neutre (NON RÉSOLU, voir reader.rs — reste à -1 pour l'instant)
    pub pos_x:  f32,
    pub pos_y:  f32,
    pub vel_x:  f32,
    pub vel_y:  f32,
    pub category: i32, // 0=arme de perso (WEAPON), 1=item ramassable (ITEM) — confirmé empiriquement le 2026-07-23
    pub lifetime: i32,
    /// AJOUTÉ (2026-07-23, round 4) : sv_battle_object::kind(id) brut —
    /// WEAPON_KIND_* si category=0, ITEM_KIND_* si category=1
    /// (lua_const.rs). Sert à distinguer un VRAI projectile en vol d'un
    /// objet rattaché en permanence au personnage (ex: WEAPON_KIND_LINK_BOW
    /// = 0x1E, l'arc lui-même, toujours présent que Link tire ou non —
    /// observé par Mehdi : vel toujours (0,0) même quand la position
    /// suit le perso, contrairement à un vrai projectile en vol dont la
    /// vitesse propre est non nulle). -1 = jamais lu.
    pub kind: i32,
    // ---- AJOUTÉ v16 (2026-12-20) : hitbox du projectile ---------------- //
    // Lues comme pour un fighter (AttackModule sur le boma du projectile),
    // converties en coordonnées MONDE. 0 si PROJECTILE_HITBOXES_ENABLED=false
    // (reader.rs) ou si le projectile n'a pas de hitbox active.
    pub n_hitboxes: i32,
    pub hitboxes: [HitboxData; MAX_PROJECTILE_HITBOXES],
}

impl ProjectileData {
    pub const fn new() -> Self {
        Self { active: 0, owner: -1, pos_x: 0.0, pos_y: 0.0,
               vel_x: 0.0, vel_y: 0.0, category: 0, lifetime: 0, kind: -1,
               n_hitboxes: 0, hitboxes: [HitboxData::new(); MAX_PROJECTILE_HITBOXES] }
    }
}

pub const MAX_PROJECTILES: usize = 5;
/// v16 : hitbox lues par projectile (une boule de feu en a 1, une bombe 1-2).
pub const MAX_PROJECTILE_HITBOXES: usize = 2;

/// DIAGNOSTIC TEMPORAIRE (2026-07-23) — nombre max d'IDs de battle
/// objects actifs remontés par diag_scan_battle_objects() (reader.rs).
/// println! ne remonte PAS dans les logs Ryujinx pour un plugin
/// Skyline (rappelé par Mehdi — canal déjà confirmé non fonctionnel
/// pour ce genre de sortie) : seul le canal RL_BRIDGE, déjà lu par
/// Python chaque frame, est un moyen confirmé de faire remonter une
/// donnée du mod. Ces champs sont volontairement séparés de la
/// donnée "de production" (p1/p2/projectiles) — à retirer une fois la
/// vraie plage d'IDs de projectiles confirmée en jeu et le vrai
/// support projectiles implémenté (voir backlog).
pub const DIAG_BO_MAX: usize = 16;

#[repr(C)]
pub struct RLBridgeState {
    /// 0x534D5242 = "SMRB". Python scanne b'\x42\x52\x4D\x53'.
    pub magic: u32,
    /// Incrémente à chaque changement de forme de RLBridgeState OU
    /// FighterData OU ProjectileData (ordre, type, ou nombre de champs).
    /// RÈGLE STRICTE : à chaque fois qu'un champ est ajouté/retiré/
    /// réordonné dans CE fichier, incrémenter ici ET dans
    /// mod_bridge.py (PROTOCOL_VERSION). Sinon un ancien .nro compilé
    /// avant le changement peut passer la vérification de version
    /// tout en ayant une forme différente — Python lit alors les
    /// mauvais octets aux mauvais endroits, produisant des valeurs
    /// aberrantes (positions à -10^13, compteurs négatifs absurdes)
    /// SANS aucune erreur explicite. Incident réel : v2 est resté à 2
    /// après l'ajout de death_count/prev_status (remplaçant stocks),
    /// causant exactement ce symptôme — corrigé en passant à v3.
    pub version: u32,
    /// Incrémente chaque frame — Python détecte un gel si figé.
    pub frame: u32,
    /// 1 si un match VS est en cours (pas dans les menus / résultats).
    pub match_active: i32,
    /// ID de stage interne (utility::get_stage_id côté Rust).
    /// Python le mappe vers son tableau de blastzones connu.
    pub stage_id: i32,

    pub p1: FighterData,
    pub p2: FighterData,

    pub projectile_count: i32,
    pub projectiles: [ProjectileData; MAX_PROJECTILES],

    // --- DIAGNOSTIC TEMPORAIRE (voir DIAG_BO_MAX ci-dessus) ---
    /// Nombre de battle objects actifs trouvés lors du dernier scan
    /// (peut dépasser DIAG_BO_MAX — dans ce cas seuls les DIAG_BO_MAX
    /// premiers IDs sont gardés dans diag_bo_ids, mais ce compteur
    /// reste le VRAI total pour information).
    pub diag_bo_count: i32,
    /// IDs bruts des battle objects actifs (voir sv_battle_object::is_active
    /// dans reader.rs). -1 = slot inutilisé.
    pub diag_bo_ids: [i32; DIAG_BO_MAX],
    /// AJOUTÉ (2026-07-23, round 3) : sv_battle_object::kind(id) pour
    /// chaque ID de diag_bo_ids (même index) — permet de comparer
    /// DIRECTEMENT au tableau ITEM_KIND_* (lua_const.rs) plutôt que de
    /// deviner par corrélation temporelle manuelle (apparition/
    /// disparition d'un item pendant un test). -1 = slot inutilisé ou
    /// pas de kind applicable (ex: fighters).
    pub diag_bo_kinds: [i32; DIAG_BO_MAX],

    // --- LOCKSTEP (v18, 2026-12-21) — voir lockstep.rs ---
    // Champs ÉCRITS PAR PYTHON (WriteProcessMemory) : lockstep_enabled,
    // lockstep_release, lockstep_timeout_ms. Écrits par le mod :
    // lockstep_waiting, lockstep_timeouts.
    /// 1 = le jeu attend Python (bloque en début de frame tant que
    /// frame >= lockstep_release). 0 = jeu libre (comportement v17).
    pub lockstep_enabled: u32,
    /// Le jeu peut avancer tant que frame < lockstep_release.
    pub lockstep_release: u32,
    /// Valeur de `frame` à laquelle le jeu est actuellement bloqué
    /// (u32::MAX = pas bloqué). Quand waiting == frame, p1/p2 sont
    /// complets pour cette frame.
    pub lockstep_waiting: u32,
    /// Attente max avant de repasser en jeu libre (Python mort/planté).
    pub lockstep_timeout_ms: u32,
    /// Nombre de timeouts depuis le lancement (diagnostic).
    pub lockstep_timeouts: u32,
}

impl RLBridgeState {
    pub const fn new() -> Self {
        Self {
            magic: 0, version: 0, frame: 0, match_active: 0, stage_id: -1,
            p1: FighterData::new(),
            p2: FighterData::new(),
            projectile_count: 0,
            projectiles: [
                ProjectileData::new(), ProjectileData::new(), ProjectileData::new(),
                ProjectileData::new(), ProjectileData::new(),
            ],
            diag_bo_count: 0,
            diag_bo_ids: [-1; DIAG_BO_MAX],
            diag_bo_kinds: [-1; DIAG_BO_MAX],
            lockstep_enabled: 0,
            lockstep_release: 0,
            lockstep_waiting: u32::MAX,
            lockstep_timeout_ms: 60_000,
            lockstep_timeouts: 0,
        }
    }
}

#[no_mangle]
pub static mut RL_BRIDGE: RLBridgeState = RLBridgeState::new();

// Garde-fou de layout (v13, 2026-12-20) : tailles identiques à
// ctypes.sizeof() côté mod_bridge.py (_HitboxData=44, _HurtboxData=20,
// _FighterData=920, RLBridgeData=2184). Si l'un de ces asserts casse la compilation, un
// champ a bougé : mettre à jour mod_bridge.py ET bumper PROTOCOL_VERSION.
const _: () = assert!(core::mem::size_of::<HitboxData>() == 44);
const _: () = assert!(core::mem::size_of::<HurtboxData>() == 20);
const _: () = assert!(core::mem::size_of::<FighterData>() == 976);     // v19 (952 + 24 frame data)
const _: () = assert!(core::mem::size_of::<ProjectileData>() == 128);   // v16 (36 + 4 + 2x44)
const _: () = assert!(core::mem::size_of::<RLBridgeState>() == 2776);  // v19 (v18 2728 + 2x24 frame data)
