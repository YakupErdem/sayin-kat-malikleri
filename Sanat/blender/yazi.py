"""Kendi yazi tipimiz: 'Kat Maliki' - firca ile yazilmis tabela harfleri. Iskelet cizgilerden TTF uretir. Blender'in python'u ile calisir."""
import numpy as np, struct, sys, os, math
W = 150            # firca kalinligi (1000'lik em icinde, buyuk harf yuksekligi 700)
rs = np.random.RandomState(4)
def arc(cx, cy, rx, ry, a0, a1, n=14): t = np.radians(np.linspace(a0, a1, n)); return [(cx + rx * math.cos(x), cy + ry * math.sin(x)) for x in t]
def L(*p): return list(p)
H = 700
G = {
 'A': (560, [L((60, 0), (285, 700)), L((275, 700), (510, 0)), L((140, 225), (435, 235))]),
 'B': (520, [L((95, 0), (90, 700)), arc(210, 525, 215, 172, 92, -88) , [(90, 695), (215, 697)], arc(215, 180, 245, 182, 88, -92), [(90, 355), (215, 358)], [(92, 2), (210, 0)]]),
 'C': (540, [arc(315, 350, 250, 350, 48, 312, 24)]),
 'D': (580, [L((95, 0), (90, 700)), [(90, 700), (200, 700)] + arc(200, 350, 300, 350, 90, -90, 20) + [(92, 0)]]),
 'E': (480, [L((95, 0), (90, 700)), L((90, 695), (420, 705)), L((92, 360), (370, 368)), L((95, 5), (430, 0))]),
 'F': (460, [L((95, 0), (90, 700)), L((90, 695), (420, 705)), L((92, 350), (365, 358))]),
 'G': (590, [arc(315, 350, 250, 350, 48, 330, 24), L((530, 170), (520, 330)), L((525, 325), (355, 320))]),
 'H': (580, [L((90, 0), (88, 700)), L((490, 0), (488, 705)), L((90, 355), (490, 365))]),
 'I': (260, [L((130, 0), (128, 700))]),
 'J': (430, [L((325, 705), (322, 190)), arc(190, 185, 134, 185, 0, -165)]),
 'K': (540, [L((92, 0), (90, 700)), L((455, 700), (110, 330)), L((210, 430), (480, 0))]),
 'L': (450, [L((92, 0), (90, 700)), L((92, 5), (410, 0))]),
 'M': (700, [L((85, 0), (105, 700)), L((105, 700), (350, 200)), L((350, 200), (590, 700)), L((590, 700), (615, 0))]),
 'N': (590, [L((90, 0), (92, 700)), L((92, 700), (495, 5)), L((495, 5), (498, 700))]),
 'O': (620, [arc(310, 350, 245, 350, 95, 460, 30)]),
 'P': (510, [L((95, 0), (90, 700)), [(90, 700), (210, 700)] + arc(215, 505, 235, 195, 90, -90) + [(92, 310)]]),
 'Q': (630, [arc(310, 350, 245, 350, 95, 460, 30), L((370, 175), (560, -45))]),
 'R': (530, [L((95, 0), (90, 700)), [(90, 700), (210, 700)] + arc(215, 515, 230, 185, 90, -90) + [(92, 330)], L((240, 325), (480, 0))]),
 'S': (500, [arc(255, 520, 185, 178, 30, 270, 16)[:-1] + arc(250, 172, 200, 172, 90, -155, 18)]),
 'T': (520, [L((40, 698), (480, 704)), L((262, 700), (260, 0))]),
 'U': (580, [[(90, 700), (90, 240)] + arc(290, 235, 200, 235, 180, 360, 18) + [(492, 702)]]),
 'V': (550, [L((50, 700), (275, 0)), L((275, 0), (505, 700))]),
 'W': (760, [L((45, 700), (205, 0)), L((205, 0), (380, 560)), L((380, 560), (555, 0)), L((555, 0), (715, 700))]),
 'X': (540, [L((60, 700), (480, 0)), L((475, 700), (65, 0))]),
 'Y': (530, [L((45, 700), (265, 330)), L((485, 700), (250, 300), ), L((262, 330), (258, 0))]),
 'Z': (510, [L((65, 698), (440, 702)), L((440, 700), (65, 5)), L((65, 4), (455, 0))]),
 '0': (540, [arc(270, 350, 200, 350, 95, 460, 28)]), '1': (330, [L((60, 560), (205, 700)), L((205, 700), (200, 0))]),
 '2': (500, [arc(245, 505, 178, 195, 165, -35, 16) + [(75, 5)], L((75, 5), (440, 0))]), '3': (500, [arc(235, 520, 178, 180, 150, -85, 16), arc(235, 178, 200, 178, 88, -150, 18)]),
 '4': (530, [L((340, 700), (55, 205)), L((55, 205), (480, 212)), L((362, 420), (358, 0))]), '5': (500, [L((415, 700), (120, 695)), L((120, 695), (95, 385)), [(95, 385)] + arc(235, 215, 205, 215, 110, -145, 18)]),
 '6': (520, [[(385, 700), (200, 530), (95, 330)] + arc(265, 205, 190, 205, 160, -190, 24)]), '7': (470, [L((50, 698), (420, 702)), L((420, 700), (170, 0))]),
 '8': (520, [arc(260, 525, 158, 172, 95, 460, 22), arc(260, 180, 195, 180, 95, 460, 24)]), '9': (520, [arc(255, 490, 185, 205, 10, 365, 24) + [(420, 320), (300, 0)]]),
 '.': (210, [L((105, 18), (106, 22))]), ',': (210, [L((115, 30), (70, -120))]), '!': (240, [L((122, 700), (118, 245)), L((118, 18), (119, 22))]), '?': (460, [arc(220, 520, 165, 178, 165, -60, 16) + [(225, 235)], L((222, 18), (223, 22))]),
 "'": (180, [L((95, 720), (80, 560))]), '-': (360, [L((60, 300), (300, 306))]), ':': (220, [L((110, 90), (111, 94)), L((110, 430), (111, 434))]), '/': (400, [L((50, -40), (350, 740))]), '(': (300, [arc(330, 330, 220, 440, 125, 235)]), ')': (300, [arc(-30, 330, 220, 440, 55, -55)]),
 '+': (480, [L((60, 330), (420, 336)), L((240, 150), (240, 515))]), '%': (640, [arc(170, 545, 95, 135, 90, 450, 16), arc(470, 150, 95, 135, 90, 450, 16), L((490, 700), (150, 0))]), '=': (460, [L((60, 230), (400, 234)), L((60, 430), (400, 436))]), '"': (300, [L((95, 720), (82, 560)), L((215, 720), (202, 560))]), '&': (600, [arc(265, 560, 125, 145, -60, 235, 18) + [(490, 0)], arc(250, 175, 185, 175, 120, 380, 18)]), '…': (560, [L((95, 18), (96, 22)), L((275, 18), (276, 22)), L((455, 18), (456, 22))]), '–': (500, [L((60, 300), (440, 306))]), '*': (400, [L((200, 700), (200, 460)), L((95, 640), (305, 520)), L((305, 640), (95, 520))]), '#': (560, [L((190, 0), (240, 700)), L((350, 0), (400, 700)), L((60, 230), (500, 238)), L((80, 470), (520, 478))]),
 '₺': (520, [[(190, 700), (188, 0)], [(188, 5)] + arc(190, 260, 270, 255, -88, 8, 12), L((60, 350), (385, 475)), L((60, 215), (385, 340))]),
 ' ': (270, []),
}
dot = lambda x, y: L((x, y), (x + 1, y + 4))
G['İ'] = (260, G['I'][1] + [dot(129, 880)]); G['Ö'] = (620, G['O'][1] + [dot(215, 880), dot(405, 880)]); G['Ü'] = (580, G['U'][1] + [dot(195, 880), dot(385, 880)]); G['Ğ'] = (590, G['G'][1] + [arc(315, 960, 118, 115, 200, 340, 9)])
hook = lambda x: [(x, -20), (x + 12, -85)] + arc(x - 8, -140, 62, 58, 60, -120, 8)
G['Ç'] = (540, G['C'][1] + [hook(320)]); G['Ş'] = (500, G['S'][1] + [hook(250)]); G['Â'] = (560, G['A'][1] + [L((190, 830), (285, 920)), L((285, 920), (385, 830))]); G['Î'] = (260, G['I'][1] + [L((45, 830), (130, 920)), L((130, 920), (220, 830))])

def smooth(p, n=5):
    p = np.array(p, float)
    if len(p) < 3: return np.array([p[0] + (p[-1] - p[0]) * t for t in np.linspace(0, 1, 7)])
    return p
def brush(p, w):
    """cizgiyi firca konturuna cevir: hafif titrek kalinlik, yuvarlak uc"""
    p = smooth(p); n = len(p); L_ = np.linalg.norm(p[-1] - p[0]) + 1
    if L_ < 12 and n <= 7: c = p.mean(0); t = np.linspace(0, -2 * np.pi, 16, endpoint=False); r = w * .62; k = 1 + .05 * np.sin(t * 3 + rs.rand() * 6); return np.stack([c[0] + np.cos(t) * r * k, c[1] + np.sin(t) * r * k], 1)
    d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; nrm = np.stack([-d[:, 1], d[:, 0]], 1); s = np.linspace(0, 1, n); ph = rs.rand() * 6
    hw = w / 2 * (1.03 - .10 * s + .045 * np.sin(s * 5 + ph)) * (1 - .10 * np.abs(d[:, 0]))       # yatay cizgiler ince
    a, b = p + nrm * hw[:, None], p - nrm * hw[:, None]
    def cap(c, dr, r, s0): t = np.linspace(0, np.pi, 7)[1:-1]; nn = np.array((-dr[1], dr[0])); return [c + (nn * math.cos(x) + dr * math.sin(x) * .62) * r for x in t]
    out = list(a) + cap(p[-1], d[-1], hw[-1], 1) + list(b[::-1]) + cap(p[0], -d[0], hw[0], 0); out = np.array(out)
    ar = np.sum(out[:, 0] * np.roll(out[:, 1], -1) - np.roll(out[:, 0], -1) * out[:, 1]); return out if ar < 0 else out[::-1]      # TrueType: saat yonu

def build(path, family, w):
    names = ['.notdef'] + list(G); low = {}
    trl = str.maketrans("abcçdefgğhıijklmnoöprsştuüvyzqwxâî", "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZQWXÂÎ")
    cmap = {ord(c): i + 1 for i, c in enumerate(G)}
    for a, b in trl.items(): cmap[a] = cmap[b]
    cmap[0x2019] = cmap[ord("'")]; cmap[0x2018] = cmap[ord("'")]; cmap[0x201C] = cmap[ord('"')]; cmap[0x201D] = cmap[ord('"')]; cmap[0xA0] = cmap[32]; cmap[0x2014] = cmap[0x2013]
    glyf, loca, hm = b'', [0], []; allx, ally = [], []; mp = mc = 0
    for nm in names:
        adv, st = (500, []) if nm == '.notdef' else G[nm]; adv += 22; cs = [np.round(brush(np.array(s, float) + (11, 0), w)).astype(int) for s in st]
        if not cs: hm.append((adv, 0)); loca.append(len(glyf)); continue
        P = np.vstack(cs); x0, y0 = P.min(0); x1, y1 = P.max(0); allx += [x0, x1]; ally += [y0, y1]; ends = np.cumsum([len(c) for c in cs]) - 1; mp = max(mp, len(P)); mc = max(mc, len(cs)); dl = np.diff(np.vstack([[0, 0], P]), axis=0)
        g = struct.pack('>hhhhh', len(cs), x0, y0, x1, y1) + b''.join(struct.pack('>H', e) for e in ends) + struct.pack('>H', 0) + bytes([1] * len(P)) + b''.join(struct.pack('>h', v) for v in dl[:, 0]) + b''.join(struct.pack('>h', v) for v in dl[:, 1]); g += b'\0' * (-len(g) % 4); glyf += g; loca.append(len(glyf)); hm.append((adv, x0))
    n = len(names); asc, desc = 1080, -260
    codes = sorted(cmap); segs = []
    for c in codes:
        if segs and c == segs[-1][1] + 1 and cmap[c] - c == segs[-1][2]: segs[-1][1] = c
        else: segs.append([c, c, cmap[c] - c])
    segs.append([0xFFFF, 0xFFFF, 1]); sc = len(segs); e = int(math.log2(sc)); sr = 2 * 2 ** e
    sub = struct.pack('>HHHHHHH', 4, 16 + 8 * sc, 0, sc * 2, sr, e, sc * 2 - sr) + b''.join(struct.pack('>H', s[1]) for s in segs) + b'\0\0' + b''.join(struct.pack('>H', s[0]) for s in segs) + b''.join(struct.pack('>H', s[2] & 0xFFFF) for s in segs) + b'\0\0' * sc
    cm = struct.pack('>HHHHIHHI', 0, 2, 0, 3, 20, 3, 1, 20) + sub
    nl = [(1, family), (2, 'Regular'), (3, family + ' 1.0'), (4, family), (5, 'Version 1.0'), (6, family.replace(' ', ''))]; st = b''; rec = b''
    for i, t in nl: b = t.encode('utf-16-be'); rec += struct.pack('>HHHHHH', 3, 1, 0x409, i, len(b), len(st)); st += b
    T = {'head': struct.pack('>IIIIHHQQhhhhHHhhh', 0x10000, 0x10000, 0, 0x5F0F3CF5, 3, 1000, 0, 0, min(allx), min(ally), max(allx), max(ally), 0, 8, 2, 1, 0), 'hhea': struct.pack('>IhhhHhhhhhhhhhhhH', 0x10000, asc, desc, 0, max(a for a, _ in hm), 0, 0, max(allx), 1, 0, 0, 0, 0, 0, 0, 0, n), 'maxp': struct.pack('>IHHHHHHHHHHHHHH', 0x10000, n, mp, mc, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0),
         'hmtx': b''.join(struct.pack('>Hh', a, b) for a, b in hm), 'cmap': cm, 'loca': b''.join(struct.pack('>I', x) for x in loca), 'glyf': glyf, 'name': struct.pack('>HHH', 0, len(nl), 6 + 12 * len(nl)) + rec + st, 'post': struct.pack('>IIhhIIIII', 0x30000, 0, -100, 50, 0, 0, 0, 0, 0),
         'OS/2': struct.pack('>HhHHHhhhhhhhhhhh10sIIII4sHHHhhhHHIIhhHHH', 4, 520, 700, 5, 0, 650, 600, 0, 75, 650, 600, 0, 350, 50, 300, 0, b'\0' * 10, 5, 0, 0, 0, b'SKM ', 0x40, 32, 0x20BA, asc, desc, 0, asc, -desc, 0x11, 0, 500, 700, 0, 32, 1)}
    k = sorted(T); m = len(k); e = int(math.log2(m)); sr = 16 * 2 ** e; off = 12 + 16 * m; hd = struct.pack('>IHHHH', 0x10000, m, sr, e, 16 * m - sr); body = b''
    for t in k:
        d = T[t]; pad = d + b'\0' * (-len(d) % 4); cs = sum(struct.unpack('>%dI' % (len(pad) // 4), pad)) & 0xFFFFFFFF; hd += t.encode() + struct.pack('>III', cs, off + len(body), len(d)); body += pad
    open(path, 'wb').write(hd + body); print(path, n, 'harf')
if __name__ == "__main__":
    D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "SayinKatMalikleri", "Assets", "Yazi"); os.makedirs(D, exist_ok=True)
    build(f"{D}/KatMaliki-Kalin.ttf", "Kat Maliki Kalin", 150); rs = np.random.RandomState(9); build(f"{D}/KatMaliki.ttf", "Kat Maliki", 98)
