# Candle

An adjustable candle for Blender, new or part burnt, with drips and a twisted wick.

![New, part burnt and nearly finished](images/preview.jpg)

- **Burns down:** one setting melts the top and blackens the wick
- **Runs of tallow** down the sides
- **Dipped or moulded:** from lumpy and tapered to straight and smooth
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Candle.blend`, or append the **Candle** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a ready-made one,** append it from the Hero, Standard or Background file.
3. Give it materials. [Tallow](https://github.com/StoryUniverseStudio/tallow) is made to go with it, and has beeswax too.

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Length, Width, Taper | The size. Dipped candles are thinner at the top |
| Burnt | 0 is new |
| Drips, Drip length | Tallow that has run down the sides |
| Wick length, Wick width, Wick bend | The wick |
| Seed | A different candle for each number |
| Unevenness, Handling | How it was made and used |
| Tallow, Wick | The materials |
| Detail | Hero, Standard or Background |

## Ready-made pieces

| Piece | For |
|---|---|
| New candle 200 | Not yet lit |
| Burnt candle 95 | About half used |
| Candle stub 35 | Nearly finished |

Names, sizes and origins match in every file, so you can swap one level for another.

| Level | File | Faces on Burnt candle 95 |
|---|---|---|
| Hero | `Candle - Hero.blend` | 51,276 |
| Standard | `Candle - Standard.blend` | 1,160 |
| Background | `Candle - Background.blend` | 145 |

![In a brass candlestick](images/candlestick.jpg)

[Candlestick](https://github.com/StoryUniverseStudio/candlestick) holds one. For a flame, see [Flame](https://github.com/StoryUniverseStudio/flame).

## Rebuilding it

The scripts that make these files are in `source`. From this folder, run:

```
blender -b --factory-startup --python-exit-code 1 -P source/build.py
```

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The wooden boards in the pictures are [Wooden board](https://github.com/StoryUniverseStudio/wooden-board) with [Aged pine](https://github.com/StoryUniverseStudio/wood-pine-aged), which use the textures below.

They were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Pine boards | Wood 098 | [ambientCG](https://ambientcg.com/a/Wood098) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-098) | [8K JPG](https://ambientcg.com/get?file=Wood098_8K-JPG.zip) |
| Board ends | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.0.0:** first version
