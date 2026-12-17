# 21:9, 16:10 and other shapes

Mods: `picture-3360x1440` (21:9), `picture-2560x1600` (16:10), or any size you choose

These mods fill screens that are not 16:9. You see more of the world, and nothing is stretched or cut off.

![The same place in 16:9 and 21:9](img/21x9.jpg)

The same place in 16:9 and 21:9: more to the left and right.

![The same place in 16:9 and 16:10](img/16x10.jpg)

The same place in 16:9 and 16:10: more above and below. This is close to the shape of a MacBook screen.

## Map and menus

![Map and inventory at 21:9](img/21x9-menus.jpg)

At 21:9 the map and the menus stay 16:9 in the middle. Beside the menus the picture is black. Beside the map you can see leftover pieces of it. The HUD (hearts, minimap) also keeps its place in the middle instead of moving to the edges.

![Map and inventory at 16:10](img/16x10-menus.jpg)

At 16:10 the map and the menus look normal, with thin, nearly black bars at the top and bottom.

## Good to know

- Pick a size that matches your screen's shape. For 3440x1440 monitors use `3440x1440`, for 5120x2160 use `5120x2160` if your computer can handle it.
- Every shape between 1.2:1 and 2.5:1 can be made, from 1280 to 7680 pixels wide, as long as both numbers can be divided by 8. 32:9 is too wide. Only 3360x1440 and 2560x1600 were tested.
- It is made for docked mode. Do not use it in handheld mode: that was not tested, and parts of the mod are active there too.
- It cannot be switched in the Cheats menu.
- Cutscenes were not checked. They may show things at the edges that are normally out of view.

## What it costs

3360x1440 has 31 % more pixels than the original, and 2560x1600 has 11 % more. A wider view also means more to draw: in the same part of the replay, the game sent about 15 % more drawing commands in 21:9 and 9 % more in 16:10. The M4 Max held 60 fps with both.

## How it works

On top of the three changes described for [4K](picture-4k.md#how-it-works), the shape needs four more:

1. **The camera's shape.** The two places that copy a camera's width-to-height ratio (`main+0x6e0748`, `main+0xc3d56c`) get the new one. Only cameras that were 16:9 change. Others draw into textures and keep theirs.
2. **The camera's angle,** for pictures taller than 16:9. Left and right stay as they were, and the vertical angle grows (`main+0x6e0714`, `main+0xc3d53c`).
3. **The HUD's canvas.** Layouts are drawn for 1920x1080. The mod makes that canvas wider or taller (`main+0x35a65c`), so the HUD keeps its proportions in the middle.
4. **The screen layer.** The game asks the system for a layer without naming a size, which gives 16:9. The mod makes it ask for the size it wants (`main+0xc104a4`), through a function the system already offers. nxnative then shows the picture in that shape.

Code: `picture` in [totkmods.py](../totkmods.py). [How the pictures were made](how-the-pictures-were-made.md).
