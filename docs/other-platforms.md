# Using the mods outside nxnative

The mods were made and tested with nxnative on a Mac. The files themselves are not tied to it: they change the game's own code and data, in the formats the Switch modding scene uses. **Nobody has tested them on another platform yet.** If you try one, please [open an issue](https://github.com/cocoman93/totk-switch2-mods/issues) and say how it went.

They only fit the Switch 2 Edition, version 1.4.3. The Switch 1 version of the game is a different program, and every address in it is different.

## The files

`python3 totkmods.py code --out mods` writes:

| File | Format | Used by |
|---|---|---|
| `mods/<mod>/exefs/<mod>.pchtxt` | IPSwitch text patch, readable and commented | nxnative, several emulators, IPSwitch |
| `mods/<mod>/ips/6FC84352F8FF29908D3E708F11BE183A.ips` | IPS32 patch with the same bytes | Atmosphère |
| `mods/cheats/6FC84352F8FF2990.txt` | Atmosphère cheat file with on and off switches | nxnative, Atmosphère |

Picture sizes and `shadows-better` also need a `romfs` folder with changed data files. The generator makes them from your own copy of the game.

Use either the `.pchtxt` or the `.ips` file of a mod, not both.

If your platform uses Atmosphère's folder layout, the usual places are:

```
atmosphere/exefs_patches/<any name>/6FC84352F8FF29908D3E708F11BE183A.ips
atmosphere/contents/0400F2C0115B6001/romfs/...
atmosphere/contents/0400F2C0115B6001/cheats/6FC84352F8FF2990.txt
```

## What to expect

- **4K and more detail cost performance.** The numbers in these pages come from an Apple M4 Max, a fast computer.
- **21:9 and 16:10** ask the system for a screen layer in the new shape. nxnative shows that correctly. What another platform does with it is unknown.
- **Everything else** changes only the game's own calculations and should behave the same wherever the game runs. That is an expectation, not a test result.

## For mod authors

All addresses are offsets in the game's `main` file, build `6FC84352F8FF2990`. New code sits in the unused space after the program code, `main+0x2c9b3a0` to `main+0x2c9c000`, with a fixed area per mod so that they can be combined. The shape mods also store one name at `main+0x36a3800` and change one import entry (`main+0x2cc63b8`). [totkmods.py](../totkmods.py) has every address with a comment, and each mod's page explains its part. You can use all of it under the MIT licence.
