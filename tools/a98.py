"""Pictures .A98 of OPENING.APL and ENDING.APL (reader: OPENING 0:244B-24E6).
File: words number, 0, size of the first picture, 0, width (bytes), height / 2; then the first picture, plane after plane (blue, red, green, intensity), column after column, two rows (a, b) at a time:
a unlike b = these two bytes; a a b n = n times the two bytes a, b. Files with a number over 1 go on with small moving parts (not read here).
read(bytes) -> array of colours; pack(old bytes, array) -> bytes (a file with moving parts keeps them)"""
import glob, os, struct
import numpy as np
def read(b):
    k, z, size, q, w, h = struct.unpack('<6H', b[:12]); n = w * h * 4; o = np.zeros((n, 2), np.uint8); i = 0; p = 12
    while i < n:
        a, c = b[p], b[p + 1]; p += 2
        if a != c: o[i] = a, c; i += 1
        else: m = b[p + 1] or 65536; o[i:i + m] = a, b[p]; i += m; p += 2
    assert i == n; P = o.reshape(4, w, h * 2).transpose(0, 2, 1); a = np.zeros((h * 2, w * 8), np.uint8)
    for i in range(4): a |= np.unpackbits(P[i], axis=1) << i
    return a, p
def pack(b, a):
    k, z, size, q, w, h = struct.unpack('<6H', b[:12]); assert a.shape == (h * 2, w * 8); _, end = read(b); s = b''.join(np.packbits(a >> i & 1, axis=1).T.tobytes() for i in range(4)); r = bytearray(); i = 0
    while i < len(s):
        n = 1
        while n < 255 and s[i + n * 2:i + n * 2 + 2] == s[i:i + 2]: n += 1
        if s[i] == s[i + 1] or n > 2: r += bytes([s[i], s[i], s[i + 1], n]) ; i += 2 * n
        else: r += s[i:i + 2]; i += 2
    return struct.pack('<6H', k, z, size + len(r) - (end - 12), q, w, h) + bytes(r) + b[end:]
if __name__ == '__main__':
    import game, ani
    for f in sorted(glob.glob(os.path.join(game.WORK, 'ja', '*.A98'))):
        b = open(f, 'rb').read(); n = os.path.basename(f)[:-4]
        try: a, p = read(b)
        except Exception as e: print(n, 'not read:', e); continue
        c = pack(b, a); assert (read(c)[0] == a).all(); print(n, a.shape, p, len(b), struct.unpack('<H', b[4:6])[0] + 6, len(c)); ani.image(a).save(os.path.join(game.WORK, 'pictures', n + '_00.png'))
