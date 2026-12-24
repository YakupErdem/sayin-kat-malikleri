"""Ses atolyesi: fiziksel modelleme (dalga kilavuzu klarnet, telli calgi, cam/ahsap/metal modlari) + merdiven boslugu yankisi. Hazir ornek ya da TTS yok."""
import numpy as np, wave, os, sys, math, time
SR = 44100; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "SayinKatMalikleri", "Assets", "Ses"); os.makedirs(OUT, exist_ok=True); rs = np.random.RandomState(11)
def T(d): return np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, sl=1.0):        # fft tabanli yumusak bant
    n = len(x); m = 1 << int(np.ceil(np.log2(n + 4096))); X = np.fft.rfft(x, m); f = np.fft.rfftfreq(m, 1 / SR) + 1e-6; g = np.ones_like(f)
    if lo: g *= 1 / (1 + (lo / f) ** (4 * sl))
    if hi: g *= 1 / (1 + (f / hi) ** (4 * sl))
    return np.fft.irfft(X * g, m)[:n]
def peaks(x, bands):                           # formant / govde rezonansi
    n = len(x); m = 1 << int(np.ceil(np.log2(n + 4096))); X = np.fft.rfft(x, m); f = np.fft.rfftfreq(m, 1 / SR); g = np.full_like(f, .10)
    for c, bw, a in bands: g += a / (1 + ((f - c) / bw) ** 2)
    return np.fft.irfft(X * g, m)[:n]
def conv(x, h): n = len(x) + len(h) - 1; m = 1 << int(np.ceil(np.log2(n))); return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:n]
def room(rt=1.1, bright=3800, pre=.011, seed=1, size=1.0):    # tas merdiven boslugu
    r = np.random.RandomState(seed); t = T(rt * 1.15); L = []
    for ch in range(2):
        n = r.randn(len(t)); lo = filt(n, 180, 900) * np.exp(-6.9 * t / rt); mi = filt(n, 900, bright) * np.exp(-6.9 * t / (rt * .72)); hi = filt(n, bright, 9000) * np.exp(-6.9 * t / (rt * .33)) * .5; h = (lo * 1.2 + mi + hi) * (1 - np.exp(-t / .012))
        for k in range(9): d = pre * size * (1 + k * .85 + r.rand() * .5); i = int(d * SR); h[i:i + 3] += (.9 ** k) * (r.rand() * .8 + .4) * (1 if r.rand() > .4 else -1) * 5
        L.append(h / np.sqrt(np.sum(h ** 2)))
    return L
MERD, ODA, KUCUK = room(1.15), room(.42, 5200, .006, 2), room(.20, 6500, .003, 3)
def wet(x, R, a=.3, tail=None):
    y = [np.r_[x, np.zeros(len(h) - 1)] + a * conv(x, h) * 1.0 for h in R]; return np.stack(y, 1)
def save(name, x, peak=.8, fade=.006, mono=False, trim=True):
    x = np.asarray(x, float); x = x[:, None] if x.ndim == 1 else x; e = np.abs(x).max(1); m = e.max() + 1e-9
    if trim: k = np.nonzero(e > m * .0012)[0]; x = x[max(0, k[0] - 40):k[-1] + 1]
    n = int(fade * SR); w = np.linspace(0, 1, n)[:, None]; x[:min(60, n)] *= np.linspace(0, 1, min(60, n))[:, None]; x[-n:] *= w[::-1]; x = np.tanh(x / m * 1.15) / np.tanh(1.15) * peak
    if mono: x = x.mean(1, keepdims=True)
    with wave.open(f"{OUT}/{name}.wav", "wb") as f: f.setnchannels(x.shape[1]); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767 + (rs.rand(*x.shape) - .5)).astype('<i2').tobytes())
def modes(d, fs, amps, decs, hit=.0006, bright=1.0):          # modal vurus
    t = T(d); y = sum(a * np.sin(2 * np.pi * f * t + rs.rand() * 6) * np.exp(-t / q) for f, a, q in zip(fs, amps, decs)); return y * (1 - np.exp(-t / hit))
def noiseburst(d, lo, hi, q, a=1): t = T(d); return a * filt(rs.randn(len(t)), lo, hi) * np.exp(-t / q)
def add(a, b, at): i = int(at * SR); n = max(len(a), i + len(b)); y = np.zeros(n); y[:len(a)] += a; y[i:i + len(b)] += b; return y
# --------------------------------------------- klarnet (dalga kilavuzu, kamis yansitma tablosu)
def clarinet(freq, breath, growl=0.0, seed=0):
    """freq, breath: ornek bazinda diziler. Tek sifirli sinir suzgeci harmonikleri tiz perdede de yasatir (olculdu)."""
    n = len(freq); N = 2048; buf = [0.0] * N; w = 0; s1 = 0.0; out = [0.0] * n; r = np.random.RandomState(seed); ns = filt(r.randn(n), 500, 7000); f = freq.tolist(); b = (np.minimum(breath, .92) * .94).tolist(); nz = ns.tolist(); gr = (1 + growl * .55 * np.sin(2 * np.pi * np.cumsum(np.full(n, 73.0)) / SR)).tolist()
    for i in range(n):
        D = SR / f[i] * .5 - .5; p = w - D; j = math.floor(p); fr = p - j; s = buf[j % N] * (1 - fr) + buf[(j + 1) % N] * fr
        lp = .5 * (s + s1); s1 = s; refl = -.95 * lp; br = b[i] * gr[i] * (1 + .07 * nz[i]); pd = refl - br; k = .7 - .3 * pd; k = 1.0 if k > 1 else -1.0 if k < -1 else k; buf[w % N] = br + pd * k; w += 1; out[i] = s
    y = filt(np.array(out), 120, None); e = y / (np.abs(y).max() + 1e-9); y = y + .16 * filt(e * e - (e * e).mean(), 200, None)       # kamis asimetrisi: cift harmonikler
    return .8 * filt(y, None, 5200) + .25 * filt(y, 1500, 7000) + .010 * ns * breath

def vowel(x, v, k=.8):
    F = dict(a=((760, 130, 2.2), (1250, 160, 1.5), (2600, 260, .6)), e=((500, 100, 2.0), (1850, 200, 1.5), (2600, 260, .7)), i=((330, 80, 1.8), (2200, 220, 1.4), (3000, 300, .7)), o=((480, 100, 2.4), (880, 130, 1.5), (2500, 300, .3)), u=((350, 80, 2.4), (760, 120, 1.0), (2300, 300, .2)))[v]; return (1 - k) * x + k * peaks(x, F)
def morph(x, v1, v2): t = np.linspace(0, 1, len(x)); s = t * t * (3 - 2 * t); return vowel(x, v1) * (1 - s) + vowel(x, v2) * s
def syl(f0, d, shape, v1, v2, seed, amp=1.0, growl=0.0):
    t = T(d + .05); u = np.clip(t / d, 0, 1); f = f0 * 2 ** (np.interp(u, *shape) / 12) * (1 + .006 * np.sin(2 * np.pi * 5.8 * t) * smooth(u)); e = np.clip(t / .016, 0, 1) * np.clip((d - t) / .035 + .0, 0, 1); br = .86 * amp * e * (1 + .10 * np.sin(np.pi * u)); pre = np.full(int(.05 * SR), f[0]); y = clarinet(np.r_[pre, f], np.r_[np.linspace(0, .45, len(pre)), br], growl, seed); y = y[int(.03 * SR):]; return morph(y, v1, v2)
def smooth(u): return u * u * (3 - 2 * u)
def seslendirme():
    A = 233.08; sh = {"duz": ([0, .3, 1], [-1.0, .3, -.6]), "yuk": ([0, .5, 1], [-1.5, .2, 3.4]), "in": ([0, .3, 1], [1.5, .6, -3.2]), "kiv": ([0, .25, .5, .75, 1], [0, 2.1, -.4, 1.4, -1.0]), "sor": ([0, .55, 1], [-2.2, -.6, 5.4]), "tep": ([0, .4, 1], [-2.0, 4.2, .4])}
    V = "aeiou"; hic = [0, 1, 4, 5, 7, 8]      # hicaz dizisi: konusma ezgisi yerli kalir
    for i in range(16): k = list(sh)[i % 4]; d = .085 + .055 * rs.rand(); s = syl(A * 2 ** (hic[i % 6] / 12), d, sh[k], V[rs.randint(5)], V[rs.randint(5)], i); save(f"nurten_hece_{i:02d}", wet(s, MERD, .16), .62)
    for nm, seq in {"oh": [("tep", 5, .34, "o", "o", 0)], "ay": [("in", 12, .42, "a", "i", 0)], "sasir": [("sor", 7, .13, "a", "e", 0), ("tep", 12, .50, "a", "a", .0)], "kizgin": [("duz", 0, .16, "e", "a", .5), ("in", 1, .16, "a", "o", .5), ("kiv", 4, .42, "a", "a", .55)], "gulus": [("in", 12, .085, "e", "a", 0), ("in", 11, .085, "e", "a", 0), ("in", 8, .085, "e", "a", 0), ("in", 7, .085, "e", "a", 0), ("in", 5, .20, "e", "a", 0)], "hmm": [("kiv", 0, .46, "u", "u", 0)], "selam": [("yuk", 5, .15, "e", "a", 0), ("kiv", 7, .32, "a", "o", 0)], "ic": [("in", 8, .55, "o", "u", 0)], "soru": [("duz", 4, .10, "e", "e", 0), ("sor", 5, .26, "e", "i", 0)]}.items():
        y = np.zeros(10); at = 0
        for j, (k, st, d, a, b, g) in enumerate(seq): y = add(y, syl(A * 2 ** (st / 12), d, sh[k], a, b, 40 + j, 1.0, g), at); at += d + .018
        save("nurten_" + nm, wet(y, MERD, .20), .72)
# --------------------------------------------- telli (cura) ve vurmali
def pluck(f, d, pos=.13, br=.55, seed=0, dec=.9965):
    n = int(d * SR); P = SR / f; N = int(P); fr = P - N; r = np.random.RandomState(seed); ex = filt(r.randn(N * 2), None, 3000 + 6500 * br)[:N]; c = int(N * pos) + 1; ex = ex - np.roll(ex, c); buf = ex / np.abs(ex).max(); b = buf.tolist(); out = [0.0] * n; prev = 0.0; g = dec
    for i in range(n): a = b[i % N]; nx = b[(i + 1) % N]; v = g * ((1 - .5 * (1 - br * .55)) * a + .5 * (1 - br * .55) * nx); v2 = (1 - fr * .5) * v + fr * .5 * prev; prev = v; out[i] = a; b[i % N] = v2
    return np.array(out)
def cura(f, d, seed=0, v=1.0):
    y = pluck(f, d, .11, .75, seed) + .75 * pluck(f * 1.0028, d, .12, .7, seed + 1) + .35 * pluck(f * 2.003, d * .8, .1, .8, seed + 2)[:int(d * SR)].repeat(1) if False else pluck(f, d, .11, .75, seed) + .75 * pluck(f * 1.0028, d, .12, .7, seed + 1); y = y + noiseburst(d, 1800, 7000, .004, .30)[:len(y)]; return v * peaks(y, ((240, 60, 1.4), (420, 90, 1.6), (900, 250, 1.1), (2300, 900, 1.0)))
def dum(v=1): t = T(.5); return v * (np.sin(2 * np.pi * (88 * t + 34 * .03 * (1 - np.exp(-t / .03)))) * np.exp(-t / .13) + .35 * np.sin(2 * np.pi * 176 * t) * np.exp(-t / .05) + noiseburst(.5, 200, 1500, .008, .5))
def tek(v=1): return v * (modes(.25, (415, 690, 1010, 1530, 2210), (.6, .8, .7, .5, .4), (.05, .045, .035, .02, .015)) + noiseburst(.25, 1500, 8000, .012, .8))
def ka(v=1): return v * .6 * (modes(.15, (520, 890, 1400), (.4, .6, .5), (.02, .02, .015)) + noiseburst(.15, 2500, 9000, .008, .7))
def zil(v=1): fs = (3180, 4270, 5460, 6890, 8120, 9340); return v * .35 * modes(.35, fs, (1, .9, .8, .6, .5, .4), (.09, .08, .07, .05, .04, .03))
def bass(f, d, v=1): t = T(d); return v * filt(pluck(f, d, .3, .2, 3, .998), None, 700) * 1.6
def note(s): return 220.0 * 2 ** (s / 12)
def klar_line(seq, beat, leg=.92, seed=0):     # tek nefes: kesintisiz perde egrisi, carpma ve kaydirma
    tot = sum(b for _, b in seq) * beat + .15; n = int(tot * SR); f = np.zeros(n); br = np.zeros(n); at = 0; prev = None; r = np.random.RandomState(seed)
    for s, b in seq:
        a, e = int(at * SR), int((at + b * beat) * SR); m = e - a; t = np.arange(m) / SR; at += b * beat
        if s is None: f[a:e] = prev or note(0); br[a:e] = 0; continue
        F0 = note(s); g = np.ones(m) * F0; gl = int(.030 * SR)
        if prev: g[:gl] = np.geomspace(prev, F0, gl)
        elif m > gl: g[:gl] = np.geomspace(F0 * .955, F0, gl)
        if b >= 1 and r.rand() < .45: o = int(.045 * SR); g[gl:gl + o] = F0 * 2 ** (1.4 / 12)
        vib = np.clip((t - .16) / .25, 0, 1); g = g * (1 + .010 * vib * np.sin(2 * np.pi * 5.4 * t)); f[a:e] = g; ee = np.ones(m); k = int(m * leg); ee[k:] = np.linspace(1, .55, m - k); ee[:300] *= np.linspace(.55, 1, 300); br[a:e] = (.84 + .07 * r.rand()) * ee; prev = F0
    f[at and int(at * SR):] = prev or note(0); x = np.arange(200) / 200; ker = np.ones(400) / 400; br = np.convolve(br, ker, 'same'); f[f == 0] = note(0); return clarinet(f, br, 0, seed) * .8
def muzik():
    """9/8 (2+2+2+3) agir roman havasi, La hicaz. Komsu dedikodusu temposu."""
    bt = 60 / 132 / 1; e8 = bt / 1.0 * .5 * 1.02; bar = 9 * e8; 
    tema = [[(7, 2), (8, 1), (7, 1), (5, 2), (4, 1), (5, 1), (7, 1)], [(5, 2), (4, 1), (1, 1), (0, 2), (1, 2), (4, 1)], [(7, 1), (8, 1), (10, 2), (8, 1), (7, 1), (5, 1), (7, 2)], [(5, 1), (4, 1), (1, 2), (0, 3), (None, 2)]]
    tema2 = [[(12, 2), (11, 1), (8, 1), (7, 2), (8, 1), (11, 1), (12, 1)], [(11, 2), (8, 1), (7, 1), (5, 2), (7, 3)], [(8, 1), (7, 1), (5, 1), (4, 1), (5, 2), (4, 1), (1, 1), (4, 1)], [(1, 1), (4, 1), (1, 1), (-2, 1), (0, 4), (None, 1)]]
    akor = [(0, (0, 4, 7)), (0, (0, 4, 7)), (5, (5, 8, 12)), (0, (0, 4, 7))]; akor2 = [(8, (8, 12, 15)), (5, (5, 8, 12)), (1, (1, 5, 8)), (0, (0, 4, 7))]
    def song(form, nm, lead=True, soft=False):
        B = len(form) * 4; N = int((B * bar) * SR); tr = {k: np.zeros(N + SR * 3) for k in ("k", "c", "p", "b", "z")}
        def put(tk, y, at, g=1.0): i = max(0, int(at * SR)); y = y[:len(tr[tk]) - i]; tr[tk][i:i + len(y)] += y * g
        hum = lambda s=.006: (rs.rand() - .5) * 2 * s
        for si, sec in enumerate(form):
            ch = akor2 if sec == "B" else akor; ml = tema2 if sec == "B" else tema; t0 = si * 4 * bar
            if sec in "AB" and lead: put("k", klar_line([x for m in ml for x in m], e8, seed=si), t0 + .012)
            for b in range(4):
                tb = t0 + b * bar; root, tri = ch[b]
                for pos, g in ((0, 1), (4, .75), (6, .85)): put("b", bass(note(root - 24 if root < 6 else root - 36), e8 * 1.9, g), tb + pos * e8 + hum())
                if sec == "C": arp = [tri[0], tri[1], tri[2], tri[1], tri[2] + 0, tri[1], tri[0], tri[1], tri[2]]
                else: arp = [None, tri[1], None, tri[2], None, tri[1], None, tri[2], tri[1]]
                for i, s in enumerate(arp):
                    if s is not None: put("c", cura(note(s - (0 if sec == "C" else 12)), .55, si * 97 + b * 13 + i, .65 + .25 * rs.rand()), tb + i * e8 + hum())
                    if sec != "C" and s is not None: put("c", cura(note((tri[2] if s == tri[1] else tri[0] + 12) - 12), .5, si * 7 + b + i * 5, .45), tb + i * e8 + .008 + hum())
                pat = [(0, dum, 1), (2, tek, .7), (4, dum, .8), (5, ka, .5), (6, tek, .85), (7, ka, .4), (8, tek, .6)] if b % 4 != 3 else [(0, dum, 1), (2, tek, .7), (3, ka, .5), (4, dum, .8), (6, tek, .8), (6.5, ka, .5), (7, tek, .6), (7.5, ka, .5), (8, tek, .8)]
                if not (soft and sec == "C"):
                    for p_, fn, v in pat: put("p", fn(v * (.85 + .2 * rs.rand())), tb + p_ * e8 + hum(.005))
                    for p_ in (2, 4, 6, 8): put("z", zil(.35 + .2 * rs.rand()), tb + p_ * e8 + hum(.004))
        def st(y, pan, w_, g): w2 = [conv(y, h)[:len(y)] for h in ODA]; l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4); return g * np.stack([y * l + w_ * w2[0], y * r + w_ * w2[1]], 1)
        nr = lambda y: y / (np.abs(y).max() + 1e-9); mx = st(nr(tr["k"]), .06, .28, .52) + st(nr(tr["c"]), -.35, .20, .40) + st(nr(tr["p"]), .22, .14, .50) + st(nr(tr["b"]), 0, .05, .42) + st(nr(tr["z"]), .45, .2, .10); tail = mx[N:]; mx = mx[:N]; mx[:len(tail)] += tail; mx = np.stack([filt(mx[:, c], 45, 11000) for c in (0, 1)], 1); x = np.tanh(mx / np.abs(mx).max() * 1.5); save(nm, x, .72, .0005, trim=False)
    song("CABA", "muzik_menu"); song("CACB", "muzik_kapi", soft=True) if False else song("CACACB"[:4], "muzik_kapi", soft=True)
    k = klar_line([(0, .5), (4, .5), (5, .5), (7, .5), (8, .5), (11, .5), (12, 3)], e8, seed=9); y = add(k * .9, dum(1), 0); [y := add(y, f(v), a * e8) for f, v, a in ((tek, .8, 1), (tek, .8, 2), (dum, 1, 3), (zil, 1, 3), (tek, .7, 3.5), (tek, .7, 4))]; save("jenerik_zafer", wet(add(y, cura(note(0), 1.6, 5) * .5 + cura(note(4), 1.6, 6) * .4 + cura(note(7), 1.6, 7) * .4, 3 * e8), ODA, .4), .8)
    k = klar_line([(8, 1), (7, 1), (5, 1), (4, 1), (1, 1.5), (0, 3)], e8 * 1.25, seed=4); save("jenerik_kayip", wet(add(k, dum(.8), 5.5 * e8 * 1.25), ODA, .4), .75)
# --------------------------------------------- foley
def glass(f, v=1, d=.9): r = (1, 2.32, 4.25, 6.63, 9.38); return v * modes(d, [f * a for a in r], (1, .55, .32, .18, .10), (.30, .17, .09, .05, .03), .0003) + noiseburst(d, 5000, 14000, .003, .25 * v)
def wood(f, v=1, d=.22, q=1.0): return v * modes(d, (f, f * 1.71, f * 2.63, f * 3.92, f * 5.4), (1, .7, .45, .3, .16), (.030 * q, .022 * q, .014 * q, .009 * q, .006 * q), .0004) + noiseburst(d, 900, 6000, .0045, .45 * v)
def metal(f, v=1, d=.6, q=1.0): return v * modes(d, [f * a for a in (1, 1.48, 2.09, 2.76, 3.91, 5.12, 6.7)], (.7, 1, .8, .7, .5, .35, .2), [q * a for a in (.16, .13, .10, .07, .05, .035, .02)], .0002) + noiseburst(d, 3000, 12000, .003, .4 * v)
def paper(d, dens=90, lo=1200, hi=9000, shape=None):
    t = T(d); y = np.zeros(len(t)); env = np.interp(t / d, *(shape or ([0, .15, .6, 1], [0, 1, .6, 0])))
    for _ in range(int(dens * d)): a = rs.rand() * d; i = int(a * SR); g = noiseburst(.03, lo, hi, .002 + .006 * rs.rand(), .3 + rs.rand() ** 3 * 1.4); g = g[:len(y) - i]; y[i:i + len(g)] += g
    return (y + .35 * filt(rs.randn(len(t)), lo * 1.4, hi) * (.6 + .4 * np.interp(t, np.linspace(0, d, 12), rs.rand(12)))) * env
def foley():
    for i in range(3):       # tavla pulu / tas: dugme
        save(f"ui_tas_{i}", wet(add(wood(980 + 120 * i, 1, .16, .7), wood(1500 + 90 * i, .35, .1, .6), .013), KUCUK, .25), .5)
    save("ui_geri", wet(add(wood(720, .9, .16), wood(560, .8, .16), .055), KUCUK, .25), .5); save("ui_ac", wet(add(paper(.26, 120), wood(620, .5), .20), KUCUK, .3), .5); save("ui_salter", wet(add(metal(1450, .5, .12, .25) + wood(420, 1, .12)[:int(.12 * SR)], wood(300, .8, .14), .028), KUCUK, .35), .6); save("ui_kaydir", wood(1650, .5, .05, .35), .22)
    save("kasik", wet(add(glass(2350), glass(2410, .7), .115), ODA, .25), .55); save("kasik_uc", wet(add(add(glass(2350), glass(2410, .7), .10), glass(2790, .9), .20), ODA, .25), .55); save("bardak", wet(add(glass(1780, .8), glass(3120, .5), .03), ODA, .2), .5)
    save("yanlis", wet(add(wood(210, 1, .3, 2.2), wood(165, 1, .35, 2.4), .12), MERD, .15), .6)
    for i in range(3): f = 142 + 9 * i; k = modes(.4, (f, f * 1.63, f * 2.41, f * 3.3, f * 4.7, f * 6.9), (1, .8, .55, .35, .22, .12), (.055, .04, .028, .018, .010, .006), .0012) + noiseburst(.4, 500, 3200, .007, .8); save(f"tiklat_{i}", wet(k, MERD, .42), .85)
    t = T(.95); ding = .0 * t; y = np.zeros(int(.95 * SR));  # mekanik zil: cekic + canak
    for k in range(26): i = int((.02 + k / 29) * SR); g = metal(1180 * (1 + .002 * rs.randn()), .55 + .2 * rs.rand(), .5, 1.3); g = g[:len(y) - i]; y[i:i + len(g)] += g
    save("zil", wet(np.r_[y, np.zeros(SR // 2)] + 0, MERD, .30), .62)
    lat = add(add(metal(900, .7, .15, .3), wood(240, 1, .2), .012), metal(1300, .5, .12, .25), .06); save("kilit", wet(lat, MERD, .35), .75)
    # menteşe gicirtisi: yapis-kay surtunme
    d = 1.15; t = T(d); r = np.interp(t, np.linspace(0, d, 9), 34 + 46 * rs.rand(9)); ph = np.cumsum(r) / SR; imp = np.diff(np.floor(ph), prepend=0) * (1 + .5 * rs.randn(len(t))); cr = peaks(imp, ((430, 30, 5), (960, 45, 6), (1510, 70, 4), (2380, 110, 3))) * np.interp(t / d, [0, .1, .5, .85, 1], [0, .8, 1, .5, 0]); save("gicirti", wet(add(lat * .5 * np.abs(cr).max(), cr, .10), MERD, .35), .55); save("gicirti_kisa", wet(cr[int(.2 * SR):int(.62 * SR)] * np.hanning(int(.62 * SR) - int(.2 * SR)), MERD, .3), .4)
    sl = modes(.6, (62, 108, 171, 260, 390, 610), (1.2, 1, .8, .5, .4, .2), (.13, .10, .07, .05, .03, .02), .002) + noiseburst(.6, 120, 2600, .022, 1.2); save("kapi_carp", wet(add(sl, lat * .6, .012), MERD, .75), .95); save("ayak_kapi", wet(add(wood(118, 1.2, .3, 2), noiseburst(.2, 300, 2000, .02, .6), 0), MERD, .4), .85)
    ch = np.zeros(10); [ch := add(ch, metal(2100 + 1500 * rs.rand(), .2 + .4 * rs.rand(), .25, .5), .5 * rs.rand() ** 1.4) for _ in range(20)]; save("zincir", wet(ch, MERD, .3), .5)
    save("otomat", wet(add(wood(520, .9, .1, .7), metal(1700, .4, .1, .2), .004), MERD, .3), .6); t = T(3.0); hum = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((100, 1), (200, .5), (300, .35), (400, .12), (700, .08))) * (1 + .05 * np.sin(2 * np.pi * 1 / 1.5 * t)); save("lamba_vizilti", hum + .1 * filt(rs.randn(len(t)), 800, 4000), .08, .02, True, False)
    for i in range(3): save(f"kagit_{i}", wet(paper(.22 + .06 * i, 130), KUCUK, .2), .5)
    save("zarf", wet(add(paper(.45, 170, 900, 7000), paper(.12, 260, 1800, 11000), .40), KUCUK, .25), .6); save("para_say", wet(add(add(add(paper(.11, 260, 1500, 9000), paper(.11, 260, 1500, 9000), .10), paper(.11, 260, 1500, 9000), .20), paper(.16, 260, 1200, 9000), .30), KUCUK, .2), .6)
    co = np.zeros(10); [co := add(co, metal(3300 + 1700 * rs.rand(), .4 + .5 * rs.rand(), .5, .9), a) for a in (0, .055, .10, .19, .25)]; save("bozuk", wet(co, ODA, .25), .5); save("bozuk_tek", wet(metal(4150, .8, .5, 1.0), ODA, .2), .4)
    st = add(wood(96, 1.3, .3, 2.4), noiseburst(.15, 200, 1800, .012, 1.0), 0); save("kase", wet(st, ODA, .25), .9)
    y = np.zeros(10); [y := add(y, glass(f, .8, 1.3), i * .085) for i, f in enumerate((1318.5, 1396.9, 1760, 1975.5, 2637))]; save("yakaladin", wet(add(y, dum(1.0), 0), ODA, .35), .8)
    b = np.sin(2 * np.pi * 172 * T(.42)) * (np.sign(np.sin(2 * np.pi * 172 * T(.42))) * .4 + .6) * ((T(.42) % .21) < .13); save("telefon", wet(add(filt(b, 120, 1400) * .8, wood(180, .4), 0), KUCUK, .2), .5); save("mesaj", wet(add(glass(1975, .7, .5), glass(2637, .8, .7), .07), KUCUK, .15), .42)
    t = T(2.2); dr = filt(np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, .25, 1.9, 2.2], [40, 118, 108, 60])) / SR)) + 1.2 * rs.randn(len(t)), 90, 1500) * np.interp(t, [0, .1, 1.9, 2.2], [0, 1, 1, 0]) * (1 + .4 * np.sin(2 * np.pi * 27 * t)); save("matkap", wet(dr, MERD, .5), .6)
    t = T(1.4); sg = np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 1.4], [230, 34])) / SR); save("elektrik_git", wet(add(filt(sg * np.exp(-t / .5) + .2 * sg ** 3, 60, 1800), wood(200, 1, .2), 0), MERD, .3), .6)
    save("kedi", wet(morph(clarinet(np.interp(T(.62), [0, .12, .35, .62], [520, 760, 700, 430]), np.interp(T(.62), [0, .05, .45, .62], [0, .82, .8, 0]), 0, 5), "i", "a"), MERD, .25), .55); save("nazar_catla", wet(add(glass(3400, 1, .6), add(glass(4200, .6, .3), glass(5100, .5, .3), .05), .01), MERD, .3), .7)
    d = 9.0; n = int(d * SR); x = filt(rs.randn(n), 60, 420) * .55 + filt(rs.randn(n), 400, 1600) * .10       # sahanlik ortami: uzak sokak, serceler, ust kat
    def chirp(f, m): t = T(.07); return np.sin(2 * np.pi * np.cumsum(f + m * np.sin(np.pi * t / .07)) / SR) * np.hanning(len(t))
    for a in (1.1, 1.24, 1.36, 4.8, 4.93, 6.9, 7.05, 7.2, 7.33): c = chirp(3900 + 500 * rs.rand(), 900) * .07; i = int(a * SR); x[i:i + len(c)] += c
    for a in (2.6, 3.05, 5.9): c = filt(wood(90, .55, .3, 2), None, 420); i = int(a * SR); x[i:i + len(c)] += c * .6
    X = np.stack([conv(x, h)[:n] * .5 + x * .5 for h in MERD], 1); xf = int(1.0 * SR); w = np.linspace(0, 1, xf)[:, None]; Y = X[xf:].copy(); Y[-xf:] = Y[-xf:] * (1 - w) + X[:xf] * w; save("ortam_sahanlik", Y, .35, .0005, trim=False)
    d = 7.0; n = int(d * SR); t = T(d); cr = filt(rs.randn(n), 300, 2600) * (.6 + .4 * np.interp(t, np.linspace(0, d, 15), rs.rand(15))); sp = np.zeros(n); at = .2                 # tv: duvardan gelen bogukluk
    while at < d - .5: q = .08 + .13 * rs.rand(); s = T(q); f0 = 125 * 2 ** (rs.rand() * .5); g = filt(np.sign(np.sin(2 * np.pi * np.cumsum(np.full(len(s), f0)) / SR)) * np.hanning(len(s)), 200, 1500); i = int(at * SR); sp[i:i + len(g)] += peaks(g, ((400 + 400 * rs.rand(), 90, 3), (1000 + 900 * rs.rand(), 150, 2))); at += q + (.03 if rs.rand() > .16 else .30)
    x = filt(.35 * cr / np.abs(cr).max() + .5 * sp / np.abs(sp).max(), 260, 1700); X = np.stack([conv(x, h)[:n] * .5 + x for h in ODA], 1); xf = int(.6 * SR); w = np.linspace(0, 1, xf)[:, None]; Y = X[xf:].copy(); Y[-xf:] = Y[-xf:] * (1 - w) + X[:xf] * w; save("tv_mac", Y, .4, .0005, trim=False)
    t = T(4.0); st_ = filt(rs.randn(len(t)), 1800, 7000) * (.7 + .3 * np.sin(2 * np.pi * .5 * t)); save("caydanlik", st_ + .25 * filt(rs.randn(len(t)), 150, 500), .14, .0005, True, False)
if __name__ == "__main__":
    t0 = time.time(); dict(s=seslendirme, m=muzik, f=foley)[sys.argv[1]](); print(sys.argv[1], "sure", round(time.time() - t0, 1))
