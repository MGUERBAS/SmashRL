> **Notes d'origine, en partie dépassées** (nom du .nro, obs_size, projectiles).
> Pour installer, suis le README à la racine.

# SmashRL Bridge v2 — Build & Deploy

## Étape 0 — Ce qui a été corrigé (vérifié via la doc officielle)

Les 113 erreurs précédentes venaient de deux bugs précis dans le `Cargo.toml` :

1. **`smash` pointait vers un dépôt Git inexistant/déplacé.** Le crate
   existe réellement, mais publié sur crates.io sous le nom
   `skyline_smash` (il s'importe en Rust sous le nom `smash` via un
   alias `package =`). C'est documenté sur docs.rs/skyline_smash.

2. **La syntaxe smashline était celle de smashline 1 (obsolète).**
   `blu-dev/smashline` original a été réécrit en "smashline 2" par
   HDR-Development. L'agent global s'appelle `"fighter"` (pas
   `"common"`), et `Main` s'importe directement via `use smashline::*`
   (pas `smashline::LineKind::Main`).

3. **Si l'erreur `libc-nnsdk` / `feature has been removed (untagged_unions)` apparaît encore** malgré le passage en Git : ça veut dire que même la version Git de `skyline_smash` pointe vers une vieille révision de `libc-nnsdk` quelque part dans son arbre de dépendances. Solution de dernier recours — patcher le fichier directement dans ton cache Cargo local :
   ```
   notepad C:\Users\<toi>\.cargo\registry\src\index.crates.io-*\libc-nnsdk-0.0.1\src\lib.rs
   ```
   Supprime la ligne `#![feature(untagged_unions)]` en haut du fichier (les unions sont stables depuis Rust 1.64, cette ligne ne sert plus à rien). Sauvegarde, relance `cargo skyline build --release`. Ce patch reste valable tant que tu ne supprimes pas le cache Cargo.



Si malgré ça la compilation échoue encore avec une erreur de
résolution de version (rare, mais possible si HDR-Development a
publié une nouvelle révision incompatible depuis), la solution de
secours reste de copier le `Cargo.toml` d'un mod source que tu as
déjà compilé toi-même avec succès.


## 1. Compilation

```
cd smash_rl_bridge
cargo skyline build --release
```

Le `.nro` :
```
target/aarch64-nintendo-switch-freestanding/release/smash_rl_bridge.nro
```

## 2. Déploiement

```
[Ryujinx data folder]/mods/contents/01006A800016E000/romfs/skyline/plugins/
    └── smash_rl_bridge.nro
```

## 3. Vérification console Ryujinx

```
[SmashRL Bridge v2] Mod chargé — lecture complète activée.
[SmashRL Bridge] Magic=0x534D5242 posé. Python peut se connecter.
[SmashRL Bridge] Hook smashline installé. En attente d'un match...
```

## 4. Si la compilation échoue encore avec "cannot find value FIGHTER_..."

Le nom exact de certaines constantes change selon la révision exacte
du crate `smash`. Ouvre :
```
~/.cargo/registry/src/.../skyline-smash-*/src/lua_const.rs
```
et cherche le préfixe avec Ctrl+F. Les plus susceptibles de différer :
`FIGHTER_INSTANCE_WORK_ID_FLAG_FAST_FALL`, `FIGHTER_INSTANCE_WORK_ID_FLAG_ESCAPE_AIR`,
`FIGHTER_INSTANCE_WORK_ID_INT_DAMAGE_FLY_FRAME`.

## 5. Si `sv_battle_object` ne compile pas

Remplace le corps de `read_projectiles()` dans `reader.rs` par :
```rust
pub unsafe fn read_projectiles() {
    RL_BRIDGE.projectile_count = 0;
}
```
Le mod compile et tourne sans projectiles (slots à 0 dans l'obs).

## 6. stage_id — vérifier le mapping

`reader::read_stage_id()` appelle `smash::app::utility::get_current_stage_id()`.
Si cette fonction n'existe pas dans ta version :
- cherche son équivalent dans `smash::app::utility::*` (souvent nommé
  différemment selon les revisions : `get_stage_id`, `stage_id`, etc.)
- ou en dernier recours, retourne `-1` en dur — Python utilisera
  Final Destination par défaut (toujours fonctionnel, juste pas polyvalent)

Une fois compilé, lance un match sur chaque stage de ta liste et note
la valeur de `stage_id` affichée dans les logs Python (`info["stage_id"]`
dans `step()`). Corrige le dictionnaire `_STAGE_BLASTZONES` dans
`smash_env.py` avec les vraies valeurs observées — celles fournies
sont une estimation, pas une garantie.

## 7. Test Python

```
py -3.13 main.py --mode test
```
`obs_size` doit afficher 133. Aucune dépendance pymem ne doit
apparaître pour la lecture du jeu — seul `mod_bridge.py` lit l'état.

## 8. Stocks — pourquoi pas de lecture directe

`FighterManager::stock_count` existe bien dans le crate (confirmé sur
docs.rs et par grep du code source réel), mais sa signature est :
```rust
pub unsafe extern "C" fn stock_count(arg1: *mut FighterInformation) -> u64
```
Il faut donc d'abord un `*mut FighterInformation`, obtenu via :
```rust
pub fn get_fighter_information(
    arg1: *mut FighterManager,
    arg2: FighterEntryID,
) -> *mut FighterInformation
```
...qui exige à son tour un `*mut FighterManager`. **Aucune fonction
publique de ce crate ne fournit ce pointeur** (vérifié par grep complet
sur `sv_system`, `sv_information`, `sv_battle_object` — le pattern
`xxx(lua_state) -> &mut TypeVoulu` qui existe pour
`BattleObjectModuleAccessor` n'a pas d'équivalent pour `FighterManager`
dans cette révision). L'obtenir demanderait de résoudre l'adresse d'un
symbole/singleton global non exposé par ce crate — un travail de
reverse engineering plus lourd qu'un simple renommage de constante.

**Solution retenue** : le mod compte lui-même les morts. Chaque frame,
`reader::read_fighter()` détecte la transition vers
`FIGHTER_STATUS_KIND_DEAD` (confirmé existant) et incrémente
`death_count`. Python calcule `stocks_restants = max_stocks - death_count`
(voir `SmashEnv._stocks()` dans `smash_env.py`). Zéro dépendance à une
API non confirmée, zéro pointeur deviné.

**Point à vérifier empiriquement** : cette approche suppose qu'une
perte de stock déclenche exactement UNE transition vers l'état DEAD
(pas plus, pas zéro). C'est le comportement standard connu de la
communauté de modding SSBU, mais vérifie-le en pratique : lance un
match, perds volontairement 1 stock, et regarde si `info["p1_stocks"]`
descend bien de 1 (et pas de 2, ou pas du tout) dans les logs Python.

Si tu retrouves un jour la vraie fonction d'accès à `FighterManager`
(par exemple en regardant le code source d'un mod tiers comme HDR ou
Training Modpack qui affiche les stocks à l'écran), le remplacement
est simple : remettre un champ `stocks` direct dans `FighterData` et
appeler `FighterInformation::stock_count` normalement.

## 9. Projectiles — toujours désactivés

`sv_battle_object` a été lu intégralement (voir cpp.rs lignes
20525-20618) : il n'y a **aucune fonction `count()`** dans ce module.
`module_accessor(id)`, `entry_id(id)`, `kind(id)`, `is_active(id)`
existent tous et prennent un `uint` (un ID de battle object) — mais
rien ne dit combien d'IDs existent ni où ils commencent/finissent.
Itérer nécessiterait une plage d'ID fixe (souvent une constante comme
`0..0x2000` dans le code de mods tiers) combinée à `is_active()` +
`is_null()` — mais deviner cette borne serait le même genre d'erreur
que les constantes mal nommées plus haut. Les 41 features projectiles
restent à 0 tant que cette plage n'est pas confirmée.
