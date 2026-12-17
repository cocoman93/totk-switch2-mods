# Real 4K

Mod: `picture-3840x2160`

In docked mode the game draws its 3D picture at 2560x1440 and then scales it up for a 4K screen. This mod makes it draw at 3840x2160 directly, which is 2.25 times as many pixels.

![Trees in the distance, 1440p and 4K](img/4k-far.jpg)

Trees in the distance, enlarged 2 times. With 4K, branches and the ground behind them have more detail. Edges also look harder, because the original is smoothed a little when it is scaled up.

![Link and his paraglider, 1440p and 4K](img/4k-link.jpg)

The paraglider with Link below, enlarged 2 times.

![The whole picture in 4K](img/4k-full.jpg)

The whole picture with the mod, scaled down.

## Good to know

- **Use it together with [full resolution](full-resolution.md).** Otherwise the game may lower the resolution again when it gets busy.
- [Sharper textures](textures.md) make the extra pixels show more.
- It is made for docked mode. Handheld mode, and switching between the two while playing, were not tested.
- Always use both parts, the code patch and the data folder. With only one of them the picture stays at 1440p.
- It cannot be switched in the Cheats menu.
- You can choose any other size, for example 1920x1080 to make the game faster. See [Make the mods](../README.md#make-the-mods).

## What it costs

The graphics chip moves 2.1 times as much data for each frame.

This is the most demanding mod here, and it brings even the M4 Max close to its limit. In five test runs of about two minutes each, together with full resolution, 2x grass and 2x model detail, 90 to 99.8 % of the frames came on time for 60 fps. The rest were drops of one or two seconds, often shortly after the map or menu was closed, and once a drop of more than 20 seconds. A slower Mac will probably not hold 60 fps.

## How it works

Three things decide the size, and all three have to change:

1. **The frame.** The game's start-up code writes a fixed size of 2560x1440 into its graphics settings (`main+0xd53b1c` and `main+0xd53b3c`). Everything else is limited by it. The mod writes the new size there.
2. **The 3D picture.** `ModelSceneExtensionParam`, a file inside `Pack/Bootup.Nin_Ounce_NVN2.pack.zs`, holds the docked size of the 3D picture. The mod changes its four numbers.
3. **The memory.** `System/HeapSize/Product.Nin_Ounce_NVN2.HeapDef.byml.zs` sets how much memory the game reserves for screen-sized textures. The mod grows it in step with the number of pixels; with the larger picture and the old size, the game crashes.

The last two are game files, so this repository cannot contain them. The generator makes the changed copies from your own game.

Code: `picture` and `picture_data` in [totkmods.py](../totkmods.py). [How the pictures were made](how-the-pictures-were-made.md).
