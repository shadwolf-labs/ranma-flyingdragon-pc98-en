# Ranma 1/2: Hiryuu Densetsu (PC-98) translation - project guide

Our own English translation of the PC-98 game *Ranma 1/2: Hiryuu Densetsu* (Bothtec / Quest / Micro Vision, December 1991, 8 disks): an icon-driven adventure with
simple fights, following the anime. No English translation of it is known. Translation only, not a port.
Sister projects: ..\Harlock PC-98 (finished), ..\Macross PC-98\Macross Skull Leader Complete Pack, ..\Bubblegum Crisis PC-98, ..\Gatchman PC-98. Read their CLAUDE.md and
docs/ for working method and the invisible DOSBox-X set-up (tools/emu.py there); never edit those folders. This game comes from another studio: their format tools don't apply.

**Read NOTES.md first**, then docs/PLAN.md. The feasibility study (2026-12-25) decoded the scene language, wrote a compiler for it, and has English running in the real game. The whole game is translated; version 1.0 released 2026-12-26 (github.com/shadwolf-labs/ranma-flyingdragon-pc98-en). docs/PLAN.md and docs/progress.md stay on this computer (not in the repository).

## The user
- Not a programmer. Plain English, explain any jargon. Short reports; say clearly what you need from them.
- Decisions: the options, what each means for the game, and a recommendation with reasons. One step at a time when they must do something.
- Never claim something works without proof (screenshots, test runs); say what is a guess.
- Ask before anything that can't be undone (deleting, pushing to GitHub, publishing).

## Ground rules
- This project lives entirely in this folder. Never modify, move or rename the two original zips; work on copies in work/.
- Never edit a scene file by hand, only through tools/build.py: it moves everything behind a longer text and corrects every address.
- Names from docs/GLOSSARY.md: official Viz spellings, as in the user's other Ranma translations.
- Only translation-related program changes, valid on a real PC-98. "Translation by shadwolf-labs" on the title screen.
- Emulator automation stays invisible (hidden desktop, private emulator copy in captures/, never take focus).
- Git: user shadwolf-labs, 344594856+shadwolf-labs@users.noreply.github.com. Commit after each working step. Never commit game data or anything extracted from it
  (zips, images, work/, captures/, the full Japanese script).
- **No new version number, push or release until the user says so** (1.0: released with their OK). Branch main = the published history; the older local history is in the branch private-history: never push that one. Release patches: smallpatch.py from ..\_patch tool (read CLAUDE_section.md there).

## Every task
- At the end, update docs/progress.md (finished, learned, didn't work, next step). Working unattended: log decisions in docs/DECISIONS.md with how to reverse them.

## Tools (`python -X utf8 tools/X.py`, plain Python 3)
unpack.py (first! zip -> work/ja) · build.py (-> work/en; all texts, programs, pictures; must say 0 Japanese, no BAD) · check.py SCENE ... (checks story files) ·
units.py (worksheets work/sheets with Japanese, speakers) · tables.py (data texts) · extract.py (raw texts) · script.py (decompiler / compiler of the scenes) ·
exe.py + english.asm (change of MAIN.APL; nasm) · programs.py (texts in the three programs) · ani.py, a98.py (picture formats) · pictures.py (redrawn pictures) ·
emu.py (invisible runs, clicks, screenshots) · jump.py SCENE FUNCTION [ja|en] (test copy that starts in one scene) · sweep.py (all scenes by themselves, contact sheets) ·
monkey.py (random player) · image.py (-> work/image/en.hdi) · smallpatch.py (patch) ·
play.py (copy to play by hand, work/play) · contact.py (contact sheets) · dosbox-x.conf (settings that run the game) · game.py (paths)
Texts: text/story/XX.txt (scene XX), data.txt (menus, places, items), programs.txt, names.txt, system.txt, intro.txt. Style and terms: docs/STYLE.md.
