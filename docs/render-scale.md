# Render scale

Mods: `render-scale-75`, `render-scale-50`

These give the graphics chip less work, at the price of a softer picture. The 3D picture is drawn at 75 % or 50 % of its width and height and scaled up. Hearts, map and text stay sharp.

![Gliding over Hyrule Field, original and 50%](img/render-scale.jpg)

The same moment in the original and at 50 %.

![Paraglider: original, 75% and 50%](img/render-scale-crop.jpg)

The paraglider from the picture above, at full size: original, 75 % and 50 %.

![Text and symbols: original, 75% and 50%](img/render-scale-hud.jpg)

Text and symbols, at full size, are the same in all three. Only the grass behind them gets softer.

| | Docked 3D size | Pixels |
|---|---|---|
| Original | 2560x1440 | 100 % |
| 75 % | 1920x1080 | 56 % |
| 50 % | 1280x720 | 25 % |

## Good to know

- **Always use it together with [full resolution](full-resolution.md).** On its own, the game still lowers the resolution on top of it. At 75 % we then saw sizes down to 1440x808 instead of 1920x1080.
- Try 75 % first. At 50 % the picture is clearly soft.
- You can switch it while playing, in the **Cheats** menu.

## What it saves

The data the graphics chip moves for each frame drops by 42 % at 75 % and by 70 % at 50 %. Slower computers should gain the most. The M4 Max holds 60 fps either way, so we could not measure a gain in frame rate.

## How it works

One function works out the size of every 3D view: the screen's size times a scale (`main+0x868214`). The mod hooks the two multiplications at `main+0x8682b8`, multiplies both results by 0.75 or 0.5, and lets the function go on. The game then rounds the size as usual. The HUD is not one of these views and keeps its size.

Code: `render_scale` in [totkmods.py](../totkmods.py). [How the pictures were made](how-the-pictures-were-made.md).
