# Sharper textures

Mods: `textures-sharper`, `textures-sharpest`

Rock, ground, bark and cloth look blurry in this game long before they are far away. These mods let the game use the more detailed versions of its textures for longer.

![Meadow ground, original, sharper and sharpest](img/textures-ground.jpg)

The ground below Link while gliding over Hyrule Field, at full size: original, sharper and sharpest.

![The boulder on Link's back, original and sharpest](img/textures-boulder.jpg)

The boulder Link carries, enlarged 3 times.

![A hillside, original and sharpest](img/textures-hill.jpg)

A hillside in the distance, enlarged 2 times.

## Good to know

- **Start with `textures-sharpest`.** If fences, gratings or fabric shimmer when the camera moves, take `textures-sharper`.
- The mod does not add new textures. It shows more of what the game already has.
- It combines well with 4K and full resolution.
- In the Cheats menu it takes effect **after you restart the game**, because the game sets its textures up once at the start.

## What it costs

Nothing we could measure. The game draws exactly the same things.

## How it works

Every texture is stored in several sizes, from full detail down to a few pixels. The graphics chip picks one by distance. The choice can be shifted with a number called LOD bias, and the mod lowers it by 0.5 (sharper) or 1 (sharpest).

The game builds its texture settings ("samplers") in one function and reads the bias there, at `main+0x2fabf8`. The mod hooks that read and changes the bias only for samplers that

- repeat the texture, as surfaces do,
- filter smoothly, switch between the stored sizes and may use more than one of them,
- do not compare depths, as shadows do, and do not look for a minimum or maximum.

The first rule matters. With the bias on every smooth sampler, the colours shift towards red. It was strongest on a sky island: the darkest parts of the picture had about 70 % more red, the whole picture about 11 %. The game also keeps data in textures, probably the ambient light among them, and reads it at a chosen blur level on purpose. Those samplers do not repeat, so they now keep the game's own setting, and the colours stay the same as in the original.

Code: `textures` in [totkmods.py](../totkmods.py). [How the pictures were made](how-the-pictures-were-made.md).
