# What the AI can do

[Français](CAPACITES.md) | **English**

As of December 26, 2026, after about 46,900 episodes (one episode = one stock).

**In short:** the AI plays Captain Falcon on its own and wins slightly more than
one stock in two against a level 3 CPU. That is beginner level: it fights, but it
still falls off the stage too often.

No trained model comes with the code. These results are from the original
training: a new installation starts from scratch.

## Measured results

Share of stocks won by the AI against a level 3 CPU:

| Date | Stocks won | Stocks played |
|---|---|---|
| Night of December 22 to 23 | 43 % | 2,596 |
| December 25, 8:00 am | 45.7 % | 2,976 |
| December 26, 2:37 am | **53.8 %** | 3,152 |

Between these measurements, settings changed and bugs were fixed, so the progress
does not come from learning alone. The last score was flat: it was no longer
rising.

## What it can do

- **Play unaided**: it goes through stocks and matches by itself once the match
  has been started.
- **Attack effectively**: in an in-game measurement on December 25, it dealt more
  damage to the level 3 CPU than it took.
- **Use its full set of actions**: do nothing, attack, special, jump, short hop,
  shield and grab, with 17 stick positions.

## What it sees

For each decision, it receives 597 values read from the game, not the image:

- positions, speeds, damage and state of both players;
- hitboxes and hurtboxes, including hitboxes about to appear;
- frame data of the current move: when each player can act, advantage on shield;
- projectiles and items, up to 5 at a time;
- the characters in play, with their physical attributes;
- the opponent's habits: shielding, aggression, going to the ledge.

Seeing a piece of information does not mean the AI has learned to use it well.

## What it cannot do yet

- **Recover to the stage reliably.** This is its biggest flaw: about three deaths
  in four are falls (58 out of 76 in one measurement). Most often, it starts a
  long action over the void, such as an air dodge or a Falcon Punch. Sometimes it
  uses its up-B too late.
- **Beat a stronger CPU.** Level 3 is not mastered yet. The target set for moving
  to level 4 is 60 % of stocks won.
- **Beat a human.** No result has been measured against a player.
- **Play other characters.** The code is designed for the whole roster, but the
  results above are for Captain Falcon only.
- **Land real combos.** Combos are described for 17 characters, including 17 for
  Falcon, and rewarded during training. Nothing proves that the AI has learned
  them.
- **Charge a move.** Attacks and specials are released after a few frames: no
  charged smash attacks and no held specials.
- **Recognize every projectile.** Some are not detected, such as Link's boomerang
  or Samus's missiles. It also cannot tell who a projectile belongs to.

## Tools included, with no proven gain

- **Self-play**: the AI can face older versions of itself. It works in the game,
  but it is off by default.
- **Imitation**: it can learn from matches played by a human.
- **Replays**: the conversion works on a recent replay, but many replays desync
  during playback. This lead is on hold.

## Next steps

1. Reduce falls: prevent long actions over the void and trigger up-B earlier.
2. Go past 60 % against the level 3 CPU, then move up level by level.
3. Add a "held special" button.
4. Train other characters.
