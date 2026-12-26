"""Texts inside ENDING.APL, OPENING.APL and MAIN.APL (text/programs.txt), put in place of the Japanese"""
import os, re, game
def load():
    R = []; run = None
    for l in open(os.path.join(game.ROOT, 'text', 'programs.txt'), encoding='utf-8').read().split('\n'):
        if not l.strip() or l[0] == '#': continue
        k, t = l.split('\t', 1)
        if k: run = [*k.split(':'), t if t != '+' else []]; R.append(run)
        else: run[2].append(t)
    return [(n + '.APL', int(p, 16), t) for n, p, t in R]
def patch(name, b):
    b = bytearray(b)
    for n, p, t in load():
        if n != name: continue
        if isinstance(t, str):
            e = b.index(b'\0', p); ja = b[p:e].decode('cp932'); x = t.encode('ascii'); assert re.search('[^\0-\x7f]', ja) and b[p - 1] in (0, ord('Y')), f'{n}:{p:x} {ja}'
            assert len(x) <= e - p, f'{n}:{p:x} {t}: {len(x)} letters, room for {e - p}'
            left = 0
            if n == 'ENDING.APL' and p < 0x6d50 and e - p > 20 or n == 'ENDING.APL' and 0x7312 <= p: left = (e - p - len(x)) // 2 & ~1
            b[p:e] = (b' ' * left + x).ljust(e - p)
        else:                                                                  # the run of lines: empty ones (one wide space or nothing) stay as they are
            q = p; out = b''; i = 0
            while i < len(t):
                e = b.index(b'\0', q); s = bytes(b[q:e]); q = e + 1
                if s.replace(b'\x81\x40', b'').strip(): out += t[i].encode('ascii'); i += 1
                out += (b'' if s.replace(b'\x81\x40', b'').strip() else s) + b'\0'
            assert len(out) <= q - p, (len(out), q - p); b[p:q] = out + bytes(q - p - len(out))
    return bytes(b)
if __name__ == '__main__':
    for n in ('ENDING.APL', 'OPENING.APL', 'MAIN.APL'): a = game.original(n); c = patch(n, a); print(n, len(a) == len(c), sum(x != y for x, y in zip(a, c)))
