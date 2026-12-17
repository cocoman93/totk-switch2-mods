# How the pictures and numbers were made

Nothing was retouched. The pictures are only scaled down, cropped and labelled, and one has a yellow box drawn in to show where to look. Crops are shown at full size or enlarged without smoothing, and the text says which.

| | |
|---|---|
| Game | Tears of the Kingdom - Nintendo Switch 2 Edition, version 1.4.3 |
| Computer | Apple M4 Max, macOS 27.2.1 |
| Runs in | [nxnative](https://github.com/seedds/nxnative), docked mode, 3840x2160 output |
| Game settings | none changed, no upscaler or other picture setting in nxnative |

## Same moment, twice

Most pairs show the same moment of the game, once without and once with the mod.

The game was played once, and the button presses were recorded. Replaying them normally never gives the same picture twice: the wind, the clouds and the characters end up somewhere else. So these pairs were made with a special build of nxnative that replays a recording exactly, down to the same frame ([how it works](https://github.com/seedds/nxnative/issues/4025)). It is not part of the normal nxnative.

- **Grass, model detail, render scale:** the replay was stopped one second before the picture, the mod was switched on, and the game went on to the same frame. Everything that differs comes from the mod.
- **Textures, shadows and 4K** have to be on from the start. Their pairs show the same recording at the same frame number. Moving things, such as cloth, leaves or companions, can look different, and the view can be a few pixels off.
- **Full resolution, 21:9 and 16:10** are pictures from normal play in the normal nxnative, taken at the same spot at almost the same time of day. Clouds and plants differ a little.

Two replays without any change differ in up to about 250 of 8.3 million pixels. Differences of that size mean nothing.

## Does it work in the normal nxnative?

Yes. On top of the replays, the mods were tried in the normal nxnative (version `f7e37e30a`, 2026-12-16):

- **Built into the app,** with the map and the menu opened: 4K, 21:9, 16:10, full resolution, 2x grass, 2x model detail, the sharpest textures and the better shadows.
- **In the Cheats menu:** all mods except the picture sizes and `shadows-better`. The shadows were switched on before the start, the others on and off while playing.

None of them crashed. Most ran at 60 fps; the page of each mod says where that is not the whole story.

## How the cost was measured

The time the graphics chip needs for a frame sounds like the obvious number, but it is not reliable on this computer: the chip changes its speed all the time, and two runs that do the same work can differ by 3 ms per frame. That is more than most of these mods cost.

So the pages mostly give numbers that are the same in every run: how many drawing commands the game sends for a frame, and how much data the chip moves for it. For most mods they were averaged over the same daytime glide over Hyrule Field, 1,330 frames. With 21:9 and 16:10 the replay takes a different course after a while, so their numbers come from an earlier part, where all runs still show the same scene. They show how much extra work a mod makes, not how many frames per second you will get.

## Not tested

Handheld mode, iPhone and iPad, slower Macs, other emulators and a real Switch 2.
