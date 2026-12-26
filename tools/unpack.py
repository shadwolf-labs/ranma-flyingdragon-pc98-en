"""The [HD] zip -> work/ja: the installed game in one folder, which runs. (All files of the 8 floppies are in it; floppy 1 has a layout of its own.)"""
import os, struct, zipfile
import game
def fat(b):
    """(path, data) of every file on a FAT12/16 volume"""
    bps, spc, res, nf, root, tot, _, spf = struct.unpack('<HBHBHHBH', b[11:24]); tot = tot or struct.unpack('<I', b[32:36])[0]
    f = b[res * bps:(res + spf) * bps]; rd = (res + nf * spf) * bps; data = rd + root * 32; f16 = (tot - data // bps) // spc >= 4085
    def chain(c):
        o = b''
        while 2 <= c < (0xfff0 if f16 else 0xff0):
            o += b[data + (c - 2) * spc * bps:data + (c - 1) * spc * bps]
            v = struct.unpack('<H', f[c * 2:c * 2 + 2] if f16 else f[c * 3 // 2:c * 3 // 2 + 2])[0]; c = v if f16 else v >> 4 if c & 1 else v & 0xfff
        return o
    def walk(d, p):
        for i in range(0, len(d), 32):
            e = d[i:i + 32]
            if not e[0]: return
            if e[0] in (0xe5, 0x2e) or e[11] & 8: continue
            n = e[:8].decode('cp932').rstrip() + ('.' + e[8:11].decode('cp932').rstrip() if e[8:11].strip() else '')
            c, z = struct.unpack('<HI', e[26:32])
            if e[11] & 16: yield from walk(chain(c), p + n + '/')
            else: yield p + n, chain(c)[:z]
    yield from walk(b[rd:data], '')
if __name__ == '__main__':
    z = zipfile.ZipFile(game.ZIP); h = z.read([n for n in z.namelist() if n.endswith('.hdi')][0]); n = 0
    for f, d in fat(h[4096 + 0x10800:]):
        if f.startswith('RANMA/'): o = os.path.join(game.WORK, 'ja', f[6:]); os.makedirs(os.path.dirname(o), exist_ok=True); open(o, 'wb').write(d); n += 1
    print(n, 'files')
