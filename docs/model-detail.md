# Model detail

Mods: `model-detail-2x`, `model-detail-4x`

**You will hardly notice this one.** The game swaps distant objects for simpler models. The mods keep the detailed ones up to 2 or 4 times as far away, but the Switch 2 Edition already does that generously, so very little is left to gain.

![The far tower, original, 2x and 4x](img/model-detail-tower.jpg)

The best example we found: a Skyview Tower far away, enlarged 3 times. With the mod its roofs keep their shape. Everything else in the picture is the same.

![The whole picture around it](img/model-detail-full.jpg)

This is the whole picture with the 4x mod. The tower is in the yellow box.

In the other scenes on these pages, between 0 and 240 of 8.3 million pixels changed, which is no more than two identical runs differ. Over a whole daytime glide across Hyrule Field, the most we saw was 0.06 % of the picture.

## Good to know

- It costs nothing, so there is no harm in using it.
- If you want fewer things to pop up in the distance, take [farther grass](grass.md) and [sharper textures](textures.md) first. They make a clear difference.
- Places where it may show more, such as villages seen from afar or the Depths, were not tested. If you find one, [tell us](https://github.com/cocoman93/totk-switch2-mods/issues).
- You can switch it while playing, in the **Cheats** menu.

## What it costs

Nothing. Over the daytime glide the game sends 0.2 % more drawing commands at 4x.

## How it works

For every model the game computes its depth in the picture plus an offset from the model's own table, and picks a simpler version for every step further away. The mod multiplies the depth by 1/2 or 1/4 before the offset is added. At 4x, for example, something 400 metres away gets about the model it would get at 100 metres.

The calculation exists 12 times in build `6FC84352F8FF2990`, once on its own (`main+0x1f71db4`) and 11 times copied into other functions. Each copy jumps to a few new instructions and back.

This is a port of the Switch 1 patch in [MacNativeGames](https://github.com/ly05010419/MacNativeGames) (MIT licence), where it was made for version 1.4.3 of the Switch 1 game.

Code: `model_detail` in [totkmods.py](../totkmods.py). [How the pictures were made](how-the-pictures-were-made.md).
