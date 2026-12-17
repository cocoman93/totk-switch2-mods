# 21:9, 16:10 and other shapes

Mods: `picture-3360x1440` (21:9), `picture-2560x1600` (16:10), or any size you choose

These mods fill screens that are not 16:9. You see more of the world, and nothing is stretched or cut off.

![The same place in 16:9 and 21:9](img/21x9.jpg)

The same place in 16:9 and 21:9: more to the left and right.

![The same place in 16:9 and 16:10](img/16x10.jpg)

The same place in 16:9 and 16:10: more above and below. This is close to the shape of a MacBook screen.

## The HUD: at the edges or in the middle

![Hearts and minimap at the edges or in the middle](img/21x9-hud.jpg)

Hearts, minimap, weather and clock sit at the edges of the picture, as in a PC game. If you prefer them closer to the middle, where they are on a 16:9 screen, make the mod with `--hud center`:

```bash
python3 totkmods.py picture 3360x1440 --hud center --romfs <RomFS.img> --nxnative <nxnative folder> --out mods
```

## Map and menus

![Map, inventory and loading screen at 21:9](img/21x9-menus.jpg)

![Map, inventory and loading screen at 16:10](img/16x10-menus.jpg)

The inventory, the quick menus and the save menu fill the whole picture with their blurred background. Their contents stay in the 16:9 middle, so everything keeps its size and distance. The map, the album, the compendium and the loading screen have black areas beside them, or above and below at 16:10.

## Good to know

- Pick a size that matches your screen's shape. For 3440x1440 monitors use `3440x1440`, for 5120x2160 use `5120x2160` if your computer can handle it.
- Every shape between 1.2:1 and 2.5:1 can be made, from 1280 to 7680 pixels wide, as long as both numbers can be divided by 8. 32:9 is too wide. Only 3360x1440 and 2560x1600 were tested.
- It is made for docked mode. Do not use it in handheld mode: that was not tested, and parts of the mod are active there too.
- It cannot be switched in the Cheats menu.
- Cutscenes, shops, the camera and dungeons were not checked. They may show things at the edges that are normally out of view.

## What it costs

3360x1440 has 31 % more pixels than the original, and 2560x1600 has 11 % more. A wider view also means more to draw: in the same part of the replay, the game sent about 15 % more drawing commands in 21:9 and 9 % more in 16:10. The M4 Max held 60 fps with both.

## How it works

On top of the three changes described for [4K](picture-4k.md#how-it-works), the shape needs five more:

1. **The camera's shape.** The two places that copy a camera's width-to-height ratio (`main+0x6e0748`, `main+0xc3d56c`) get the new one. Only cameras that were 16:9 change. Others draw into textures and keep theirs.
2. **The camera's angle,** for pictures taller than 16:9. Left and right stay as they were, and the vertical angle grows (`main+0x6e0714`, `main+0xc3d53c`).
3. **The canvas for menus and HUD.** They are drawn for 1920x1080. The mod makes that canvas wider or taller (`main+0x35a65c`), so everything keeps its proportions.
4. **The screen layer.** The game asks the system for a layer without naming a size, which gives 16:9. The mod makes it ask for the size it wants (`main+0xc104a4`), through a function the system already offers. nxnative then shows the picture in that shape.
5. **The layouts.** The game keeps its menus and HUD in two archives, `UI/LayoutArchive/Common` and `Title`. The mod changes positions and sizes in them: HUD parts move with the edges, blurred backgrounds and fades become as large as the picture, and menus that keep things waiting outside the screen are cut off at 16:9. Only numbers change; the files keep their length.

Code: `picture` and `shape_layouts` in [totkmods.py](../totkmods.py). [How the pictures were made](how-the-pictures-were-made.md).
