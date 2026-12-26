"""Checks finished translations: python -X utf8 tools/check.py 11 12 ... (scenes) - missing lines, lines too long, missing waits. Needs work/sheets (units.py)."""
import os, sys
import build, game, units
bad = 0
for k in sys.argv[1:]:
    f = os.path.join(game.ROOT, 'text', 'story', k + '.txt'); en = {}; U = {u.name: u for u in units.Scene(f'SCENE_{k}.COM').units}
    for i, l in enumerate(open(f, encoding='utf-8'), 1):
        l = l.rstrip('\n')
        if not l.strip() or l[0] == '#': continue
        u, t, x = l.partition('\t'); p = []
        if not t: p = ['no tab']
        elif u not in U: p = ['no such unit']
        elif u in en: p = ['twice']
        elif any('぀' <= c <= '鿿' for c in x): p = ['Japanese left']
        else: en[u] = x; p = build.problems(U[u].ja, x, build.width(u))
        for q in p: print(f'{k}.txt line {i} {u}: {q}'); bad += 1
    for l in open(os.path.join(game.WORK, 'sheets', k + '.txt'), encoding='utf-8'):
        u = l.split('\t')[0]
        if u.strip() and not u.startswith('=') and u not in en: print('missing', l.strip()[:90]); bad += 1
    print(k, len(en), 'lines')
print('problems:', bad)
