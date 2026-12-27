#![feature(proc_macro_hygiene)]

/// smash_rl_bridge — lib.rs
/// ==========================
/// Hook smashline déclenché chaque frame pour chaque fighter.
/// Toute la donnée part de RL_BRIDGE, lue par Python en UN SEUL
/// memcpy (voir mod_bridge.py) — plus aucune lecture pymem
/// individuelle d'adresse n'est nécessaire côté Python.
///
/// NOTE : `use skyline::prelude::*` retiré — il entrait en conflit
/// avec le `println!` de std (E0659 "ambiguous"). On n'en a pas
/// besoin : `#[skyline::main]` se référence par chemin complet.
use smash::app::lua_bind::*;
use smash::lib::lua_const::*;
use smashline::*;   // expose Main, Agent, etc. (smashline 2 / HDR-Development)

mod types;
mod reader;
mod hurtbox_table;   // GÉNÉRÉ par extract_hurtboxes.py (vl.prc -> capsules)
mod hitbox_diag;   // DIAGNOSTIC TEMPORAIRE (2026-12-20) — bloc séparé "SMHD", RL_BRIDGE v11 inchangé
mod flags;         // interrupteurs runtime (sd:/smashrl/bridge_flags.txt), 2026-12-21
mod lockstep;      // synchro jeu <-> Python (v18, 2026-12-21)
mod input_diag;    // DIAGNOSTIC TEMPORAIRE (2026-12-20) — inputs pendant un replay, bloc "SMIN", RL_BRIDGE v16 inchangé

pub use types::*;

// ------------------------------------------------------------------ //
//  DIAGNOSTIC (2026-07-23) — a servi à confirmer empiriquement que la //
//  catégorie 4 (bits de poids fort du battle_object_id) correspond    //
//  aux items (kind=0x78=ITEM_KIND_LINKBOMB observé par Mehdi pendant  //
//  qu'une bombe de Link était active). Le vrai support des projectiles//
//  (reader.rs::read_projectiles()) est maintenant implémenté sur cette//
//  base — le scan diagnostic est DÉSACTIVÉ pour éviter un double scan //
//  inutile chaque frame (un pour le diagnostic, un pour la donnée de  //
//  production). Champs diag_bo_* laissés dans RLBridgeState/          //
//  mod_bridge.py (pas de bump de version pour un simple retrait —     //
//  peuvent être nettoyés plus tard si besoin) au cas où une           //
//  re-vérification serait utile (ex: nouveau type d'item à confirmer).//
// ------------------------------------------------------------------ //
// ------------------------------------------------------------------ //
//  DIAGNOSTIC (2026-07-23) — RÉACTIVÉ TEMPORAIREMENT pour tester la   //
//  catégorie des projectiles liés à un perso (ex: boule de feu de     //
//  Mario) — le scan couvre déjà TOUTES les catégories (0-15), pas     //
//  seulement 4 (items), donc réutilisable tel quel pour cette         //
//  vérification. À repasser à `false` une fois ce test terminé (le    //
//  vrai read_projectiles() de production tourne en parallèle, ce      //
//  double scan n'est utile que pour CETTE session de test).           //
// ------------------------------------------------------------------ //
// ------------------------------------------------------------------ //
//  DIAGNOSTIC (2026-07-23) — investigation terminée (voir reader.rs   //
//  pour l'état final détaillé : couverture confirmée et limites       //
//  connues des projectiles). Scan désactivé pour la production —      //
//  champs diag_bo_* laissés dans le protocole au cas où une nouvelle  //
//  investigation serait utile plus tard (repasser à true si besoin).  //
// ------------------------------------------------------------------ //
const DIAG_BATTLE_OBJECT_SCAN_ENABLED: bool = false;
const DIAG_BATTLE_OBJECT_SCAN_INTERVAL: u32 = 60;   // 1x par seconde à 60fps

// DIAGNOSTIC HITBOX (2026-12-20) — voir hitbox_diag.rs. Écrit dans un
// bloc mémoire SÉPARÉ (RL_HITBOX_DIAG, magic "SMHD"), lu par
// diag_hitbox.py. RL_BRIDGE n'est pas touché (toujours v11).
// Repasser à false (ou retirer le module) une fois l'étape 1 tranchée.
const DIAG_HITBOX_ENABLED: bool = false;  // étape 1 tranchée le 2026-12-20 -> données réelles dans FighterData (v12)

// DIAGNOSTIC INPUTS / REPLAY (2026-12-20) — voir input_diag.rs. Bloc
// SÉPARÉ RL_INPUT_DIAG (magic "SMIN"), lu par diag_replay_inputs.py.
// RL_BRIDGE n'est pas touché (toujours v16). Coût : ~25 appels
// ControlModule par fighter et par frame. Repasser à false une fois
// la question "ControlModule voit-il les inputs d'un replay ?" tranchée.
const DIAG_INPUT_ENABLED: bool = false;  // tranché le 2026-12-20 (100 % identique live/replay) -> FighterData.pad_* (v17)

unsafe extern "C" fn fighter_common_main(
    fighter: &mut smash::lua2cpp::L2CFighterCommon,
) {
    let boma = fighter.module_accessor;

    let entry_id = WorkModule::get_int(boma, *FIGHTER_INSTANCE_WORK_ID_INT_ENTRY_ID);

    match entry_id {
        0 => {
            // LOCKSTEP (v18) : bloque ici, en tout début de frame, tant
            // que Python n'a pas autorisé la suite. No-op si désactivé.
            lockstep::wait_if_needed();
            if !flags::get().all {
                // Lecture coupée : seul le compteur de frames avance (Python
                // voit le mod vivant mais aucune donnée).
                RL_BRIDGE.frame = RL_BRIDGE.frame.wrapping_add(1);
                return;
            }
            // &raw mut au lieu de &mut : évite le warning Rust 2024
            // "mutable reference to mutable static" sans changer le
            // comportement — read_fighter attend toujours &mut FighterData.
            reader::read_fighter(boma, &mut *(&raw mut RL_BRIDGE.p1));
            if DIAG_HITBOX_ENABLED {
                hitbox_diag::read(boma, 0);
            }
            if DIAG_INPUT_ENABLED {
                input_diag::read(boma, 0);
            }

            // match_active indique "un fighter est simulé" (= on est en
            // VS mode, pas dans un menu), PAS "ce fighter est vivant".
            // L'ancienne version mettait match_active=0 à chaque perte
            // de stock (transition DEAD) — bug : ça aurait déclenché une
            // fausse fin de match côté Python à chaque mort, bien avant
            // que les stocks soient épuisés. La fin de match réelle est
            // déjà détectée côté Python via death_count >= max_stocks
            // (voir smash_env.py). Ici on se contente de signaler que
            // le hook tourne — un fighter n'existe que pendant un match.
            RL_BRIDGE.match_active = 1;

            RL_BRIDGE.frame = RL_BRIDGE.frame.wrapping_add(1);
            RL_BRIDGE.stage_id = reader::read_stage_id();

            if flags::get().projectiles {
                reader::read_projectiles();
            }

            // DIAGNOSTIC — voir bloc de constantes ci-dessus. Enregistre
            // le vrai battle_object_id de P1 (slot 0, garanti exact —
            // lu directement depuis son propre boma) puis lance le scan
            // par catégorie x index (slots 2..14). Placé ici (branche
            // entry_id==0, une seule fois par frame réelle, comme
            // frame/stage_id) plutôt que dans la branche P2, pour ne
            // pas doubler le scan.
            if DIAG_BATTLE_OBJECT_SCAN_ENABLED {
                reader::diag_record_own_battle_object_id(boma, 0);
                reader::diag_scan_battle_objects(
                    RL_BRIDGE.frame,
                    DIAG_BATTLE_OBJECT_SCAN_INTERVAL,
                );
            }
        }
        1 => {
            if !flags::get().all {
                return;
            }
            reader::read_fighter(boma, &mut *(&raw mut RL_BRIDGE.p2));
            if DIAG_HITBOX_ENABLED {
                hitbox_diag::read(boma, 1);
            }
            if DIAG_INPUT_ENABLED {
                input_diag::read(boma, 1);
            }

            // Vrai battle_object_id de P2 (slot 1, garanti exact).
            if DIAG_BATTLE_OBJECT_SCAN_ENABLED {
                reader::diag_record_own_battle_object_id(boma, 1);
            }
        }
        _ => {}
    }
}

#[skyline::main(name = "smash_rl_bridge")]
pub fn main() {
    unsafe {
        RL_BRIDGE.magic    = 0x534D_5242;
        RL_BRIDGE.version  = 19;  // v19 = frame data live (6 champs en fin de FighterData :
                                  // actionable, motion_end_frame, motion_rate, cancel_frame,
                                  // hitstun_left, shieldstun_left ; 976 B, RLBridgeState 2776).
                                  // v18 = lockstep (5 u32 en fin de RLBridgeState,
                                  // voir lockstep.rs), 2026-12-21.
                                  // v17 = inputs du joueur dans FighterData (pad_*, 952 B,
                                  // RLBridgeState 2704) — conversion de replays.
                                  // v16 = hitbox des projectiles (ProjectileData 128 B, RLBridgeState 2640).
                                  // v15 = MAX_HURTBOXES 16 -> 20 (Ridley/Min Min 20,
                                  // Pac-Man buddy/Plante Piranha 18 capsules).
                                  // v14 = hurt_scale (remplace _pad_hurt) + rayons de
                                  // hurtbox multipliés par l'échelle de leur os (Bowser x0.81).
                                  // v13 = hurtbox (FighterData.hurtboxes[16] monde +
                                  // n_hurtboxes), table générée depuis vl.prc (2026-12-20).
                                  // v12 = vraies hitbox (FighterData.hitboxes[8], monde),
                                  // hit_status (HitModule, intangibilité réelle),
                                  // n_hitboxes, hip_x/hip_y (2026-12-20).
                                  // v11 = ajout de motion_frame (frame courante dans
                                  // l'animation active, MotionModule::frame, f32).
                                  // RAPPEL : ce littéral ET PROTOCOL_VERSION dans
                                  // mod_bridge.py doivent TOUJOURS être changés
                                  // ENSEMBLE, dans le même diff (bug déjà vécu une
                                  // fois sur v9/v10, voir historique).
                                  // v10 = ajout de current_move_slot (FighterData) —
                                  // décodage VÉRIFIÉ de motion_kind_hash vers un slot
                                  // de coup universel (jab/tilts/smashes/aerials/
                                  // grab/throws/specials/final), table confirmée
                                  // contre de vrais dumps motion_list.bin. Voir
                                  // character_knowledge.py (MOVE_SLOT_NAMES).
                                  // v9 = ajout de motion_kind_hash (FighterData) —
                                  // hash40 brut de l'animation/coup en cours
                                  // (MotionModule::motion_kind), première brique du
                                  // chantier "l'IA sait quel coup est actif".
                                  // v8 = ajout de kind (ProjectileData) — permet de
                                  // distinguer un vrai projectile en vol d'un objet
                                  // rattaché en permanence au perso (ex: arc de Link
                                  // toujours présent, vel=(0,0), confirmé par Mehdi
                                  // le 2026-07-23). v7 = ajout de diag_bo_kinds (RLBridgeState)
                                  // — DIAGNOSTIC TEMPORAIRE (2026-07-23, round 3) :
                                  // sv_battle_object::kind(id) par objet trouvé,
                                  // pour comparer directement aux constantes
                                  // ITEM_KIND_* plutôt que de deviner par
                                  // corrélation temporelle manuelle.
                                  // v6 = ajout de diag_bo_count/diag_bo_ids
                                  // (RLBridgeState) — champs DIAGNOSTIC
                                  // TEMPORAIRES (2026-07-23) pour découvrir
                                  // empiriquement la plage d'IDs de battle
                                  // objects utilisée par le moteur pour les
                                  // projectiles (println! confirmé non
                                  // fonctionnel pour un plugin Skyline, donc
                                  // le résultat du scan doit transiter par
                                  // RL_BRIDGE comme tout le reste). À retirer
                                  // (et redescendre en v5, ou bumper à v7 en
                                  // les retirant) une fois la plage confirmée.
                                  // v5 = ajout de is_helpless (FighterData,
                                  // remplace _pad) — détection freefall réelle,
                                  // FIGHTER_STATUS_KIND_FALL_SPECIAL confirmé
                                  // empiriquement le 2026-07-20 (status=16).
                                  // v4 = ajout de character_kind (FighterData)
                                  // v3 = death_count/prev_status remplacent
                                  // stocks — v2 avait une forme différente.
                                  // Un ancien .nro compilé en v4 doit être
                                  // rejeté par Python, pas lu silencieusement
                                  // avec le mauvais layout (bug corrigé le
                                  // 2026-07-01 : le numéro n'avait pas été
                                  // incrémenté lors du changement de struct).
        RL_BRIDGE.frame    = 0;
        RL_BRIDGE.stage_id = -1;

        flags::load();

        if DIAG_HITBOX_ENABLED {
            hitbox_diag::init();
        }
        if DIAG_INPUT_ENABLED {
            input_diag::init();
        }
    }

    // NOTE (2026-07-23) : println!() ne remonte PAS dans les logs Ryujinx
    // pour un plugin Skyline (confirmé par Mehdi) — ces appels sont
    // conservés tels quels (comportement pré-existant, harmless) mais
    // ne doivent plus être utilisés comme canal de diagnostic. Voir
    // diag_scan_battle_objects() dans reader.rs, qui écrit désormais
    // dans RL_BRIDGE plutôt que d'imprimer.
    println!("[SmashRL Bridge v3] Mod chargé — lecture complète activée.");
    println!("[SmashRL Bridge] Magic=0x534D5242 posé. Python peut se connecter.");

    smashline::Agent::new("fighter")   // "fighter" = hook global, tous persos
        .on_line(Main, fighter_common_main)
        .install();

    println!("[SmashRL Bridge] Hook smashline installé. En attente d'un match...");
}
