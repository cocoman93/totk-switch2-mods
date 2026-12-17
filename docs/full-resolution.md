# Always full resolution

Mod: `full-resolution`

The game lowers the resolution of its 3D picture when it thinks the graphics chip is too busy. The picture then turns blurry and later sharp again, while hearts and text stay sharp all the time. This mod keeps the full resolution.

![Standing on a sky island, original and full resolution](img/full-resolution.jpg)

Standing on a sky island. At this size the two look alike.

![Trees, original and full resolution](img/full-resolution-crop.jpg)

The trees from the picture above, enlarged 2 times.

![Link, original and full resolution](img/full-resolution-link.jpg)

Link, enlarged 2 times.

## How often it happens

In the scene above, with nobody touching the controls, the original drew only 1480x832 most of the time instead of 2560x1440. That is a third of the pixels. Walking around made no difference. With the mod it was always 2560x1440. We looked once per second:

| | Full size | Smaller | Most common size |
|---|---|---|---|
| Original, standing | 0 of 101 samples | 101 | 1480x832 |
| With the mod, standing | 66 of 66 | 0 | 2560x1440 |
| Original, walking | 0 of 59 (2 unclear) | 57 | 1480x832 |
| With the mod, walking | 59 of 59 | 0 | 2560x1440 |

It depends on the place: elsewhere the original often stays at full size.

## Good to know

- **If you only take one mod, take this one.**
- If your computer drops below 60 fps with it, add [render scale](render-scale.md) 75 %. You get a steady picture at a size your computer can hold.
- You can switch it while playing, in the **Cheats** menu. The difference shows within a few seconds.
- The game's code also has two fixed smaller sizes for special situations. We never saw it use them, and the mod leaves them alone.

## What it costs

More work for the graphics chip, because it now draws all the pixels. On the M4 Max the scene above ran at 60 fps in both cases. With the mod there were three short dips within a minute, each about a third of a second long.

## How it works

Once per frame the game asks one function (`main+0x6b90c0`) whether it should switch to a smaller size. The function answers with a step, or with -1 for "full size". It ends in two places: one returns the step it worked out, and right behind it one returns -1.

The mod replaces a single instruction. The first `ret`, at `main+0x6b92d4`, becomes a `nop`, so the code runs on into the part that answers -1. The rest of the function still runs, and the game's own bookkeeping stays correct.

Code: `full_resolution` in [totkmods.py](../totkmods.py). The pictures of this page come from normal play, a few seconds apart, not from an exact replay: [how the pictures were made](how-the-pictures-were-made.md).
