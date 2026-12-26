"""MAIN.APL (an ordinary MS-DOS program, not packed): English texts from ENGLISH.DAT, three letters in a cell of the text windows and menus.
The new code (english.asm -> english.bin) lies in debugging code that nothing calls any more (0:2A0A-2E99)."""
import os, struct
HERE = os.path.dirname(os.path.abspath(__file__)); ORG, END = 0x2a10, 0x2e98
CODE = open(os.path.join(HERE, 'english.bin'), 'rb').read(); DRAW, PRINT, CELL, MENU, BUF = struct.unpack('<5H', CODE[-10:]); ROOM = END - BUF     # longest text + final 0
def jump(a, to, op=0xe9): return bytes([op]) + struct.pack('<H', to - a - 3 & 0xffff)
PATCHES = ((0x2a03, '7505', b'\x90\x90'),                                    # the debugging code can never be reached
           (0x3490, '8cdbb9', jump(0x3490, DRAW)),                           # drawing a cell
           (0x315f, '5583ec', jump(0x315f, PRINT)),                          # printing a text
           (0x3191, 'ff36fc08c4', jump(0x3191, CELL, 0xe8) + b'\xeb\x0e'),   # ... its next cell; go on at 31A4
           (0x4371, '3a25740e', b'\x3a\x25\x74\x0e'), (0x437b, '80e402', b'\x80\xe4\xfe'),     # scrolling: keep the third letter
           (0x43d9, '80e70280cf01083d', bytes.fromhex('80e7fe80cf01883d')),  # writing a cell: replace the flags
           (0x454e, 'c4760c', jump(0x454e, MENU)))                           # a line of a menu
def patch(b):
    b = bytearray(b); w = struct.unpack('<14H', b[:28]); h = w[4] * 16; new = [(a, x) for a, _, x in PATCHES] + [(ORG, CODE)]
    assert ORG + len(CODE) - 10 == BUF and ROOM > 600
    for k in range(w[3]):                                                     # nothing changed may contain an address that the loader changes
        o, s = struct.unpack('<HH', b[w[12] + 4 * k:w[12] + 4 * k + 4]); r = s * 16 + o
        assert not any(a - 1 <= r < a + len(x) for a, x in new + [(ORG, bytes(END - ORG))]), hex(r)
    for a, old, x in PATCHES: old = bytes.fromhex(old); assert len(old) == len(x) and b[h + a:h + a + len(old)] == old, hex(a)
    for a, x in new: b[h + a:h + a + len(x)] = x
    return bytes(b)
