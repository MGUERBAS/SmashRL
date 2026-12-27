# SmashRL

[Français](README.md) | **English**

An AI that learns to play Super Smash Bros. Ultimate through reinforcement
learning (PPO + LSTM, PyTorch), in the Ryujinx emulator, on Windows.
Project created by Mehdi.

The code comments, the logs and the interface are in French.

**What can the AI do today, and where are its limits?** See
[`CAPABILITIES.md`](CAPABILITIES.md).

## How it works

1. A Skyline mod (`smash_rl_bridge`, Rust) reads the match state inside the game.
2. Python reads that state, picks an action and trains the network.
3. Python sends the action to a virtual gamepad added to Ryujinx
   (`ryujinx_patch`).
4. `FSmashRL` is an optional Windows interface for launching the scripts.

## What you must provide yourself

None of this is in the folder, and it must not be added to it:

- your own copy of Super Smash Bros. Ultimate and its update (the project ran
  on **13.0.4**);
- the keys and firmware from your own console;
- Skyline and the smashline plugin.

## Installation

### 1. Tools

- 64-bit Windows 10 or 11
- Python 3.13
- .NET 9 SDK
- Rust, with [cargo-skyline](https://lib.rs/crates/cargo-skyline):
  `cargo install cargo-skyline`

### 2. Modified Ryujinx 1.3.3

Follow [`ryujinx_patch/README.md`](ryujinx_patch/README.md) (in French; the code
to change is shown there). Then set up this Ryujinx with your keys, your firmware,
your game and its update, and check that the game starts normally.

### 3. Skyline mod

1. Install [Skyline](https://github.com/skyline-dev/skyline) and the
   [smashline](https://github.com/HDR-Development/smashline) plugin
   (`libsmashline_plugin.nro`) for the game.
2. Build the mod:

   ```
   cd smash_rl_bridge
   cargo skyline build --release
   ```

3. Copy
   `target\aarch64-skyline-switch\release\libsmash_rl_bridge.nro` to
   `%APPDATA%\Ryujinx\mods\contents\01006A800016E000\romfs\skyline\plugins\`.

Keep `Cargo.lock`: it pins the versions that compile. If the build fails,
`smash_rl_bridge/BUILD.md` has some leads (in French).

### 4. Python

From the project root:

```
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 5. Settings

In `config/default.yaml`, replace the two `C:/CHEMIN/VERS/...` paths
(`ryujinx_path` and `rom_path`) with your own.

In Ryujinx, set **Player 1 = SmashRL Virtual Gamepad**.

In the game, the settings must match `config/default.yaml`:

- Stock mode, 99 stocks, no time limit (`mode`, `stock_count`, `time_limit`);
- a CPU as player 2, at level 3 (`curriculum.cpu_level` is only a label: the
  level is set by hand in the game);
- stage hazards off, and no Town & City (moving platforms);
- default controls: ZL = shield, R = grab, X and Y = jump.

### 6. Check, then run

```
python main.py --mode test
python main.py --mode train
```

Close any other Ryujinx first. The program opens the game: start the match
yourself, and the AI takes over once the fight begins. `python main.py` with no
option shows a menu.

### 7. FSmashRL interface (optional)

```
cd FSmashRL
dotnet build -c Release
bin\Release\net9.0-windows\FSmashRL.exe
```

FSmashRL runs `py -3.13`, so it uses the system Python. To use the one in
`.venv`, change the Python command in Fichier > Paramètres (File > Settings).

## Going faster

- **Game speed**: in Ryujinx, a custom VSync above 100 % speeds up the game. See
  the comments on `frame_skip` in `config/default.yaml`.
- **Several games in parallel**: set `emulator.instances` to 2, close Ryujinx and
  run `preparer_instances.bat 2`. This script copies your Ryujinx folder,
  including your keys: never share those copies.

## Good to know

- No trained model is included: the AI starts from scratch.
- The mod and Python must use the same protocol version (19), and so must the
  gamepad (2). If you change a shared structure, change both sides.
- An observation holds 597 values. Changing that size makes older models
  incompatible.
- To play with the keyboard instead of the AI: `python manette_clavier.py`.

## Where the project stands

The AI (Captain Falcon) was winning about 54 % of stocks against a level 3 CPU
after 46,900 episodes. Next lead: it mostly dies by falling off the stage, often
because of long actions started over the void.

## Folders

| Folder or file | Role |
|---|---|
| `ai/` | Network, PPO, training loop |
| `env/` | Environment, rewards, self-play |
| `emulator/` | Ryujinx launcher, gamepad, mod reader |
| `smash_rl_bridge/` | Skyline mod (Rust) |
| `ryujinx_patch/` | Files to add to Ryujinx |
| `FSmashRL/` | Windows interface |
| `config/` | Settings and character data |
| `diag_*.py`, `tools/` | Diagnostic tools |
| `scrape_*.py`, `ssbwiki_scraper.py`, `extract_*.py` | Scripts that build the data |

## License

SmashRL is released under the **GNU GPL version 3** (GPL-3.0), full text in
[`LICENSE`](LICENSE). You may use, modify and redistribute it. If you distribute a
modified version, it must stay under GPL-3.0, with its source code.

Some data comes from elsewhere and keeps its own terms:

- `config/characters.yaml`: notes taken from SmashWiki (CC BY-SA) and data from
  ultimateframedata.com;
- `config/smashtuces_techniques.yaml`: Smashtuces Fandom wiki;
- `config/acmd_hitboxes.json`, `config/hurtboxes.yaml`,
  `config/special_motions.json` and `smash_rl_bridge/src/hurtbox_table.rs`:
  numeric values derived from data extracted from the game.

`ryujinx_patch/` is added to the Ryujinx code, which has its own license.
