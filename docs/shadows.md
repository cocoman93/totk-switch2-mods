# Better shadows

Mods: `shadows-farther`, `shadows-better`

Further away, trees and rocks in this game have no real shadow, only a soft dark spot on the ground. These mods give them real ones, twice as far from you.

![A tree and logs: original, shadows-farther and shadows-better](img/shadows-crop.jpg)

A tree and a stack of logs below Link while gliding, at full size: the original, `shadows-farther` and `shadows-better`.

![The whole picture, original and shadows-farther](img/shadows.jpg)

The whole picture at the same moment.

## Good to know

- **Start with `shadows-farther`.** It makes nearly all of the difference, works from the Cheats menu and needs no changed game file. `shadows-better` has the same reach and slightly finer edges.
- Both take effect when the game starts. After switching `shadows-farther` in the Cheats menu, **restart the game**.
- With 4K, make `shadows-better` for that size: `--picture 3840x2160` (see below).
- Not checked yet: caves, the Depths and shrines.

## Make and use it

`shadows-farther` comes with `totkmods.py code`, like most mods. `shadows-better` needs your own dump of the game, because it also changes the game's memory settings:

```bash
python3 totkmods.py shadows --romfs <RomFS.img> --nxnative <nxnative folder> --out mods
```

If you also use a picture size mod, name its size, so that the memory is enough for both:

```bash
python3 totkmods.py shadows --picture 3840x2160 --romfs <RomFS.img> --nxnative <nxnative folder> --out mods
```

Both mods then contain the same memory file. Put the shadow mod first in `env.txt`, because the first folder wins:

```
DM_ROMFS_OVERLAY=<full path>/mods/shadows-better/romfs:<full path>/mods/picture-3840x2160/romfs
```

## What it costs

Little. In our replays the game sent 3 to 4 % more drawing commands. `shadows-better` also moves 3 to 4 % more picture data.

## How it works

The sun's shadows are drawn into four maps. The first covers the ground around Link, each further one a larger area with less detail. The mods change the numbers behind them:

| | Original | Mod |
|---|---|---|
| Smallest thing that casts a shadow in the last map | 50 m | 8 m |
| The third map ends at | 120 m | 240 m |
| The last map ends at | 450 m | 900 m |
| The first map ends behind Link at | 3 m | 6 m |
| Size of each map (`shadows-better` only) | 1024 to 1440 pixels, depending on the zoom | always 2048 |

The first number matters most. A tree is smaller than 50 m, so in the original it never gets into the last map, and the game puts a soft spot under it instead.

The game sets these numbers once when it starts and again when you change between the surface and other places, so most of them are changed twice (`main+0xb71b48` to `main+0xb73e48`, and `main+0x6bb864` to `main+0x6bb880`). The map size is one instruction at `main+0x929208`. The larger maps need 72 MB more memory, which the changed `HeapDef` file provides.

Code: `shadow_patch` and `heap_data` in [totkmods.py](../totkmods.py). [How the pictures were made](how-the-pictures-were-made.md).
