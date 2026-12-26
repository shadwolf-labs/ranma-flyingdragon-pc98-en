# Ranma ½: Legend of the Flying Dragon (PC-98) — English Translation

An English fan translation of *Ranma ½: Hiryuu Densetsu* (らんま1/2 飛龍伝説, Bothtec / Quest / Micro Vision, 1991) for the NEC PC-98,
by **shadwolf-labs**. An icon-driven adventure with simple fights, after the anime: Happosai is on the loose again, and when his
Weakness Moxibustion leaves Ranma as weak as a kitten, only a mountain temple and the Hiryu Shoten Ha can help.

**Also known as:** Ranma 1/2 Hiryu Densetsu, Ranma Nibunnoichi: Hiryuu Densetsu. **Platform:** NEC PC-98 (PC-9801 / PC-9821).

**Current version: 1.0** (26 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![The title menu](screenshots/menu.png)

![The opening](screenshots/opening.png)
![Good morning, Ranma](screenshots/choice.png)

![Genma's alarm clock](screenshots/firecrackers.png)
![Shampoo introduces the characters](screenshots/profile.png)

![Facing Happosai](screenshots/happosai.png)
![A fight](screenshots/fight.png)

## Translated

- The whole story, all four chapters: about 6,900 lines
- All menus, places, items, fights, settings, and the save and load screens
- The character introductions, the opening, the ending, the credits and the music mode
- The pictures with Japanese writing that matters: title and logo, name plates, shop signs, Genma's panda signs, notes, letters and diagrams
- A credit line on the title screen

Names follow the official English releases by Viz (Happosai, Cologne, Mousse, Ukyo ...). Not translated: small street signs in the
backgrounds.

## Patching

This patch is for the **hard disk version** of the game. The floppy version is not supported.

| Your disk image | Patch |
|---|---|
| `Ranma 1-2 - Hiryuu Densetsu.hdi` | `Ranma.Hiryuu.Densetsu.PC-98.English.1.0.xdelta` |

Apply it with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher. Your file name may differ; the
checksums are what counts. The game writes its saves to the hard disk, so an image you have played on will not match: patch a clean copy.

Checksums before patching:

| Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|
| 20,955,136 | 82DBCD80 | baa7202373d1ece57d6aebc994ee49c8 | f7f9000a29e64d7933b130c761e140acdb96419f |

After patching (English 1.0):

| Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|
| 20,955,136 | 70597601 | 91569b90616d038c40024ff3a1f31b28 | 20888322bab939875b5a72dc4ae4de52e83a9f55 |

## Playing

Start the machine from the hard disk image. If a Japanese disk menu appears, press Enter; the game then starts by itself. Enter also
skips the opening.

| Mouse | Keyboard | What it does |
|---|---|---|
| Left button | Enter | choose, next text |
| Right button | Esc or Space | makes the pointer jump to the icons |
| Move | Number pad | moves the pointer |

- **Icons at the top left:** the eyes look around, the bag shows your belongings, the shoes take you somewhere else.
- **To save or load,** click the kitten: the icons change to load, save and settings (text speed, music on / off). The panda changes
  them back.
- **There are three save slots.** The matching image already has three old saves in them; you can load them or save over them.
- **Meet the characters** in the title menu introduces the cast.

## Notes

- Tested in DOSBox-X. Not yet tested in Neko Project 21/W or on a real PC-98.
- The staff names in the credits are our best reading of the Japanese.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, NumPy, Pillow; Windows fonts for the
pictures). No game data is included in this repository. Put `Ranma 1-2 - Hiryuu Densetsu [HD].zip` with the disk image in the project
folder and run `python -X utf8 tools/unpack.py`, `python -X utf8 tools/build.py` and `python -X utf8 tools/image.py`; the English image
appears in `work/image/`. The texts are in [`text/`](text/); [`NOTES.md`](NOTES.md) describes the game's formats.

## Credits

Translation and tools by shadwolf-labs.

*Ranma ½* © Rumiko Takahashi / Shogakukan / Kitty / Fuji TV, game by Bothtec / Quest / Micro Vision 1991. This is an unofficial fan
translation; it contains no game data.
