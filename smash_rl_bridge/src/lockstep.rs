/// lockstep.rs — synchronisation jeu <-> Python (v18, 2026-12-21)
/// ===============================================================
/// Sans lockstep, le jeu tourne librement et Python doit suivre : à
/// 240 FPS (VSync « customisé » 400 %), il a 4,2 ms par frame, sinon des
/// frames passent sans décision. Avec lockstep, le jeu BLOQUE en tout
/// début de frame (hook de P1, avant toute lecture) tant que Python
/// n'a pas autorisé la frame suivante :
///
///   Python : écrit la manette, attend l'accusé de Ryujinx, puis
///            lockstep_release = frame + K.
///   Mod    : avance tant que frame < release ; à frame == release,
///            écrit lockstep_waiting = frame et attend.
///
/// Le jeu va donc exactement à la vitesse de Python (aussi vite que
/// possible, jamais de frame ratée) et se met en pause pendant
/// l'update PPO. Si Python ne répond plus pendant lockstep_timeout_ms,
/// le mod repasse en jeu libre (lockstep_enabled = 0) pour ne pas figer
/// Ryujinx indéfiniment.
///
/// Les champs écrits par Python sont lus en volatile : Python les
/// modifie de l'extérieur (WriteProcessMemory), le compilateur ne doit
/// pas mettre leur valeur en cache.
use core::ptr::{addr_of, addr_of_mut, read_volatile, write_volatile};

use crate::types::RL_BRIDGE;

/// Fréquence du compteur système Switch (nn::os::GetSystemTick).
const TICKS_PER_MS: u64 = 19_200;

/// Appelé en tête du hook de P1, une fois par frame, AVANT la lecture
/// des fighters et l'incrément de `frame`. À ce moment, RL_BRIDGE
/// contient la frame précédente complète (P1 et P2).
pub unsafe fn wait_if_needed() {
    let bridge = &raw mut RL_BRIDGE;
    if read_volatile(addr_of!((*bridge).lockstep_enabled)) == 0 {
        return;
    }
    let frame = (*bridge).frame;
    // release <= frame (avec gestion du débordement u32) -> attendre
    if (read_volatile(addr_of!((*bridge).lockstep_release)).wrapping_sub(frame) as i32) > 0 {
        return;
    }

    write_volatile(addr_of_mut!((*bridge).lockstep_waiting), frame);
    let timeout_ms = read_volatile(addr_of!((*bridge).lockstep_timeout_ms)).max(100) as u64;
    let start = skyline::nn::os::GetSystemTick();
    loop {
        if read_volatile(addr_of!((*bridge).lockstep_enabled)) == 0 {
            break;
        }
        if (read_volatile(addr_of!((*bridge).lockstep_release)).wrapping_sub(frame) as i32) > 0 {
            break;
        }
        if skyline::nn::os::GetSystemTick().wrapping_sub(start) > timeout_ms * TICKS_PER_MS {
            write_volatile(addr_of_mut!((*bridge).lockstep_enabled), 0);
            let n = (*bridge).lockstep_timeouts;
            write_volatile(addr_of_mut!((*bridge).lockstep_timeouts), n.wrapping_add(1));
            break;
        }
        skyline::nn::os::YieldThread();
    }
    write_volatile(addr_of_mut!((*bridge).lockstep_waiting), u32::MAX);
}
