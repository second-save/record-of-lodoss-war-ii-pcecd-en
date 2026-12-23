# Record of Lodoss War II (PC Engine CD): English translation

Unofficial English fan translation of **Record of Lodoss War II** (ロードス島戦記II, PC Engine Super CD-ROM², Hudson
Soft, 1994): the English text and the tools that build the patch.

![A talk with King Kashue, a shop and a battle, in English](docs/img/gameplay.gif)

| | |
|---|---|
| ![Title screen](docs/img/title.png) | ![Dialogue](docs/img/dialogue.png) |
| ![Town map](docs/img/town.png) | ![Shop](docs/img/shop.png) |
| ![Potions](docs/img/shop2.png) | ![Camp menu](docs/img/camp.png) |
| ![Battle](docs/img/battle.png) | ![Battle](docs/img/battle2.png) |

**Trailer:** [youtu.be/PWR6J5uwGRM](https://youtu.be/PWR6J5uwGRM)

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository
holds no game data: you need your own dump of the Japanese disc.

**Found a bug?** [Report it](../../issues/new): untranslated text, typos, overflow, crashes.

All the text is in English, but the game has **not been played from start to finish**: the opening, the first
castle and town (talks, shops, temple), the camp menu and a first battle were checked in an emulator, the rest by
tools. The first game is at [record-of-lodoss-war-pcecd-en](https://github.com/second-save/record-of-lodoss-war-pcecd-en).

## Translation status

| Part | Status |
|---|---|
| Dialogue, narration, system and battle messages | English |
| Menus | English |
| Items, spells, monsters, places in the tile font | English, in capitals, shortened to the width of their lists |
| Party names and status words in the status boxes (drawn tiles) | English |
| Intro cast | English |
| Ending staff roll | English, names given name first; **not seen on screen** |
| Title screen | Already in Latin letters in the original |
| Voiced scenes | Japanese voice, no subtitles (the original shows no text there) |

Names follow the official English releases of the franchise (Spark, Kashue, Slayn, Leylia, Neese, Ashram, Wagnard,
Parn, Deedlit, Orson, Shiris...). Honorifics are dropped. See `docs/translation-guide.md`.

## Known issues

- Text is drawn two letters to a 12-pixel cell, so a word after an odd-length name can be followed by a wider gap.
- Numbers inside messages keep the console's own wide digits ("Dealt 13 damage").
- Names in lists are in capitals and abbreviated ("LTHR ARM", "SHT SWD", "RESTR POT", "POTNS").
- The staff roll was translated from the data but not reached in play. Some name readings are best guesses.
- The debug menu left in the game is not translated.

## Patching

The release zip holds two xdelta patches and a `README.txt` with the steps: Track 02 is the data track and Track 11
is its spare copy, so both are patched. Put the results in place of the original tracks and load the original
`.cue`. A single-`.bin` dump or a CHD won't work.

Base image (BIN/CUE, 11 tracks), the tracks the patches apply to:

| Track | File | Size | SHA-1 |
|---|---|---|---|
| 02 | Record of Lodoss War II (Japan) (Track 02).bin | 54,100,704 | 51111c61d9af69a6d455396b10fe616fb487e41f |
| 11 | Record of Lodoss War II (Japan) (Track 11).bin | 53,750,256 | ad39054f0759574e6df730cd2fa9b08be1a9288c |

The other tracks' SHA-1 are in `rom.sha1`. Tested in Mesen 2. Start from a cold boot: savestates made on the
Japanese disc keep the old text.

## What's here

| Path | What it is |
|---|---|
| `script/en.json` | The English text, keyed by a hash of the original string. Translation fixes go here. |
| `docs/translation-guide.md` | Names, terms and style rules. |
| `tools/build.py` | Builds the patched tracks: `extract.py` finds the strings and their pointer tables, `insert.py` lays the English out, `patch.py` adds the two-letters-a-cell font to the text printer, `tiles.py` does the tile-font lists, `plates.py` the drawn name plates, `credits.py` the cast and staff roll. |
| `tools/emu.sh`, `tools/emu.lua` | Headless Mesen 2 harness used for the checks. |
| `tools/release.sh` | Makes the xdelta patches. |

## Building from source

Needs Python 3 with NumPy (and Pillow for the contact sheets), `xdelta3` for the release step, and the original disc.

    ORIG="/path/to/folder with the .cue" python3 tools/build.py    # -> build/disc/
    ORIG="/path/to/folder with the .cue" tools/release.sh 1.0      # -> release/

## Credits

- Hacking, translation and testing: Second Save.
- Made with extensive AI assistance (Anthropic's Claude) for reverse engineering, tools, translation and review.
  Corrections are very welcome.

If you enjoy it: [ko-fi.com/second_save](https://ko-fi.com/second_save)

*Record of Lodoss War* belongs to Group SNE, Kadokawa, Hudson Soft (now Konami) and its other rights holders.
This is an unofficial, non-commercial fan work, not affiliated with or endorsed by them. No pre-patched images,
please.

## Licence

Tools and docs: MIT (see LICENSE). The game itself is not included.
