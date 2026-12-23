# UMDOOM · Ash Relay

**Developed by OpenAI Codex.** I asked Codex to build a first-person shooter in [엄랭 (umjunsik-lang)](https://github.com/rycont/umjunsik-lang). Codex designed the level, wrote the game and its code generator, and tested the escape route. I'm sharing the result.

![A drone in the sights of the pulse gun in UMDOOM](UMDOOM.png)

## Play on Windows

You'll need Python 3.10 or newer and a terminal with ANSI color support. Windows Terminal works well. No extra Python packages are required.

1. Select **Code → Download ZIP** and extract the archive.
2. Double-click **PLAY.cmd**. Use a terminal at least 80 columns wide and 30 rows tall.
3. Press **1** to switch to the scattergun, then **5** to take out the first drone.

## Escape the relay

Recover core **A** in the west and core **B** in the east. Destroy the guard **G**, then reach the northern exit **E**. For an extra challenge, clear all eight robots before you leave.

```
7  Strafe left     8  Forward     9  Strafe right
4  Turn left       5  Fire        6  Turn right
1  Swap weapon     2  Back up     3  Toggle map
                   0  Quit
```

Each action takes one turn. The map pauses combat. Turns rotate your view by 90 degrees. Press **5** after a win or defeat to play again.

- **LOCK** means you have a clear shot. The pulse gun deals 1 damage with unlimited ammo. The scattergun deals 3 damage per shell.
- **FIRE FROM N IN 2** means an enemy to the north will fire in two turns. Strafe out of its line of sight or take it down first.
- A green **+** restores full health and gives you four shells.

## How it works

The game draws each view with 39 rays, two characters per ray. Walls, robots, weapons and muzzle flashes are all terminal characters.

- [UMDOOM.umm](UMDOOM.umm) runs movement, collision, combat, enemy timing and ANSI rendering.
- [generate.py](generate.py) generates the 엄랭 source, including precomputed ray traversal paths and sprite projections. It isn't needed to play. Running `python generate.py` overwrites `UMDOOM.umm`, so back up any manual edits first.
- [console.py](runtime/console.py) buffers terminal output, reads single digits without Enter and disables the interpreter's default 100,000-step limit for extended play.
- [runtime.py](runtime/runtime.py) is the unmodified [upstream Python interpreter by rycont and contributors](https://github.com/rycont/umjunsik-lang/tree/e973f9d22b9803ee86b53d8e60f1b65ab08c7547/umjunsik-lang-python). Its [MIT license](runtime/LICENSE.txt) is included.

