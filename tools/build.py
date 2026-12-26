"""text/story/*.txt + text/data.txt -> work/en, a folder that runs. No file of the game changes its length and nothing in a scene moves: the English lies in ENGLISH.DAT,
a Japanese text becomes a 3-byte pointer to it (english.asm).
text/story: "UNIT <tab> English"; UNIT = scene:address as in work/scenes (units.py). A unit without a line of its own takes the English of the same Japanese text elsewhere.
  | = new line, <F4> = wait for a key (only inside a text). Marks at the start and end of the Japanese are added by themselves. Lines are wrapped by themselves.
  "^" in front of the English: all lines centred. "=": nothing is added or wrapped; {n} = fill up to n letters.   # = comment.
text/data.txt: the same for menu lines (width in cells x 3 letters) and other texts in the data, see tables.py (list: work/data_items.tsv)."""
import glob, os, re, shutil, sys, textwrap
import exe, extract, game, pictures, programs, script, tables, units
WIDTH = 36; WIDTHS = {'02': 51}                            # letters in a line of the text window
def width(name): return 42 if name[:3] == '03:' and int(name[3:], 16) < 0xb00 else 60 if name[:3] == '03:' else 45 if name[:3] == '04:' else WIDTHS.get(name[:2], WIDTH)       # opening, introductions
MARK = r'(?:<F\d>|　)'
def ascii_(t):
    for a, b in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), ('…', '...'), ('—', '--'), ('–', '-'), ('é', 'e'), ('ö', 'o'), ('ā', 'a'), ('ū', 'u'), ('ō', 'o')): t = t.replace(a, b)
    return t.encode('ascii')
def cells(t):
    """marks and letters -> bytes; letters are filled up to whole cells"""
    o = b''
    for x in re.split(r'(<\w\w>)', t):
        if re.fullmatch(r'<\w\w>', x): o += bytes([int(x[1:3], 16)])
        else: x = ascii_(x); o += x + b' ' * (-len(x) % 3)
    return o
def wrap(t, w):
    """breaks lines between words; a mark inside a line starts at a new cell (3 letters)"""
    out = ''; col = 0; gap = False
    for x in re.findall(r'\||<F\d>| +|(?:(?!<F\d>)[^| ])+', t):
        if x == '|' or x in ('<F6>', '<F1>', '<F4>'): out += '<F6>' if x == '|' else x; col = 0; gap = False
        elif x[0] == '<': col += gap; out += ' ' * gap + x; gap = False; col += -col % 3
        elif x[0] == ' ': gap = col > 0 and out[-4:] not in ('<F1>', '<F4>', '<F6>')
        else:
            if col + gap + len(x) > w: out += '<F6>'; col = 0; gap = False
            out += ' ' * gap + x; col += gap + len(x); gap = False
    return out
def auto(ja):
    """texts of dots and marks only: no translation needed"""
    b = units.bare(ja)
    if not b: return ''
    if re.fullmatch('[・．。…！？!?]+', b): return re.sub('・{3,}', '...', re.sub(MARK + '+$', '', re.sub('^' + MARK + '+', '', ja))).translate(str.maketrans('・．。！？　', '...!? '))
def problems(ja, t, w=WIDTH):
    """what is wrong with a translation (list of words)"""
    P = []
    try: x = english(ja, t, w)
    except UnicodeEncodeError as e: return ['a letter that is not plain English: ' + e.object[e.start:e.end]]
    for l in re.split(rb'[\xf1\xf4\xf6]', x):
        n = sum(len(q) for q in re.split(rb'[\xf0-\xff]', l))
        if n > w + (l[-1:] == b' ') * 2: P.append(f'{n} letters in a line: {l[:30]}')
    if len(x) >= exe.ROOM: P.append(f'too long ({len(x)})')
    page = max(1 + len(re.sub(rb'^(\xf6)+|(\xf6)+$', b'', q).split(b'\xf6')) for q in re.split(rb'[\xf1\xf4]', x))
    if page > 8: P.append(f'{page - 1} lines without a wait (at most 7)')
    f = lambda s: s.count('<F4>') + s.count('<F1>')
    a = re.sub(MARK + '+$', '', ja)
    if t[:1] not in ('=', '^') and f(re.sub('^' + MARK + '+', '', a)) > f(t): P.append('a <F4> or <F1> inside the Japanese text is missing')
    if t[:1] not in ('=', '^') and re.search('<F[146]>$', t.strip()): P.append('a mark at the end (added by itself)')
    return P
def english(ja, t, w):
    if t.startswith('='): return cells(re.sub(r'^(.*)\{(\d+)\}$', lambda m: m[1].ljust(int(m[2])), t[1:]))
    if t.startswith('^'):                                  # every line centred; two lines with an empty one between
        L = [x.strip().center(w).rstrip() for x in t[1:].split('|')]; return cells(('<F6><F6>'[4 * (len(L) > 1):] if ja[:1] == '<' else '') + '<F6><F6>'.join(L))
    a = re.match(MARK + '*', ja)[0]; e = re.search(MARK + '*$', ja[len(a):])[0]; f = lambda x: x.replace('　', '')
    return cells(f(a) + wrap(t.strip(), w) + f(e))
class Bank:
    def __init__(self): self.b = bytearray(b'\0'); self.at = {b'': 0}
    def pointer(self, t):
        assert len(t) < exe.ROOM, ('text too long', len(t), t[:40]); assert 0 not in t
        if t not in self.at: self.at[t] = len(self.b); self.b += t + b'\0'
        v = self.at[t]; a, c = divmod(v, 255 * 255); assert a < 16; return bytes([0xe0 + a, c // 255 + 1, c % 255 + 1])
def load(pattern):
    en = {}; F = sorted(glob.glob(os.path.join(game.ROOT, 'text', pattern))); assert F, f'no file text/{pattern}'
    for f in F:
        for i, l in enumerate(open(f, encoding='utf-8'), 1):
            l = l.rstrip('\n')
            if not l.strip() or l.startswith('#'): continue
            k, tab, t = l.partition('\t'); assert tab and re.fullmatch(r'\w\w:[0-9a-f]+', k), f'{f}:{i}: {l[:60]}'
            assert k not in en, f'{f}:{i}: {k} twice'; en[k] = t
    return en
def main(story='story/*.txt', texts='data.txt'):
    en = load(story); data = load(texts); out = os.path.join(game.WORK, 'en'); shutil.copytree(os.path.join(game.WORK, 'ja'), out, dirs_exist_ok=True)
    S = {n: units.Scene(n) for n in game.scripts()}; same = {}; used = set(); bank = Bank(); bad = []; todo = 0; empty = bank.pointer(b'')
    for s in S.values():
        for u in s.units:
            if u.name in en: same.setdefault((u.ja, u.who), en[u.name]); same.setdefault(u.ja, en[u.name])
    DATA = {n: tables.items(n) for n in S}; dsame = {}; left = 0
    for n in DATA:
        for p, l, c, ja, sure in DATA[n]:
            if (k := f'{n[6:8]}:{p:x}') in data: dsame.setdefault((c, ja), data[k])
    for n, s in S.items():
        b = bytearray(s.d)
        for u in s.units:
            w = width(u.name); t = en.get(u.name, same.get((u.ja, u.who), same.get(u.ja)))
            if not units.bare(u.ja): continue                                  # only marks
            if t is None: t = auto(u.ja)
            if t is None:
                if units.bare(u.ja) not in '○●⇒': todo += 1; os.environ.get('SHOW') and print(u.name, u.who, u.ja)
                continue
            used.add(u.name)
            try: x = english(u.ja, t, w); q = problems(u.ja, t, w); assert not q, '; '.join(q); ref = bank.pointer(x)
            except (AssertionError, UnicodeEncodeError) as e: bad.append((u.name, str(e), t[:50])); continue
            for p, l in u.slots:
                if l < 3: b[p:p + l] = b'\xf2' * l                        # "style off": does nothing
                else: b[p:p + 3] = ref; ref = empty
            if ref != empty and x: bad.append((u.name, 'no room for the pointer', t[:50]))
        for p, l, c, ja, sure in DATA[n]:
            k = f'{n[6:8]}:{p:x}'; w = width(k); t = data.get(k, dsame.get((c, ja)))
            if t is None: left += sure; continue
            used.add(k)
            try:
                if c: x = ascii_(t.strip()); assert len(x) <= c * 3, f'longer than {c * 3}'; x = x.center(c * 3) if ja[0] == '　' else x.ljust(c * 3)
                else: x = english(ja, t, w)
                assert l > 2, 'no room for the pointer'; b[p:p + 3] = bank.pointer(x)
            except (AssertionError, UnicodeEncodeError) as e: bad.append((k, str(e), t[:50]))
        assert len(b) == len(s.d); open(os.path.join(out, n), 'wb').write(b)
    open(os.path.join(out, 'ENGLISH.DAT'), 'wb').write(bank.b); open(os.path.join(out, 'MAIN.APL'), 'wb').write(programs.patch('MAIN.APL', exe.patch(game.original('MAIN.APL'))))
    for n in ('ENDING.APL', 'OPENING.APL'): open(os.path.join(out, n), 'wb').write(programs.patch(n, game.original(n)))
    for n, x in pictures.make().items(): open(os.path.join(out, n), 'wb').write(x)
    lost = (set(en) | set(data)) - used
    print(len(en), 'lines; units still Japanese:', todo, '; ENGLISH.DAT', len(bank.b), 'bytes; not in the game:', sorted(lost)[:8]); [print('BAD', *x) for x in bad[:60]]
    return not bad and not lost
if __name__ == '__main__': sys.exit(not main(*sys.argv[1:]))
