"""Redraws the pictures with Japanese writing (from work/ja) -> {file name: bytes}; build.py puts them into work/en. Alone: also proof pictures work/pictures/new_*.png.
Only words that matter are redrawn; small street signs in the background stay as they are."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import a98, ani, game
FONTS = os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts')
def font(n, s): return ImageFont.truetype(os.path.join(FONTS, n + '.ttf'), s)
def small(text, sizes, width, names=('arialbd', 'tahomabd', 'arial')):
    """a line of small letters without grey edges, the biggest that fits -> mask"""
    for s in sizes:
        for n in names:
            f = font(n, s); b = f.getbbox(text)
            if b[2] - b[0] <= width:
                m = Image.new('1', (b[2] - b[0] + 20, b[3] - b[1] + 8)); d = ImageDraw.Draw(m); d.fontmode = '1'; d.text((2 - b[0], 2 - b[1]), text, font=f, fill=1); a = np.array(m)
                r, c = np.where(a); return a[r.min():r.max() + 1, c.min():c.max() + 1]
    raise ValueError(text)
def stamp(a, m, x, y, c):
    h, w = m.shape; v = a[y:y + h, x:x + w]; v[m[:v.shape[0], :v.shape[1]]] = c
def middle(a, m, x0, x1, y0, y1, c, shadow=None):
    x = (x0 + x1 - m.shape[1]) // 2; y = (y0 + y1 - m.shape[0]) // 2
    if shadow is not None: stamp(a, m, x + 1, y + 1, shadow)
    stamp(a, m, x, y, c)
def quad(shape, lines, q, name, gap=.12, k=4, fill=1.0):
    """lines of big letters laid into the four corners q (top left, top right, bottom right, bottom left) -> mask"""
    f = font(name, 100); W = max(f.getbbox(t)[2] for t in lines); H = 100; bx = [f.getbbox(t) for t in lines]; T = max(b[3] - b[1] for b in bx); S = int(T * (1 + gap))
    m = Image.new('L', (W + 8, S * len(lines) + 8)); d = ImageDraw.Draw(m)
    for i, (t, b) in enumerate(zip(lines, bx)): d.text(((W - (b[2] - b[0])) // 2 - b[0] + 4, i * S - min(x[1] for x in bx) + 4), t, font=f, fill=255)
    w, h = m.size; src = [(0, 0), (w, 0), (w, h), (0, h)]; M = []; V = []
    for (X, Y), (x, y) in zip([(x * k, y * k) for x, y in q], src): M += [[X, Y, 1, 0, 0, 0, -x * X, -x * Y], [0, 0, 0, X, Y, 1, -y * X, -y * Y]]; V += [x, y]
    o = m.transform((shape[1] * k, shape[0] * k), Image.PERSPECTIVE, np.linalg.solve(np.array(M, float), np.array(V, float)), Image.BILINEAR)
    return np.array(o.resize((shape[1], shape[0]), Image.BOX)) > 110
def inside(shape, q):
    m = Image.new('1', (shape[1], shape[0])); ImageDraw.Draw(m).polygon(q, fill=1); return np.array(m)
def grow(m, r):
    o = np.zeros_like(m); h, w = m.shape
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y <= r * r + 1: o[max(y, 0):h + min(y, 0), max(x, 0):w + min(x, 0)] |= m[max(-y, 0):h + min(-y, 0), max(-x, 0):w + min(-x, 0)]
    return o
ARC = [(.55 + .4 * np.sin(t), .25 - .25 * np.cos(t)) for t in np.linspace(0, np.pi, 9)]
LETTERS = {'R': [[(0, 1), (0, 0), *ARC, (0, .5)], [(.4, .5), (1, 1)]], 'A': [[(0, 1), (.5, 0), (1, 1)], [(.22, .66), (.78, .66)]], 'N': [[(0, 1), (0, 0), (1, 1), (1, 0)]],
           'M': [[(0, 1), (.1, 0), (.5, .75), (.9, 0), (1, 1)]]}
def balloon(shape, boxes, word='RANMA'):
    """distance of every dot from the skeletons of the letters: fat round letters of any thickness; boxes = (x, y, width, height, turn)"""
    Y, X = np.mgrid[:shape[0], :shape[1]].astype(float); D = np.full(shape, 1e9)
    for ch, (x, y, w, h, turn) in zip(word, boxes):
        c, s = np.cos(turn), np.sin(turn)
        for line in LETTERS[ch]:
            P = [(x + w / 2 + c * (u - .5) * w - s * (v - .5) * h, y + h / 2 + s * (u - .5) * w + c * (v - .5) * h) for u, v in line]
            for (ax, ay), (bx, by) in zip(P, P[1:]):
                L = (bx - ax) ** 2 + (by - ay) ** 2; t = np.clip(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / L, 0, 1); D = np.minimum(D, np.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay)))
    return D
def big_logo(a, dx, dy, bg):
    """the title: letters 2-282 x 50-206 of LOGO00"""
    r = (slice(61 + dy, 216 + dy), slice(0 + dx, 282 + dx)); v = a[r]; v[(v == 10) | (v == 15) | (v == 3)] = bg
    v = a[45 + dy:61 + dy, dx:282 + dx]; v[(v == 10) | (v == 15)] = bg
    if dy == 0: v[v == 3] = bg
    else: m = v == 3; t = m.copy(); t[:, :58] = 0; t[5:] = 0; v[m & ~t] = bg
    D = balloon(a.shape, [(18 + dx, 84 + dy, 33, 100, -.07), (69 + dx, 79 + dy, 40, 108, .03), (127 + dx, 90 + dy, 34, 100, -.05), (179 + dx, 80 + dy, 43, 106, .03), (241 + dx, 86 + dy, 30, 102, -.03)])
    a[D < 15] = 3; a[D < 14] = 15; a[D < 10] = 10
def panel_logo(p):
    """the small logo on the main screen, 144 x 112"""
    v = p[26:92, 7:103]; v[:] = 5
    D = balloon(p.shape, [(14, 42, 11, 33, -.08), (33, 39, 12, 35, .04), (52, 43, 10, 32, -.05), (69, 39, 13, 35, .03), (89, 42, 9, 32, -.03)]); keep = p.copy()
    up = np.roll(np.roll(D, 2, 0), 2, 1); down = np.roll(np.roll(D, -2, 0), -1, 1); p[(D < 7.5) | (up < 7)] = 3; p[(D < 6.6) | (up < 6)] = 7; p[up < 4.4] = 9; p[D < 4.6] = 2
    p[(D < 4.6) & (down >= 4.6)] = 10; hi = np.roll(np.roll(D, -1, 0), -1, 1); p[(D < 2.6) & (np.roll(np.roll(D, 2, 0), 2, 1) >= 3.9)] = 6; p[(D < 1.6) & (np.roll(np.roll(D, 1, 0), 2, 1) >= 2.9)] = 7
    p[:, 103:] = keep[:, 103:]; return p
PLATES = {'DEMOP0B1': ['Ranma Saotome', 'Akane Tendo', 'Shampoo', 'Ukyo Kuonji', 'P-chan (Ryoga)', 'Shirokuro'],
          'DEMOP1B1': ['Soun Tendo', 'Kasumi Tendo', 'Nabiki Tendo', 'Genma Saotome', 'Cologne', 'Dr. Tofu'],
          'DEMOP2B1': ['Happosai', 'Tatewaki Kuno', 'Kodachi Kuno', 'The Principal', 'Gosunkugi', 'Mousse']}
def base(a, m, bg):
    """fills the mask with the pattern around it: the commonest colour of bg for each place of a 2 x 2 checker"""
    for i in range(2):
        for j in range(2):
            c = np.zeros_like(m); c[i::2, j::2] = 1; v = a[c & ~m & grow(m, 6)]; n = [(int((v == b).sum()), b) for b in bg]; a[c & m] = max(n)[1]
def make():
    out = {}; R = lambda n: ani.read(open(os.path.join(game.WORK, 'ja', n + '.ANI'), 'rb').read())
    def put(n, x, y, F): out[n + '.ANI'] = ani.pack(x, y, F)
    # title
    f = open(os.path.join(game.WORK, 'ja', 'LOGO00.A98'), 'rb').read(); a = a98.read(f)[0].copy(); big_logo(a, 0, 0, 13); out['LOGO00.A98'] = a98.pack(f, a)
    f = open(os.path.join(game.WORK, 'ja', 'LOGO01.A98'), 'rb').read(); a = a98.read(f)[0].copy(); big_logo(a, 120, -1, 13)
    v = a[232:288, 195:412]; v[:] = 13
    for t, y, w in (('LEGEND OF THE', 229, 210), ('FLYING DRAGON', 258, 224)):
        m = quad(a.shape, [t], [(303 - w // 2, y), (303 + w // 2, y), (303 + w // 2, y + 27), (303 - w // 2, y + 27)], 'ariblk'); a[grow(m, 1)] = 3; a[m] = 9
    v = a[324:342, 159:500]; v[(v == 3) | (v == 8)] = 13
    for t, y in (('Rumiko Takahashi/Shogakukan,Kitty,Fuji TV', 326), ('Translation by shadwolf-labs', 386)):
        m = small(t, (15, 14, 13, 12), 330, ('courbd',)); x = 160 if y < 380 else 140; stamp(a, m, x + 1, y, 8); stamp(a, m, x, y, 3)
    out['LOGO01.A98'] = a98.pack(f, a)
    # small logo
    x, y, F = R('CCON00A1'); p = panel_logo(np.vstack([np.hstack(F[0:2]), np.hstack(F[2:4])])); F[:4] = [p[:56, :72], p[:56, 72:], p[56:, :72], p[56:, 72:]]; put('CCON00A1', x, y, F)
    for n in ('PANL00A1', 'PANL01A1', 'PANL03A1'): x, y, F = R(n); F[0][16:128, 480:624] = p; put(n, x, y, F)
    # name plates of the introductions
    for n, T in PLATES.items():
        x, y, F = R(n)
        for i, t in enumerate(T):
            for j, (bg, c) in enumerate(((14, 4), (4, 14))): a = F[10 + 2 * i + j]; a[8:24, 7:89] = bg; middle(a, small(t, (12, 11, 10, 9), 79), 6, 90, 8, 24, c, 11)
        put(n, x, y, F)
    # signs, letters, diagrams
    def sign(n, area, old, bg, lines, q, name, c, gap=.12, edge=None, more=None):
        x, y, F = R(n); a = F[0]; m = inside(a.shape, area) & np.isin(a, old)
        if isinstance(bg, int): a[m] = bg
        else: base(a, grow(m, 1) & inside(a.shape, area), bg)
        if more: more(a)
        if lines:
            t = quad(a.shape, lines, q, name, gap)
            if edge is not None: a[grow(t, 1)] = edge
            a[t] = c
        put(n, x, y, F)
    sign('ACT262A1', [(213, 31), (273, 46), (263, 84), (204, 68)], [3, 15], 7, ['What do', 'you think', "you're doing?"], [(214, 32), (271, 47), (262, 82), (206, 68)], 'comicbd', 3)
    for n in ('ACT212A1', 'ACT212A2'): sign(n, [(11, 44), (65, 28), (71, 48), (20, 62)], [3, 15], 7, ['WA HA HA!'], [(17, 48), (60, 34), (64, 45), (21, 60)], 'comicbd', 3)
    sign('ACT293A1', [(56, 100), (180, 26), (238, 100), (215, 170), (118, 190)], [3], 7, ["RANMA'S", 'GOTTEN', 'WEAK!'], [(74, 102), (184, 42), (230, 108), (120, 170)], 'segoeprb', 3, .02)
    for n in ('ACT250A1', 'ACT430A1'): sign(n, [(127, 69), (232, 40), (232, 73), (127, 99)], [7, 9, 3, 15], 2, ['CAT CAFE'], [(127, 72), (231, 42), (231, 68), (127, 96)], 'ariblk', 7, edge=9)
    def grill(a): m = quad(a.shape, ['OKONOMIYAKI'], [(143, 90), (190, 77), (190, 85), (143, 98)], 'arialbd'); a[m] = 15
    for n in ('ACT270A1', 'ACT450A1'):
        sign(n, [(141, 98), (145, 86), (190, 74), (190, 80), (274, 74), (274, 100), (222, 108), (140, 122)], [7, 15], (1, 8), ["UCCHAN'S"], [(146, 101), (270, 78), (270, 98), (146, 121)], 'comicbd', 7, more=grill)
    sign('ACT230A1', [(148, 131), (209, 113), (209, 150), (148, 165)], [3, 15], 7, ['Bonesetting', 'Acupuncture', 'ONO CLINIC'], [(149, 132), (208, 115), (208, 148), (149, 164)], 'arialbd', 3)
    sign('ACT410B', [(30, 94), (65, 94), (65, 110), (30, 110)], [3, 15], 7, [], None, '', 3, more=lambda a: middle(a, small('CLOSED', (9, 8), 36, ('arialbd', 'arial', 'tahoma')), 30, 67, 94, 110, 3))
    x, y, F = R('ACT170A1'); a = F[0]; v = a[79:93, 132:181]; v[v == 3] = 7
    for t, X in zip('ABC', (139, 155, 172)): m = small(t, (15,), 20, ('ariblk',)); stamp(a, m, X - m.shape[1] // 2, 80, 3)
    put('ACT170A1', x, y, F)
    def poster(a):
        for t, x0, x1, y0, y1, turn in (('UNDERWEAR', 23, 38, 56, 131, 1), ('THIEF', 134, 148, 36, 86, 3)): middle(a, np.rot90(small(t, (11, 10), 74), turn), x0, x1, y0, y1, 3)
    x, y, F = R('ACT314A1'); a = F[0]
    for r in ((slice(24, 48), slice(46, 116)), (slice(36, 88), slice(133, 148)), (slice(54, 133), slice(22, 38))): v = a[r]; v[np.isin(v, [3, 11, 8])] = 14
    poster(a); a[quad(a.shape, ['WANTED'], [(48, 27), (115, 27), (115, 46), (48, 46)], 'ariblk')] = 3; put('ACT314A1', x, y, F)
    x, y, F = R('ACT317A1'); a = F[0]
    for q in ([(90, 57), (150, 25), (164, 25), (224, 105), (224, 180), (159, 180)], [(65, 64), (85, 62), (151, 180), (65, 180)]): m = inside(a.shape, q) & (a == 3); a[m] = 7
    P = lambda X, Y: ((X * 1.0853 - 558) / 3 + 50, Y * 1.0853 / 3)
    for t, X, Y, L, H in (('My dearest,', 672, 208, 200, 46), ('my darling', 712, 282, 222, 50), ('priest...', 766, 366, 200, 56), ('I long', 566, 262, 84, 34), ('for you', 566, 340, 125, 42), ('so...', 572, 440, 120, 50)):
        ux, uy = .86, -.51; vx, vy = .51, .86; a[quad(a.shape, [t], [P(X, Y), P(X + ux * L, Y + uy * L), P(X + ux * L + vx * H, Y + uy * L + vy * H), P(X + vx * H, Y + vy * H)], 'segoeprb')] = 3
    put('ACT317A1', x, y, F)
    x, y, F = R('ACT348A1'); a = F[0]; a[10:31, 225:308] = 8; a[117:136, 112:194] = np.where(a[117:136, 112:194] >= 0, 8, 8)
    for t, yy in (('Vortex of', 9), ('battle aura', 21)): m = small(t, (12, 11), 80); stamp(a, m, 306 - m.shape[1], yy, 10); stamp(a, m[:4], 306 - m.shape[1], yy, 7)
    middle(a, small('calm, cold aura', (12, 11, 10), 80), 112, 194, 117, 134, 13); put('ACT348A1', x, y, F)
    x, y, F = R('ACT349A1'); a = F[0]; a[16:90, 240:266] = 8; middle(a, small('Rising', (14,), 60), 226, 280, 36, 50, 6); middle(a, small('air', (14,), 60), 226, 280, 54, 68, 6)
    a[108:135, 222:244] = np.where(np.isin(a[108:135, 222:244], [2, 10, 3]), 8, a[108:135, 222:244]); a[108:135, 262:281] = np.where(np.isin(a[108:135, 262:281], [2, 10, 3]), 8, a[108:135, 262:281])
    middle(a, small('Warm air', (12,), 60), 222, 284, 108, 122, 10)
    v = a[144:186, 244:262]
    for r in v: c = r[r != 1]; r[r == 1] = np.bincount(c).argmax() if len(c) else 13
    middle(a, small('Cold', (9, 8), 20, ('arial', 'tahoma')), 242, 263, 148, 162, 1); middle(a, small('air', (9,), 20, ('arial', 'tahoma')), 242, 263, 162, 176, 1); put('ACT349A1', x, y, F)
    for n, q, box in (('ACT485A1', [(80, 60), (110, 18), (165, 12), (215, 50), (228, 100), (215, 155), (160, 178), (70, 182), (45, 130), (55, 60)], (66, 226, 32, 172)),
                      ('ACT487A1', [(75, 55), (120, 30), (190, 20), (205, 70), (235, 110), (225, 150), (165, 180), (90, 185), (75, 140), (60, 70)], (72, 226, 34, 176))):
        x, y, F = R(n); a = F[0]; I = inside(a.shape, q); m = grow(I & (a == 9), 3) & I; base(a, m, (13, 15, 14, 12)); x0, x1, y0, y1 = box; T = ['TODAY', 'AFTER SCHOOL', 'COME TO THE', 'SCHOOL FIELD!', 'RANMA']; h = (y1 - y0) / len(T); c = (x0 + x1) / 2
        for i, t in enumerate(T):
            w = (x1 - x0) * (min(1, len(t) / 13) * .5 + .5) * (.62 if len(t) == 5 else 1); yy = y0 + i * h; g = quad(a.shape, [t], [(c - w / 2, yy + 4), (c + w / 2, yy - 3), (c + w / 2, yy + h - 7), (c - w / 2, yy + h)], 'comicbd')
            a[grow(g, 1)] = 3; a[g] = 9; a[g & ~np.roll(np.roll(g, 1, 0), 1, 1)] = 7
        put(n, x, y, F)
    x, y, F = R('DEMO50A1'); a = F[0]; v = a[11:58, 48:70]; v[(v == 0) | (v == 11) | (v == 15)] = 14; middle(a, small('Awoo', (11, 10), 32), 43, 78, 26, 40, 0); put('DEMO50A1', x, y, F)
    return out
if __name__ == '__main__':
    P = make(); ims = []
    for n, b in P.items():
        old = os.path.getsize(os.path.join(game.WORK, 'ja', n)); print(n, old, '->', len(b), end='; '); a = [a98.read(b)[0]] if n.endswith('98') else ani.read(b)[2]
        for i, x in enumerate(a[:4] if n[:4] == 'CCON' else a[10:] if n[:5] == 'DEMOP' else a): ani.image(x).save(os.path.join(game.WORK, 'pictures', f'new_{n[:-4]}_{i:02d}.png'))
