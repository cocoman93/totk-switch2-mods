# Grass distance

Mods: `grass-1.5x`, `grass-2x`

In open fields the grass ends at a visible line, and behind it the meadow is a flat green surface. These mods move that line away from you, to 1.5 or 2 times the distance.

![Gliding over Hyrule Field, original and grass 2x](img/grass-day.jpg)

The same moment, gliding over Hyrule Field at noon. Look at the slope in the middle of the picture: with the mod it is covered in grass.

![The slope in the middle distance: original, 1.5x and 2x](img/grass-day-crop.jpg)

The slope from the picture above, at full size: original, 1.5x and 2x.

![Standing in the grass at night, original and grass 2x](img/grass-night.jpg)

At ground level. In the original the grass gets short and thin behind the fire; with the mod it stays tall and dense much further up the hill.

## Good to know

- **Start with 2x.** If your computer struggles in fields, take 1.5x.
- It changes grass and other low plants. Trees, rocks and buildings stay as they are.
- When you zoom in, for example with the camera or the bow, 2x reaches a little less than twice as far.
- You can switch it while playing, in the **Cheats** menu.

## What it costs

On the daytime glide the game sends 29 % more drawing commands to the graphics chip with 1.5x, and 58 % more with 2x. The M4 Max still holds 60 fps.

In a foggy forest full of undergrowth, an earlier test counted 39 % more with 2x.

## How it works

The game has set distances at which grass thins out and ends, and divides them by a detail factor of the current camera. Zooming in makes that factor smaller, which is why grass reaches further through a scope. The mod divides the factor itself by 1.5 or 2 wherever the grass code reads it, and the distances grow by the same amount.

The factor is read in 25 places in build `6FC84352F8FF2990`: in the code that picks the grass patches, builds them and fades them out, and in two other plant systems. Each place jumps to a few new instructions that repeat the read, divide, and jump back. No other register is changed. The game never lets the factor go below about 0.245; that limit stays and is the reason for the shorter reach when zoomed in.

A PC port of the Switch 1 version does the same ([totk-pc-recomp PR #1697](https://github.com/valentderah/totk-pc-recomp/pull/1697)); its list of places was the map for finding these.

Code: `grass_distance` in [totkmods.py](../totkmods.py). [How the pictures were made](how-the-pictures-were-made.md).
