# Decisions made while working unattended
(date, what, why, how to reverse)

- 2026-12-25: DOSBox-X 2026.12.01 copied from the Gatchaman project to captures/dosbox-x. Reverse: delete that folder.
- 2026-12-25: created the local git repository (nothing pushed). Reverse: delete .git.
- 2026-12-25: test runs steer the game through its pointer variables and the machine's key table, in the running copy's memory only. Reverse: tools/emu.py.
- 2026-12-25: English texts in a new file ENGLISH.DAT instead of word codes inside the scenes (NOTES). It gives room without limits. Reverse: git history before ec17fc4.
- 2026-12-25: three small letters a cell instead of two wide ones: 36 letters a line in the main window. Reverse: git history before ec17fc4.
- 2026-12-25: chapter titles "Morning at the Tendo House", "Down with Happosai!", "To the Mountain Temple", "Behold! The Hiryu Shoten Ha". Reverse: text/data.txt.
- 2026-12-25: speakers stand as "Ranma:" in colour instead of Japanese brackets. Terms and voices: docs/STYLE.md. Reverse: tools/build.py, story files.
- 2026-12-25: helper agents translated the story files, another one proofread them (English only, Japanese where something looked odd).
- 2026-12-26: pictures redrawn: title, small logo, 18 name plates, panda's signs, notes, poster, diagrams, okonomiyaki, shop signs (Cat Cafe, Ucchan's, Ono Clinic). Small street signs stay.
  Reverse one picture: take its line out of tools/pictures.py.
- 2026-12-26: "RANMA NIBUNNOICHI" above the logo stays (it is the original's own Latin lettering). "Translation by shadwolf-labs" stands under the copyright lines.
- 2026-12-26: staff names in the credits in Latin letters; the readings are guesses. Reverse: text/programs.txt.
- 2026-12-26: the music mode's titles translated freely; "Nettohen" (the TV series' subtitle) kept.
