"""Pictures .ANI of MAIN.APL (reader: 0:52CF, 0:5349-5625).
File: words number of frames, size of the file, x (in bytes), y, width (bytes), height; for each frame 8 words = places of the data: planes 0-3 of the even rows, planes 0-3 of
the odd rows. Data: column after column (8 dots wide), from top to bottom. Byte a, unlike the next one = itself; a a n = n times a; a a 0 n = n bytes as in the column to the left.
  python -X utf8 tools/ani.py sheets       all pictures -> work/pictures/*.png and contact sheets
read(bytes) -> (x, y, [array height x width*8 of colours 0-15]); pack(x, y, frames) -> bytes"""
import glob, os, struct, sys
import numpy as np
def planes(b, p, w, h):
    o = np.zeros((h, w), np.uint8); n = 0; copy = False; v = 0
    for x in range(w):
        for y in range(h):
            if not n:
                v = b[p]
                if p + 1 < len(b) and b[p + 1] == v:
                    n = b[p + 2]; copy = n == 0; p += 3
                    if copy: n = b[p] or 256; p += 1
                else: n = 1; copy = False; p += 1
            o[y, x] = o[y, x - 1] if copy else v; n -= 1
    return o, p
def read(b):
    k, size, x, y, w, h = struct.unpack('<6H', b[:12]); F = []
    for f in range(k):
        P = struct.unpack('<8H', b[12 + 16 * f:28 + 16 * f]); a = np.zeros((h, w * 8), np.uint8)
        for i, p in enumerate(P):
            o, _ = planes(b, p, w, len(range(i // 4, h, 2))); a[i // 4::2] |= np.unpackbits(o, axis=1) << (i % 4)
        F.append(a)
    return x, y, F
def squeeze(o):
    """run-length: at each place the longer of run and copy from the left, else the byte itself"""
    h, w = o.shape; s = o.T.reshape(-1).tolist(); left = [-1] * h + s; r = bytearray(); i = 0; n = len(s); lit = -1
    while i < n:
        a = c = i
        while a < n and a - i < 255 and s[a] == s[i]: a += 1
        while c < n and c - i < 255 and s[c] == left[c]: c += 1
        a -= i; c -= i
        if c > 3 and c > a: m = 1 if lit == 0 else 0; r += bytes([m, m, 0, c]); i += c; lit = -1          # the two equal bytes may be anything, but unlike a single byte in front
        elif a > 1 or i == n - 1: r += bytes([s[i], s[i], a]); i += a; lit = -1                            # the last byte is a run, too: what follows it is unknown
        else: lit = s[i]; r.append(lit); i += 1
    return bytes(r)
def pack(x, y, frames):
    h, w = frames[0].shape; head = 12 + 16 * len(frames); body = b''; P = []; seen = {}
    for a in frames:
        for i in range(8):
            d = squeeze(np.packbits(a[i // 4::2] >> (i % 4) & 1, axis=1))
            if d not in seen: seen[d] = head + len(body); body += d
            P.append(seen[d])
    assert head + len(body) < 65536
    return struct.pack('<6H', len(frames), head + len(body), x, y, w // 8, h) + struct.pack(f'<{len(P)}H', *P) + body
PAL = [(0, 0, 0), (0, 0, 230), (230, 0, 0), (230, 0, 230), (0, 200, 0), (0, 200, 230), (250, 230, 0), (255, 255, 255), (90, 90, 90), (90, 120, 255), (255, 110, 90), (255, 150, 220), (90, 230, 90), (140, 240, 255), (255, 225, 180), (190, 190, 190)]
def image(a, pal=PAL):
    from PIL import Image
    m = Image.fromarray(a); m.putpalette([c for p in pal for c in p]); return m
if __name__ == '__main__':
    import game
    out = os.path.join(game.WORK, 'pictures'); os.makedirs(out, exist_ok=True); bad = 0
    for f in sorted(glob.glob(os.path.join(game.WORK, 'ja', '*.ANI'))):
        b = open(f, 'rb').read(); n = os.path.basename(f)[:-4]; x, y, F = read(b)
        r = read(pack(x, y, F)); bad += not (r[:2] == (x, y) and all((p == q).all() for p, q in zip(r[2], F))); L = len(pack(x, y, F))
        if L > len(b) * 1.1: print(n, 'grows', len(b), L)
        for i, a in enumerate(F): image(a).save(os.path.join(out, f'{n}_{i:02d}.png'))
    print('not the same after packing:', bad)
