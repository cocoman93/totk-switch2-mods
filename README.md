# Tears of the Kingdom (Switch 2 Edition): picture mods

Mods for **The Legend of Zelda: Tears of the Kingdom - Nintendo Switch 2 Edition, version 1.4.3** (title `0400F2C0115B6001`, build `6FC84352F8FF2990`). They use the formats Atmosphère and [nxnative](https://github.com/seedds/nxnative) already read: `.pchtxt` code patches, a RomFS folder and a cheat file. Other versions of the game are not supported; the build ID in each file keeps it from being applied to them.

| Mod | What it does | Cost |
|---|---|---|
| `picture-3840x2160` | Renders the docked game in real 4K instead of 1440p | about 2.25 times the pixels |
| `picture-3360x1440` | 21:9: more to see left and right | about 1.3 times the pixels |
| `picture-2560x1600` | 16:10: more to see above and below | about 1.1 times the pixels |
| `full-resolution` | The game never lowers its resolution. Without it, the picture can switch between sharp and blurry | slower in heavy scenes |
| `render-scale-75`, `render-scale-50` | Renders the 3D picture smaller, the HUD stays sharp | faster |
| `model-detail-2x`, `model-detail-4x` | Detailed models stay visible 2 or 4 times as far | more GPU work outdoors |
| `grass-1.5x`, `grass-2x` | Grass reaches 1.5 or 2 times as far | more GPU work in fields |
| `textures-sharper`, `textures-sharpest` | Ground, rock and other surface textures keep more detail. Fine patterns can shimmer more in motion | hardly any |

Use at most one mod of each kind. Different kinds work together.

With 21:9 and 16:10 the HUD, the map and the menus keep their 16:9 shape in the middle of the picture. At 21:9 you can see leftover edges beside the map.

Tested on an M4 Max with nxnative `f7e37e30a` (2026-12-16): all of these ran at 60 fps on a sky island. Not tested: handheld mode, iPhone and iPad, slower Macs, a real Switch 2.

## Make the mods

You need Python 3. The picture sizes also need your own dump of the game, a checkout of nxnative and two packages (`python3 -m pip install zstandard lz4`).

```bash
python3 totkmods.py code --out mods
python3 totkmods.py picture 3840x2160 --romfs <RomFS.img> --nxnative <nxnative folder> --out mods
```

`picture` takes any size from 1.2:1 to 2.5:1. It writes changed copies of two game files into the mods folder: those are for you only, do not share them. After an nxnative build, `RomFS.img` is in `<title ID>_build/extract/v0/`.

## Use them in nxnative

Code patches are built into the app. Give the packing script each mod's `exefs` folder:

```bash
python3 scripts/build_ipa_from_nsp.py --platform mac-app --exefs-patches mods/picture-3840x2160/exefs "<game>.nup"
```

A picture size also needs its RomFS folder when the game starts. Put this line into `~/Library/Application Support/nxnative/0400F2C0115B6001/env.txt`:

```
DM_ROMFS_OVERLAY=<full path>/mods/picture-3840x2160/romfs
```

To switch mods on and off while playing (Mac only), copy `mods/cheats/6FC84352F8FF2990.txt` to `~/Library/Application Support/nxnative/0400F2C0115B6001/cheats/` instead and use the **Cheats** menu. Picture sizes cannot be switched this way, and the texture mods change only after you restart the game.

## Credits

The model detail patch is a port of the Switch 1 patch in [MacNativeGames](https://github.com/ly05010419/MacNativeGames) (MIT). The places the grass distance changes were found with the help of [totk-pc-recomp PR #1697](https://github.com/valentderah/totk-pc-recomp/pull/1697).

This repository contains no game files. It is a fan project, not affiliated with or endorsed by Nintendo.
