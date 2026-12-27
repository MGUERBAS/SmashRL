# SmashRL

**Français** | [English](README.en.md)

Une IA qui apprend à jouer à Super Smash Bros. Ultimate par renforcement
(PPO + LSTM, PyTorch), dans l'émulateur Ryujinx, sous Windows.
Projet créé par Mehdi.

**Que sait faire l'IA aujourd'hui, et où sont ses limites ?** Voir
[`CAPACITES.md`](CAPACITES.md).

## Comment ça marche

1. Un mod Skyline (`smash_rl_bridge`, Rust) lit l'état du match dans le jeu.
2. Python lit cet état, choisit une action et entraîne le réseau.
3. Python envoie l'action à une manette virtuelle ajoutée à Ryujinx
   (`ryujinx_patch`).
4. `FSmashRL` est une interface Windows facultative pour lancer les scripts.

## Ce que tu dois fournir toi-même

Rien de tout cela n'est dans ce dossier, et il ne faut pas l'y ajouter :

- ton propre jeu Super Smash Bros. Ultimate et sa mise à jour (le projet a
  tourné avec la **13.0.4**) ;
- les clés et le firmware de ta propre console ;
- Skyline et le plugin smashline.

## Installation

### 1. Outils

- Windows 10 ou 11 en 64 bits
- Python 3.13
- SDK .NET 9
- Rust, avec [cargo-skyline](https://lib.rs/crates/cargo-skyline) :
  `cargo install cargo-skyline`

### 2. Ryujinx 1.3.3 modifié

Suis [`ryujinx_patch/README.md`](ryujinx_patch/README.md). Configure ensuite ce
Ryujinx avec tes clés, ton firmware, ton jeu et sa mise à jour, et vérifie que le
jeu démarre normalement.

### 3. Mod Skyline

1. Installe [Skyline](https://github.com/skyline-dev/skyline) et le plugin
   [smashline](https://github.com/HDR-Development/smashline)
   (`libsmashline_plugin.nro`) pour le jeu.
2. Compile le mod :

   ```
   cd smash_rl_bridge
   cargo skyline build --release
   ```

3. Copie
   `target\aarch64-skyline-switch\release\libsmash_rl_bridge.nro` dans
   `%APPDATA%\Ryujinx\mods\contents\01006A800016E000\romfs\skyline\plugins\`.

Garde le `Cargo.lock` : il fixe les versions qui compilent. Si la compilation
bloque, `smash_rl_bridge/BUILD.md` contient des pistes.

### 4. Python

À la racine du projet :

```
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 5. Réglages

Dans `config/default.yaml`, remplace les deux chemins `C:/CHEMIN/VERS/...` :
`ryujinx_path` et `rom_path`.

Dans Ryujinx, **Joueur 1 = SmashRL Virtual Gamepad**.

Dans le jeu, les réglages doivent correspondre à `config/default.yaml` :

- mode Vies, 99 vies, sans limite de temps (`mode`, `stock_count`, `time_limit`) ;
- un CPU en joueur 2, de niveau 3 (`curriculum.cpu_level` est une simple
  étiquette : le niveau se règle à la main dans le jeu) ;
- dangers des stages désactivés, et pas Town & City (plateformes mobiles) ;
- commandes par défaut : ZL = bouclier, R = saisie, X et Y = saut.

### 6. Vérifier, puis lancer

```
python main.py --mode test
python main.py --mode train
```

Ferme tout autre Ryujinx avant. Le programme ouvre le jeu : lance le match
toi-même, l'IA démarre une fois en combat. `python main.py` sans option affiche
un menu.

### 7. Interface FSmashRL (facultatif)

```
cd FSmashRL
dotnet build -c Release
bin\Release\net9.0-windows\FSmashRL.exe
```

FSmashRL lance `py -3.13`, donc le Python du système. Pour utiliser celui du
`.venv`, change la commande Python dans Fichier > Paramètres.

## Aller plus vite

- **Vitesse du jeu** : dans Ryujinx, un VSync personnalisé au-dessus de 100 %
  accélère le jeu. Voir les commentaires de `frame_skip` dans
  `config/default.yaml`.
- **Plusieurs jeux en parallèle** : passe `emulator.instances` à 2, ferme
  Ryujinx et lance `preparer_instances.bat 2`. Ce script copie ton dossier
  Ryujinx, clés comprises : ne partage jamais ces copies.

## Bon à savoir

- Aucun modèle entraîné n'est fourni : l'IA repart de zéro.
- Le mod et Python doivent avoir la même version de protocole (19), et la manette
  aussi (2). Si tu modifies une structure partagée, change les deux côtés.
- Une observation compte 597 valeurs. Changer cette taille rend les anciens
  modèles incompatibles.
- Pour jouer au clavier à la place de l'IA : `python manette_clavier.py`.

## Où en est le projet

L'IA (Captain Falcon) gagnait environ 54 % des vies contre un CPU de niveau 3
après 46 900 épisodes. Prochaine piste : elle meurt surtout en tombant hors du
terrain, souvent à cause d'actions longues lancées au-dessus du vide.

## Dossiers

| Dossier ou fichier | Rôle |
|---|---|
| `ai/` | Réseau, PPO, boucle d'entraînement |
| `env/` | Environnement, récompenses, self-play |
| `emulator/` | Lancement de Ryujinx, manette, lecture du mod |
| `smash_rl_bridge/` | Mod Skyline (Rust) |
| `ryujinx_patch/` | Fichiers à ajouter à Ryujinx |
| `FSmashRL/` | Interface Windows |
| `config/` | Réglages et données des personnages |
| `diag_*.py`, `tools/` | Outils de diagnostic |
| `scrape_*.py`, `ssbwiki_scraper.py`, `extract_*.py` | Fabrication des données |

## Licence

SmashRL est distribué sous licence **GNU GPL version 3** (GPL-3.0), texte complet
dans [`LICENSE`](LICENSE). Tu peux l'utiliser, le modifier et le redistribuer. Si
tu en distribues une version modifiée, elle doit rester sous GPL-3.0, avec son
code source.

Certaines données viennent d'ailleurs et gardent leurs propres conditions :

- `config/characters.yaml` : notes tirées de SmashWiki (CC BY-SA) et données
  d'ultimateframedata.com ;
- `config/smashtuces_techniques.yaml` : wiki Fandom Smashtuces ;
- `config/acmd_hitboxes.json`, `config/hurtboxes.yaml`,
  `config/special_motions.json` et `smash_rl_bridge/src/hurtbox_table.rs` :
  valeurs numériques issues de données extraites du jeu.

`ryujinx_patch/` s'ajoute au code de Ryujinx, qui a sa propre licence.
