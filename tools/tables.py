"""Texts in the data of the scenes: lines of menus (command 8B: address -> width in cells, then the lines) and single texts ended by 0 (fights, reached by pointers).
items(file) -> [(position, length in bytes, cells or 0 for a single text, Japanese)]; run: -> work/data_items.tsv"""
import os, re
import game, script, extract, units
TEXT = rb'(?:[\x81-\xd4][\x21-\x7e]|[\xf1-\xf7])'
def items(n):
    d = game.original(n); r = script.Reader(d).run(); code = bytearray(len(d)); out = []
    for a, e in r.span.items(): code[a:e] = b'\1' * (e - a)
    menus = {}
    for a, c in r.cmd.items():
        if c == 0x8b:
            for p in range(a, r.end[a]):
                if r.adr.get(p) == 'data': menus.setdefault(r.w(p), a)
    for m in re.finditer(TEXT + b'+', d):
        p, e = m.span(); t = m.group(); j = extract.show(t)
        if any(code[p:e]) or not re.search('[\u3041-\u30ff\u4e00-\u9fff]', j): continue
        if p - 1 in menus or (1 <= d[p - 1] <= 16 and len(t) % (2 * d[p - 1]) == 0 and d[e] != 0):
            w = d[p - 1] * 2; out += [(q, w, w // 2, extract.show(d[q:q + w]), p - 1 in menus) for q in range(p, e - w + 1, w)]
        else: out.append((p, e - p, 0, j, d[e] == 0))
    return out
if __name__ == '__main__':
    L = []; seen = {}
    for n in game.scripts():
        for p, l, c, j, sure in items(n): L.append(f'{n[6:8]}:{p:x}\t{c}\t{"" if sure else "?"}\t{j}'); seen[c > 0, j] = 1
    open(os.path.join(game.WORK, 'data_items.tsv'), 'w', encoding='utf-8').write('\n'.join(L)); print(len(L), 'items', len(seen), 'different')
