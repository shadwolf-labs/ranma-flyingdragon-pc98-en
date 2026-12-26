"""Text units: what is translated as one piece = printing commands (8E) that follow each other directly, joined. -> work/scenes/<scene>.txt (Japanese, for reading) and
the list used by build.py. A unit's name is scene:address of its first text (hexadecimal), e.g. 11:38a6. Numbers the game prints inside a text split a unit."""
import collections, os, re, sys
import game, script, extract
WHO = ['Ranma', 'Akane', 'Happosai', 'Ryoga', 'Tofu', 'Genma', 'Soun', 'Kuno', 'Kodachi', 'Kasumi', 'Nabiki', 'Shampoo', 'Cologne', 'Mousse', 'Ukyo', 'Gosunkugi', 'Shirokuro', 'Principal']
Unit = collections.namedtuple('Unit', 'name file slots ja who start')            # slots = [(position, length)], who = speaker, start = 'header' / 'cont' / '' (what came before)
class Scene:
    def __init__(self, n):
        self.n = n; self.d = d = game.original(n); self.r = r = script.Reader(d).run(); self.units = []
        target = {r.w(p) for p, k in r.adr.items() if k in ('code', 'function')}; order = sorted(r.span); F = sorted(r.func)
        T = {p: t for p, t, _ in r.txt}
        heads = set()                                        # functions that print a speaker's name: they end the line with a closing bracket
        for i, f in enumerate(F):
            e = F[i + 1] if i + 1 < len(F) else len(d)
            if any(f < p < e and '】' in extract.show(t) for p, t in T.items()): heads.add(f)
        self.heads = heads; cur = None; who = ''; before = ''
        def close():
            nonlocal cur
            if cur: self.units.append(Unit(f'{n[6:8]}:{cur[0][0]:x}', n, [(p, len(T[p])) for p, _ in cur[0:]], ''.join(extract.show(T[p]) for p, _ in cur), cur_who, cur_start)); cur = None
        cur_who = cur_start = ''; end = None
        for a in order:
            c = r.cmd[a]; e = r.span[a]
            if a in target or a - 1 in r.func or a != end: close()
            if a - 1 in r.func: who = ''; before = 'func'
            if c == 0x8e:
                i = a + 1
                while d[i] != 0xff:
                    b = d[i]
                    if b <= 0x3f or b >= 0xf8: close(); before = 'num'; i = r.operand(i if b <= 0x3f else i + 1); continue
                    if cur is None: cur = []; cur_who = who; cur_start = before
                    cur.append((i, 0)); before = 'cont'; i = d.index(0, i) + 1
            else:
                close()
                if c == 0x65 and r.w(a + 1) in heads: x = d[a + 3:e - 1]; who = (WHO + ['?'] * 99)[x[1]] if x[:1] == b'\x30' else '?'; before = 'header'
                elif c in (0x8a,): who = '(8a%s)' % d[a + 1:e].hex()
                elif c == 0x65 or c == 0x62: before = 'call'
            end = e
        close()
def bare(t): return re.sub(r'<\w+>|[\s　]', '', t)
def sheet(n, seen):
    """worksheet of a scene: UNIT <tab> speaker <tab> Japanese; '=' in front: the same text has been seen before and needs no line of its own"""
    import build
    s = Scene(n); L = []; k = 0; F = sorted(s.r.func); last = None; new = 0
    for u in s.units:
        a = u.slots[0][0]
        if build.auto(u.ja) is not None or '【<F3>' in u.ja[:5] and len(u.ja) < 13 or u.ja == '<F2>】<F6>' or '⇒' in u.ja: continue
        f = sum(x < a for x in F)
        if f != last: L.append(''); last = f
        old = (u.ja, u.who) in seen; seen.add((u.ja, u.who)); new += not old
        who = {'(8a307b)': 'narrator', '(8a3073)': 'other person', '': 'narrator?'}.get(u.who, u.who)
        L.append(('= ' if old else '') + u.name + '\t' + who + ('\t(goes on after a number or name) ' if u.start == 'num' else '\t') + u.ja)
    return L, new
ORDER = [*range(0x00, 0x30), *range(0xb0, 0xbb), *range(0x30, 0x50)]                                                  # order of the story
if __name__ == '__main__':
    out = os.path.join(game.WORK, 'sheets'); os.makedirs(out, exist_ok=True); seen = set(); all_ = {n: 1 for n in game.scripts()}
    for x in ORDER:
        n = f'SCENE_{x:02X}.COM'
        if n in all_: L, new = sheet(n, seen); open(os.path.join(out, n[6:8] + '.txt'), 'w', encoding='utf-8').write('\n'.join(L).strip() + '\n'); print(n[6:8], new, end='  ')
