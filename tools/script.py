"""The scene programs (SCENE_xx.COM): decompiler and compiler. Not real .COM files: a small C-like language run by MAIN.APL (handlers: table at 0:5A0FC,
first command = 60; operands: 0:2799; expressions: 0:24FD; printing: 0:2E9A).
File: 2 or more words = start of the functions (0 = none), then data, functions (1 byte: size of the local memory, then commands) in any order.
Operand (bits 30 = kind, 0C = size): 0x a = variable | 1x a b = array | 2x a = through a pointer | 30 b | 34 w | 38 l | 3C address (inside this file).
Addresses are 14 bits: a file can't be bigger than 16,384 bytes.
Text is JIS with 60h added to the first byte. Printing = command 8E: parts until FF: a text ended by 00, an operand (a number), F8 / F9 / FA + operand.
Marks inside a text (0:323E): F1 empty the window, F2 / F3 letter style off / on, F4 wait for a key and empty, F5 step back, F6 new line, F7 poll the keys."""
import struct
N = {0x61: 0, 0x63: 1, 0x64: 0, 0x68: 2, 0x69: 2, 0x6a: 2, 0x6b: 2, 0x6c: 2, 0x6d: 2, 0x6e: 1, 0x6f: 1, 0x70: 0, 0x71: 0, 0x73: 0, 0x74: 3, 0x75: 0, 0x76: 0, 0x78: 0, 0x79: 1, 0x7a: 1,
     0x7b: 0, 0x7c: 2, 0x7d: 2, 0x7e: 2, 0x7f: 1, 0x80: 1, 0x81: 1, 0x82: 0, 0x83: 7, 0x84: 1, 0x85: 0, 0x86: 1, 0x87: 0, 0x88: 1, 0x89: 2, 0x8a: 1, 0x8b: 8, 0x8c: 1, 0x8d: 1,
     0x8f: 2, 0x90: 1, 0x91: 1, 0x92: 0, 0x93: 1, 0x94: 0, 0x95: 0, 0x96: 4, 0x97: 2, 0x98: 0, 0x99: 1, 0x9a: 0, 0x9b: 2, 0x9c: 2, 0x9d: 1, 0x9e: 3, 0x9f: 6, 0xa0: 3, 0xa1: 0,
     0xa2: 0, 0xa3: 1, 0xa4: 1, 0xa5: 2, 0xa6: 0, 0xa7: 1, 0xa8: 3, 0xa9: 1, 0xaa: 0, 0xab: 1, 0xac: 5, 0xad: 7, 0xae: 1, 0xaf: 3}       # number of operands
JUMP = {0x64, 0x68, 0x69, 0x6a, 0x6b, 0x6c, 0x6d, 0x6e, 0x6f, 0x70, 0x71, 0x79}                                                    # ... followed by an address
class Reader:
    """walks over commands; .adr = positions of all words that are addresses, .txt = [(position, bytes, kind)] of the texts, .cmd = {position: command}"""
    def __init__(self, d): self.d = d; self.adr = {}; self.txt = []; self.cmd = {}; self.goal = []; self.end = {}
    def w(self, i): return self.d[i] | self.d[i + 1] << 8
    def operand(self, i):
        b = self.d[i]
        if b > 0x3f: raise ValueError(f'{i:x}: operand {b:02x}')
        k = b & 0x30
        if k == 0x30:
            s = b & 0x0c
            if s == 0x0c: self.adr[i + 1] = 'data'
            return i + {0: 2, 4: 3, 8: 5, 12: 3}[s]
        return i + (3 if k == 0x10 else 2)
    def call(self, i):
        self.adr[i] = 'function'; self.goal.append((self.w(i), 1)); i += 2
        while self.d[i] != 0x66: i = self.operand(i)
        return i + 1
    def expr(self, i):
        while self.d[i] != 0x40:
            b = self.d[i]
            if b <= 0x3f: i = self.operand(i)
            elif 0x41 <= b <= 0x50: i += 1
            elif b == 0x65: i = self.call(i + 1)
            elif 0x60 <= b <= 0xaf: i = self.command(i)
            else: raise ValueError(f'{i:x}: expression {b:02x}')
        return i + 1
    def jump(self, i): self.adr[i] = 'code'; self.goal.append((self.w(i), 0)); return i + 2
    def command(self, i):
        e = self.end[i] = self.command_(i); return e                         # .end also has commands inside an expression, .span doesn't
    def command_(self, i):
        s = i; c = self.d[i]; self.cmd[s] = c
        if c <= 0x3f: return self.expr(self.operand(i))                      # assignment: variable, expression, 40
        i += 1
        if c == 0x62:
            while self.d[i] != 0x66: i = self.operand(i)
            return i + 1
        if c == 0x65: return self.call(i)
        if c in (0x67, 0x72): return self.jump(self.expr(i))
        if c == 0x77: return self.expr(i)
        if c == 0x8e:
            while self.d[i] != 0xff:
                b = self.d[i]
                if b <= 0x3f: i = self.operand(i)
                elif b >= 0xf8: i = self.operand(i + 1)
                else: e = self.d.index(0, i); self.txt.append((i, bytes(self.d[i:e]), 'print')); i = e + 1
            return i + 1
        if c not in N: raise ValueError(f'{s:x}: command {c:02x}')
        for _ in range(N[c]): i = self.operand(i)
        return self.jump(i) if c in JUMP else i
    def run(self):
        d = self.d; self.func = {}
        for k in range(16):
            a = self.w(k * 2)
            if (a, self.w(k * 2 + 2)) == (0x100, 0x302) or k > 3 and a and not 0x700 <= a < len(d): break      # the data begin (often 00 01 02 03 ...)
            if a: self.adr[k * 2] = 'function'; self.goal.append((a, 1))
        self.span = {}
        while self.goal:
            a, f = self.goal.pop()
            if f: self.func[a] = 1; a += 1
            while a not in self.cmd:
                e = self.command(a); self.span[a] = e; c = self.cmd[a]; a = e
                if c in (0x63, 0x64, 0x78): break          # return, goto, break out of a loop
        return self
def rebuild(d, new, r=None):
    """d with printed texts replaced: new = {position of the text: bytes without the final 00}. Everything after a longer text moves; every address follows.
    Address words outside the commands (tables in the data) are found by tables()."""
    r = r or Reader(d).run(); adr = {**r.adr, **tables(d, r)}; cut = sorted((p, p + len(t), new[p]) for p, t, _ in r.txt if p in new)
    out = bytearray(); where = []; i = 0
    for p, e, t in cut: out += d[i:p]; where.append((p, len(out), e)); out += t; i = e
    out += d[i:]
    def to(a):
        n = a
        for (p, q, e), (_, _, t) in zip(where, cut):
            if a > p: n = a + q - p + len(t) - (e - p)
            else: break
        return n
    for p in adr:
        v = d[p] | d[p + 1] << 8; q = to(p); struct.pack_into('<H', out, q, to(v))
    return bytes(out)
def tables(d, r):
    """words in the data that are addresses: runs of words reached by an address operand (3C), each pointing into the data"""
    code = bytearray(len(d))
    for a, e in r.span.items(): code[a:e] = b'\1' * (e - a)
    for a in r.func: code[a] = 1
    start = {d[p] | d[p + 1] << 8 for p, k in r.adr.items() if k == 'data'}; res = {}
    lo = min(r.func)
    for a in sorted(start):
        i = a; run = []
        while i + 1 < len(d) and not code[i] and not code[i + 1]:
            v = d[i] | d[i + 1] << 8
            if not 8 <= v < len(d) or code[v] or (i > a and i in start): break
            run.append(i); i += 2
        ok = [d[p] | d[p + 1] << 8 for p in run]
        if ok and all(v >= a - 0x800 for v in ok) and (len(ok) > 1 or ok[0] in start or ok[0] > a): res.update((p, 'table') for p in run)
    return res
