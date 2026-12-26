"""Random player: python -X utf8 tools/monkey.py NAME SLOT(1-3, 0 = new game) SEED ROUNDS [FOLDER] -> captures/runs/NAME/m*.png. Tries the action icons, picks random menu lines, clicks texts on.
Several can run at once. Saves of its own copy may be overwritten."""
import os, random, subprocess, sys, time
import game
from PIL import Image
n, slot, seed, rounds = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); src = (sys.argv[5:] or [os.path.join(game.WORK, 'en')])[0]; R = random.Random(seed)
E = [sys.executable, '-X', 'utf8', os.path.join(game.ROOT, 'tools', 'emu.py'), n]; p = subprocess.Popen(E + ['start', src], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(13)
s = ['key:Enter', 'wait:4'] + (['click:300:290', 'wait:3', 'clicks:16:.7'] if not slot else ['click:300:308', 'wait:3'] + ['key:Down', 'wait:.3'] * (slot - 1) + ['click', 'wait:5'])
subprocess.run(E + ['do'] + s, capture_output=True, timeout=120)
for i in range(rounds):
    x, y = R.choice([(41, 45), (111, 45), (111, 45), (41, 100), (111, 100), (111, 100), (111, 100)]); s = [f'click:{x}:{y}', 'wait:.7'] + ['key:Down:.1', 'wait:.2'] * R.randrange(5) + ['click', 'wait:.8', f'shot:m{i:03d}a'] + ['key:Down:.1', 'wait:.2'] * R.randrange(3) + ['clicks:5:.5', f'shot:m{i:03d}b']
    r = subprocess.run(E + ['do'] + s, capture_output=True, text=True, timeout=120).stdout
    if 'ended' in r: print('ENDED', r); break
    for k in range(3):                                                         # a red icon = a menu is open, or the system icons (panda) are up: right click
        m = Image.open(os.path.join(game.ROOT, 'captures', 'runs', n, f'm{i:03d}b.png' if not k else 'x.png')).convert('RGB').crop((4, 10, 150, 130)); red = sum(c for c, (a, b, d) in m.getcolors(65536) if a > 190 and b < 60 and d < 110)
        if red < 900: break
        subprocess.run(E + ['do', 'rclick', 'wait:.6', 'shot:x'], capture_output=True, timeout=60)
subprocess.run(E + ['do', 'stop'], capture_output=True, timeout=60); print(n, 'done', i + 1)
