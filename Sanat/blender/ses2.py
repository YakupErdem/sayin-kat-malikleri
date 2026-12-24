"""Ses atolyesi 2: diger komsularin calgi-sesleri, kendi havalari, yeni kapi olaylari. Hepsi hesaplanan calgi; ornek ya da TTS yok.
ses2.py s <ad>  |  m <ad>  |  f"""
from ses import *
import ses
L_ = lambda x: x.tolist()
# ------------------------------------------------------------ calgilar: (perde egrisi, nefes/yay egrisi) -> ses
def yay(freq, br, growl=0.0, seed=0, KV=(3.0, 2.2, .16, .127)):
    """kemence: yay-tel surtunmesi, iki gecikme hatti (koprü ve esik tarafi)"""
    n = len(freq); N = 2048; A = [0.0] * N; B = [0.0] * N; r = np.random.RandomState(seed); ns = L_(1 + .05 * filt(r.randn(n), None, 900) + .05 * filt(r.randn(n), 900, 5000)); f = L_(freq); b = L_(br); out = [0.0] * n; lp = 0.0; beta = KV[3]; w = 0
    for i in range(n):
        D = SR / f[i] - .75; d1 = D * beta; d2 = D * (1 - beta)
        p = w - d1; j = math.floor(p); fr = p - j; x1 = A[j % N] * (1 - fr) + A[(j + 1) % N] * fr
        p = w - d2; j = math.floor(p); fr = p - j; x2 = B[j % N] * (1 - fr) + B[(j + 1) % N] * fr
        lp = .62 * x1 + .38 * lp; k = -.955 * lp; e = -.995 * x2; v = b[i] * KV[2] * ns[i]; dv = v - (k + e); sl = KV[0] - KV[1] * min(1.0, b[i]); q = abs(dv * sl) + .75; t = q ** -4; t = 1.0 if t > 1 else t; nv = dv * t if b[i] > .004 else 0.0; B[w % N] = k + nv; A[w % N] = e + nv; w += 1; out[i] = x1
    y = np.array(out); y = y - filt(y, None, 60); return 5.0 * peaks(y, ((285, 50, 1.3), (460, 70, 1.5), (720, 110, 1.1), (1250, 260, 1.0), (2700, 600, 1.1), (3900, 900, .5)))
def kamis(freq, br, en, growl, seed, par, vucut, sert):
    """konik boru: kamis her devirde sabit surede acilip kapanir (darbe kurami); formant perdeyle kaymaz, siddet kapanisi keskinlestirir"""
    r = np.random.RandomState(seed); n = len(freq); b = np.clip(br, 0, 1); f = freq * (1 + .010 * filt(r.randn(n), None, 22) * 5); ph = np.cumsum(f) / SR + r.rand(); u = ph % 1; w = np.clip(en * f * (1.25 - .45 * b), .04, .62); x = np.clip(u / w, 0, 1); p = np.sin(np.pi * x ** (1 + sert * b)) ** 1.3 * (u < w); y = p - w * .6
    tur = 1 + .05 * filt(r.randn(n), None, 60) * 4 + growl * .55 * np.sin(2 * np.pi * np.cumsum(np.full(n, 66.0) * (1 + .1 * r.rand())) / SR); hava = filt(r.randn(n), 500, 6000) * (.35 + .65 * p); y = filt(y * tur * b ** 1.15, 45, par) + .035 * hava * b
    return peaks(y, vucut) * 1.6
def fagot(f, b, g=0.0, s=0): return kamis(f, b, .00125, g, s, 2600, ((470, 110, 2.3), (1150, 220, .8), (240, 90, .7)), .35)
def saks(f, b, g=0.0, s=0): return kamis(f, b, .00105, g, s, 5200, ((640, 220, 1.3), (1400, 320, 1.2), (2600, 600, .9), (260, 140, .9)), 1.1)
def mizika(freq, br, growl=0.0, seed=0):
    """tremolo mizika: iki serbest dil, dar atim; siddetle parlakligi degisir"""
    r = np.random.RandomState(seed); n = len(freq); y = np.zeros(n); j = 1 + .0025 * filt(r.randn(n), None, 25) * 6
    for det, a, w0 in ((1.0, 1, .30), (1.0048, .8, .36)):
        ph = np.cumsum(freq * det * j) / SR; b = np.clip(br, 0, 1); u = (ph + r.rand()) % 1; w = w0 * (1.15 - .55 * b); p = np.where(u < w, np.sin(np.pi * u / np.maximum(w, .05)) ** 1.5, 0); y += a * (p - w * .55)
    y = filt(y, 170, 7000) * np.clip(br, 0, None) ** 1.2; return 1.4 * peaks(y, ((520, 140, 1.2), (1700, 350, 1.3), (3100, 600, 1.0))) + .02 * filt(r.randn(n), 1500, 7000) * br * (1 + growl)
def tuba(freq, br, growl=0.0, seed=0):
    """dudak titresimli bakir: siddet arttikca ust harmonikler acilir, dudak dagilmasi"""
    r = np.random.RandomState(seed); n = len(freq); b = np.clip(br, 0, 1); jit = 1 + .012 * filt(r.randn(n), None, 18) * 4; ph = 2 * np.pi * np.cumsum(freq * jit) / SR; y = np.zeros(n); sb = np.convolve(b, np.ones(700) / 700, 'same')
    for k in range(1, 22):
        esik = .030 * k; a = np.clip((sb - esik) / (.10 + .035 * k), 0, 1) * k ** -.62 * np.exp(-((k * freq) / 1500) ** 1.3); y += a * np.sin(k * ph + .35 * k * k ** .3)
    dud = 1 + (.22 + growl * .5) * np.sin(ph * .5 + .7) * np.exp(-((sb - .5) / .4) ** 2); y = np.tanh(y * 1.3 * dud); return peaks(y, ((180, 90, 1.2), (420, 120, 1.7), (900, 220, .7))) * (.3 + .7 * sb) + .012 * filt(r.randn(n), 200, 1800) * b
CALGI = dict(necla=(yay, 311.1, 5.6, .010), sukru=(fagot, 110.0, 4.6, .004), kaan=(mizika, 261.6, 6.2, .006), riza=(tuba, 87.3, 4.2, .006), cevat=(saks, 155.6, 5.0, .012))
# her komsunun konusma hizi, ezgi genisligi, dizisi: necla sakrak, albay kisa-kesik, kaan yayvan, riza agir, cevat kaygan
HAL = dict(necla=(.080, .060, 1.15, (0, 2, 3, 7, 8, 10)), sukru=(.070, .030, .55, (0, 0, 5, 7, 5, 0)), kaan=(.090, .070, .9, (0, 3, 5, 6, 7, 10)), riza=(.115, .060, .75, (0, 1, 3, 5, 3, 1)), cevat=(.105, .075, 1.35, (0, 1, 4, 5, 7, 8)))
def hece(ad, f0, d, shape, v1, v2, seed, growl=0.0, amp=1.0):
    fn, _, vr, vd = CALGI[ad]; t = T(d + .05); u = np.clip(t / d, 0, 1); f = f0 * 2 ** (np.interp(u, *shape) * HAL[ad][2] / 12) * (1 + vd * np.sin(2 * np.pi * vr * t) * smooth(u)); a_ = dict(necla=.022, sukru=.010, kaan=.020, riza=.028, cevat=.024)[ad]; e = np.clip(t / a_, 0, 1) * np.clip((d - t) / .035, 0, 1); br = .84 * amp * e * (1 + .12 * np.sin(np.pi * u)); on = int(.05 * SR); y = fn(np.r_[np.full(on, f[0]), f], np.r_[np.linspace(0, .40, on), br], growl, seed)[int(.03 * SR):]; m = morph(y, v1, v2)
    if ad == "sukru": m[:int(.02 * SR)] += .10 * noiseburst(.02, 700, 4000, .004)[:int(.02 * SR)] * np.abs(m).max()
    return m
def seslendir(ad):
    A = CALGI[ad][1]; d0, d1, _, diz = HAL[ad]; r = np.random.RandomState(sum(map(ord, ad))); V = dict(necla="eiaie", sukru="oaoeu", kaan="aeoua", riza="ouaou", cevat="aoiea")[ad]
    sh = {"duz": ([0, .3, 1], [-1.0, .3, -.6]), "yuk": ([0, .5, 1], [-1.5, .2, 3.4]), "in": ([0, .3, 1], [1.5, .6, -3.2]), "kiv": ([0, .25, .5, .75, 1], [0, 2.1, -.4, 1.4, -1.0]), "sor": ([0, .55, 1], [-2.2, -.6, 5.4]), "tep": ([0, .4, 1], [-2.0, 4.2, .4])}
    for i in range(16): s = hece(ad, A * 2 ** (diz[i % 6] / 12), d0 + d1 * r.rand(), sh[list(sh)[i % 4]], V[r.randint(5)], V[r.randint(5)], i); save(f"{ad}_hece_{i:02d}", wet(s, MERD, .16), .62)
    C = {"oh": [("tep", 5, .34, "o", "o", 0)], "ay": [("in", 12, .42, "a", "i", 0)], "sasir": [("sor", 7, .13, "a", "e", 0), ("tep", 12, .50, "a", "a", 0)], "kizgin": [("duz", 0, .16, "e", "a", .5), ("in", 1, .16, "a", "o", .5), ("kiv", 4, .42, "a", "a", .55)], "gulus": [("in", 12 - 2 * k, .085, "e", "a", 0) for k in range(4)] + [("in", 4, .20, "e", "a", 0)], "hmm": [("kiv", 0, .46, "u", "u", 0)], "selam": [("yuk", 5, .15, "e", "a", 0), ("kiv", 7, .32, "a", "o", 0)], "ic": [("in", 8, .55, "o", "u", 0)], "soru": [("duz", 4, .10, "e", "e", 0), ("sor", 5, .26, "e", "i", 0)]}
    # kisilik imzalari
    if ad == "sukru": C["selam"] = [("duz", 0, .10, "a", "a", 0), ("duz", 0, .10, "a", "a", 0), ("duz", 7, .38, "a", "a", 0)]; C["kizgin"] = [("duz", 0, .09, "o", "a", .5), ("duz", 0, .09, "o", "a", .5), ("duz", 5, .40, "a", "a", .6)]; C["gulus"] = [("in", 5, .10, "o", "o", 0), ("in", 5, .10, "o", "o", 0), ("in", 0, .24, "o", "o", 0)]
    if ad == "riza": C["ic"] = [("in", 5, .85, "o", "u", 0)]; C["selam"] = [("yuk", 0, .20, "o", "o", 0), ("in", 5, .42, "o", "u", 0)]; C["gulus"] = [("in", 5 - k, .13, "o", "o", 0) for k in range(4)]
    if ad == "kaan": C["selam"] = [("sor", 0, .50, "o", "a", 0)]; C["hmm"] = [("in", 5, .60, "u", "o", 0)]
    if ad == "cevat": C["gulus"] = [("in", 7, .10, "e", "a", .2), ("in", 7, .10, "e", "a", .2), ("in", 5, .10, "e", "a", .2), ("yuk", 3, .32, "e", "a", .3)]; C["selam"] = [("kiv", 0, .18, "o", "a", 0), ("tep", 7, .46, "a", "o", 0)]
    if ad == "necla": C["gulus"] = [("in", 15 - k, .070, "i", "e", 0) for k in range(7)] + [("in", 7, .22, "i", "a", 0)]; C["oh"] = [("tep", 7, .50, "o", "a", 0)]
    for nm, seq in C.items():
        y = np.zeros(10); at = 0
        for j, (k, st, d, a, b, g) in enumerate(seq): y = add(y, hece(ad, A * 2 ** (st / 12), d, sh[k], a, b, 40 + j, g), at); at += d + .018
        save(f"{ad}_{nm}", wet(y, MERD, .20), .72)
# ------------------------------------------------------------ havalar
def ezgi(fn, seq, birim, leg=.92, seed=0, ok=0, vib=.010, kay=.030):
    tot = sum(b for _, b in seq) * birim + .15; n = int(tot * SR); f = np.zeros(n); br = np.zeros(n); at = 0; prev = None; r = np.random.RandomState(seed)
    for s, b in seq:
        a, e = int(at * SR), int((at + b * birim) * SR); m = e - a; t = np.arange(m) / SR; at += b * birim
        if s is None: f[a:e] = prev or note(ok); continue
        F0 = note(s + ok); g = np.ones(m) * F0; gl = min(m - 1, int(kay * SR)); g[:gl] = np.geomspace(prev or F0 * .955, F0, gl)
        if b >= 1.5 and r.rand() < .4 and m > gl + 2400: g[gl:gl + 1900] = F0 * 2 ** (1.3 / 12)
        g = g * (1 + vib * np.clip((t - .14) / .25, 0, 1) * np.sin(2 * np.pi * 5.5 * t)); f[a:e] = g; ee = np.ones(m); k = int(m * leg); ee[k:] = np.linspace(1, .0 if leg < .8 else .55, m - k); q = min(300, m); ee[:q] *= np.linspace(.5, 1, q); br[a:e] = (.80 + .08 * r.rand()) * ee; prev = F0
    f[f == 0] = prev or note(ok); return fn(f, np.convolve(br, np.ones(400) / 400, 'same'), 0, seed)
def davul(v=1): t = T(.6); return v * (np.sin(2 * np.pi * (62 * t + 1.4 * (1 - np.exp(-t / .03)))) * np.exp(-t / .17) + noiseburst(.6, 90, 900, .012, .5))
def cubuk(v=1): return v * (noiseburst(.12, 1200, 7000, .010, 1.0) + modes(.12, (330, 520), (.4, .3), (.02, .015)))
def trampet(v=1): return v * (noiseburst(.22, 1400, 9000, .045, .9) + modes(.22, (190, 330), (.7, .4), (.03, .02)))
def sil(v=1): return v * .5 * noiseburst(.10, 5500, 13000, .018)
def tel(s, d=.6, sd=0, v=1): return v * cura(note(s), d, sd)
def pizz(s, d=.35, sd=0, v=1): return v * peaks(pluck(note(s), d, .22, .35, sd, .985), ((290, 60, 1.6), (520, 90, 1.4), (1100, 300, .8)))
def elsaz(s, d, sd=0, v=1): y = pluck(note(s), d, .09, .8, sd, .9985) + .6 * pluck(note(s + 12) * 1.002, d, .1, .8, sd + 1, .997); y = np.tanh(3.2 * y / (np.abs(y).max() + 1e-9)); return v * filt(y, 180, 3600) * np.clip((d - T(d)[:len(y)]) / .03, 0, 1)
def kalin(s, d, sd=0, v=1): return bass(note(s), d, v)
def parca(ad):
    """(olcu sn, bolum listesi). her bolum: ezgi, eslik, vurma"""
    r = np.random.RandomState(3); hum = lambda s=.005: (r.rand() - .5) * 2 * s
    H = {}
    if ad == "necla":   # nihavent kanto-tango, 4/4, 104
        q = 60 / 104; bar = 4 * q; M = [[(7, 1.5), (8, .5), (7, 1), (3, 1)], [(5, 1.5), (7, .5), (5, 1), (2, 1)], [(3, .5), (5, .5), (7, .5), (8, .5), (11, 1), (8, 1)], [(7, 3), (None, 1)], [(12, 1.5), (14, .5), (15, 1), (12, 1)], [(11, 1), (8, 1), (7, 1), (5, 1)], [(3, .5), (2, .5), (3, .5), (5, .5), (2, 1), (-1, 1)], [(0, 3), (None, 1)]]; ak = [(0, 3, 7), (5, 8, 12), (7, 11, 14), (0, 3, 7), (0, 3, 7), (5, 8, 12), (7, 11, 14), (0, 3, 7)]; form = [0, 1, 0]
        def olcu(put, b, bol):
            a = ak[b % 8]
            for i, v in ((0, 1), (1.5, .6), (2, .8), (3, .8)): put("b", kalin(a[0] - 24 if a[0] < 6 else a[0] - 36, q * .9, b, v), i * q)
            for i in (.5, 1, 1.5, 2.5, 3, 3.5): [put("c", pizz(s, .35, b * 9 + int(i * 2) + s, .5 + .2 * r.rand()), i * q + hum()) for s in (a[1], a[2])]
            [put("p", f_(v), i * q + hum(.004)) for i, f_, v in ((0, dum, .8), (1.5, ka, .4), (2, tek, .6), (3, tek, .6), (3.5, ka, .4))]; [put("z", sil(.5), i * q) for i in (1, 3)]
            if bol == 1: [put("c", tel(a[k % 3] + 12, .5, b * 5 + k, .55), k * q / 2) for k in range(8)]
        return bar, 8, form, lambda bol: (yay, [x for m in M for x in m], q, 0, .95) if bol == 0 else None, olcu, (.50, .34, .34, .40, .10)
    if ad == "sukru":   # mars, 4/4, 112, fagot + trampet
        q = 60 / 112; bar = 4 * q; M = [[(0, .75), (0, .25), (5, 1), (5, .75), (7, .25), (9, 1)], [(5, .5), (4, .5), (2, .5), (4, .5), (0, 1), (None, 1)], [(0, .75), (0, .25), (7, 1), (7, .75), (9, .25), (10, 1)], [(9, .5), (7, .5), (5, .5), (7, .5), (5, 1), (None, 1)], [(12, 1), (9, .5), (12, .5), (10, 1), (7, 1)], [(9, 1), (5, .5), (9, .5), (7, 1), (4, 1)], [(5, .5), (4, .5), (5, .5), (7, .5), (9, .5), (7, .5), (4, .5), (0, .5)], [(5, 1), (0, 1), (5, 1), (None, 1)]]; ak = [(5, 9, 12), (0, 4, 7), (0, 4, 10), (5, 9, 12), (5, 9, 12), (5, 9, 12), (0, 4, 10), (5, 9, 12)]; form = [0, 1, 0]
        def olcu(put, b, bol):
            a = ak[b % 8]; [put("b", tuba(np.full(int(q * .55 * SR), note(s - 24)), .8 * np.minimum(1, np.minimum(T(q * .55) / .02, (q * .55 - T(q * .55)) / .05))[:int(q * .55 * SR)], 0, b + i), i * q) for i, s in ((0, a[0]), (2, a[2] - 12 if a[2] > 7 else a[2]))]
            for i in (1, 3): [put("c", pizz(s, .25, b * 7 + i + s, .7), i * q + hum(.003)) for s in a]
            pat = ((0, 1), (.75, .35), (1, .8), (1.5, .4), (1.75, .4), (2, 1), (2.75, .35), (3, .8), (3.25, .35), (3.5, .5), (3.75, .4)) if b % 4 != 3 else ((0, 1), (1, .8), (2, .5), (2.25, .5), (2.5, .6), (2.75, .7), (3, 1)); [put("p", trampet(v * (.8 + .2 * r.rand())), i * q + hum(.003)) for i, v in pat]; [put("p", davul(.9), i * q) for i in (0, 2)]
            if bol == 1: [put("k", note_isl(s, q * .4, b + k), k * q / 2) for k, s in enumerate((a[0] + 12, a[1] + 12, a[2] + 12, a[1] + 12, a[0] + 12, a[2], a[1], a[2]))]
        note_isl = lambda s, d, sd: .30 * mizika(np.full(int(d * SR), note(s + 12)), .6 * np.hanning(int(d * SR)), 0, sd)
        return bar, 8, form, lambda bol: (fagot, [x for m in M for x in m], q, -12, .62) if bol == 0 else None, olcu, (.52, .30, .36, .38, .06)
    if ad == "kaan":    # anadolu saykodelik, 4/4, 96, elektro saz + mizika
        q = 60 / 96; bar = 4 * q; M = [[(0, .5), (3, .5), (5, 1), (6, .5), (5, .5), (3, 1)], [(0, .5), (-2, .5), (0, 2), (None, 1)], [(7, .5), (10, .5), (12, 1), (10, .5), (7, .5), (6, .5), (5, .5)], [(3, .5), (5, .5), (3, .5), (0, 1.5), (None, 1)]]; ak = [0, 0, 3, -2, 0, 0, 5, 0]; form = [1, 0, 2, 0]
        def olcu(put, b, bol):
            k0 = ak[b % 8]; rif = ((0, 0), (.75, 0), (1, 3), (1.5, 5), (2, 6), (2.25, 5), (2.5, 3), (3, 0), (3.5, -2)); [put("c", elsaz(k0 + s - 12, .42 if i % 1 else .55, b * 11 + int(i * 4), .75 if bol != 2 else .45), i * q + hum()) for i, s in rif]; [put("b", kalin(k0 - 24 + s, q * .8, b, v), i * q) for i, s, v in ((0, 0, 1), (.75, 0, .7), (1.5, 12, .6), (2, 0, 1), (2.75, 7, .7), (3.5, 10, .6))]
            [put("p", davul(v), i * q) for i, v in ((0, 1), (1.75, .7), (2.5, .8))]; [put("p", trampet(.75), i * q + .006) for i in (1, 3)]; [put("p", tek(.35), i * q + hum()) for i in (.5, 1.25, 2.25, 3.25, 3.75)]; [put("z", sil(.9 if i % 2 else .5), i * q / 2 + (.02 if i % 2 else 0)) for i in range(8)]
        return bar, 8, form, lambda bol: (mizika, [x for _ in range(2) for m in M for x in m], q, 0 if bol == 0 else 12, .92) if bol != 1 else None, olcu, (.40, .36, .46, .46, .12)
    if ad == "riza":    # agir halay, 4/4, 88, tuba + zurna-kemence, davul
        q = 60 / 88; bar = 4 * q; M = [[(0, 1), (1, .5), (0, .5), (3, 1), (1, 1)], [(0, .5), (1, .5), (3, .5), (1, .5), (0, 2)], [(5, 1), (3, .5), (5, .5), (7, .5), (5, .5), (3, 1)], [(1, .5), (3, .5), (1, .5), (0, .5), (0, 1), (None, 1)]]; ak = [0, 0, 5, 0, 0, 1, 5, 0]; form = [0, 1, 0]
        def olcu(put, b, bol):
            k0 = ak[b % 8]; d_ = q * .7; e = np.minimum(1, np.minimum(T(d_) / .03, (d_ - T(d_)) / .08)); [put("b", tuba(np.full(len(e), note(k0 + s - 24)), .85 * e, 0, b), i * q) for i, s in ((0, 0), (1.5, 0), (2, 7), (3, 0))]
            [put("p", davul(v), i * q + hum()) for i, v in ((0, 1.1), (1.5, .8), (2, 1))]; [put("p", cubuk(v), i * q + hum()) for i, v in ((.5, .5), (1, .7), (1.25, .4), (2.5, .5), (3, .7), (3.25, .4), (3.5, .6))]; [put("c", tel(k0 + s, .6, b * 3 + int(i * 2) + s, .5), i * q + hum()) for i, s in ((.5, 7), (1, 12), (1.5, 7), (2.5, 7), (3, 12), (3.5, 10))]
        return bar, 8, form, lambda bol: (yay, [x for _ in range(2) for m in M for x in m], q, 0, .9) if bol == 0 else None, olcu, (.38, .30, .56, .50, .05)
    if ad == "cevat":   # kovalamaca: 9/8 roman, 168'lik, hicaz, saksofon
        e8 = .168; bar = 9 * e8; M = [[(12, 1), (11, 1), (12, 1), (11, 1), (8, 1), (7, 1), (8, 1), (7, 1), (5, 1)], [(4, 1), (5, 1), (7, 2), (5, 1), (4, 1), (1, 1), (4, 1), (1, 1)], [(0, 1), (1, 1), (4, 1), (5, 1), (7, 1), (8, 1), (11, 1), (12, 2)], [(8, 1), (7, 1), (5, 1), (4, 1), (1, 1), (4, 1), (0, 2), (None, 1)]]; ak = [(0, 4, 7), (5, 8, 12), (1, 5, 8), (0, 4, 7)] * 2; form = [1, 0, 1, 0]
        def olcu(put, b, bol):
            a = ak[b % 8]; [put("b", kalin((a[0] - 24) + s, e8 * 1.5, b, v), i * e8 + hum(.003)) for i, s, v in ((0, 0, 1), (2, 0, .8), (4, 7, .8), (6, 0, 1), (8, 1, .7))]; [put("c", tel(a[k % 3] + (12 if bol else 0), .25, b * 9 + k, .7), k * e8 + hum(.003)) for k in range(9)]
            [put("p", f_(v), i * e8 + hum(.003)) for i, f_, v in ((0, davul, 1), (1, ka, .5), (2, tek, .8), (3, ka, .5), (4, dum, .9), (5, ka, .6), (6, tek, .9), (7, tek, .7), (7.5, ka, .5), (8, tek, .9))]; [put("z", zil(.4), i * e8) for i in (2, 4, 6, 8)]
        return bar, 8, form, lambda bol: (saks, [x for _ in range(2) for m in M for x in m], e8, -12, .90) if bol == 0 else None, olcu, (.46, .36, .50, .42, .10)
    if ad == "parti":   # disko-roman 4/4 120: vurus tam .5 sn, oyunda kanit bu vurusta yer degistirir
        q = .5; bar = 2.0; M = [[(0, .5), (0, .5), (3, .5), (5, .5), (7, 1), (5, .5), (3, .5)], [(5, .5), (3, .5), (0, 1), (-2, .5), (0, .5), (None, 1)]]; ak = [0, 0, -4, -2]; form = [0, 1]
        def olcu(put, b, bol):
            k0 = ak[b % 4]; [put("p", davul(1.15), i * q) for i in range(4)]; [put("p", trampet(.8), i * q) for i in (1, 3)]; [put("z", sil(1.2), (i + .5) * q) for i in range(4)]; [put("b", kalin(k0 - 24 + (12 if i % 2 else 0), .22, b, .9), i * q / 2) for i in range(8)]; [put("c", elsaz(k0 + s, .16, b * 5 + s, .5), (i + .5) * q) for i in range(4) for s in (0, 7)]
        return bar, 8, form, lambda bol: (mizika, [x for _ in range(4) for m in M for x in m], q, 12, .85), olcu, (.36, .34, .56, .46, .16)
def muzik2(ad):
    bar, nb, form, melodi, olcu, sev = parca(ad); N = int(round(len(form) * nb * bar * SR)); tr = {k: np.zeros(N + SR * 4) for k in "kcpbz"}
    for si, bol in enumerate(form):
        t0 = si * nb * bar; m = melodi(bol)
        if m: fn, seq, q, ok, leg = m; y = ezgi(fn, seq, q, leg, si, ok); i = int((t0 + .010) * SR); tr["k"][i:i + len(y)] += y[:len(tr["k"]) - i]
        for b in range(nb):
            def put(tk, y, at, t1=t0 + b * bar): i = max(0, int((t1 + at) * SR)); y = y[:len(tr[tk]) - i]; tr[tk][i:i + len(y)] += y
            olcu(put, b, bol)
    def st(y, pan, w_, g): w2 = [conv(y, h)[:len(y)] for h in ODA]; l, r_ = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4); return g * np.stack([y * l + w_ * w2[0], y * r_ + w_ * w2[1]], 1)
    nr = lambda y: y / (np.percentile(np.abs(y), 99.7) + 1e-9); mx = sum(st(np.tanh(nr(tr[k]) * .8), p, w, g) for (k, p, w), g in zip((("k", .06, .28), ("c", -.32, .20), ("p", .18, .14), ("b", 0, .05), ("z", .42, .2)), sev)); tail = mx[N:]; mx = mx[:N]; mx[:len(tail)] += tail; mx = np.stack([filt(mx[:, c], 42, 11500) for c in (0, 1)], 1); save("muzik_" + ad, np.tanh(mx / np.percentile(np.abs(mx), 99.95) * 1.25), .72, .0005, trim=False)
# ------------------------------------------------------------ yeni olay sesleri
def foley2():
    t = T(.85); fs = filt(rs.randn(len(t)), 2600, 11000) * np.interp(t, [0, .02, .10, .55, .85], [0, 1, .8, .35, 0]); save("parfum", wet(add(metal(2600, .3, .08, .2), fs, .03), ODA, .3), .5)
    save("bez", wet(filt(rs.randn(int(.30 * SR)), 700, 3800) * np.hanning(int(.30 * SR)) * (1 + .5 * np.sin(2 * np.pi * 19 * T(.30))), KUCUK, .2), .3)
    y = np.zeros(int(1.5 * SR))                                                       # ev telefonu: iki canli cekic zil
    for k in range(44): i = int((.02 + k / 32) * SR); g = metal(1520 if k % 2 else 1905, .6, .4, 1.1); g = g[:len(y) - i]; y[i:i + len(g)] += g
    save("ev_telefonu", wet(np.r_[y, np.zeros(SR // 3)], ODA, .30), .55)
    d = 4.0; n = int((d + .5) * SR); s = filt(rs.randn(n), 900, 6500) * (.75 + .25 * np.interp(np.arange(n) / SR, np.linspace(0, d + .5, 30), rs.rand(30))) + .5 * filt(rs.randn(n), 90, 500); xf = int(.5 * SR); w = np.linspace(0, 1, xf); Y = s[xf:].copy(); Y[-xf:] = Y[-xf:] * (1 - w) + s[:xf] * w; save("buhar", Y, .35, .0005, True, False); save("buhar_fis", wet(filt(rs.randn(int(.7 * SR)), 1100, 8000) * np.interp(T(.7), [0, .02, .7], [0, 1, 0]) ** 2, MERD, .3), .6)
    d = .30; t = T(d); r = 60 + 50 * np.sin(np.pi * t / d); imp = np.diff(np.floor(np.cumsum(r) / SR), prepend=0) * (1 + .4 * rs.randn(len(t))); cr = peaks(imp, ((780, 40, 5), (1640, 70, 5), (2900, 140, 3))) * np.hanning(len(t)); [save(f"vana_{i}", wet(add(cr * (1 + .1 * i), metal(520 + 90 * i, .15 * np.abs(cr).max(), .2, .4), .02), MERD, .3), .5) for i in range(3)]
    def duduk(d, tr): t = T(d); return (np.sin(2 * np.pi * np.cumsum(2350 + 130 * np.sign(np.sin(2 * np.pi * 34 * t)) * tr) / SR) + .5 * filt(rs.randn(len(t)), 1800, 3400)) * np.interp(t, [0, .015, d - .05, d], [0, 1, .9, 0])
    save("duduk", wet(add(duduk(.16, 1), duduk(.55, 1), .22), MERD, .35), .55)
    y = np.zeros(10); [y := add(y, peaks(clarinet(np.interp(T(q), [0, q * .3, q], [900, 1500, f]), .85 * np.hanning(int(q * SR)), .9, i), ((1700, 200, 3), (2900, 300, 3))), a) for i, (a, q, f) in enumerate(((0, .14, 1000), (.18, .11, 1250), (.33, .30, 720)))]; save("papagan", wet(y, MERD, .25), .55)
    save("tren", wet(add(mizika(np.full(int(.45 * SR), 392.0), .8 * np.hanning(int(.45 * SR)) ** .4, 0, 1) + .8 * mizika(np.full(int(.45 * SR), 493.9), .8 * np.hanning(int(.45 * SR)) ** .4, 0, 2), mizika(np.full(int(.8 * SR), 392.0), .8 * np.hanning(int(.8 * SR)) ** .4, 0, 3) + .8 * mizika(np.full(int(.8 * SR), 493.9), .8 * np.hanning(int(.8 * SR)) ** .4, 0, 4), .52), ODA, .3), .5)
    # merdiven: terlikli yonetici adimlari
    y = np.zeros(10); [y := add(y, add(wood(105 + 12 * rs.rand(), .8, .22, 1.8), noiseburst(.09, 700, 3800, .014, .7), .012), k * .235 + .012 * rs.randn()) for k in range(5)]; save("merdiven", wet(y, MERD, .55), .6)
    y = add(glass(1046.5, .9, 1.4), glass(784, .8, 1.4), .32); save("asansor", wet(y, MERD, .35), .45)
    y = np.zeros(10); [y := add(y, glass(f, .7, 1.2), i * .07) for i, f in enumerate((1046.5, 1318.5, 1568, 2093))]; y = add(y, paper(.25, 160), .30); save("koleksiyon", wet(y, ODA, .35), .6)
    y = metal(2300, .8, .3, .5); y = add(y, metal(3400, .8, .7, 1.4), .07); y = add(y, wood(260, 1, .2, 1.4), .0); save("satin_al", wet(y, KUCUK, .3), .6)
    y = np.zeros(int(1.6 * SR)); 
    for _ in range(34): i = int(rs.rand() ** 1.2 * 1.3 * SR); g = metal(3000 + 2600 * rs.rand(), .3 + .5 * rs.rand(), .28, .8); g = g[:len(y) - i]; y[i:i + len(g)] += g
    save("para_yagmuru", wet(y, ODA, .25), .55)
    for i, f in enumerate((523.3, 587.3, 659.3, 784, 880, 1046.5)): save(f"seri_{i}", wet(add(glass(f * 2, .7, .6), wood(f * 1.5, .4, .1), 0), KUCUK, .25), .42)
    y = np.zeros(10); [y := add(y, wood(170 + 14 * (k % 3), 1.1, .3, 2.0), a) for k, a in enumerate((0, .16, .32))]; save("tokmak", wet(y, ODA, .45), .85)          # toplanti tokmagi
    x = filt(rs.randn(int(4.4 * SR)), 180, 1300); X = np.zeros(len(x))              # toplanti ugultusu: herkesin calgisi ayni anda
    for i in range(44): ad = list(CALGI)[i % 5]; k = int(rs.rand() * 3.7 * SR); s = hece(ad, CALGI[ad][1] * 2 ** (rs.randint(0, 8) / 12), .12 + .1 * rs.rand(), ([0, .5, 1], [0, 2 * rs.rand(), -2]), "aeiou"[rs.randint(5)], "aeiou"[rs.randint(5)], i); s = s / (np.abs(s).max() + 1e-9) * (.3 + .4 * rs.rand()); X[k:k + len(s)] += s[:len(X) - k]
    save("ugultu", wet(X + .05 * x, ODA, .6), .5, .3); [save(f"alkis_{i}", wet(sum((np.r_[np.zeros(int(rs.rand() * 1.2 * SR)), noiseburst(.06, 700, 4500, .008, .4 + .6 * rs.rand()), np.zeros(SR * 2)])[:int(1.5 * SR)] for _ in range(80)), ODA, .4), .6, .2) for i in range(1)]
if __name__ == "__main__":
    t0 = time.time(); k = sys.argv[1]
    if k == "f": foley2()
    else: (seslendir if k == "s" else muzik2)(sys.argv[2])
    print(sys.argv[1:], "sure", round(time.time() - t0, 1))
