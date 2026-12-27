// GÉNÉRÉ par extract_hurtboxes.py — NE PAS MODIFIER À LA MAIN.
// Source : fighter/<perso>/param/vl.prc (liste hit_data).
// Offsets LOCAUX à l'os ; le mod les convertit en monde chaque frame
// (ModelModule::joint_global_position_with_offset, validé en jeu).
use smash::lib::lua_const::*;

pub struct HurtDef { pub node: u64, pub o1: [f32; 3], pub o2: [f32; 3], pub size: f32 }

static BAYONETTA: [HurtDef; 11] = [
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 1.8 }, // head
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 2.2 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 2.2 }, // bust
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.2 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.2 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.3, 0.0], o2: [3.0, 0.3, 0.0], size: 1.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.3, 0.0], o2: [3.0, 0.3, 0.0], size: 1.6 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.9, 0.0, 0.0], size: 1.6 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.9, 0.0, 0.0], size: 1.6 }, // kneel
];

static BRAVE: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [-0.25, 0.0, 0.0], o2: [-0.25, 0.0, 0.0], size: 2.0 }, // hip
    HurtDef { node: 0x051A36341B, o1: [0.6, 0.1, 0.0], o2: [2.35, 0.1, 0.0], size: 2.0 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [1.1, 0.1, 0.0], o2: [0.6, 0.1, 0.0], size: 1.55 }, // head
    HurtDef { node: 0x048A1F731C, o1: [0.2, 0.0, 0.1], o2: [3.5, 0.0, 0.0], size: 1.3 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.2, 0.0, -0.1], o2: [3.5, 0.0, 0.0], size: 1.3 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.5, 0.0, 0.0], o2: [3.8, 0.0, 0.0], size: 1.25 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.5, 0.0, 0.0], o2: [3.8, 0.0, 0.0], size: 1.25 }, // kneel
    HurtDef { node: 0x090FA00879, o1: [-0.2, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 0.95 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [-0.2, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 0.95 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.2, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 0.95 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.2, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 0.95 }, // arml
];

static BUDDY: [HurtDef; 18] = [
    HurtDef { node: 0x051A36341B, o1: [-0.2, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 3.2 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.6, 1.0, 0.0], o2: [0.6, 1.0, 0.0], size: 3.0 }, // head
    HurtDef { node: 0x04A7F3F69C, o1: [0.4, 3.2, 0.0], o2: [0.4, 4.2, 0.0], size: 1.8 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.6 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.6 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.6 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.6 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.4, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.4, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.6 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 1.8 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 1.8 }, // kneel
    HurtDef { node: 0x054F934137, o1: [0.0, -3.6, 3.2], o2: [0.0, 0.6, 4.2], size: 3.6 }, // 0x054F934137
    HurtDef { node: 0x054C695E3A, o1: [0.0, -1.0, 0.0], o2: [0.8, -1.0, 0.0], size: 2.2 }, // 0x054C695E3A
    HurtDef { node: 0x08855F4B16, o1: [-1.2, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 2.2 }, // 0x08855F4B16
    HurtDef { node: 0x08C1A65F14, o1: [-0.8, -1.0, 0.0], o2: [1.8, -1.0, 0.0], size: 1.6 }, // 0x08C1A65F14
    HurtDef { node: 0x0815E760CB, o1: [-0.8, -1.0, 0.0], o2: [1.8, -1.0, 0.0], size: 1.6 }, // 0x0815E760CB
    HurtDef { node: 0x07CE8C0075, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 1.6 }, // 0x07CE8C0075
    HurtDef { node: 0x0734833D16, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 1.6 }, // 0x0734833D16
];

static CAPTAIN: [HurtDef; 11] = [
    HurtDef { node: 0x04A7F3F69C, o1: [1.2, 0.0, 0.0], o2: [1.2, 0.5, 0.0], size: 1.7 }, // head
    HurtDef { node: 0x04B12BD53F, o1: [0.7, 0.0, 0.0], o2: [1.5, 0.1, 0.0], size: 3.1 }, // bust
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.2, 0.0], o2: [4.6, -0.2, 0.4], size: 1.6 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.2, 0.0], o2: [4.6, -0.2, -0.4], size: 1.6 }, // kneel
    HurtDef { node: 0x035DBFE258, o1: [0.0, 1.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.4 }, // hip
    HurtDef { node: 0x090FA00879, o1: [-0.2, 0.0, 0.0], o2: [2.3, 0.0, -0.2], size: 1.5 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.2, 0.0, 0.0], o2: [2.3, 0.0, 0.2], size: 1.5 }, // shoulderl
    HurtDef { node: 0x048A1F731C, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.1, 0.4], size: 1.9 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.1, -0.4], size: 1.9 }, // legl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.5, 0.1, -0.2], size: 1.4 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.5, 0.1, 0.2], size: 1.4 }, // arml
];

static CHROM: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 1.8 }, // hip
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 2.2 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.0, 0.0], o2: [0.7, 0.0, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 1.5 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 1.5 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.9, 0.0, 0.0], size: 1.15 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.15 }, // arml
];

static CLOUD: [HurtDef; 11] = [
    HurtDef { node: 0x04B12BD53F, o1: [-0.4, 0.2, 0.0], o2: [0.8, -0.1, 0.0], size: 2.1 }, // bust
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, 0.0], o2: [0.4, 0.0, 0.0], size: 1.9 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [0.7, 0.2, 0.0], o2: [0.9, 0.2, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.2, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 1.0 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [-0.2, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 1.0 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.2, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 1.0 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.2, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 1.0 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.5, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.5, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.6, -0.2, 0.0], size: 1.5 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.6, -0.2, 0.0], size: 1.5 }, // kneel
];

static DAISY: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [-0.4, 0.0, -0.6], o2: [-0.4, 0.0, 0.6], size: 2.0 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.0, 0.0], o2: [0.8, 0.0, 0.0], size: 1.7 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [0.9, -0.2, 0.0], o2: [1.7, -0.2, 0.0], size: 1.8 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 0.9 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 0.9 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.4, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.4, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.6 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.2, 0.0, 0.0], o2: [3.7, -0.6, 0.0], size: 1.6 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.2, 0.0, 0.0], o2: [3.7, -0.6, 0.0], size: 1.6 }, // kneel
];

static DEDEDE: [HurtDef; 9] = [
    HurtDef { node: 0x0505C6B25A, o1: [1.8, -3.2, 0.0], o2: [1.8, 1.2, 0.0], size: 1.8 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [1.8, -3.2, 0.0], o2: [1.8, 1.2, 0.0], size: 1.8 }, // footl
    HurtDef { node: 0x051A36341B, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 6.5 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [3.0, 0.1, 0.0], o2: [2.3, 0.1, 0.0], size: 4.7 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 2.2 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 2.2 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.2, -0.4, 0.0], o2: [3.0, -0.4, 0.0], size: 2.5 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.2, -0.4, 0.0], o2: [3.0, -0.4, 0.0], size: 2.5 }, // arml
    HurtDef { node: 0x0CAE9B5938, o1: [3.4, 2.2, 0.0], o2: [3.0, 2.2, 0.0], size: 8.5 }, // 0x0CAE9B5938
];

static DEMON: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.2 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [0.6, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 1.5 }, // head
    HurtDef { node: 0x04B12BD53F, o1: [0.5, 0.5, 0.0], o2: [1.4, 0.5, 0.0], size: 2.8 }, // bust
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.4 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [4.1, 0.0, 0.0], size: 1.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [4.1, 0.0, 0.0], size: 1.6 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.4 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.4 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.3, 0.0, 0.0], size: 1.2 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.3, 0.0, 0.0], size: 1.2 }, // arml
];

static DIDDY: [HurtDef; 13] = [
    HurtDef { node: 0x051A36341B, o1: [1.2, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.8 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [1.7, 1.2, 0.0], o2: [1.2, 1.2, 0.0], size: 2.8 }, // head
    HurtDef { node: 0x059EC55C97, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 1.2], size: 1.8 }, // 0x059EC55C97
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.6 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.6 }, // kneel
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.6 }, // legl
    HurtDef { node: 0x07ED6CADBD, o1: [0.5, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 0.9 }, // 0x07ED6CADBD
    HurtDef { node: 0x077465FC07, o1: [0.1, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 0.9 }, // 0x077465FC07
];

static DOLLY: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 1.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.2 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [0.6, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 1.5 }, // head
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.5, 0.0], o2: [0.7, 0.5, 0.0], size: 2.8 }, // bust
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.2, 0.0], o2: [4.6, -0.2, 0.4], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.2, 0.0], o2: [4.6, -0.2, -0.4], size: 1.4 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.1, 0.4], size: 1.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.1, -0.4], size: 1.6 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, -0.2], size: 1.4 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.2], size: 1.4 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.5, 0.1, -0.2], size: 1.3 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.5, 0.1, 0.2], size: 1.3 }, // arml
];

static DONKEY: [HurtDef; 14] = [
    HurtDef { node: 0x035DBFE258, o1: [1.2, 0.0, 0.5], o2: [1.2, 0.0, -0.5], size: 4.1 }, // hip
    HurtDef { node: 0x051BA4B748, o1: [0.5, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 2.5 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.5, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 2.5 }, // kneel
    HurtDef { node: 0x04A7F3F69C, o1: [0.0, 0.8, 0.0], o2: [3.0, 1.5, 0.0], size: 3.9 }, // head
    HurtDef { node: 0x04B12BD53F, o1: [0.9, 0.0, -1.5], o2: [0.9, 0.0, 1.5], size: 5.1 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [-1.3, 4.5, 0.0], o2: [-1.3, 4.5, 0.0], size: 3.5 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, -0.5], o2: [5.0, 0.0, 0.0], size: 2.7 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.5], o2: [5.0, 0.0, 0.0], size: 2.7 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [1.0, 0.0, 0.0], o2: [6.3, 0.0, 0.0], size: 3.0 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [1.0, 0.0, 0.0], o2: [6.3, 0.0, 0.0], size: 3.0 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, -0.8], o2: [3.5, 0.0, -0.6], size: 2.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.8], o2: [3.5, 0.0, 0.6], size: 2.4 }, // legl
    HurtDef { node: 0x051A36341B, o1: [3.0, 5.0, 0.0], o2: [4.0, 5.0, 0.0], size: 5.3 }, // waist
    HurtDef { node: 0x051A36341B, o1: [3.0, 5.0, 0.0], o2: [5.0, 7.0, 0.0], size: 6.0 }, // waist
];

static DUCKHUNT: [HurtDef; 9] = [
    HurtDef { node: 0x04B12BD53F, o1: [1.1, 0.7, 0.0], o2: [-0.1, 0.7, 0.0], size: 2.5 }, // bust
    HurtDef { node: 0x035DBFE258, o1: [0.5, 0.8, 0.0], o2: [0.2, 0.6, 0.0], size: 2.5 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [1.0, 1.5, 0.0], o2: [2.0, 1.7, 0.0], size: 2.8 }, // head
    HurtDef { node: 0x0869E69C8C, o1: [1.2, -0.3, 0.0], o2: [0.4, 0.0, 0.0], size: 1.3 }, // 0x0869E69C8C
    HurtDef { node: 0x0729316D2F, o1: [-0.8, 0.5, 0.0], o2: [1.2, 0.5, 0.0], size: 1.9 }, // 0x0729316D2F
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // arml
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 1.4 }, // kneel
];

static EDGE: [HurtDef; 11] = [
    HurtDef { node: 0x04B12BD53F, o1: [-0.7, 0.0, 0.0], o2: [1.3, 0.0, 0.0], size: 2.0 }, // bust
    HurtDef { node: 0x035DBFE258, o1: [0.15, 0.0, 0.0], o2: [0.15, 0.0, 0.0], size: 2.0 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [0.3, 0.0, 0.0], o2: [0.6, 0.0, 0.0], size: 1.45 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.1, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 1.1 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.1, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 1.1 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.2, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.1 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.2, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.1 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.4, -0.1, 0.0], o2: [4.6, -0.1, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.4, -0.1, 0.0], o2: [4.6, -0.1, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.4, 0.2, 0.0], o2: [4.2, 0.2, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.4, 0.2, 0.0], o2: [4.2, 0.2, 0.0], size: 1.4 }, // kneel
];

static EFLAME: [HurtDef; 10] = [
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 2.0 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.0, 0.0], o2: [0.5, 0.0, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.8 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.8 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.2 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.2 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [1.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.2 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [1.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.2 }, // kneel
];

static ELIGHT: [HurtDef; 10] = [
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 2.0 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.0, 0.0], o2: [0.5, 0.0, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.8 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.8 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.2 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.2 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [1.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.2 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [1.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.2 }, // kneel
];

static FALCO: [HurtDef; 13] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.0 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.5, 0.0, 0.0], o2: [0.5, 0.0, 0.0], size: 2.4 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [1.3, 0.0, 0.0], o2: [1.8, -0.5, 0.0], size: 2.0 }, // head
    HurtDef { node: 0x059EC55C97, o1: [1.0, -0.5, 0.0], o2: [1.4, 0.0, 0.0], size: 1.4 }, // 0x059EC55C97
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.4 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.4 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.7, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.7, 0.0, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [3.3, 0.0, 0.0], size: 1.2 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [3.3, 0.0, 0.0], size: 1.2 }, // kneel
    HurtDef { node: 0x050F73A4F0, o1: [1.0, -0.5, 0.0], o2: [-2.0, -0.5, 0.0], size: 1.0 }, // tail2
];

static FOX: [HurtDef; 13] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.2, -0.7], o2: [0.0, 0.2, 0.7], size: 2.0 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.5, 0.0, 0.7], o2: [0.5, 0.0, -0.7], size: 2.4 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [1.0, -0.1, 0.0], o2: [1.6, -0.1, 0.0], size: 2.5 }, // head
    HurtDef { node: 0x04A7F3F69C, o1: [0.0, 2.0, 0.0], o2: [0.0, 2.0, 0.0], size: 1.0 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [3.1, 0.0, 0.0], size: 1.5 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [3.1, 0.0, 0.0], size: 1.5 }, // kneel
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.3, 0.0], o2: [2.3, 0.3, 0.0], size: 1.2 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.3, 0.0], o2: [2.3, 0.3, 0.0], size: 1.2 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 1.5 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 1.5 }, // legl
    HurtDef { node: 0x050F73A4F0, o1: [0.8, 0.0, 0.0], o2: [-0.8, 0.0, 0.0], size: 1.6 }, // tail2
];

static GAMEWATCH: [HurtDef; 15] = [
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.5, 0.0], size: 1.9 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [1.9, 0.0, 0.0], o2: [1.9, 0.0, 0.0], size: 3.0 }, // head
    HurtDef { node: 0x04A7F3F69C, o1: [2.4, 2.9, 0.0], o2: [2.4, 3.3, 0.0], size: 1.1 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 0.8 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 0.8 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 0.8 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 0.8 }, // arml
    HurtDef { node: 0x051129036E, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.5 }, // handr
    HurtDef { node: 0x05EB263E0D, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.5 }, // handl
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 0.8 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 0.8 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 0.8 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 0.8 }, // kneel
    HurtDef { node: 0x0505C6B25A, o1: [0.4, -1.7, 0.0], o2: [0.4, -0.3, 0.0], size: 1.2 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.4, -1.7, 0.0], o2: [0.4, -0.3, 0.0], size: 1.2 }, // footl
];

static GANON: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 1.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.8 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 3.6 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [0.8, 0.2, 0.0], o2: [0.8, -0.1, 0.0], size: 2.0 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [5.7, 0.0, 0.0], size: 1.8 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [5.7, 0.0, 0.0], size: 1.8 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [4.5, 0.0, 0.0], size: 2.3 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [4.5, 0.0, 0.0], size: 2.3 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.7 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.7 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.6, 0.0, 0.0], size: 1.5 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.6, 0.0, 0.0], size: 1.5 }, // arml
];

static GAOGAEN: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.6, 0.0], o2: [0.8, 0.0, 0.0], size: 2.8 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [2.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 3.6 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [0.8, 0.2, 0.0], o2: [0.8, -0.1, 0.0], size: 2.0 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.7 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.7 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.6, 0.0, 0.0], size: 1.5 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.6, 0.0, 0.0], size: 1.5 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.8, 0.0, 0.0], size: 2.1 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.8, 0.0, 0.0], size: 2.1 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 1.8 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 1.8 }, // kneel
];

static GEKKOUGA: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.3, 0.2, 0.0], o2: [0.3, 0.2, 0.0], size: 2.1 }, // hip
    HurtDef { node: 0x051A36341B, o1: [0.5, 0.3, 0.0], o2: [2.1, 0.3, 0.0], size: 2.3 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.7, 1.5, 0.0], o2: [1.5, -2.6, 0.0], size: 2.7 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.2, 0.0, 0.0], size: 1.5 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.2, 0.0, 0.0], size: 1.5 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [1.7, 0.0, 0.0], o2: [4.1, 0.0, 0.0], size: 2.1 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [1.7, 0.0, 0.0], o2: [4.1, 0.0, 0.0], size: 2.1 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.2 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.2 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 1.3 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 1.3 }, // arml
];

static IKE: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, -0.4], o2: [0.0, 0.0, 0.4], size: 2.0 }, // hip
    HurtDef { node: 0x051A36341B, o1: [1.7, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 2.2 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.7, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.15 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.15 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.5 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.5 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.6, 0.0, 0.0], size: 1.5 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.6, 0.0, 0.0], size: 1.5 }, // kneel
];

static INKLING: [HurtDef; 13] = [
    HurtDef { node: 0x04A7F3F69C, o1: [1.8, -0.2, 0.0], o2: [1.8, -0.2, 0.0], size: 3.1 }, // head
    HurtDef { node: 0x051A36341B, o1: [0.4, -0.2, 0.0], o2: [1.2, -0.2, 0.0], size: 2.4 }, // waist
    HurtDef { node: 0x051BA4B748, o1: [0.8, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.3 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.8, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.3 }, // kneel
    HurtDef { node: 0x04AD12B739, o1: [1.2, 0.5, -0.7], o2: [4.5, 0.5, -0.7], size: 1.3 }, // 0x04AD12B739
    HurtDef { node: 0x090FA00879, o1: [0.2, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.2, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.6, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 1.0 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.6, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 1.0 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.2, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 1.2 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.2, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 1.2 }, // legl
    HurtDef { node: 0x0570211EBD, o1: [0.0, 4.5, 4.0], o2: [0.0, 4.5, 4.0], size: 3.0 }, // trans
    HurtDef { node: 0x031ED91FCA, o1: [0.0, 2.3, -3.0], o2: [0.0, 2.3, 3.0], size: 3.0 }, // top
];

static JACK: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [-0.6, 0.0, 0.0], o2: [-0.6, 0.0, 0.0], size: 1.7 }, // hip
    HurtDef { node: 0x051A36341B, o1: [1.5, 0.0, 0.0], o2: [2.7, 0.0, 0.0], size: 2.0 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.4 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.0, 0.0], size: 1.2 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.0, 0.0], size: 1.2 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 1.3 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 1.3 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 1.2 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 1.2 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.15 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.15 }, // arml
];

static KAMUI: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [-0.3, 0.0, 0.0], o2: [-0.3, 0.0, 0.0], size: 1.8 }, // hip
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.1, 0.0], o2: [2.2, 0.1, 0.0], size: 2.0 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.6, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.3, 0.0, 0.0], o2: [1.9, 0.0, 0.0], size: 1.1 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.3, 0.0, 0.0], o2: [1.9, 0.0, 0.0], size: 1.1 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.9, 0.0, 0.0], size: 1.15 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.9, 0.0, 0.0], size: 1.15 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.2, 0.0, 0.0], o2: [3.8, 0.0, 0.0], size: 1.5 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.2, 0.0, 0.0], o2: [3.8, 0.0, 0.0], size: 1.5 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.2, 0.0, 0.0], o2: [4.6, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.2, 0.0, 0.0], o2: [4.6, 0.0, 0.0], size: 1.4 }, // kneel
];

static KEN: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 1.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.4 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [0.6, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 1.7 }, // head
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.5, 0.0], o2: [0.7, 0.5, 0.0], size: 3.0 }, // bust
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.2, 0.0], o2: [4.6, -0.2, 0.4], size: 1.6 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.2, 0.0], o2: [4.6, -0.2, -0.4], size: 1.6 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.1, 0.4], size: 1.9 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.1, -0.4], size: 1.9 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, -0.2], size: 1.5 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.2], size: 1.5 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.5, 0.1, -0.2], size: 1.4 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.5, 0.1, 0.2], size: 1.4 }, // arml
];

static KIRBY: [HurtDef; 9] = [
    HurtDef { node: 0x10F198450E, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.0 }, // 0x10F198450E
    HurtDef { node: 0x04DBA80BB2, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 5.0 }, // 0x04DBA80BB2
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.8 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.8 }, // shoulderl
    HurtDef { node: 0x0505C6B25A, o1: [0.8, 0.0, 0.0], o2: [0.8, -1.8, 0.0], size: 1.92 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.8, 0.0, 0.0], o2: [0.8, -1.8, 0.0], size: 1.92 }, // footl
    HurtDef { node: 0x042013EB38, o1: [0.0, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 1.8 }, // toer
    HurtDef { node: 0x04DA1CD65B, o1: [0.0, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 1.8 }, // toel
    HurtDef { node: 0x04DBA80BB2, o1: [6.0, -2.0, 0.0], o2: [6.0, -2.0, 0.0], size: 5.0 }, // 0x04DBA80BB2
];

static KOOPA: [HurtDef; 11] = [
    HurtDef { node: 0x0674207DB6, o1: [1.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 3.8 }, // 0x0674207DB6
    HurtDef { node: 0x04A7F3F69C, o1: [1.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 4.0 }, // head
    HurtDef { node: 0x04B12BD53F, o1: [2.5, -2.0, 0.0], o2: [-2.0, -2.0, 0.0], size: 7.5 }, // bust
    HurtDef { node: 0x0505C6B25A, o1: [0.0, 1.0, 0.0], o2: [0.0, -1.5, 0.0], size: 3.0 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.0, -1.0, 0.0], o2: [0.0, 1.5, 0.0], size: 3.0 }, // footl
    HurtDef { node: 0x090FA00879, o1: [0.5, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 3.1 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.5, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 3.1 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [1.2, 0.0, 0.0], o2: [4.5, 0.0, 0.0], size: 2.8 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [1.2, 0.0, 0.0], o2: [4.5, 0.0, 0.0], size: 2.8 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 3.1 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 3.1 }, // legl
];

static KOOPAG: [HurtDef; 12] = [
    HurtDef { node: 0x04B12BD53F, o1: [5.0, 1.0, 0.0], o2: [-5.0, 9.0, 0.0], size: 28.0 }, // bust
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, 0.0], o2: [-5.0, -8.0, 0.0], size: 18.0 }, // hip
    HurtDef { node: 0x06ED292C0C, o1: [1.5, 1.5, 6.0], o2: [0.0, 1.5, 0.0], size: 9.0 }, // 0x06ED292C0C
    HurtDef { node: 0x04A7F3F69C, o1: [4.2, 2.0, 10.0], o2: [4.2, 2.0, 0.0], size: 13.0 }, // head
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [14.0, 0.0, 0.0], size: 8.0 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [14.0, 0.0, 0.0], size: 8.0 }, // arml
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [13.0, 0.0, 0.0], size: 6.0 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [13.0, 0.0, 0.0], size: 6.0 }, // kneel
    HurtDef { node: 0x042013EB38, o1: [4.0, 0.0, 0.0], o2: [-13.0, 0.0, 0.0], size: 8.0 }, // toer
    HurtDef { node: 0x04DA1CD65B, o1: [5.0, 0.0, -7.0], o2: [-8.0, 0.0, 0.0], size: 8.0 }, // toel
    HurtDef { node: 0x0578749466, o1: [5.0, 0.0, 0.0], o2: [-6.0, 0.0, 0.0], size: 6.0 }, // tail3
    HurtDef { node: 0x05E61001C5, o1: [10.0, 2.0, 0.0], o2: [0.0, 0.0, 0.0], size: 5.0 }, // 0x05E61001C5
];

static KOOPAJR: [HurtDef; 11] = [
    HurtDef { node: 0x04A7F3F69C, o1: [1.0, 2.2, 0.0], o2: [1.0, 1.5, 0.0], size: 3.1 }, // head
    HurtDef { node: 0x08BC07648A, o1: [0.8, 0.0, 0.0], o2: [-0.8, 0.0, 0.0], size: 6.0 }, // 0x08BC07648A
    HurtDef { node: 0x04B12BD53F, o1: [-1.0, 0.0, 0.0], o2: [-1.0, -1.0, 0.0], size: 4.0 }, // bust
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 1.4 }, // kneel
];

static KROOL: [HurtDef; 12] = [
    HurtDef { node: 0x0505C6B25A, o1: [0.8, 0.0, 0.0], o2: [1.2, -2.8, 0.0], size: 1.7 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.8, 0.0, 0.0], o2: [1.2, -2.8, 0.0], size: 1.7 }, // footl
    HurtDef { node: 0x04A7F3F69C, o1: [1.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 3.6 }, // head
    HurtDef { node: 0x04A7F3F69C, o1: [-0.5, 3.5, 0.0], o2: [-0.5, 5.0, 0.0], size: 2.5 }, // head
    HurtDef { node: 0x051A36341B, o1: [-0.6, 1.5, -1.3], o2: [-0.6, 1.5, 1.3], size: 7.3 }, // waist
    HurtDef { node: 0x04B12BD53F, o1: [1.0, 1.0, -1.5], o2: [1.0, 1.0, 1.5], size: 5.5 }, // bust
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 3.3 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 3.3 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 2.5 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 2.5 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [1.2, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 2.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [1.2, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 2.6 }, // legl
];

static LINK: [HurtDef; 11] = [
    HurtDef { node: 0x04A7F3F69C, o1: [1.1, 0.0, 0.0], o2: [1.1, 0.0, 0.0], size: 1.85 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.4, 0.0], o2: [4.0, 0.4, 0.0], size: 1.35 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.4, 0.0], o2: [4.0, 0.4, 0.0], size: 1.35 }, // kneel
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 2.1 }, // hip
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 2.3 }, // waist
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.1 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.1 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.1 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.1 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.35 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.35 }, // legl
];

static LITTLEMAC: [HurtDef; 11] = [
    HurtDef { node: 0x04A7F3F69C, o1: [0.8, 0.0, 0.0], o2: [0.8, 0.5, 0.0], size: 1.5 }, // head
    HurtDef { node: 0x035DBFE258, o1: [0.2, 0.5, 0.0], o2: [0.2, 0.0, 0.0], size: 1.9 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.0, 0.0], o2: [0.8, 0.0, 0.0], size: 2.2 }, // bust
    HurtDef { node: 0x090FA00879, o1: [0.5, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.3 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.5, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.3 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.2, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.3 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.2, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.3 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [3.5, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [3.5, 0.0, 0.0], size: 1.4 }, // kneel
];

static LUCARIO: [HurtDef; 13] = [
    HurtDef { node: 0x04B12BD53F, o1: [1.7, 0.2, 0.0], o2: [0.3, 0.0, 0.0], size: 1.4 }, // bust
    HurtDef { node: 0x051A36341B, o1: [-0.2, 0.0, 0.0], o2: [1.5, -0.3, 0.0], size: 1.4 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.0, 0.0], o2: [1.3, 0.0, 0.0], size: 2.2 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.2, 0.0], size: 0.8 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.2, 0.0], size: 0.8 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.2, 0.0, 0.0], o2: [2.0, -0.3, 0.0], size: 1.0 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.2, 0.0, 0.0], o2: [2.0, -0.3, 0.0], size: 1.0 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.3, -0.1, 0.1], o2: [2.3, 0.6, -0.1], size: 1.9 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.3, -0.1, -0.1], o2: [2.3, 0.6, 0.1], size: 1.9 }, // legl
    HurtDef { node: 0x0505C6B25A, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.2, 0.0], size: 1.4 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.2, 0.0], size: 1.4 }, // footl
    HurtDef { node: 0x05967AF54A, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.2 }, // tail1
    HurtDef { node: 0x0578749466, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.6 }, // tail3
];

static LUCAS: [HurtDef; 11] = [
    HurtDef { node: 0x04B12BD53F, o1: [0.3, 0.0, 0.2], o2: [0.3, 0.0, -0.2], size: 2.2 }, // bust
    HurtDef { node: 0x035DBFE258, o1: [0.2, 0.0, 0.3], o2: [0.2, 0.0, -0.3], size: 1.9 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [2.2, 0.0, 0.0], o2: [2.6, 0.0, 0.0], size: 3.5 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.7 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.7 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 0.7 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 0.7 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.7 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.7 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // kneel
];

static LUCINA: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 1.8 }, // hip
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 2.2 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.0, 0.0], o2: [0.7, 0.0, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 1.5 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 1.5 }, // kneel
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.9, 0.0, 0.0], size: 1.15 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.15 }, // arml
];

static LUIGI: [HurtDef; 11] = [
    HurtDef { node: 0x051A36341B, o1: [0.0, 0.0, 0.0], o2: [1.1, 0.0, 0.0], size: 2.4 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [3.0, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 2.3 }, // head
    HurtDef { node: 0x05E50259B9, o1: [1.1, 0.0, 0.0], o2: [1.1, 0.0, 0.0], size: 0.9 }, // 0x05E50259B9
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 1.0 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 1.0 }, // shoulderl
    HurtDef { node: 0x048A1F731C, o1: [0.5, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.3 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.5, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.3 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // kneel
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.2 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.2 }, // arml
];

static MARIO: [HurtDef; 10] = [
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.5, 0.3], o2: [0.0, 0.5, 0.3], size: 2.5 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [2.0, 0.5, 0.0], o2: [1.2, 0.5, 0.0], size: 3.1 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.3, 0.0, 0.2], o2: [2.2, 0.0, 0.0], size: 1.1 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.3, 0.0, 0.2], o2: [2.2, 0.0, 0.0], size: 1.1 }, // arml
];

static MARIOD: [HurtDef; 10] = [
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.5, 0.3], o2: [0.0, 0.5, 0.3], size: 2.5 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [2.0, 0.5, 0.0], o2: [1.2, 0.5, 0.0], size: 3.1 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.3, 0.0, 0.2], o2: [2.2, 0.0, 0.0], size: 1.1 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.3, 0.0, 0.2], o2: [2.2, 0.0, 0.0], size: 1.1 }, // arml
];

static MARTH: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 1.8 }, // hip
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 2.2 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.0, 0.0], o2: [0.7, 0.0, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 1.5 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 1.5 }, // kneel
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.9, 0.0, 0.0], size: 1.15 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.15 }, // arml
];

static MASTER: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.85 }, // hip
    HurtDef { node: 0x051A36341B, o1: [1.5, 0.0, 0.0], o2: [3.1, 0.0, 0.0], size: 1.95 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.8, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.48 }, // head
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.1], o2: [3.5, 0.0, 0.1], size: 1.3 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, -0.1], o2: [3.5, 0.0, -0.1], size: 1.3 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.3, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.3 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.3, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.3 }, // kneel
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.2, 0.0, 0.0], size: 0.9 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.2, 0.0, 0.0], size: 0.9 }, // arml
];

static METAKNIGHT: [HurtDef; 9] = [
    HurtDef { node: 0x04DBA80BB2, o1: [0.0, 0.0, 0.0], o2: [0.6, 0.0, 0.0], size: 5.4 }, // 0x04DBA80BB2
    HurtDef { node: 0x0CE6E8740D, o1: [1.8, 0.0, -0.2], o2: [1.0, 0.0, -0.2], size: 1.7 }, // 0x0CE6E8740D
    HurtDef { node: 0x0C1CE7496E, o1: [1.8, 0.0, -0.2], o2: [1.0, 0.0, -0.2], size: 1.7 }, // 0x0C1CE7496E
    HurtDef { node: 0x051129036E, o1: [1.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 2.1 }, // handr
    HurtDef { node: 0x05EB263E0D, o1: [1.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 2.1 }, // handl
    HurtDef { node: 0x0505C6B25A, o1: [0.0, 0.0, 0.0], o2: [0.8, -1.0, 0.0], size: 1.9 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.0, 0.0, 0.0], o2: [0.8, -1.0, 0.0], size: 1.9 }, // footl
    HurtDef { node: 0x042013EB38, o1: [1.0, 0.0, 0.0], o2: [-0.8, 0.0, 0.0], size: 1.8 }, // toer
    HurtDef { node: 0x04DA1CD65B, o1: [1.0, 0.0, 0.0], o2: [-0.8, 0.0, 0.0], size: 1.8 }, // toel
];

static MEWTWO: [HurtDef; 14] = [
    HurtDef { node: 0x035DBFE258, o1: [-2.1, 0.0, 0.0], o2: [0.3, -0.2, 0.0], size: 2.4 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.5, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 2.3 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [2.8, -0.3, 0.0], o2: [1.0, 1.1, 0.0], size: 2.4 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 0.7 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 0.7 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 0.8 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 0.8 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.9 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.9 }, // legl
    HurtDef { node: 0x0505C6B25A, o1: [0.0, 1.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.1 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.0, 1.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.1 }, // footl
    HurtDef { node: 0x07ED6CADBD, o1: [3.5, 0.3, 0.0], o2: [0.0, 0.0, 0.0], size: 2.5 }, // 0x07ED6CADBD
    HurtDef { node: 0x070362CC91, o1: [4.0, 0.3, 0.0], o2: [0.0, -0.3, 0.0], size: 1.4 }, // 0x070362CC91
    HurtDef { node: 0x07EA0169A4, o1: [2.0, 0.0, 0.0], o2: [-1.0, 0.3, 0.0], size: 1.0 }, // 0x07EA0169A4
];

static MIIENEMYF: [HurtDef; 2] = [
    HurtDef { node: 0x051A36341B, o1: [0.0, 0.0, 0.0], o2: [-2.5, 0.0, 0.0], size: 4.8 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [2.6, -0.2, 0.0], o2: [1.6, 0.1, 0.0], size: 2.5 }, // head
];

static MIIENEMYG: [HurtDef; 2] = [
    HurtDef { node: 0x051A36341B, o1: [0.0, 0.0, 0.0], o2: [-2.5, 0.0, 0.0], size: 4.8 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [2.6, -0.2, 0.0], o2: [1.6, 0.1, 0.0], size: 2.5 }, // head
];

static MIIENEMYS: [HurtDef; 2] = [
    HurtDef { node: 0x051A36341B, o1: [0.0, 0.0, 0.0], o2: [-2.5, 0.0, 0.0], size: 4.8 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [2.6, -0.2, 0.0], o2: [1.6, 0.1, 0.0], size: 2.5 }, // head
];

static MIIFIGHTER: [HurtDef; 10] = [
    HurtDef { node: 0x051A36341B, o1: [2.0, 0.0, 0.0], o2: [-0.4, 0.0, 0.0], size: 1.8 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [2.6, -0.2, 0.0], o2: [1.6, 0.1, 0.0], size: 2.2 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // kneel
];

static MIIGUNNER: [HurtDef; 10] = [
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.5, 0.0], o2: [0.0, 0.5, 0.0], size: 2.5 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [2.6, -0.2, 0.0], o2: [1.6, 0.1, 0.0], size: 2.2 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.6, 0.0, 0.0], o2: [4.3, 0.0, 0.0], size: 1.5 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // kneel
];

static MIISWORDSMAN: [HurtDef; 10] = [
    HurtDef { node: 0x051A36341B, o1: [2.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.0 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [2.6, 0.0, 0.0], o2: [1.7, 0.1, 0.0], size: 2.2 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // kneel
];

static MURABITO: [HurtDef; 9] = [
    HurtDef { node: 0x051A36341B, o1: [0.8, 0.0, 0.2], o2: [0.8, 0.0, -0.2], size: 2.2 }, // waist
    HurtDef { node: 0x035DBFE258, o1: [0.5, 0.2, 0.0], o2: [0.5, -0.2, 0.0], size: 1.8 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [3.4, 0.0, 0.0], o2: [3.4, 0.0, 0.0], size: 3.8 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.4, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.0 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.4, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.0 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.2, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 1.2 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.2, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 1.2 }, // legl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.0 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.0 }, // arml
];

static NANA: [HurtDef; 6] = [
    HurtDef { node: 0x035DBFE258, o1: [0.3, 0.0, 0.0], o2: [0.6, 0.0, 0.0], size: 3.5 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [1.7, 0.0, 0.0], o2: [1.7, 0.0, 0.0], size: 3.8 }, // head
    HurtDef { node: 0x049BF3F6BE, o1: [0.7, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.6 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.7, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.6 }, // arml
    HurtDef { node: 0x0505C6B25A, o1: [0.7, 0.5, 0.0], o2: [0.7, -3.0, 0.0], size: 1.5 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.7, 0.5, 0.0], o2: [0.7, -3.0, 0.0], size: 1.5 }, // footl
];

static NESS: [HurtDef; 11] = [
    HurtDef { node: 0x04B12BD53F, o1: [0.3, 0.0, 0.2], o2: [0.3, 0.0, -0.2], size: 2.2 }, // bust
    HurtDef { node: 0x035DBFE258, o1: [0.2, 0.0, 0.3], o2: [0.2, 0.0, -0.3], size: 1.9 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [2.2, 0.0, 0.0], o2: [2.6, 0.0, 0.0], size: 3.5 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.7 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.7 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 0.7 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 0.7 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.7 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.7 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // kneel
];

static PACKUN: [HurtDef; 18] = [
    HurtDef { node: 0x042011D653, o1: [0.0, 0.0, 0.0], o2: [2.5, -0.3, -0.3], size: 1.2 }, // neck
    HurtDef { node: 0x059F909F03, o1: [-0.5, 0.0, 0.0], o2: [3.8, 0.0, 0.0], size: 1.2 }, // 0x059F909F03
    HurtDef { node: 0x05EFFA6B8C, o1: [-1.2, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.2 }, // 0x05EFFA6B8C
    HurtDef { node: 0x050842468B, o1: [-1.0, 0.0, 0.0], o2: [3.0, 0.2, 0.2], size: 1.2 }, // 0x050842468B
    HurtDef { node: 0x059EC55C97, o1: [1.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 4.2 }, // 0x059EC55C97
    HurtDef { node: 0x0565A7512D, o1: [0.0, 0.0, 1.5], o2: [0.0, 0.0, -1.5], size: 1.7 }, // 0x0565A7512D
    HurtDef { node: 0x05367E723D, o1: [0.0, 0.0, 1.5], o2: [0.0, 0.0, -1.5], size: 1.7 }, // 0x05367E723D
    HurtDef { node: 0x0A3303D79D, o1: [0.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 2.1 }, // 0x0A3303D79D
    HurtDef { node: 0x0AE742E842, o1: [0.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 2.1 }, // 0x0AE742E842
    HurtDef { node: 0x051129036E, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.8 }, // handr
    HurtDef { node: 0x05EB263E0D, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.8 }, // handl
    HurtDef { node: 0x051A36341B, o1: [0.8, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 4.0 }, // waist
    HurtDef { node: 0x035DBFE258, o1: [6.5, 1.1, -2.3], o2: [6.5, 1.1, -2.3], size: 4.0 }, // hip
    HurtDef { node: 0x031ED91FCA, o1: [0.0, 4.0, -2.5], o2: [0.0, 4.0, 7.5], size: 4.0 }, // top
    HurtDef { node: 0x0501F40AA0, o1: [-3.0, 0.0, 0.0], o2: [-9.0, 0.0, 0.0], size: 1.2 }, // 0x0501F40AA0
    HurtDef { node: 0x0576F33A36, o1: [-4.0, 0.0, 0.0], o2: [-10.0, 0.0, 0.0], size: 1.2 }, // 0x0576F33A36
    HurtDef { node: 0x0598FD5B1A, o1: [-4.0, 0.0, 0.0], o2: [-10.0, 0.0, 0.0], size: 1.2 }, // 0x0598FD5B1A
    HurtDef { node: 0x057F45761D, o1: [-2.0, 0.0, 0.0], o2: [-10.0, 0.0, 0.0], size: 1.2 }, // 0x057F45761D
];

static PACMAN: [HurtDef; 10] = [
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x051129036E, o1: [1.2, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.4 }, // handr
    HurtDef { node: 0x05EB263E0D, o1: [1.2, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.4 }, // handl
    HurtDef { node: 0x051A36341B, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 4.7 }, // waist
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.3, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.3, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.4 }, // kneel
    HurtDef { node: 0x0BDD8B0AFC, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 4.5 }, // 0x0BDD8B0AFC
];

static PALUTENA: [HurtDef; 12] = [
    HurtDef { node: 0x04B12BD53F, o1: [0.2, -0.4, 0.0], o2: [1.2, -0.2, 0.0], size: 1.9 }, // bust
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, 0.0], o2: [0.2, 0.0, 0.0], size: 2.0 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.2, 0.0], o2: [1.0, 0.2, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.4, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.4, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.7, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.1 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.7, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.1 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.5, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.5, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.3, 0.0, 0.0], o2: [5.1, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.3, 0.0, 0.2], o2: [5.1, 0.0, 0.2], size: 1.4 }, // kneel
    HurtDef { node: 0x0DBC400EF7, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.4 }, // 0x0DBC400EF7
];

static PEACH: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [-0.4, 0.0, -0.6], o2: [-0.4, 0.0, 0.6], size: 2.0 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.0, 0.0], o2: [0.8, 0.0, 0.0], size: 1.7 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [0.9, -0.2, 0.0], o2: [1.7, -0.2, 0.0], size: 1.8 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 0.9 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 0.9 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.4, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.4, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.6 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.2, 0.0, 0.0], o2: [3.7, -0.6, 0.0], size: 1.6 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.2, 0.0, 0.0], o2: [3.7, -0.6, 0.0], size: 1.6 }, // kneel
];

static PFUSHIGISOU: [HurtDef; 9] = [
    HurtDef { node: 0x049BF3F6BE, o1: [0.2, 0.3, 0.0], o2: [1.0, 0.8, 0.0], size: 1.5 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.2, 0.3, 0.0], o2: [1.0, 0.8, 0.0], size: 1.5 }, // arml
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 1.7 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 1.7 }, // kneel
    HurtDef { node: 0x051A36341B, o1: [1.0, -0.4, -1.5], o2: [-1.5, -0.4, -1.5], size: 3.1 }, // waist
    HurtDef { node: 0x051A36341B, o1: [1.0, -0.4, 1.5], o2: [-1.5, -0.4, 1.5], size: 3.1 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.7, 0.7, 0.0], o2: [0.4, 1.3, 0.0], size: 3.1 }, // head
    HurtDef { node: 0x06A7D7C1DA, o1: [2.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 3.3 }, // 0x06A7D7C1DA
    HurtDef { node: 0x05A80D9FF3, o1: [1.2, 2.5, 0.0], o2: [1.2, -2.5, 0.0], size: 1.3 }, // 0x05A80D9FF3
];

static PICHU: [HurtDef; 9] = [
    HurtDef { node: 0x035DBFE258, o1: [0.9, 0.0, 0.4], o2: [0.9, 0.0, -0.4], size: 2.7 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [2.5, 0.7, 0.0], o2: [2.5, -0.2, 0.0], size: 3.6 }, // head
    HurtDef { node: 0x0653176C24, o1: [2.8, 0.0, 0.4], o2: [1.7, 0.0, 0.4], size: 2.3 }, // 0x0653176C24
    HurtDef { node: 0x06875653FB, o1: [2.8, 0.0, -0.4], o2: [1.7, 0.0, -0.4], size: 2.3 }, // 0x06875653FB
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 0.8 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 0.8 }, // arml
    HurtDef { node: 0x042013EB38, o1: [0.9, -0.3, 0.0], o2: [-1.0, -0.3, 0.0], size: 0.7 }, // toer
    HurtDef { node: 0x04DA1CD65B, o1: [0.9, -0.3, 0.0], o2: [-1.0, -0.3, 0.0], size: 0.7 }, // toel
    HurtDef { node: 0x05967AF54A, o1: [1.5, 0.0, 0.0], o2: [0.5, 0.0, 0.0], size: 0.7 }, // tail1
];

static PICKEL: [HurtDef; 10] = [
    HurtDef { node: 0x051A36341B, o1: [0.6, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 2.4 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [1.4, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 2.8 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.3, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 1.3 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.3, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 1.3 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.4, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 1.3 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.4, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 1.3 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.6, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 1.3 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.6, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 1.3 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.6, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.3 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.6, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.3 }, // kneel
];

static PIKACHU: [HurtDef; 12] = [
    HurtDef { node: 0x035DBFE258, o1: [1.0, 0.2, 0.0], o2: [-0.3, -0.3, 0.0], size: 3.2 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [0.8, 0.7, 0.0], o2: [1.0, 0.0, 0.0], size: 3.1 }, // head
    HurtDef { node: 0x090FA00879, o1: [-0.8, 0.0, 0.0], o2: [0.8, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [-0.8, 0.0, 0.0], o2: [0.8, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [0.8, 0.0, 0.0], size: 0.5 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [0.8, 0.0, 0.0], size: 0.5 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 1.8 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 1.8 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // kneel
    HurtDef { node: 0x05967AF54A, o1: [2.8, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.4 }, // tail1
    HurtDef { node: 0x0578749466, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, -2.0], size: 1.6 }, // tail3
];

static PIKMIN: [HurtDef; 9] = [
    HurtDef { node: 0x051A36341B, o1: [0.2, -0.3, 0.0], o2: [1.4, -0.3, 0.0], size: 2.2 }, // waist
    HurtDef { node: 0x031B226841, o1: [0.0, 0.0, -1.0], o2: [0.0, -0.8, -1.0], size: 1.5 }, // 0x031B226841
    HurtDef { node: 0x04A7F3F69C, o1: [2.2, -0.1, 0.0], o2: [1.7, 2.3, 0.0], size: 4.1 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.2, 0.0], o2: [0.0, 0.2, 0.0], size: 1.2 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.2, 0.0], o2: [0.0, 0.2, 0.0], size: 1.2 }, // kneel
    HurtDef { node: 0x049BF3F6BE, o1: [0.2, 0.0, 0.0], o2: [1.3, 0.0, 0.0], size: 1.0 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.2, 0.0, 0.0], o2: [1.3, 0.0, 0.0], size: 1.0 }, // arml
    HurtDef { node: 0x0505C6B25A, o1: [0.4, 0.3, 0.0], o2: [0.4, -1.2, 0.0], size: 1.2 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.4, 0.3, 0.0], o2: [0.4, -1.2, 0.0], size: 1.2 }, // footl
];

static PIT: [HurtDef; 11] = [
    HurtDef { node: 0x04A7F3F69C, o1: [1.0, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 2.2 }, // head
    HurtDef { node: 0x051A36341B, o1: [1.1, -0.1, 0.0], o2: [2.1, -0.1, 0.0], size: 2.6 }, // waist
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 2.2 }, // hip
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.6, 0.0, 0.0], size: 1.6 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.6, 0.0, 0.0], size: 1.6 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.6 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.3 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.3 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.3 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.3 }, // arml
];

static PITB: [HurtDef; 11] = [
    HurtDef { node: 0x04A7F3F69C, o1: [1.0, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 2.2 }, // head
    HurtDef { node: 0x051A36341B, o1: [1.1, -0.1, 0.0], o2: [2.1, -0.1, 0.0], size: 2.6 }, // waist
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 2.2 }, // hip
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.6, 0.0, 0.0], size: 1.6 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.6, 0.0, 0.0], size: 1.6 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.6 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.3 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.3 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.3 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.3 }, // arml
];

static PLIZARDON: [HurtDef; 15] = [
    HurtDef { node: 0x042011D653, o1: [0.0, -0.5, 0.0], o2: [5.2, 0.0, 0.0], size: 2.0 }, // neck
    HurtDef { node: 0x04A7F3F69C, o1: [1.0, 2.0, 0.0], o2: [0.0, 4.2, 0.0], size: 2.2 }, // head
    HurtDef { node: 0x0505C6B25A, o1: [0.5, 0.3, 0.0], o2: [0.5, -2.0, 0.0], size: 1.6 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.5, 0.3, 0.0], o2: [0.5, -2.0, 0.0], size: 1.6 }, // footl
    HurtDef { node: 0x035DBFE258, o1: [0.7, 1.3, 0.0], o2: [2.8, 0.0, 0.0], size: 4.2 }, // hip
    HurtDef { node: 0x090FA00879, o1: [-1.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [-1.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.2 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.2 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.5, 0.0], size: 2.3 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.5, 0.0], size: 2.3 }, // legl
    HurtDef { node: 0x05967AF54A, o1: [-1.1, 1.7, 0.0], o2: [2.2, 0.0, 0.0], size: 3.0 }, // tail1
    HurtDef { node: 0x050F73A4F0, o1: [0.0, 0.5, 0.0], o2: [2.9, 0.6, 0.0], size: 2.3 }, // tail2
    HurtDef { node: 0x0670789E87, o1: [-1.0, 1.0, -3.0], o2: [4.0, 1.5, -2.5], size: 1.7 }, // 0x0670789E87
    HurtDef { node: 0x06A439A158, o1: [-1.0, 1.0, 3.0], o2: [4.0, 1.5, 2.5], size: 1.7 }, // 0x06A439A158
];

static POPO: [HurtDef; 6] = [
    HurtDef { node: 0x035DBFE258, o1: [0.3, 0.0, 0.0], o2: [0.6, 0.0, 0.0], size: 3.5 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [1.7, 0.0, 0.0], o2: [1.7, 0.0, 0.0], size: 3.8 }, // head
    HurtDef { node: 0x049BF3F6BE, o1: [0.7, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.6 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.7, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.6 }, // arml
    HurtDef { node: 0x0505C6B25A, o1: [0.7, 0.5, 0.0], o2: [0.7, -3.0, 0.0], size: 1.5 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.7, 0.5, 0.0], o2: [0.7, -3.0, 0.0], size: 1.5 }, // footl
];

static PURIN: [HurtDef; 9] = [
    HurtDef { node: 0x05E72BB016, o1: [0.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 1.0 }, // 0x05E72BB016
    HurtDef { node: 0x057E22E1AC, o1: [0.0, 0.0, 0.0], o2: [1.5, 0.0, 0.8], size: 1.0 }, // 0x057E22E1AC
    HurtDef { node: 0x04C7AB725E, o1: [0.0, 0.0, -0.8], o2: [0.0, 0.8, -0.5], size: 1.8 }, // 0x04C7AB725E
    HurtDef { node: 0x043DA44F3D, o1: [0.0, 0.0, -0.8], o2: [0.0, 0.8, -0.5], size: 1.8 }, // 0x043DA44F3D
    HurtDef { node: 0x04DBA80BB2, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 5.6 }, // 0x04DBA80BB2
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.1, 0.0, 0.0], size: 0.84 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.1, 0.0, 0.0], size: 0.84 }, // shoulderl
    HurtDef { node: 0x0505C6B25A, o1: [0.6, 0.0, 0.0], o2: [0.6, -2.2, 0.0], size: 1.2 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.6, 0.0, 0.0], o2: [0.6, -2.2, 0.0], size: 1.2 }, // footl
];

static PZENIGAME: [HurtDef; 12] = [
    HurtDef { node: 0x0505C6B25A, o1: [-0.2, 0.3, 0.0], o2: [-0.2, -0.5, 0.0], size: 1.5 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [0.2, -0.3, 0.0], o2: [0.2, 0.5, 0.0], size: 1.5 }, // footl
    HurtDef { node: 0x04B12BD53F, o1: [-1.0, -0.3, 0.0], o2: [0.6, -0.3, 0.0], size: 4.1 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [0.6, 0.5, 0.0], o2: [1.1, 0.5, 0.0], size: 3.3 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.2 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.2 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.2, 0.0, 0.0], o2: [1.1, 0.0, 0.0], size: 1.3 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.2, 0.0, 0.0], o2: [1.1, 0.0, 0.0], size: 1.3 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [-0.5, 0.0, 0.0], o2: [0.3, 0.0, 0.0], size: 1.5 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.5, 0.0, 0.0], o2: [-0.3, 0.0, 0.0], size: 1.5 }, // legl
    HurtDef { node: 0x050F73A4F0, o1: [2.5, 1.4, 0.0], o2: [2.5, 1.4, 0.0], size: 2.3 }, // tail2
    HurtDef { node: 0x050F73A4F0, o1: [0.0, 0.3, 0.0], o2: [0.0, 0.3, 0.0], size: 1.0 }, // tail2
];

static REFLET: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 1.8 }, // hip
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 2.1 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [1.0, 0.2, 0.0], o2: [1.4, 0.2, 0.0], size: 1.65 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.15 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.15 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.2, 0.0], o2: [2.9, 0.2, 0.0], size: 1.15 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.15 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.3, 0.0, 0.0], size: 1.5 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.3, 0.0, 0.0], size: 1.5 }, // kneel
];

static RICHTER: [HurtDef; 11] = [
    HurtDef { node: 0x04A7F3F69C, o1: [0.3, 0.3, 0.0], o2: [1.1, 0.3, 0.0], size: 1.5 }, // head
    HurtDef { node: 0x04B12BD53F, o1: [-0.3, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 2.7 }, // bust
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.5 }, // hip
    HurtDef { node: 0x090FA00879, o1: [-0.3, 0.0, 0.0], o2: [2.3, 0.0, -0.2], size: 1.4 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [-0.3, 0.0, 0.0], o2: [2.3, 0.0, -0.2], size: 1.4 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.2, 0.0, 0.0], o2: [3.2, 0.1, -0.2], size: 1.2 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.2, 0.0, 0.0], o2: [3.2, 0.1, 0.2], size: 1.2 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.1, 0.2], size: 2.0 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.1, -0.2], size: 2.0 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.1, 0.2, 0.3], o2: [4.0, -0.2, 0.8], size: 2.0 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.1, 0.2, -0.3], o2: [4.0, -0.2, -0.8], size: 2.0 }, // kneel
];

static RIDLEY: [HurtDef; 20] = [
    HurtDef { node: 0x10F198450E, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.0 }, // 0x10F198450E
    HurtDef { node: 0x04A7F3F69C, o1: [0.8, 0.8, 0.0], o2: [4.4, -3.0, 0.0], size: 2.3 }, // head
    HurtDef { node: 0x035DBFE258, o1: [0.2, 1.0, 0.0], o2: [0.8, 1.5, 0.0], size: 4.0 }, // hip
    HurtDef { node: 0x042013EB38, o1: [0.4, -0.4, 0.0], o2: [3.0, -0.4, 0.0], size: 1.8 }, // toer
    HurtDef { node: 0x04DA1CD65B, o1: [0.4, -0.4, 0.0], o2: [3.0, -0.4, 0.0], size: 1.8 }, // toel
    HurtDef { node: 0x04B12BD53F, o1: [0.8, 1.7, 0.0], o2: [2.3, 1.7, 0.0], size: 5.0 }, // bust
    HurtDef { node: 0x048A1F731C, o1: [0.7, 0.0, 0.4], o2: [5.7, 0.0, 0.4], size: 2.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.7, 0.0, -0.4], o2: [5.7, 0.0, -0.4], size: 2.4 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [1.0, 0.5, 2.0], o2: [5.0, 0.8, 2.0], size: 3.0 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [1.0, 0.5, -2.0], o2: [5.0, 0.8, -2.0], size: 3.0 }, // kneel
    HurtDef { node: 0x04A7F3F69C, o1: [-4.8, 5.0, 0.0], o2: [-0.5, 2.7, 0.0], size: 1.1 }, // head
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [8.0, 0.0, 0.0], size: 2.0 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [8.0, 0.0, 0.0], size: 2.0 }, // arml
    HurtDef { node: 0x090FA00879, o1: [0.3, 0.0, -0.2], o2: [4.5, 0.0, -0.2], size: 1.5 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.3, 0.0, 0.2], o2: [4.5, 0.0, 0.2], size: 1.5 }, // shoulderl
    HurtDef { node: 0x06ED292C0C, o1: [3.7, -1.8, -1.5], o2: [3.7, -1.8, -1.5], size: 3.5 }, // 0x06ED292C0C
    HurtDef { node: 0x0670789E87, o1: [-1.5, 0.5, -1.0], o2: [4.0, 0.5, -1.0], size: 1.5 }, // 0x0670789E87
    HurtDef { node: 0x06A439A158, o1: [-1.5, 0.5, 1.0], o2: [4.0, 0.5, 1.0], size: 1.5 }, // 0x06A439A158
    HurtDef { node: 0x05967AF54A, o1: [-1.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.2 }, // tail1
    HurtDef { node: 0x0578749466, o1: [-0.5, 0.0, 0.0], o2: [3.5, 0.0, 0.0], size: 1.2 }, // tail3
];

static ROBOT: [HurtDef; 15] = [
    HurtDef { node: 0x057AC2C32E, o1: [1.5, 2.0, 1.5], o2: [1.5, -2.0, 1.5], size: 2.0 }, // 0x057AC2C32E
    HurtDef { node: 0x057AC2C32E, o1: [1.5, 2.0, -1.5], o2: [1.5, -2.0, -1.5], size: 2.0 }, // 0x057AC2C32E
    HurtDef { node: 0x04DBA80BB2, o1: [0.0, 1.5, -3.0], o2: [0.0, 1.5, 3.0], size: 2.2 }, // 0x04DBA80BB2
    HurtDef { node: 0x04DBA80BB2, o1: [0.0, -1.5, -3.0], o2: [0.0, -1.5, 3.0], size: 2.2 }, // 0x04DBA80BB2
    HurtDef { node: 0x090FA00879, o1: [-3.0, -0.5, 0.0], o2: [1.6, -0.5, 0.0], size: 1.7 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [-3.0, -0.5, 0.0], o2: [1.6, -0.5, 0.0], size: 1.7 }, // shoulderl
    HurtDef { node: 0x05AF9E82CA, o1: [0.0, 0.0, 0.0], o2: [3.3, 0.0, 0.0], size: 1.2 }, // 0x05AF9E82CA
    HurtDef { node: 0x057BDFBD15, o1: [0.0, 0.0, 0.0], o2: [3.3, 0.0, 0.0], size: 1.2 }, // 0x057BDFBD15
    HurtDef { node: 0x04AA784301, o1: [-1.5, 0.0, -5.0], o2: [-1.5, 0.0, 5.0], size: 2.0 }, // 0x04AA784301
    HurtDef { node: 0x04AA784301, o1: [-1.5, -2.3, -4.0], o2: [-1.5, -2.3, 4.0], size: 2.0 }, // 0x04AA784301
    HurtDef { node: 0x04AA784301, o1: [-1.5, 2.3, -4.0], o2: [-1.5, 2.3, 4.0], size: 2.0 }, // 0x04AA784301
    HurtDef { node: 0x04AA784301, o1: [-1.5, -4.6, -3.0], o2: [-1.5, -4.6, 3.0], size: 2.0 }, // 0x04AA784301
    HurtDef { node: 0x04AA784301, o1: [-1.5, 4.6, -3.0], o2: [-1.5, 4.6, 3.0], size: 2.0 }, // 0x04AA784301
    HurtDef { node: 0x0609A3106F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 3.3 }, // 0x0609A3106F
    HurtDef { node: 0x0679C9E4E0, o1: [-1.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 3.3 }, // 0x0679C9E4E0
];

static ROCKMAN: [HurtDef; 10] = [
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.0 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [2.2, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 2.9 }, // head
    HurtDef { node: 0x051BA4B748, o1: [1.5, 0.0, 0.0], o2: [2.2, -0.2, 0.0], size: 1.8 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [1.5, 0.0, 0.0], o2: [2.2, -0.2, 0.0], size: 1.8 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.8, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.1 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.8, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.1 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.3, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.3, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [1.0, 0.0, 0.0], o2: [2.6, 0.0, 0.0], size: 1.5 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [1.0, 0.0, 0.0], o2: [2.6, 0.0, 0.0], size: 1.5 }, // arml
];

static ROSETTA: [HurtDef; 14] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, 0.0], o2: [-0.3, 0.0, 0.0], size: 2.1 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 2.0 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [0.9, 0.0, 0.0], o2: [1.7, 0.0, 0.0], size: 2.4 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.5], size: 0.9 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, -0.5], size: 0.9 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.8, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.8, 0.0, 0.0], o2: [2.3, 0.0, 0.0], size: 1.6 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.5, 0.4, -0.3], o2: [1.0, 0.4, -0.3], size: 2.1 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.5, 0.4, 0.3], o2: [1.0, 0.4, 0.3], size: 2.1 }, // kneel
    HurtDef { node: 0x051BA4B748, o1: [2.8, 0.8, -0.6], o2: [4.0, 0.8, -0.6], size: 2.6 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [2.8, 0.8, 0.6], o2: [4.0, 0.8, 0.6], size: 2.6 }, // kneel
    HurtDef { node: 0x031ED91FCA, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.5 }, // top
];

static ROY: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 1.8 }, // hip
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 2.2 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.0, 0.0], o2: [0.7, 0.0, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 1.5 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 1.5 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.9, 0.0, 0.0], size: 1.15 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.15 }, // arml
];

static RYU: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 1.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.4 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [0.6, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 1.7 }, // head
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.5, 0.0], o2: [0.7, 0.5, 0.0], size: 3.0 }, // bust
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.2, 0.0], o2: [4.6, -0.2, 0.4], size: 1.6 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.2, 0.0], o2: [4.6, -0.2, -0.4], size: 1.6 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.1, 0.4], size: 1.9 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.1, -0.4], size: 1.9 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, -0.2], size: 1.5 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.3, 0.0, 0.2], size: 1.5 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.5, 0.1, -0.2], size: 1.4 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.5, 0.1, 0.2], size: 1.4 }, // arml
];

static SAMUS: [HurtDef; 13] = [
    HurtDef { node: 0x04A7F3F69C, o1: [0.3, 0.1, 0.0], o2: [0.3, -0.2, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 1.9 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [1.0, 0.0, 0.0], o2: [0.5, 0.0, 0.0], size: 3.0 }, // bust
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [6.3, 0.0, 0.0], size: 1.8 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [6.3, 0.0, 0.0], size: 1.8 }, // kneel
    HurtDef { node: 0x0CE6E8740D, o1: [1.2, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 2.2 }, // 0x0CE6E8740D
    HurtDef { node: 0x0C1CE7496E, o1: [1.2, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 2.2 }, // 0x0C1CE7496E
    HurtDef { node: 0x090FA00879, o1: [1.4, 0.0, 0.5], o2: [2.6, 0.0, 0.0], size: 1.4 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [1.4, 0.0, -0.5], o2: [2.6, 0.0, 0.0], size: 1.4 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [1.5, 0.0, 0.0], o2: [6.0, 0.0, 0.0], size: 1.6 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.6, 0.0, 0.0], size: 1.1 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [4.5, 0.0, 0.0], size: 1.8 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [4.5, 0.0, 0.0], size: 1.8 }, // legl
];

static SAMUSD: [HurtDef; 13] = [
    HurtDef { node: 0x04A7F3F69C, o1: [0.3, 0.1, 0.0], o2: [0.3, -0.2, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 1.9 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [1.0, 0.0, 0.0], o2: [0.5, 0.0, 0.0], size: 3.0 }, // bust
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [6.3, 0.0, 0.0], size: 1.8 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [6.3, 0.0, 0.0], size: 1.8 }, // kneel
    HurtDef { node: 0x0CE6E8740D, o1: [1.2, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 2.2 }, // 0x0CE6E8740D
    HurtDef { node: 0x0C1CE7496E, o1: [1.2, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 2.2 }, // 0x0C1CE7496E
    HurtDef { node: 0x090FA00879, o1: [1.4, 0.0, 0.5], o2: [2.6, 0.0, 0.0], size: 1.4 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [1.4, 0.0, -0.5], o2: [2.6, 0.0, 0.0], size: 1.4 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [1.5, 0.0, 0.0], o2: [6.0, 0.0, 0.0], size: 1.6 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.6, 0.0, 0.0], size: 1.1 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [4.5, 0.0, 0.0], size: 1.8 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [4.5, 0.0, 0.0], size: 1.8 }, // legl
];

static SHEIK: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, -0.5], o2: [0.0, 0.0, 0.5], size: 1.7 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.5, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 2.3 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [0.0, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 2.0 }, // head
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.8, 0.0, 0.0], size: 1.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.8, 0.0, 0.0], size: 1.6 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.5, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.5, 0.0, 0.0], size: 1.4 }, // kneel
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.3 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.3 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.9, 0.0, 0.0], size: 1.2 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.9, 0.0, 0.0], size: 1.2 }, // arml
];

static SHIZUE: [HurtDef; 9] = [
    HurtDef { node: 0x051A36341B, o1: [0.9, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 1.8 }, // waist
    HurtDef { node: 0x035DBFE258, o1: [0.4, 0.0, 0.0], o2: [0.4, 0.0, 0.0], size: 1.9 }, // hip
    HurtDef { node: 0x04A7F3F69C, o1: [3.2, 0.0, 0.0], o2: [3.2, 0.0, 0.0], size: 3.7 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.1, 0.1, 0.0], o2: [0.8, 0.0, 0.0], size: 0.9 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.1, 0.1, 0.0], o2: [0.8, 0.0, 0.0], size: 0.9 }, // kneel
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [0.8, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [0.8, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.3, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 0.9 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.3, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 0.9 }, // arml
];

static SHULK: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.9 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [1.2, 0.0, 0.0], o2: [-0.7, 0.0, 0.0], size: 1.9 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.0, 0.0], o2: [0.7, 0.0, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 0.9 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 0.9 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [4.7, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [4.7, 0.0, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.7, 0.0, 0.0], size: 1.2 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.7, 0.0, 0.0], size: 1.2 }, // kneel
];

static SIMON: [HurtDef; 11] = [
    HurtDef { node: 0x04A7F3F69C, o1: [0.3, 0.3, 0.0], o2: [1.1, 0.3, 0.0], size: 1.5 }, // head
    HurtDef { node: 0x04B12BD53F, o1: [-0.3, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 2.7 }, // bust
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 2.5 }, // hip
    HurtDef { node: 0x090FA00879, o1: [-0.3, 0.0, 0.0], o2: [2.3, 0.0, -0.2], size: 1.4 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [-0.3, 0.0, 0.0], o2: [2.3, 0.0, -0.2], size: 1.4 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.2, 0.0, 0.0], o2: [3.2, 0.1, -0.2], size: 1.2 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.2, 0.0, 0.0], o2: [3.2, 0.1, 0.2], size: 1.2 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.1, 0.2], size: 2.0 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.5, 0.0, 0.0], o2: [4.3, 0.1, -0.2], size: 2.0 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.1, 0.2, 0.3], o2: [4.0, -0.2, 0.8], size: 2.0 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.1, 0.2, -0.3], o2: [4.0, -0.2, -0.8], size: 2.0 }, // kneel
];

static SNAKE: [HurtDef; 11] = [
    HurtDef { node: 0x04A7F3F69C, o1: [0.0, 0.2, 0.0], o2: [1.0, 0.2, 0.0], size: 2.0 }, // head
    HurtDef { node: 0x04B12BD53F, o1: [0.2, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 2.4 }, // bust
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, -0.4], o2: [-0.5, 0.0, 0.4], size: 2.3 }, // hip
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.2, 0.3], o2: [4.9, 0.0, 0.6], size: 1.8 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.2, -0.3], o2: [4.9, 0.0, -0.6], size: 1.8 }, // kneel
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.4 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.4 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.4 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.2], o2: [3.0, 0.0, 0.2], size: 1.8 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, -0.2], o2: [3.0, 0.0, -0.2], size: 1.8 }, // legl
];

static SONIC: [HurtDef; 14] = [
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.5 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [3.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 2.6 }, // head
    HurtDef { node: 0x09BC1E6985, o1: [0.2, -1.0, 0.0], o2: [1.6, -0.5, 0.0], size: 3.5 }, // 0x09BC1E6985
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.2 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.0, 0.0, 0.0], size: 1.2 }, // kneel
    HurtDef { node: 0x0505C6B25A, o1: [1.0, -1.6, 0.0], o2: [1.0, 0.0, 0.0], size: 1.1 }, // footr
    HurtDef { node: 0x05FFC98F39, o1: [1.0, -1.6, 0.0], o2: [1.0, 0.0, 0.0], size: 1.1 }, // footl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 0.9 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 0.9 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // legl
    HurtDef { node: 0x031D39A761, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 5.5 }, // rot
];

static SZEROSUIT: [HurtDef; 11] = [
    HurtDef { node: 0x04A7F3F69C, o1: [0.0, 0.0, 0.0], o2: [1.3, 0.0, 0.0], size: 1.8 }, // head
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.0, 0.0], o2: [1.4, 0.0, 0.0], size: 2.2 }, // bust
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 2.2 }, // hip
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.9, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.9, 0.0, 0.0], size: 1.4 }, // kneel
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.2 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.2 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.4 }, // legl
];

static TANTAN: [HurtDef; 20] = [
    HurtDef { node: 0x051A36341B, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 2.0 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 1.8 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.0 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.5, 0.0, 0.0], size: 1.0 }, // shoulderl
    HurtDef { node: 0x05AF9E82CA, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.2 }, // 0x05AF9E82CA
    HurtDef { node: 0x053697D370, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.2 }, // 0x053697D370
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.2 }, // armr
    HurtDef { node: 0x05DFF47645, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.2 }, // 0x05DFF47645
    HurtDef { node: 0x05A8F346D3, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.2 }, // 0x05A8F346D3
    HurtDef { node: 0x057BDFBD15, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.2 }, // 0x057BDFBD15
    HurtDef { node: 0x05E2D6ECAF, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.2 }, // 0x05E2D6ECAF
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.2 }, // arml
    HurtDef { node: 0x050BB5499A, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.2 }, // 0x050BB5499A
    HurtDef { node: 0x057CB2790C, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.2 }, // 0x057CB2790C
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.2 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.2 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 1.2 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [5.0, 0.0, 0.0], size: 1.2 }, // kneel
    HurtDef { node: 0x051129036E, o1: [1.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // handr
    HurtDef { node: 0x05EB263E0D, o1: [1.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.5 }, // handl
];

static TOONLINK: [HurtDef; 11] = [
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.0, 0.0], o2: [1.5, 0.0, 0.0], size: 2.0 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [2.0, 0.0, 0.0], o2: [2.0, -1.0, 0.0], size: 3.0 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.3, 0.0], o2: [1.5, 0.0, 0.0], size: 1.0 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.3, 0.0], o2: [1.5, 0.0, 0.0], size: 1.0 }, // kneel
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.1], o2: [-0.5, 0.0, -0.1], size: 1.8 }, // hip
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.0 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.3, 0.0], o2: [2.3, 0.0, 0.0], size: 1.0 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.3, 0.0], o2: [2.3, 0.0, 0.0], size: 1.0 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.7, 0.0, 0.0], size: 1.0 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.7, 0.0, 0.0], size: 1.0 }, // legl
];

static TRAIL: [HurtDef; 11] = [
    HurtDef { node: 0x051A36341B, o1: [-0.4, 0.0, 0.0], o2: [0.6, 0.0, 0.0], size: 2.6 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [1.0, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 1.8 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 1.0 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.6, 0.0, 0.0], size: 1.0 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.0 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.0 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.4, 0.0, 0.0], o2: [3.2, 0.0, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.4, 0.0, 0.0], o2: [3.2, 0.0, 0.0], size: 1.4 }, // kneel
    HurtDef { node: 0x0570211EBD, o1: [0.0, 1.6, 1.6], o2: [0.0, 1.6, 4.6], size: 1.6 }, // trans
];

static WARIO: [HurtDef; 10] = [
    HurtDef { node: 0x051A36341B, o1: [1.3, 0.0, 0.0], o2: [1.3, 0.0, 0.0], size: 4.9 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [1.8, 0.8, 0.0], o2: [1.2, 0.8, 0.0], size: 3.8 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.3, 0.0, 0.0], size: 1.5 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.3, 0.0, 0.0], size: 1.5 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.4 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.4 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [1.1, 0.0, 0.0], size: 1.5 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [1.1, 0.0, 0.0], size: 1.5 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [1.1, 0.0, 0.0], size: 1.5 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [1.1, 0.0, 0.0], size: 1.5 }, // kneel
];

static WIIFIT: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.2, 0.0, 0.0], o2: [0.2, 0.0, 0.0], size: 1.9 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [1.2, 0.2, 0.0], o2: [-0.7, 0.2, 0.0], size: 1.8 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [0.5, 0.3, 0.0], o2: [0.7, 0.3, 0.0], size: 1.6 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 1.0 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 1.0 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.0 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [3.0, 0.0, 0.0], size: 1.0 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, -0.15, 0.0], o2: [4.5, -0.3, 0.0], size: 1.6 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, -0.15, 0.0], o2: [4.5, -0.3, 0.0], size: 1.6 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.5, -0.3, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.5, -0.3, 0.0], size: 1.4 }, // kneel
];

static WOLF: [HurtDef; 13] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, 0.6], o2: [0.0, 0.0, -0.6], size: 1.7 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.5, 0.0, 0.6], o2: [0.5, 0.0, -0.6], size: 2.1 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [1.0, 0.1, 0.0], o2: [1.3, -0.5, 0.0], size: 1.9 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.4, 0.0], o2: [3.2, 0.4, 0.0], size: 1.4 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.4, 0.0], o2: [3.2, -0.4, 0.0], size: 1.4 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.7, 0.0, 0.0], size: 1.4 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.7, 0.0, 0.0], size: 1.4 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.3 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.3 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 1.1 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 1.1 }, // arml
    HurtDef { node: 0x05967AF54A, o1: [0.0, 0.0, 0.0], o2: [0.9, 0.0, 0.0], size: 0.8 }, // tail1
    HurtDef { node: 0x050F73A4F0, o1: [0.6, 0.0, 0.0], o2: [-0.2, 0.0, 0.0], size: 1.0 }, // tail2
];

static YOSHI: [HurtDef; 14] = [
    HurtDef { node: 0x035DBFE258, o1: [1.6, 0.0, 0.0], o2: [-0.7, 0.0, 0.0], size: 3.0 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.0, 0.0], o2: [1.2, 0.0, 0.0], size: 2.4 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [4.6, 0.4, 0.0], o2: [2.0, -0.4, 0.0], size: 3.0 }, // head
    HurtDef { node: 0x05E50259B9, o1: [0.0, -0.6, 2.3], o2: [0.0, 0.1, 2.3], size: 2.9 }, // 0x05E50259B9
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.0, 0.0], o2: [2.1, 0.0, 0.0], size: 1.0 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.0, 0.0], o2: [2.1, 0.0, 0.0], size: 1.0 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.8 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.8 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 1.2 }, // kneel
    HurtDef { node: 0x042013EB38, o1: [-1.6, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.4 }, // toer
    HurtDef { node: 0x04DA1CD65B, o1: [-1.6, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 1.4 }, // toel
    HurtDef { node: 0x050F73A4F0, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.2 }, // tail2
    HurtDef { node: 0x031D39A761, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 5.5 }, // rot
];

static YOUNGLINK: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [-0.5, 0.0, 0.0], o2: [-0.5, 0.0, 0.0], size: 2.0 }, // hip
    HurtDef { node: 0x051A36341B, o1: [1.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 2.1 }, // waist
    HurtDef { node: 0x04A7F3F69C, o1: [1.0, 0.0, 0.0], o2: [1.0, 0.0, 0.0], size: 2.2 }, // head
    HurtDef { node: 0x051BA4B748, o1: [0.5, 0.0, 0.0], o2: [3.9, 0.0, 0.0], size: 1.3 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.5, 0.0, 0.0], o2: [3.9, 0.0, 0.0], size: 1.3 }, // kneel
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 1.3 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.4, 0.0, 0.0], size: 1.3 }, // legl
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.1 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [1.8, 0.0, 0.0], size: 1.1 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.2, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.2, 0.0, 0.0], o2: [2.2, 0.0, 0.0], size: 1.1 }, // arml
];

static ZELDA: [HurtDef; 11] = [
    HurtDef { node: 0x035DBFE258, o1: [0.0, 0.0, 0.0], o2: [0.0, 0.0, 0.0], size: 1.8 }, // hip
    HurtDef { node: 0x04B12BD53F, o1: [0.0, 0.0, 0.0], o2: [1.1, 0.0, 0.0], size: 1.7 }, // bust
    HurtDef { node: 0x04A7F3F69C, o1: [0.6, 0.0, 0.0], o2: [1.3, 0.0, 0.0], size: 1.5 }, // head
    HurtDef { node: 0x090FA00879, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.9 }, // shoulderr
    HurtDef { node: 0x09F5AF351A, o1: [0.0, 0.0, 0.0], o2: [2.0, 0.0, 0.0], size: 0.9 }, // shoulderl
    HurtDef { node: 0x049BF3F6BE, o1: [0.0, 0.2, 0.0], o2: [2.8, 0.0, 0.0], size: 0.9 }, // armr
    HurtDef { node: 0x0461FCCBDD, o1: [0.0, 0.2, 0.0], o2: [2.8, 0.0, 0.0], size: 0.9 }, // arml
    HurtDef { node: 0x048A1F731C, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 1.2 }, // legr
    HurtDef { node: 0x0470104E7F, o1: [0.0, 0.0, 0.0], o2: [2.8, 0.0, 0.0], size: 1.2 }, // legl
    HurtDef { node: 0x051BA4B748, o1: [0.0, 0.0, 0.0], o2: [4.5, 0.0, 0.0], size: 1.1 }, // kneer
    HurtDef { node: 0x05E1AB8A2B, o1: [0.0, 0.0, 0.0], o2: [4.5, 0.0, 0.0], size: 1.1 }, // kneel
];

/// Hurtbox du perso `kind` (FIGHTER_KIND_*), vide si perso pas encore extrait.
pub unsafe fn hurtboxes_for(kind: i32) -> &'static [HurtDef] {
    if kind == *FIGHTER_KIND_BAYONETTA as i32 { return &BAYONETTA; }
    if kind == *FIGHTER_KIND_BRAVE as i32 { return &BRAVE; }
    if kind == *FIGHTER_KIND_BUDDY as i32 { return &BUDDY; }
    if kind == *FIGHTER_KIND_CAPTAIN as i32 { return &CAPTAIN; }
    if kind == *FIGHTER_KIND_CHROM as i32 { return &CHROM; }
    if kind == *FIGHTER_KIND_CLOUD as i32 { return &CLOUD; }
    if kind == *FIGHTER_KIND_DAISY as i32 { return &DAISY; }
    if kind == *FIGHTER_KIND_DEDEDE as i32 { return &DEDEDE; }
    if kind == *FIGHTER_KIND_DEMON as i32 { return &DEMON; }
    if kind == *FIGHTER_KIND_DIDDY as i32 { return &DIDDY; }
    if kind == *FIGHTER_KIND_DOLLY as i32 { return &DOLLY; }
    if kind == *FIGHTER_KIND_DONKEY as i32 { return &DONKEY; }
    if kind == *FIGHTER_KIND_DUCKHUNT as i32 { return &DUCKHUNT; }
    if kind == *FIGHTER_KIND_EDGE as i32 { return &EDGE; }
    if kind == *FIGHTER_KIND_EFLAME as i32 { return &EFLAME; }
    if kind == *FIGHTER_KIND_ELIGHT as i32 { return &ELIGHT; }
    if kind == *FIGHTER_KIND_FALCO as i32 { return &FALCO; }
    if kind == *FIGHTER_KIND_FOX as i32 { return &FOX; }
    if kind == *FIGHTER_KIND_GAMEWATCH as i32 { return &GAMEWATCH; }
    if kind == *FIGHTER_KIND_GANON as i32 { return &GANON; }
    if kind == *FIGHTER_KIND_GAOGAEN as i32 { return &GAOGAEN; }
    if kind == *FIGHTER_KIND_GEKKOUGA as i32 { return &GEKKOUGA; }
    if kind == *FIGHTER_KIND_IKE as i32 { return &IKE; }
    if kind == *FIGHTER_KIND_INKLING as i32 { return &INKLING; }
    if kind == *FIGHTER_KIND_JACK as i32 { return &JACK; }
    if kind == *FIGHTER_KIND_KAMUI as i32 { return &KAMUI; }
    if kind == *FIGHTER_KIND_KEN as i32 { return &KEN; }
    if kind == *FIGHTER_KIND_KIRBY as i32 { return &KIRBY; }
    if kind == *FIGHTER_KIND_KOOPA as i32 { return &KOOPA; }
    if kind == *FIGHTER_KIND_KOOPAG as i32 { return &KOOPAG; }
    if kind == *FIGHTER_KIND_KOOPAJR as i32 { return &KOOPAJR; }
    if kind == *FIGHTER_KIND_KROOL as i32 { return &KROOL; }
    if kind == *FIGHTER_KIND_LINK as i32 { return &LINK; }
    if kind == *FIGHTER_KIND_LITTLEMAC as i32 { return &LITTLEMAC; }
    if kind == *FIGHTER_KIND_LUCARIO as i32 { return &LUCARIO; }
    if kind == *FIGHTER_KIND_LUCAS as i32 { return &LUCAS; }
    if kind == *FIGHTER_KIND_LUCINA as i32 { return &LUCINA; }
    if kind == *FIGHTER_KIND_LUIGI as i32 { return &LUIGI; }
    if kind == *FIGHTER_KIND_MARIO as i32 { return &MARIO; }
    if kind == *FIGHTER_KIND_MARIOD as i32 { return &MARIOD; }
    if kind == *FIGHTER_KIND_MARTH as i32 { return &MARTH; }
    if kind == *FIGHTER_KIND_MASTER as i32 { return &MASTER; }
    if kind == *FIGHTER_KIND_METAKNIGHT as i32 { return &METAKNIGHT; }
    if kind == *FIGHTER_KIND_MEWTWO as i32 { return &MEWTWO; }
    if kind == *FIGHTER_KIND_MIIENEMYF as i32 { return &MIIENEMYF; }
    if kind == *FIGHTER_KIND_MIIENEMYG as i32 { return &MIIENEMYG; }
    if kind == *FIGHTER_KIND_MIIENEMYS as i32 { return &MIIENEMYS; }
    if kind == *FIGHTER_KIND_MIIFIGHTER as i32 { return &MIIFIGHTER; }
    if kind == *FIGHTER_KIND_MIIGUNNER as i32 { return &MIIGUNNER; }
    if kind == *FIGHTER_KIND_MIISWORDSMAN as i32 { return &MIISWORDSMAN; }
    if kind == *FIGHTER_KIND_MURABITO as i32 { return &MURABITO; }
    if kind == *FIGHTER_KIND_NANA as i32 { return &NANA; }
    if kind == *FIGHTER_KIND_NESS as i32 { return &NESS; }
    if kind == *FIGHTER_KIND_PACKUN as i32 { return &PACKUN; }
    if kind == *FIGHTER_KIND_PACMAN as i32 { return &PACMAN; }
    if kind == *FIGHTER_KIND_PALUTENA as i32 { return &PALUTENA; }
    if kind == *FIGHTER_KIND_PEACH as i32 { return &PEACH; }
    if kind == *FIGHTER_KIND_PFUSHIGISOU as i32 { return &PFUSHIGISOU; }
    if kind == *FIGHTER_KIND_PICHU as i32 { return &PICHU; }
    if kind == *FIGHTER_KIND_PICKEL as i32 { return &PICKEL; }
    if kind == *FIGHTER_KIND_PIKACHU as i32 { return &PIKACHU; }
    if kind == *FIGHTER_KIND_PIKMIN as i32 { return &PIKMIN; }
    if kind == *FIGHTER_KIND_PIT as i32 { return &PIT; }
    if kind == *FIGHTER_KIND_PITB as i32 { return &PITB; }
    if kind == *FIGHTER_KIND_PLIZARDON as i32 { return &PLIZARDON; }
    if kind == *FIGHTER_KIND_POPO as i32 { return &POPO; }
    if kind == *FIGHTER_KIND_PURIN as i32 { return &PURIN; }
    if kind == *FIGHTER_KIND_PZENIGAME as i32 { return &PZENIGAME; }
    if kind == *FIGHTER_KIND_REFLET as i32 { return &REFLET; }
    if kind == *FIGHTER_KIND_RICHTER as i32 { return &RICHTER; }
    if kind == *FIGHTER_KIND_RIDLEY as i32 { return &RIDLEY; }
    if kind == *FIGHTER_KIND_ROBOT as i32 { return &ROBOT; }
    if kind == *FIGHTER_KIND_ROCKMAN as i32 { return &ROCKMAN; }
    if kind == *FIGHTER_KIND_ROSETTA as i32 { return &ROSETTA; }
    if kind == *FIGHTER_KIND_ROY as i32 { return &ROY; }
    if kind == *FIGHTER_KIND_RYU as i32 { return &RYU; }
    if kind == *FIGHTER_KIND_SAMUS as i32 { return &SAMUS; }
    if kind == *FIGHTER_KIND_SAMUSD as i32 { return &SAMUSD; }
    if kind == *FIGHTER_KIND_SHEIK as i32 { return &SHEIK; }
    if kind == *FIGHTER_KIND_SHIZUE as i32 { return &SHIZUE; }
    if kind == *FIGHTER_KIND_SHULK as i32 { return &SHULK; }
    if kind == *FIGHTER_KIND_SIMON as i32 { return &SIMON; }
    if kind == *FIGHTER_KIND_SNAKE as i32 { return &SNAKE; }
    if kind == *FIGHTER_KIND_SONIC as i32 { return &SONIC; }
    if kind == *FIGHTER_KIND_SZEROSUIT as i32 { return &SZEROSUIT; }
    if kind == *FIGHTER_KIND_TANTAN as i32 { return &TANTAN; }
    if kind == *FIGHTER_KIND_TOONLINK as i32 { return &TOONLINK; }
    if kind == *FIGHTER_KIND_TRAIL as i32 { return &TRAIL; }
    if kind == *FIGHTER_KIND_WARIO as i32 { return &WARIO; }
    if kind == *FIGHTER_KIND_WIIFIT as i32 { return &WIIFIT; }
    if kind == *FIGHTER_KIND_WOLF as i32 { return &WOLF; }
    if kind == *FIGHTER_KIND_YOSHI as i32 { return &YOSHI; }
    if kind == *FIGHTER_KIND_YOUNGLINK as i32 { return &YOUNGLINK; }
    if kind == *FIGHTER_KIND_ZELDA as i32 { return &ZELDA; }
    &[]
}
