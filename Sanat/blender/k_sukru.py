"""Albay Sukru, 7 numara: dimdik, gumus biyik, gur kas, lacivert robdosambr, cizgili pijama, madalyalar."""
from kisi import *
D = .245; s_ = 1.24; SH = np.array((.200, .006, 1.050)); EL = SH + np.array((.13, -.004, -.154)) * s_; WR = EL + np.array((.084, -.05, -.138)) * s_
K = Kisi("sukru", D, SH, EL, WR, els=1.12, ele=1.10, tirnak=0, dk=.9, ag=.92, dudak="B0615A", kapak_boya="CC8C70", IRIS=("35505E", "86A9B8"), MC=1.030,
         kemik=dict(kalca=.66, govde=.78, gogus=.94, kafa=.92 + D, etek=.70, bacak=(.085, .012, .50), ayak=(.088, .012, .10)), govde_z=(.70, .82, .84, 1.00), ucu=((.030, -.165, .800), "govde"), kas_yer=(.066, -.178, 1.256))
def head(P, detail=True):
    M = mir(P); d = ellipsoid(P, (0, .012, 1.215), (.160, .178, .172)); d = smin(d, ellipsoid(P, (0, -.018, 1.075), (.142, .144, .118)), .07); d = smin(d, ellipsoid(M, (.092, -.040, 1.020), (.050, .070, .040)), .05)        # kose cene
    d = smin(d, ellipsoid(P, (0, -.138, .988), (.054, .036, .034)), .035); d = ssub(d, sphere(P, (0, -.182, .984), .012), .014); d = smin(d, sphere(M, (.092, -.108, 1.128), .046), .04); d = ssub(d, ellipsoid(M, (.112, -.126, 1.062), (.030, .030, .036)), .035)      # cokuk yanak
    d = smin(d, cone(P, (0, .012, 1.02), (0, .012, .82), .078, .080), .04); d = smin(d, cone(P, (0, -.060, .945), (0, -.056, .925), .016, .014), .02)
    for a, b in (((.040, -.050, .93), (.018, -.070, .84)),): d = smin(d, cone(M, a, b, .012, .010), .02)
    d = smin(d, cone(M, (.020, -.172, 1.246), (.104, -.136, 1.250), .022, .016), .03); d = ssub(d, ellipsoid(M, (.066, -.182, 1.190), (.046, .036, .034)), .028); d = smin(d, ellipsoid(P, (0, -.140, 1.045), (.070, .044, .040)), .035)
    n = tube(P, [(0, -.158, 1.232), (0, -.214, 1.192), (0, -.238, 1.142)], [.019, .024, .027], .012); n = smin(n, ellipsoid(P, (0, -.232, 1.122), (.030, .030, .024)), .02); n = smin(n, sphere(M, (.030, -.194, 1.116), .020), .016); d = smin(d, n, .018); d = ssub(d, sphere(M, (.015, -.216, 1.098), .0085), .009)
    if detail:
        for pts, r, k in (([(.046, -.196, 1.118), (.078, -.180, 1.078), (.086, -.158, 1.020)], [.005, .009, .004], .013), ([(.034, -.186, 1.154), (.066, -.180, 1.138), (.096, -.156, 1.150)], [.003, .0055, .003], .012), ([(.040, -.180, 1.140), (.068, -.174, 1.126), (.092, -.154, 1.136)], [.002, .004, .002], .010), ([(.116, -.140, 1.198), (.140, -.108, 1.214)], [.0035, .002], .010), ([(.116, -.140, 1.184), (.142, -.104, 1.182)], [.0035, .002], .010), ([(0, -.184, 1.290), (.050, -.176, 1.296), (.100, -.140, 1.286)], [.004, .0045, .002], .013), ([(0, -.176, 1.318), (.050, -.168, 1.322), (.090, -.142, 1.314)], [.0035, .004, .002], .013), ([(.010, -.196, 1.262), (.014, -.196, 1.236)], [.0045, .003], .010)): d = ssub(d, tube(M, pts, r), k)
    d = smin(d, ellipsoid(P, (0, .012, .800), (.130, .085, .060)), .05); return d
K.head = head
kulaklar = lambda P: kulak(mir(P), (.150, .016, 1.150), 1.28, 24)
def hair(P):
    """geriye taranmis gumus sac, yandan ayrik; alin acik"""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; ph = x + .045; top = smoothstep(1.27, 1.33, z)
    d = ellipsoid(P, (0, .020, 1.220), (.171, .186, .184)); g = np.sin(x * 118 + 3.0 * np.sin(y * 16) + 1.2 * vnoise(P, 9, 2)); yan = np.sin((z * .8 + y * .55) * 135 + 1.4 * vnoise(P, 9, 6)); d = d - .0052 * (g * top + yan * (1 - top)) - .0018 * np.sin(x * 290 + 5 * vnoise(P, 14, 3)) * top; d = d - .020 * np.exp(-((ph - .035) / .045) ** 2) * smoothstep(-.02, -.12, y) * top
    d = ssub(d, tube(P, curve_pts([(-.052, -.140, 1.350), (-.055, -.06, 1.402), (-.052, .06, 1.412)], 10), np.full(11, .0045)), .010)
    on = y + .052 + .62 * np.maximum(1.318 - z, 0) - .085 * smoothstep(1.32, 1.37, z) - .020 * np.cos(x * 24); d = smax(d, -on, .010); d = smax(d, 1.095 - z + .20 * (y - .05), .010); kl = ellipsoid(mir(P), (.165, .010, 1.142), (.040, .036, .062)); return ssub(d, kl, .010)
def _bundle(L, r, jit, n, seed):
    r_ = np.random.RandomState(seed); out = []
    for i in range(n):
        o = (r_.rand(3) - .5) * jit; c = np.array(L[i % len(L)]) + o * np.array((1, .6, 1)); c = curve_pts(c, 12); out.append(tel(c, r * (.45 + .65 * np.sin(np.linspace(.35, 2.95, len(c)))) * (.8 + .4 * r_.rand()), .0))
    return out
bL = []
for i in range(34):                                                        # biyik: ortadan yanlara dokulen teller
    t = i / 33; x0 = .001 + .060 * t; bL.append(tel(curve_pts([(x0, -.206 + .10 * x0, 1.104 - .004 * t), (x0 + .005 + .031 * t, -.226 + .30 * x0, 1.086 - .008 * t), (x0 + .007 + .055 * t, -.214 + .42 * x0, 1.060 - .010 * t), (x0 + .008 + .064 * t, -.200 + .46 * x0, 1.036 - .008 * t)], 12), .0064 * np.array([.55, .8, .95, 1, 1, .95, .9, .8, .7, .6, .45, .3, .2])[:13]))
def biyik(P): M = mir(P); d = tube(M, curve_pts([(.0, -.206, 1.078), (.036, -.206, 1.076), (.074, -.180, 1.058), (.096, -.158, 1.038)], 9), np.linspace(.024, .011, 10), .004); return smin(d, yerel(M, bL, .0010), .003)
kL = []
_r = np.random.RandomState(8)
for i in range(30): t = i / 29; x0 = .016 + .100 * t; y0 = -.200 + .62 * max(0, x0 - .045) ** 1.25 * 2.0; z0 = 1.246 + .016 * math.sin(t * 2.6); kL.append(tel(curve_pts([(x0, y0, z0 - .006), (x0 + .010, y0 - .012, z0 + .012), (x0 + .024 + .012 * _r.rand(), y0 - .010 + .012 * t, z0 + .020 + .010 * _r.rand())], 8), .0056 * np.linspace(1, .3, 9)))
def brow(P): return yerel(P, kL, .0008)
# ---------- govde
def core(P):
    d = ellipsoid(P, (0, .010, 1.010), (.198, .142, .150)); d = smin(d, ellipsoid(mir(P), (.085, -.070, 1.000), (.085, .070, .075)), .05); d = smin(d, ellipsoid(P, (0, .004, .830), (.160, .128, .130)), .10); d = smin(d, ellipsoid(P, (0, .010, .700), (.175, .140, .120)), .08); return smin(d, cone(P, (-.17, .008, 1.065), (.17, .008, 1.065), .062, .062), .05)
def robe(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; th = np.arctan2(x, -y); f = smoothstep(.76, .40, z); R_ = .172 + .040 * f; w = (.002 + .014 * f) * (np.sin(th * 8 + 1.4 * np.sin(th * 2 + .6) + 1.0 * vnoise(P, 5, 2)) + .3 * np.sin(th * 19 + 1)); q = np.sqrt((x / 1.06) ** 2 + (y / .88) ** 2); sk = smax((q - R_ - w) * .9, np.maximum(z - .76, .365 - z), .03); inner = smax(q - R_ - w + .022, .30 - z, .01); sk = smax(sk, -smax(inner, z - .44, .01), .012)
    d = smin(core(P) - .017, sk, .06); d = d - .0050 * np.sin(z * 90 + 6 * vnoise(P, 6, 1) + 4 * x) * np.exp(-((z - .815) / .055) ** 2) - .0042 * vnoise(P, 9, 9)
    ln = x - .010 - (.80 - z) * .10; ust = np.where((y < 0) & (z < .80), np.abs(ln) - .006, .1); d = ssub(d, np.maximum(ust, -(d + .014)), .006); d = np.where((y < 0) & (z < .80), d - .005 * smoothstep(-.004, .010, ln), d)
    v = np.abs(x) - .48 * np.maximum(z - .845, 0); ac = np.maximum(np.maximum(v, y - .02), .842 - z); d = smax(d, -np.maximum(ac, -(core(P) + .010)), .008)
    for s, zz in ((-1, .640), (1, .640)):                                   # yama cepler
        c = np.maximum(np.abs(x - s * .118) - .052, np.abs(z - zz) - .056); d = np.where(y < 0, smin(d, smax(d - .0075, c, .006), .003), d); d = np.where(y < 0, smin(d, smax(d - .0115, np.maximum(np.abs(x - s * .118) - .054, np.abs(z - zz - .046) - .012), .004), .003), d)
    return smax(d, z - 1.125 + .06 * smoothstep(.0, -.1, y), .012)
def yaka(P):
    """sal yaka"""
    M = mir(P); x, y, z = M[..., 0], M[..., 1], M[..., 2]; b = core(P) - .017; lx = .48 * np.maximum(z - .845, 0); gen = .052 * smoothstep(.845, .93, z) + .012; d = smax(np.abs(b - .0075) - .0068, np.maximum(np.abs(x - lx - gen * .5) - gen * .5, .846 - z), .006); d = np.where(y < .02, d, .1); d = smax(d, z - 1.118, .008)
    en = tube(M, curve_pts([(.128, -.040, 1.120), (.108, .040, 1.142), (.0, .086, 1.150)], 10), np.linspace(.026, .030, 11), .01); return smin(d, en, .02)
def ic(P):
    """pijama ustu"""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; d = core(P) - .006 - .0035 * vnoise(P, 14, 4) - .002 * np.sin(z * 120 + 6 * vnoise(P, 7, 2)); d = smax(d, np.maximum(np.maximum(np.abs(x) - .115, y + .01), .82 - z), .01); pt = smax(d - .0055, np.abs(x) - .013, .004); d = smin(d, pt, .003); d = smax(d, -np.maximum(np.abs(x) - .30 * np.maximum(z - 1.045, 0), 1.044 - z), .006)
    k = tube(mir(P), curve_pts([(.010, -.142, 1.062), (.050, -.110, 1.098), (.082, -.050, 1.118), (.080, .02, 1.128)], 12), np.linspace(.012, .016, 13), .006); return smin(d, k, .010)
def kusak(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; b = core(P) - .026; kord = np.sqrt((b) ** 2 + (z - .812 - .006 * np.sin(x * 14)) ** 2) - .0150; th = np.arctan2(x, -y); d = kord - .0026 * np.sin(th * 34 + z * 260); dm = ellipsoid(P, (0, -.152, .806), (.026, .020, .022)); return smin(d, dm - .002 * np.sin(z * 230 + x * 130), .008)
def kordon(P):
    d = None
    for s, zz in ((1, .610), (-1, .650)):
        c = curve_pts([(.0, -.160, .802), (s * .024, -.188, .745), (s * .036, -.196, zz + .055)], 10); e = tube(P, c, np.full(len(c), .0092), .003) - .0018 * np.sin(P[..., 2] * 330 + P[..., 0] * 160); p = cone(P, (s * .036, -.197, zz + .052), (s * .037, -.199, zz), .012, .019) - .0022 * np.sin(np.arctan2(P[..., 0] - s * .036, P[..., 1] + .197) * 13); p = smin(p, sphere(P, (s * .036, -.197, zz + .056), .0155), .004); e = np.minimum(e, p); d = e if d is None else np.minimum(d, e)
    return d
def sleeve(P): return yen(P, K, (.076, .070, .066), .0070, .20, .062, (.0100, .020))
def paca(P):
    M = mir(P); x, z = M[..., 0], M[..., 2]; d = cone(M, (.082, .012, .50), (.086, .012, .115), .078, .068); d = d - .0060 * np.sin(z * 85 + 5 * vnoise(P, 7, 3) + 2 * np.arctan2(x - .085, M[..., 1])) * smoothstep(.30, .13, z) - .004 * vnoise(P, 11, 5); d = smax(d, .088 - z, .008); return smin(d, smax(np.abs(np.hypot(x - .086, M[..., 1] - .012) - .068) - .008, np.abs(z - .100) - .012, .005), .006)
def ayak(P): q = (mir(P) - V(.092, -.045, 0)) @ rot(0, 0, 9); return smin(ellipsoid(q, (0, .02, .055), (.044, .075, .036)), cone(mir(P), (.088, .012, .150), (.090, .010, .060), .048, .044), .03)
def terlik(P):
    q = (mir(P) - V(.092, -.045, 0)) @ rot(0, 0, 9); y, z = q[..., 1], q[..., 2]; d = smax(ellipsoid(q, (0, 0, .02), (.062, .132, .3)), np.abs(z - .010) - .010, .006); d = smin(d, smax(ellipsoid(q, (0, .070, .01), (.052, .055, .3)), np.abs(z - .014) - .014, .005), .004); up = smax(ellipsoid(q, (0, -.040, .028), (.058, .092, .058)), -ellipsoid(q, (0, -.020, .024), (.047, .086, .046)), .006); up = smax(smax(up, .020 - z, .004), y - .018 + .5 * (z - .05), .008); return smin(d, up, .004)
gumus = lambda P, N, K: np.ones((len(P), 3))
yuz_b = ten("D99E78", None, [(1, (.108, -.140, 1.100), .040, .45, "C4604E"), (0, (0, -.262, 1.128), .040, .75, "C65A4A"), (1, (.066, -.170, 1.146), .026, .55, "A86F62"), (0, (0, -.16, .99), .060, .45, "B9A29A"), (1, (.080, -.120, 1.000), .050, .45, "BBA196"), (0, (0, -.09, 1.38), .09, .30, "E9BE98"), (0, (.05, -.150, 1.335), .008, .8, "A9694C"), (0, (-.074, -.120, 1.345), .007, .8, "A9694C")])
def robe_b(P, N, K):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; c = np.ones((len(P), 3)); ln = x - .010 - (.80 - z) * .10; al = (np.abs(ln - .012) < .0045) & (y < 0) & (z < .80)
    for s in (-1, 1): al |= (y < 0) & (np.abs(z - .681) < .0030) & (np.abs(x - s * .118) < .054)
    al |= np.abs(z - .388) < .0045; c[al] = np.array(col("D9A441")) / col("2C3E5E"); return c
A = K.parca
A("kafa", head, (-.24, -.32, .72), (.24, .24, 1.42), .0030, "kafa", 6400, lambda: H.clay("m_ten"), yuz_b, True, w=lambda P, bw: (lambda k: dict(kafa=k, gogus=1 - k))(smoothstep(.84 + D, .94 + D, P[:, 2])), uv="dikis", uvk=1.5, gizli=lambda P, N: (P[:, 2] - D < .80) | (P[:, 2] - D > 1.36) & (P[:, 1] > .0))
A("kulak", kulaklar, (.10, -.08, 1.06), (.24, .10, 1.24), .0020, "kafa", 900, lambda: H.clay("m_ten2", fp=0), ten("D98F6C", None, [(0, (.17, .02, 1.10), .03, .5, "CB6B55")]), True, ayna=True, ext=.004)
A("sac", hair, (-.20, -.22, 1.04), (.20, .24, 1.44), .0024, "kafa", 4600, lambda: sac_mat("m_sac", "9A9DA0", "DEDFDA", (190, 14, 40)), None, True, uv="dikis", ext=.006, gizli=lambda P, N: ellipsoid(P - V(0, 0, D), (0, .012, 1.215), (.157, .175, .169)) < 0)
A("biyik", biyik, (-.14, -.26, .99), (.14, -.10, 1.14), .0017, "kafa", 2200, lambda: sac_mat("m_biyik", "A9ABAC", "F0EFE8", (210, 210, 40)), None, True, w="biyik", uvk=1.3, ext=.004)
K.yuz_parcalari(brow, lambda: sac_mat("m_kas", "A3A5A6", "ECEBE4", (210, 210, 40))); K.P["kas"].update(yuz=1300, lo=(.0, -.245, 1.225 + D), hi=(.165, -.09, 1.31 + D), h=.0015)
A("robdosambr", robe, (-.30, -.26, .34), (.30, .24, 1.16), .0034, "govde", 7000, lambda: saten("m_robe", "2C3E5E", rough=.62), robe_b, w="etekli", uv="dikis", dikis=lambda A_, B_, m: (A_[2] - .375) * (B_[2] - .375) < 0, ext=.007)
A("yaka", yaka, (-.20, -.22, .82), (.20, .14, 1.20), .0024, "govde", 2300, lambda: saten("m_yaka", "8C2F38", rough=.30), None, tam=True, w="gogus", uv="dikis", ext=.005)
A("ic", ic, (-.14, -.20, .80), (.14, .06, 1.16), .0024, "govde", 1500, lambda: H.cloth("m_pijama", "pijama", tile=.16, attr=True), None, w="gogus", ext=.005)
A("kusak", kusak, (-.24, -.21, .77), (.24, .19, .86), .0020, "govde", 1500, lambda: H.cloth("m_kord", base=col("C99A3E"), attr=True, wv=.8), None, w="govde", ext=.004)
A("kordon", kordon, (-.07, -.23, .57), (.07, -.13, .83), .0018, "govde", 1300, lambda: H.cloth("m_kord2", base=col("C99A3E"), attr=True, wv=.8), None, w=lambda P, bw: (lambda u, l: dict(govde=1 - u, ucu_L=u * l, ucu_R=u * (1 - l)))(smoothstep(.800, .745, P[:, 2]), (P[:, 0] > 0).astype(float)), ao=False, ext=.004)
A("kol", sleeve, (.09, -.20, .64), (.58, .13, 1.16), .0034, "govde", 1500, lambda: saten("m_kol", "2C3E5E", rough=.62), lambda P, N, K: (lambda t: np.where((np.abs(t) < .012)[:, None], np.array(col("8C2F38")) / col("2C3E5E"), 1.0))(((P - V(*(WR + (EL - WR) * .20))) @ V(*((WR - EL) / np.linalg.norm(WR - EL)))) - .004), ayna=True, w="kol", uv="kol")
A("el", lambda P: el(P, K), (.34, -.24, .40), (.68, .08, .84), .0024, "govde", 1300, lambda: H.clay("m_el"), el_boyasi("D99E78", "C9715A", "EBC2A8"), ayna=True, w="el", uvk=1.25, ao=False, ext=.004)
A("paca", paca, (-.18, -.09, .07), (.18, .11, .60), .0034, "govde", 1800, lambda: H.cloth("m_pijama2", "pijama", tile=.16, attr=True), None, w="bacak", uv="smart", gizli=lambda P, N: P[:, 2] > .50)
A("ayak", ayak, (-.16, -.14, .02), (.16, .08, .17), .0030, "govde", 420, lambda: H.cloth("m_corap", base=col("6B5A4C"), wv=.9), None, w="ayak", ao=False)
A("terlik", terlik, (-.20, -.20, -.01), (.20, .11, .10), .0024, "govde", 1200, lambda: deri("m_terlik", "6A3520"), None, w="ayak", ao=False, ext=.004)
def susler(K):
    g = []
    for i, (x, k1, k2, m) in enumerate(((.106, "A8313A", "F1E7D2", "E3B341"), (.129, "2F5F8C", "E3B341", "C9CDD0"), (.152, "4E7A4E", "A8313A", "C98A3A"))):
        z = 1.040 - .004 * i; p, n = yuzeye(lambda P: np.minimum(robe(P), yaka(P)), x, z); p = p + n * .003; u = Vector((1, 0, 0)); u = (u - u.dot(n) * n).normalized(); w = n.cross(u); w = -w if w.z < 0 else w; vs, fs, cs = [], [], []
        for j, (a, c) in enumerate(((-.0105, k1), (-.0036, k1), (-.0036, k2), (.0036, k2), (.0036, k1), (.0105, k1))):
            for b in (.020, -.018): vs.append(p + n * .0065 + u * a + w * b); cs.append(col(c))
        for j in (0, 2, 4): fs.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
        o = make_obj("kurdele", np.array([tuple(v) for v in vs]), fs, False); set_col(o, np.array(cs)); apply_mod(o, 'SOLIDIFY', thickness=.0025, offset=0); g.append(o); g.append(pul(p + n * .0070 - w * .030, n, .0140, m, ((0, .0050), (.42, .0050), (.50, .0024), (.80, .0024), (.90, .0052), (1.0, .0026), (1.02, -.001)), 18, (1.15, 1.1, .6, .75, 1.2, .9, .6))); g.append(boru([p + n * .008 + w * .021 - u * .0125, p + n * .008 + w * .021 + u * .0125], .0028, "D9A441", 6))
    for z in (1.018, .950, .885): p, n = yuzeye(ic, 0, z); g.append(pul(p + n * .001, n, .0085, "EDE3CE", ((0, .0022), (.5, .0022), (.75, .0036), (1, .002), (1.02, -.001)), 12, (.6, .75, 1.1, .9, .6)))
    return [(birlestir(g, "madalya"), .3)]
K.susler = susler; K.sus_w = ["gogus"]
