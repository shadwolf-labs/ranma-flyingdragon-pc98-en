"""All printed texts -> work/script.tsv (file, position, Japanese) and work/unique.tsv (times, Japanese); Japanese in the scenes' data (menus, choices, some
battle texts) -> work/data_texts.tsv (file, position, Japanese; build.py can't replace these yet). Marks: <F4> etc., see NOTES."""
import collections, os, re
import game, script
def show(b):
    o = ''; i = 0
    while i < len(b):
        if 0x81 <= b[i] <= 0xd4 and i + 1 < len(b) and 0x21 <= b[i + 1] <= 0x7e:
            try: o += (b'\x1b$B' + bytes([b[i] - 0x60, b[i + 1]]) + b'\x1b(B').decode('iso2022_jp')
            except UnicodeDecodeError: o += f'<{b[i]:02X}{b[i + 1]:02X}>'
            i += 2
        else: o += f'<{b[i]:02X}>'; i += 1
    return o
def bare(t): return re.sub(r'<\w+>|\s', '', t)
if __name__ == '__main__':
    rows = []; data = []
    for n in game.scripts():
        d = game.original(n); r = script.Reader(d).run(); rows += [(n, p, show(t)) for p, t, _ in r.txt]; code = bytearray(len(d))
        for a, e in r.span.items(): code[a:e] = b'\1' * (e - a)
        for m in re.finditer(rb'(?:[\x81-\xd4][\x21-\x7e]){3,}', d):
            if not any(code[m.start():m.end()]) and re.search('[ぁ-んァ-ヶ]', show(m.group())): data.append((n, m.start(), show(m.group())))
    u = collections.Counter(r[2] for r in rows if bare(r[2]))
    for f, l in (('script.tsv', rows), ('unique.tsv', [(c, t) for t, c in u.items()]), ('data_texts.tsv', data)): open(os.path.join(game.WORK, f), 'w', encoding='utf-8').write('\n'.join('\t'.join(map(str, x)) for x in l))
    print(len(rows), 'texts,', len(u), 'different,', sum(len(bare(t)) for t in u), 'characters')
    du = {t for *_, t in data}; print('in the data:', len(data), 'texts,', len(du), 'different,', sum(len(bare(t)) for t in du), 'characters')
