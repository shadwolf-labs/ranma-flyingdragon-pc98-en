"""Wide test: jumps into the functions with the most dialogue of every story scene, clicks on and takes pictures; several emulators at once.
python -X utf8 tools/sweep.py [en|ja] [workers] [rank (0 = longest function, 1 = second ...)] [SCENE ...] -> captures/sweep/<v>_<rank>_<SCENE>.png (contact sheets); game copies are removed again"""
import bisect, concurrent.futures as cf, glob, os, shutil, subprocess, sys, time
from PIL import Image
import game, jump, script, units
OUT = os.path.join(game.ROOT, 'captures', 'sweep'); RUNS = os.path.join(game.ROOT, 'captures', 'runs'); EMU = [sys.executable, '-X', 'utf8', os.path.join(game.ROOT, 'tools', 'emu.py')]
def functions(n):
    s = units.Scene(n); F = sorted(script.Reader(game.original(n)).run().func); c = {}
    for u in s.units: f = F[bisect.bisect(F, int(u.name.split(':')[1], 16)) - 1]; c[f] = c.get(f, 0) + 1
    return sorted(c, key=lambda f: -c[f])
def one(v, rank, sc):
    f = functions(f'SCENE_{sc}.COM')[rank]; name = f'W_{v}{rank}_{sc}'; src = jump.make(int(sc, 16), f, v); d = os.path.join(RUNS, name)
    p = subprocess.Popen(EMU + [name, 'start', src], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(12)
    steps = ['key:Enter', 'wait:4', 'click:300:290', 'wait:3', 'clicks:14:.7']
    for i in range(15): steps += ['clicks:3:.6', 'wait:.8', f'shot:s{i:02d}']
    try: r = subprocess.run(EMU + [name, 'do'] + steps + ['stop'], capture_output=True, text=True, timeout=200).stdout[-200:]
    except subprocess.TimeoutExpired: r = 'TIMEOUT'
    try: p.wait(20)
    except subprocess.TimeoutExpired: p.kill()
    P = []
    for g in sorted(glob.glob(os.path.join(d, 's*.png'))):
        m = Image.open(g).convert('RGB').resize((320, 200), 1)
        if not P or m.tobytes() != P[-1].tobytes(): P.append(m)
    o = Image.new('RGB', (5 * 324, max(1, (len(P) + 4) // 5) * 204), (120, 0, 120))
    for i, m in enumerate(P): o.paste(m, (i % 5 * 324, i // 5 * 204))
    o.save(os.path.join(OUT, f'{v}_{rank}_{sc}.png')); time.sleep(1); shutil.rmtree(src, True); shutil.rmtree(d, True); return f'{sc} {f:x} {len(P)} pictures {r.strip()[-60:] if "TIME" in r else ""}'
if __name__ == '__main__':
    a = sys.argv[1:] + [None] * 3; v = a[0] or 'en'; rank = int(a[2] or 0); S = sys.argv[4:] or [os.path.basename(f)[:2] for f in sorted(glob.glob(os.path.join(game.ROOT, 'text', 'story', '[1-4B][0-9A-F].txt')))]
    os.makedirs(OUT, exist_ok=True)
    with cf.ThreadPoolExecutor(int(a[1] or 5)) as ex:
        for r in ex.map(lambda s: one(v, rank, s), S): print(r, flush=True)
