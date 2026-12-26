"""Copy for playing by hand: python -X utf8 tools/play.py [en|ja] -> work/play/<version> and a starter work/play/Play <version>.bat (window, sound, real mouse).
An existing copy keeps its saves (SAVEDATA.DAT); everything else is refreshed."""
import os, shutil, sys
import game
v = (sys.argv[1:] or ['en'])[0]; d = os.path.join(game.WORK, 'play'); t = os.path.join(d, v)
keep = (lambda p, n: [x for x in n if x == 'SAVEDATA.DAT']) if os.path.isdir(t) else None
shutil.copytree(os.path.join(game.WORK, v), t, dirs_exist_ok=True, ignore=keep)
x = r'..\..\captures\dosbox-x\bin\x64\Release\dosbox-x.exe'
open(os.path.join(d, f'Play {v}.bat'), 'w', newline='\r\n').write(f'@echo off\ncd /d "%~dp0"\nstart "" "{x}" -conf "..\\..\\tools\\dosbox-x.conf" -c "mount c {v}" -c "c:" -c "startup" -c "exit"\n'); print(d)
