"""Translated hard disk image: a copy of the image in the [HD] zip with the changed files of work/en in RANMA/ -> work/image/en.hdi (and ja.hdi, the untouched one).
Files keep their places as far as possible, so the patch stays small. Checked by reading everything back."""
import os, struct, zipfile
import game, unpack
START = 4096 + 0x10800
def put(b, name, data):
    """writes one file of the folder RANMA into the volume b (bytearray): its own clusters first, then free ones"""
    bps, spc, res, nf, root, tot, _, spf = struct.unpack('<HBHBHHBH', b[11:24]); tot = tot or struct.unpack('<I', b[32:36])[0]
    rd = (res + nf * spf) * bps; start = rd + root * 32; f16 = (tot - start // bps) // spc >= 4085; C = spc * bps; last = (tot - start // bps) // spc + 1
    F = res * bps; pos = lambda c: start + (c - 2) * C
    def get(c): v = struct.unpack_from('<H', b, F + (c * 2 if f16 else c * 3 // 2))[0]; return v if f16 else v >> 4 if c & 1 else v & 0xfff
    def set_(c, v):
        for i in range(nf):
            p = F + i * spf * bps + (c * 2 if f16 else c * 3 // 2); o = struct.unpack_from('<H', b, p)[0]; struct.pack_into('<H', b, p, v if f16 else (o & 0xf | v << 4) if c & 1 else (o & 0xf000 | v))
    def chain(c):
        o = []
        while 2 <= c <= last: o.append(c); c = get(c)
        return o
    enc = lambda n: (lambda s, _, x: s.ljust(8).encode('cp932') + x.ljust(3).encode('cp932'))(*n.partition('.'))
    d = next(p for p in range(rd, start, 32) if b[p:p + 11] == enc('RANMA')); E = [pos(c) + i for c in chain(struct.unpack_from('<H', b, d + 26)[0]) for i in range(0, C, 32)]
    e = next((p for p in E if b[p:p + 11] == enc(name)), None)
    if e is None:                                                          # a new file: entry like its neighbour's (date, attributes)
        e = next(p for p in E if b[p] in (0, 0xe5)); like = next(p for p in E if b[p:p + 11] == enc('MAIN.APL')); b[e:e + 32] = enc(name) + b[like + 11:like + 26] + bytes(6)
    old = chain(struct.unpack_from('<H', b, e + 26)[0]); n = -(-len(data) // C); L = old[:n]
    if len(L) < n: free = [c for c in range(2, last + 1) if get(c) == 0][:n - len(L)]; assert len(free) == n - len(L), 'disk full'; L += free
    for c in old[n:]: set_(c, 0)
    for c, x in zip(L, L[1:] + [0xffff if f16 else 0xfff]): set_(c, x)
    for i, c in enumerate(L): x = data[i * C:i * C + C]; b[pos(c):pos(c) + len(x)] = x
    struct.pack_into('<HI', b, e + 26, L[0], len(data))
def make():
    z = zipfile.ZipFile(game.ZIP); h = z.read([n for n in z.namelist() if n.endswith('.hdi')][0]); v = bytearray(h[START:]); old = dict(unpack.fat(bytes(v))); new = dict(old); en = os.path.join(game.WORK, 'en'); k = []
    for n in sorted(os.listdir(en)):
        x = open(os.path.join(en, n), 'rb').read()
        if n != 'SAVEDATA.DAT' and old.get('RANMA/' + n) != x: put(v, n, x); new['RANMA/' + n] = x; k.append(n)
    assert dict(unpack.fat(bytes(v))) == new, 'the image does not read back'; o = os.path.join(game.WORK, 'image'); os.makedirs(o, exist_ok=True)
    open(os.path.join(o, 'ja.hdi'), 'wb').write(h); open(os.path.join(o, 'en.hdi'), 'wb').write(h[:START] + v); print(len(k), 'files changed,', len(new), 'files read back;', sum(x != y for x, y in zip(h[START:], v)), 'bytes differ')
if __name__ == '__main__': make()
