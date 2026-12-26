# Technical findings (feasibility study, 2026-12-25)
**[proved]** = checked on the data or by running the game, **[likely]** = strong inference, **[open]** = unknown.

## What is in the folder
- **[HD].zip**: hard disk image with MS-DOS and the installed game (RANMA/, 673 files). **Base for our work.** Runs from a plain folder.
- **[FD].zip**: 8 floppies. 2-8 are normal disks with the same files. Floppy 1 (start, program, opening) has a layout of its own; its files are all in the HD version.
  alts/: second copies; disk 2 differs only in the saves, disk 1 in many places [open why].
- All in Japanese. README.DOC on disk 8: three unused pictures and a viewer were put there for the players.
- STARTUP.COM runs OPENING.APL, MAIN.APL (the game), ENDING.APL: ordinary MS-DOS programs under another name, not packed.

## Running it
- DOSBox-X, straight from a folder, no PC-98 ROMs and no DOS disk needed [proved, Linux build 2024.03]:
  `dosbox-x -conf tools/dosbox-x.conf -c "mount c work\en" -c "c:" -c "startup"`. **Enter** skips the opening, starts a new game and moves the text on [proved].
- The MSX edition of this game is reported to refuse changed disks. Nothing like that seen here: our changed MAIN.APL and scenes run from a folder. Floppy version: [open].

## Scenes (SCENE_xx.COM)
- Not programs: a small C-like language run by MAIN.APL. All 80 commands, operands and jumps: header and tables of tools/script.py.
  [proved: all 77 decompile without gaps in the commands, rebuild byte for byte, and keep their structure when every text is made longer]
- SCENE_00 title menu, 02 disk requests and chapter titles, 03 chapter openings and character introductions, 04 saving, 05 fights [likely], 1x-4x chapters 1-4, Bx [open].
- Texts are printed by command 8E and sit in the middle of the commands: JIS codes with 60h added to the first byte (a normal search finds nothing).
  Marks: F1 empty the window, F2 / F3 letter style off / on, F4 wait for a key and empty, F5 step back, F6 new line, F7 poll the keys.
- Counts: 12,454 printed texts, **8,425 different, about 98,000 characters**: over twice Gatchaman. Many are pieces of one line: read them in order in script.tsv.
- **Tables of addresses in the data** are recognised by a rule (script.tables()), not by certainty [likely; opening scenes with moved texts run]. If a menu or fight in a
  rebuilt scene misbehaves, look there first.
- 256 more texts are in the scenes' data (title menu, chapter titles, rooms, items, choices, fights): fields of fixed length, tools/tables.py lists them.

## English texts: ENGLISH.DAT [proved in the game]
- Addresses have 14 bits, so a scene can't be bigger than 16,384 bytes, and several are nearly full. Way out: **nothing in a scene moves or grows.** The first 3 bytes of the
  Japanese text become a pointer (E0-EF, b1, b2: counted in base 255; these first bytes never occur in Japanese texts) into the new file ENGLISH.DAT, which holds all English texts.
- tools/english.asm (426 bytes) sits in MAIN.APL in place of code that is never used; exe.py puts it in and changes 8 places. Longest text 744 bytes.
- Three letters of 8 dots stand in one cell of 24 dots. Letters a line: main window 36 (8 lines), opening 42, introductions 60, chapter card 51, settings 45, slots 33.
- Marks keep their meaning; build.py wraps the lines, adds the marks at the end of a text by itself and checks marks, letters and lengths. The same Japanese by the same person
  inherits its English unless a line of its own is given (text/story/*.txt; form of the files: docs/STYLE.md).
- Numbers the game prints itself are still full-width digits [open where they show].

## Texts inside the programs [ending, credits proved; error messages and music mode not seen running]
- text/programs.txt, tools/programs.py: in place, never longer. ENDING.APL draws plain ASCII itself (12-dot letters under the pictures, 8-dot letters in the credits).
- The readings of the staff's names are the usual ones for the characters, not confirmed anywhere [guess]; 前田自由 is the least certain.
- To see the ending alone: copy ENDING.APL to E.EXE and run it (emu.py: RUN="copy ENDING.APL E.EXE;E").

## Pictures [proved: all read and packed again without a difference; shown in the game: title, logo, main screen]
- .ANI (456 files, MAIN.APL), tools/ani.py: words frames, size, x, y, width, height; planes in columns, even and odd rows apart; a a n = run, a a 0 n = copy from the left column.
- .A98 (OPENING / ENDING), tools/a98.py: two rows at a time, column by column; a a b n = n times the bytes a, b. BOTHTEC and OPEN023 have another form (no writing in them).
- tools/pictures.py redraws those with Japanese that matters, from drawing instructions (needs the Windows fonts Arial, Comic Sans, Segoe Print, Courier New, Tahoma).
  Left as they are: small street signs in the backgrounds.

## Invisible runs and controls (milestone 1) [proved unless marked]
- tools/emu.py on Windows DOSBox-X 2026.12.01 (private copy in captures/dosbox-x). Quick start: wait 9 s, Enter (skips the opening), 4 s, title menu.
- MAIN.APL reads the mouse hardware itself (interrupt at 0:67BB); while the mouse rests it reads the machine's table of pressed keys at 0:52A (0:63C0):
  Enter = left button, Space / Esc / keypad 0 = right button [0 read in the code only], number pad = move the pointer.
- Data segment = program + 59F40: 2D78 / 2D7A pointer x, y; 2D7C buttons (80h = no left, 20h = no right); 2D7E / 2D80 movement still to be done. Limits 608 x 368.
- Title menu lines: y 290 = new game, 308 = continue, 326 = character introductions.
- Action icons: (41,45) kitten = swaps to the system icons (panda = back) [proved 2026-12-26], (111,45) look, (41,100) belongings, (111,100) go. Right click / Esc / Space only makes the pointer jump (icons, top right panel). System icons:
  (41,45) panda (back), (111,45) load, (41,100) settings (text speed, music on / off), (111,100) save. Three slots. Menus put the pointer on their first line.
- Saves: SAVEDATA.DAT, 33,024 bytes. Slot 1 changed bytes in the first 10 KB. The same save in both builds differed only in one byte repeated 16 times [open what it is].
- Fights: scene 5, called with 62 05 00 n (n = opponent, 3 = Ryoga): menu punch / kick / leg sweep, two bars. A fight can be lost and the story goes on (Ryoga).
- Forms: array 80, by person (14h = Ranma ... 17h = Ryoga): 1 = cursed form [likely; seen for Ryoga]. Fights started from the wrong form hang with garbage, in the original too.
- Sound: 47 s recorded from both builds, the loudness curves agree (correlation 0.99). Not listened to.

## Not tested
Disk changes, playing from floppies, Neko Project 21/W, a real PC-98.
