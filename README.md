# Tears of the Kingdom (Switch 2 Edition): picture mods

Sharper, farther, wider: picture mods for **The Legend of Zelda: Tears of the Kingdom - Nintendo Switch 2 Edition, version 1.4.3**, made and tested with [nxnative](https://github.com/seedds/nxnative) on a Mac.

![Link on a sky island, original and full resolution](docs/img/full-resolution-link.jpg)

Link on a sky island, enlarged 2 times. Left: the original at a moment when it had lowered its resolution. Right: the `full-resolution` mod.

Click a mod for before and after pictures, tips and how it works.

| Mod | What it does | Cost |
|---|---|---|
| [`full-resolution`](docs/full-resolution.md) | The game never lowers its resolution. **Start with this one** | slower in heavy scenes |
| [`picture-3840x2160`](docs/picture-4k.md) | Real 4K instead of 1440p in docked mode | 2.25 times the pixels |
| [`shadows-farther`, `shadows-better`](docs/shadows.md) | Trees and rocks keep real shadows twice as far away | 3 to 4 % more to draw |
| [`textures-sharper`, `textures-sharpest`](docs/textures.md) | Rock, ground and cloth keep their detail further away | hardly any |
| [`grass-1.5x`, `grass-2x`](docs/grass.md) | Grass reaches 1.5 or 2 times as far | more work in fields |
| [`picture-3360x1440`, `picture-2560x1600`](docs/picture-shapes.md) | 21:9 and 16:10: see more of the world, with the HUD at the edges or in the middle | 1.3 and 1.1 times the pixels |
| [`render-scale-75`, `render-scale-50`](docs/render-scale.md) | Draws the 3D picture smaller, the HUD stays sharp. Use it with `full-resolution` | less work for the graphics chip |
| [`model-detail-2x`, `model-detail-4x`](docs/model-detail.md) | Detailed models stay visible further away (barely noticeable) | none |

Use at most one mod of each kind. Different kinds work together.

They only fit version 1.4.3 (title `0400F2C0115B6001`, build `6FC84352F8FF2990`). The build ID in each file keeps it from being applied to another version.

Tested on an Apple M4 Max in docked mode. Most of them hold 60 fps there; 4K is at the limit and has drops. Not tested: handheld mode, iPhone and iPad, slower Macs, a real Switch 2. More about the tests: [how the pictures were made](docs/how-the-pictures-were-made.md).

## Make the mods

You need Python 3. The picture sizes and `shadows-better` also need your own dump of the game, a copy of the nxnative source folder and two packages (`python3 -m pip install zstandard lz4`).

```bash
python3 totkmods.py code --out mods
python3 totkmods.py picture 3840x2160 --romfs <RomFS.img> --nxnative <nxnative folder> --out mods
python3 totkmods.py shadows --picture 3840x2160 --romfs <RomFS.img> --nxnative <nxnative folder> --out mods
```

`picture` takes any shape between 1.2:1 and 2.5:1, from 1280 to 7680 pixels wide, if both numbers can be divided by 8. In `shadows`, name the picture size you use, or leave `--picture` out if you use none. Both write changed copies of game files (one to four) into the mods folder: those are for you only, do not share them. After an nxnative build, `RomFS.img` is in `<title ID>_build/extract/v0/`.

## Use them in nxnative

**The easy way (Mac):** copy `mods/cheats/6FC84352F8FF2990.txt` to `~/Library/Application Support/nxnative/0400F2C0115B6001/cheats/` (create the `cheats` folder if it is missing). Start the game and switch the mods on and off in the **Cheats** menu while you play. The texture and shadow mods change only after you restart the game. Picture sizes and `shadows-better` cannot be switched this way.

**Built into the app:** run the packing script in your nxnative folder, with one `--exefs-patches` for each mod.

```bash
python3 scripts/build_ipa_from_nsp.py --platform mac-app \
  --exefs-patches "<full path>/mods/picture-3840x2160/exefs" \
  --exefs-patches "<full path>/mods/full-resolution/exefs" \
  "<game>.nup"
```

Picture sizes and `shadows-better` also need their RomFS folders when the game starts. Put this line into `~/Library/Application Support/nxnative/0400F2C0115B6001/env.txt`, with the shadows first if you use both:

```
DM_ROMFS_OVERLAY=<full path>/mods/shadows-better/romfs:<full path>/mods/picture-3840x2160/romfs
```

Using something other than nxnative? See [other platforms](docs/other-platforms.md).

## Credits

The model detail patch is a port of the Switch 1 patch in [MacNativeGames](https://github.com/ly05010419/MacNativeGames) (MIT). The places the grass distance changes were found with the help of [totk-pc-recomp PR #1697](https://github.com/valentderah/totk-pc-recomp/pull/1697).

This repository contains no game files. It is a fan project, not affiliated with or endorsed by Nintendo.
