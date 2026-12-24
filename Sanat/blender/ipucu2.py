"""Yeni komsularin suc aletleri. ipucu2.py <a|b> bak|bake   a: Necla+Albay, b: Kaan+Riza+Cevat"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ipucu import *
from desen import rgb, blob
mir = lambda P: np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1)
SIN, COS, PI = math.sin, math.cos, math.pi
def halka(c, R0, n=40, ax='Z', kx=1, ky=1): return [(c[0] + R0 * kx * COS(t), c[1] + R0 * ky * SIN(t), c[2]) if ax == 'Z' else (c[0] + R0 * kx * COS(t), c[1], c[2] + R0 * ky * SIN(t)) if ax == 'Y' else (c[0], c[1] + R0 * kx * COS(t), c[2] + R0 * ky * SIN(t)) for t in np.linspace(0, 2 * PI, n + 1)]
def yer_(obs, T=(0, 0, 0), a=0, ax='Z', s=1.0):
    X = Matrix.Translation(T) @ Matrix.Rotation(math.radians(a), 4, ax) @ Matrix.Scale(s, 4)
    for o in obs: bpy.context.view_layer.update(); o.matrix_world = X @ Matrix.LocRotScale(o.location, o.rotation_euler, o.scale)
    return obs
def yuz(o, art, w, h, x=0, z=0, r=.6, ad=None): o.data.materials.clear(); planar_uv(o, lambda p: (p.x - x) / w + .5, lambda p: (p.z - z) / h + .5); o.data.materials.append(image_mat(ad or o.name, art, bump_=.03, rough=r)); return o
def kagit(name, pts, mat, kal=.0015): o = make_obj(name, np.array(pts, float), [tuple(range(len(pts)))], False); o.data.materials.append(mat); apply_mod(o, 'SOLIDIFY', thickness=kal); return o
def ipli(name, c, r, mat, tur=9, S=5):       # yun yumagi: gercek ip sarimi
    out = []
    for q in range(3):
        R_ = Matrix.Rotation(q * 1.1, 3, 'X') @ Matrix.Rotation(q * 2.0 + .4, 3, 'Y'); pts = []
        for i in range(tur * 14): t = i / 14 * 2 * PI; f = (i / (tur * 14) - .5) * 1.5; pts.append(tuple(Vector(c) + R_ @ Vector((COS(t) * COS(f), SIN(t) * COS(f), SIN(f))) * r)); 
        out.append(pipe(name, pts, r * .085, mat, S))
    s = bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=r * .97, location=c); o = bpy.context.object; o.data.materials.append(mat); return out + [o]
def cay_b(c, M, s=1.0):
    gl = M["_cam"]; cy = M["_cay"]; return yer_([lathe("tb", [(0, .003), (.040, .003), (.052, .009), (.054, .009), (.042, 0), (0, 0)], (0, 0, 0), M["beyaz"], 18), lathe("bd", [(.017, .006), (.022, .010), (.0225, .032), (.0165, .052), (.020, .070), (.026, .086)], (0, 0, 0), cy, 14), lathe("bd2", [(.0185, .070), (.0275, .088), (.0258, .088), (.018, .072)], (0, 0, 0), gl, 14), lathe("yz", [(0, .080), (.0235, .080)], (0, 0, 0), cy, 14)], c, 0, 'Z', s)

def ortak(M):
    M["_cam"] = flat("cam_", col("C8D8D2"), .08, .02); M["_cay"] = flat("cay_", col("9A3414"), .1, .02); M["_kr"] = flat("karton_", col("B98A56"), .9, .4, 90); M["_pembe"] = flat("pembe_", col("E07A9A"), .55, .2); M["_altin"] = metal("altin_", col("E8B23C"), .18, .2); M["_krom"] = metal("krom_", col("C9CDD0"), .16, .15); M["_yesil"] = flat("yesil_", col("4F6B45"), .6, .3); M["_tur"] = flat("turuncu_", col("E8702E"), .45, .2); M["_lac"] = flat("lac_", col("24364E"), .4, .2); M["_tahta"] = wood("sandik_", tuple(col("9A7446")), tuple(col("D0A66A")), 'X', .7); return M

def grup_a():
    M = ortak(palette_mats()); R = {}; siy = M["siyah"]; by = M["beyaz"]; al = M["_altin"]; kr = M["_krom"]; pb = M["_pembe"]
    # --- hazir kek
    art = np.empty((512, 384, 3), np.float32); art[:] = rgb("C23B4E"); art[300:] = rgb("F2D7A0"); art = np.pad(art, ((0, 0), (0, 128), (0, 0)))
    blob(art, 192, 330, 120, 70, 0, rgb("8A4E26"), wob=.04); blob(art, 192, 312, 118, 46, 0, rgb("A8642F"), wob=.04); blob(art, 192, 312, 34, 14, 0, rgb("6A3A1C")); art = art[:, :384]
    k = yuz(bx("kek", (0, 0, .15), (.20, .075, .30), M["kirmizi"], .003), art, .20, .30, 0, .0, .4, "kekkutu"); kt = [k, text("t", "HAZIR", (0, -.0390, .262), .040, by, .0006, "Arial Black.ttf"), text("t", "KEK", (0, -.0390, .215), .062, M["sari"], .0006, "Arial Black.ttf"), text("t", "5 DAKİKADA", (0, -.0390, .022), .022, M["kirmizi"], .0004, "Arial Bold.ttf")]; yer_(kt, (-.175, .03, 0), -16)
    kek = flat("kek_", col("9A5A2A"), .8, .8, 70); sos = flat("sos_", col("3E2013"), .22, .1); n, m_ = 64, 14; vs = []
    for i in range(n):
        a = i / n * 2 * PI; rr = .088 * (1 + .10 * abs(SIN(a * 6)))
        for j in range(m_): b = j / m_ * 2 * PI; vs.append(((rr + .052 * COS(b)) * COS(a), (rr + .052 * COS(b)) * SIN(a), .060 + .055 * SIN(b)))
    kk = make_obj("kekg", np.array(vs), [(i * m_ + j, ((i + 1) % n) * m_ + j, ((i + 1) % n) * m_ + (j + 1) % m_, i * m_ + (j + 1) % m_) for i in range(n) for j in range(m_)]); kk.data.materials.append(kek)
    vs = []
    for i in range(n):
        a = i / n * 2 * PI; rr = .088 * (1 + .10 * abs(SIN(a * 6))); sark = .35 + .45 * abs(SIN(a * 4.5 + .6)) ** 2
        for j in range(11): b = PI / 2 + (j / 10 - .5) * 2 * (1.0 + sark); vs.append(((rr + .0565 * COS(b)) * COS(a), (rr + .0565 * COS(b)) * SIN(a), .060 + .0600 * SIN(b)))
    ss = make_obj("sos", np.array(vs), [(i * 11 + j, ((i + 1) % n) * 11 + j, ((i + 1) % n) * 11 + j + 1, i * 11 + j + 1) for i in range(n) for j in range(10)]); ss.data.materials.append(sos); g = [kk, ss]
    ay = [lathe("ayk", [(0, 0), (.075, 0), (.078, .008), (.020, .022), (.014, .060), (.022, .092), (.165, .098), (.172, .110), (.166, .112), (0, .106)], (0, 0, 0), by, 36)]; yer_(g, (0, 0, .106)); R["kek"] = kt + yer_(g + ay, (.075, -.03, 0), 0)
    # --- alisveris torbalari
    al_ = []
    for (x, y, a, w, d, h, c, yz, yc, fs) in ((-.13, .03, 10, .26, .12, .36, "E07A9A", "ŞIK", "FFF3E4", .10), (.13, .05, -14, .22, .11, .30, "24364E", "BUTİK", "E8B23C", .052), (.02, -.12, -4, .20, .10, .23, "F2E6CC", "%70", "C23B4E", .075)):
        mt = flat("torba" + yz, col(c), .32, .15, 30); q = [bx("torba", (0, 0, h / 2), (w, d, h), mt, .003)]; q += [bx("ag", (0, 0, h - .004), (w * .95, d * .9, .012), M["koyu"], 0), text("t", yz, (0, -d / 2 - .0012, h * .50), fs, flat("ty" + yz, col(yc), .5), .0006, "Georgia Bold.ttf")]
        for s in (-1, 1): q.append(pipe("sap", [(-w * .22, s * d * .42, h - .01), (-w * .20, s * d * .44, h + .07), (0, s * d * .46, h + .11), (w * .20, s * d * .44, h + .07), (w * .22, s * d * .42, h - .01)], .0042, siy if yz != "BUTİK" else al, 7, 16))
        for i in range(5): t = i * 1.3; q.append(kagit("pelur", [(-w * .3 + i * w * .13, 0, h - .02), (-w * .3 + i * w * .13 + .05, .012 * SIN(t), h - .02), (-w * .3 + i * w * .13 + .045 + .02 * SIN(t), .01, h + .035 + .02 * COS(t)), (-w * .3 + i * w * .13 - .01, -.01, h + .025 + .02 * SIN(t * 2))], by))
        al_ += yer_(q, (x, y, 0), a)
    R["alisveris"] = al_
    # --- dinleme seti: tabure + bardak + stetoskop + defter
    q = [lathe("tabure", [(0, .30), (.130, .30), (.140, .312), (.140, .325), (.130, .335), (0, .335)], (0, 0, 0), M["mese"], 30)] + [pipe("tb_a", [(.085 * COS(a), .085 * SIN(a), .31), (.125 * COS(a), .125 * SIN(a), 0)], .013, M["mese"], 10) for a in (.8, 2.4, 3.9, 5.5)] + [pipe("tb_h", halka((0, 0, .13), .108, 24), .008, M["mese"], 8)]
    q += [lathe("bardak", [(0, .345), (.030, .345), (.032, .337), (.040, .430), (.0375, .430), (.029, .350), (0, .350)], (-.045, .03, 0), M["_cam"], 22)]
    q += [pipe("st", [(.10, -.10, .345), (.045, -.125, .343), (-.02, -.085, .345), (.02, -.03, .347), (.085, -.02, .345), (.115, .045, .350), (.070, .085, .352), (.02, .06, .352)], .0065, M["kirmizi"], 10, 40), lathe("st_b", [(0, .012), (.022, .012), (.027, .006), (.024, 0), (0, 0)], (.10, -.105, .336), kr, 20)] + [pipe("st_k", [(.02, .06, .352), (.0 + s * .0, .10, .352), (s * .035 - .03, .118, .355), (s * .035 - .055, .085, .372)], .0040, kr, 8, 12) for s in (-1, 1)]
    q += yer_([bx("defter", (0, 0, .008), (.12, .16, .016), pb, .003), bx("def_k", (.003, 0, .008), (.119, .154, .012), by, 0), text("t", "KİM", (0, .04, .0165), .036, by, .0006, "Arial Black.ttf", (0, 0, 0)), text("t", "NE DEDİ", (0, .0, .0165), .022, by, .0006, "Arial Black.ttf", (0, 0, 0)), pipe("klm", [(-.045, -.055, .021), (.045, -.035, .021)], .0045, M["sari"], 7)], (.235, -.10, 0), -24, 'Z', 1.35); R["dinleme"] = q
    # --- papagan
    def pf(P):
        M_ = mir(P); d = ellipsoid(P, (0, 0, .090), (.052, .058, .088), rot(-14, 0, 0)); d = smin(d, sphere(P, (0, -.030, .190), .047), .03); d = smin(d, ellipsoid(M_, (.047, .018, .092), (.018, .046, .078), rot(-16, 0, 8)), .008); g_ = tube(P, [(0, -.066, .200), (0, -.092, .190), (0, -.095, .168)], [.020, .016, .005], .006); d = smin(d, g_, .006); d = smin(d, ellipsoid(P, (0, -.070, .172), (.012, .014, .010)), .004)
        for x, l in ((0, .245), (.016, .20), (-.016, .20)): d = smin(d, ellipsoid(P, (x, .062 + l * .16, .030 - l * .32), (.012, .008, l * .46), rot(-20, 0, 0)), .008)
        for i in range(4): d = smin(d, cone(P, (0, -.030 + i * .008, .228), (0, -.010 + i * .022, .262 - i * .006), .009, .003), .004)
        return d - .0012 * np.sin(P[..., 2] * 330 + 6 * np.abs(P[..., 0]) * 40) * (P[..., 1] > -.02)
    def pc(P, N):
        A_ = np.abs(P[:, 0]); c = np.tile(col("2E8B57"), (len(P), 1)); c[P[:, 2] > .150] = col("E2443B"); c[(P[:, 2] <= .150) & (P[:, 1] < -.025)] = col("E9B53A"); w = (A_ > .044) & (P[:, 2] < .165); c[w] = col("2C6FB0"); c[w & (P[:, 2] > .115)] = col("2E8B57"); c[P[:, 2] < -.005] = col("2C6FB0"); c[(np.abs(P[:, 0]) < .009) & (P[:, 2] < -.01)] = col("E2443B"); gz = (np.hypot(P[:, 1] + .044, P[:, 2] - .202) < .019) & (A_ > .028); c[gz] = col("F4EFE2"); c[(np.hypot(P[:, 1] + .046, P[:, 2] - .203) < .0085) & (A_ > .03)] = col("17100D"); c[(P[:, 1] < -.069) & (P[:, 2] > .160)] = col("2B2522"); c[P[:, 2] > .236] = col("E9B53A"); return c
    ps = sdf_obj("papagan", pf, (-.09, -.12, -.16), (.09, .16, .28), .0026, 6500, attr_mat("m_papagan", .55, .35, 120), pc); ps.location = (0, 0, .58); q = [ps, lathe("tb", [(0, 0), (.15, 0), (.155, .012), (.03, .026), (.012, .05), (0, .05)], (0, 0, 0), M["pirinc"], 30), pipe("dr", [(0, .02, .03), (0, .02, .555)], .010, M["pirinc"], 12), pipe("tnk", [(-.17, 0, .565), (.17, 0, .565)], .0115, M["mese"], 12)] + [lathe("kase", [(0, 0), (.026, 0), (.034, .030), (.031, .030), (.024, .005), (0, .005)], (s * .15, 0, .577), M["pirinc"] if s > 0 else by, 18) for s in (-1, 1)]
    for s in (-1, 1):
        for i in (-1, 0, 1): q.append(pipe("pence", [(s * .022, 0, .590), (s * .022 + i * .010, -.014, .583), (s * .022 + i * .010, -.016, .566)], .0038, M["gri"], 6, 6))
    R["papagan"] = q
    # --- kuafor basligi
    q = [lathe("bas", [(.185, .80), (.192, .80), (.196, .86), (.182, .96), (.130, 1.045), (.055, 1.085), (0, 1.090)], (0, -.02, 0), pb, 36), lathe("bas_ic", [(.180, .803), (.170, .92), (.10, 1.02), (0, 1.05)], (0, -.02, 0), siy, 30), pipe("cv", halka((0, -.02, .803), .189, 44), .0065, kr, 8), pipe("kol", [(0, .165, .93), (0, .235, .90), (0, .245, .80), (0, .245, .12)], .014, kr, 12, 24), lathe("kt", [(0, 1.088), (.045, 1.086), (.050, 1.115), (.030, 1.135), (0, 1.138)], (0, -.02, 0), kr, 24), lathe("dgm", [(0, .020), (.016, .018), (.018, 0)], (.10, -.178, .885), al, 14, 'Y')]
    for i in range(5): a = i * 2 * PI / 5 + .3; q += [pipe("ak", [(0, .245, .13), (.10 * COS(a), .245 + .10 * SIN(a), .085), (.19 * COS(a), .245 + .19 * SIN(a), .045)], .011, kr, 8, 8), lathe("tk", [(0, -.012), (.018, -.012), (.022, 0), (.018, .012), (0, .012)], (.195 * COS(a), .245 + .195 * SIN(a), .022), siy, 12, 'X')]
    for i in range(9): a = i * .698; q.append(lathe("dl", [(0, .003), (.012, .003), (.013, 0)], (.188 * SIN(a) * .985, -.02 - .188 * COS(a) * .985, .840), siy, 10, 'Y')) if abs(SIN(a)) < .7 and COS(a) > 0 else None
    for i in range(6): a = .6 + i * .9; q.append(lathe("bigudi", [(.016, -.038), (.020, -.036), (.018, 0), (.020, .036), (.016, .038)], (.06 + .10 * COS(a), -.12 + .06 * SIN(a) - .04 * (i % 2), .020), (pb, M["sari"], M["acikmavi"])[i % 3], 14, 'X'))
    R["kuafor"] = q
    # --- oyuncak tren
    q = []; ray = [(.27 * COS(t) + (.10 if COS(t) > 0 else -.10) * min(1, abs(COS(t)) * 4), .19 * SIN(t), 0) for t in np.linspace(0, 2 * PI, 73)]
    for s in (-1, 1): q.append(pipe("ray", [(x * (1 + s * .055), y * (1 + s * .085), .014) for x, y, z in ray], .0042, kr, 6))
    for i in range(0, 72, 2): x, y, _ = ray[i]; x2, y2, _ = ray[i + 1]; q.append(bx("trv", (x, y, .005), (.016, .066, .010), M["pervaz"], .001, rot_=(0, 0, math.degrees(math.atan2(y2 - y, x2 - x)))))
    def vagon(T, a, govde): return yer_(govde + [lathe("tkr", [(0, -.007), (.017, -.007), (.021, -.005), (.021, .005), (.017, .007), (0, .007)], (x, y, .020), siy, 14, 'Y') for x in (-.032, .032) for y in (-.024, .024)], T, a, 'Z', 1.15)
    q += vagon((-.02, -.19, .014), 0, [bx("lk", (0, 0, .034), (.130, .044, .016), siy, .003), lathe("kz", [(0, -.050), (.022, -.050), (.025, -.044), (.025, .034), (0, .034)], (-.022, 0, .066), M["_yesil"], 18, 'X'), bx("kb", (.040, 0, .078), (.046, .052, .070), M["kirmizi"], .003), bx("ct", (.040, 0, .117), (.060, .064, .008), siy, .003), lathe("bc", [(.008, .085), (.009, .110), (.015, .124), (.013, .124), (.006, .108)], (-.052, 0, 0), al, 14), lathe("kb2", [(0, .100), (.008, .098), (.011, .088), (.011, .084)], (-.018, 0, 0), al, 14), bx("tmp", (-.070, 0, .034), (.010, .050, .014), M["kirmizi"], .003), lathe("fn", [(0, .010), (.009, .009), (.010, 0)], (-.073, 0, .066), al, 12, 'X')])
    q += vagon((.155, -.186, .014), 5, [bx("vg", (0, 0, .034), (.105, .044, .012), siy, .002), bx("kmr", (0, 0, .058), (.098, .048, .036), M["_lac"], .003), bx("km", (0, 0, .078), (.086, .038, .014), M["koyu"], .005)]); q += vagon((.305, -.105, .014), 56, [bx("vg", (0, 0, .034), (.105, .044, .012), siy, .002), bx("ylc", (0, 0, .070), (.100, .048, .060), M["sari"], .004), bx("ct", (0, 0, .104), (.108, .056, .010), M["kirmizi"], .004)] + [bx("cm", (x, s * .0245, .078), (.018, .002, .022), siy, 0) for x in (-.032, 0, .032) for s in (-1, 1)])
    q += [bx("ist", (.0, .02, .045), (.16, .09, .09), by, .003), bx("istc", (0, .02, .096), (.20, .13, .014), M["kirmizi"], .004), text("t", "ANKARA", (0, -.0265, .070), .026, siy, .0004, "Arial Bold.ttf")] + [bx("kp", (x, -.0255, .026), (.028, .002, .044), M["pervaz"], 0) for x in (-.045, .045)]; R["tren"] = q
    # --- durbun
    q = [pipe("ayak", [(0, 0, .74), (.24 * SIN(a), -.24 * COS(a), 0)], .012, M["mese"], 10) for a in (0, 2.094, 4.188)] + [lathe("gb", [(0, .70), (.030, .70), (.036, .72), (.036, .78), (.020, .80), (.012, .84), (0, .84)], (0, 0, 0), M["pirinc"], 20)]
    g = []
    for s in (-1, 1): g += [lathe("tp", [(0, -.150), (.040, -.150), (.044, -.146), (.044, -.090), (.034, -.060), (.029, .030), (.022, .050), (.021, .085), (.026, .090), (.026, .105), (0, .105)], (s * .042, 0, 0), M["_yesil"], 22, 'Y'), lathe("mr", [(0, .001), (.037, .001), (.037, 0)], (s * .042, -.1515, 0), M["mavi"], 20, 'Y'), pipe("bz", halka((s * .042, -.147, 0), .0425, 28, 'Y'), .0040, M["pirinc"], 6)]
    for o in g:
        if o.name.startswith("tp"): o.rotation_euler = (-PI / 2, 0, 0)
    g += [bx("kp", (0, -.005, .006), (.060, .085, .020), M["_yesil"], .006), lathe("nt", [(0, -.024), (.012, -.024), (.012, .024), (0, .024)], (0, .040, .010), siy, 14, 'Y')]; q += yer_(g, (0, 0, .880), 7, 'X'); q += [pipe("kys", [(-.07, .05, .87), (-.12, .08, .72), (-.06, .10, .62), (.05, .10, .64), (.10, .08, .76), (.07, .05, .87)], .005, M["pervaz"], 7, 30)]; R["durbun"] = q
    # --- pembe orgu
    hs = flat("hasir", col("B98650"), .85, .5, 60); q = [lathe("sepet", [(0, .004), (.115, .004), (.150, .070), (.165, .150), (.156, .150), (.140, .070), (0, .020)], (0, 0, 0), hs, 40)]
    for j in range(8): z = .012 + j * .019; r_ = .118 + .048 * (z / .15) ** .7; q.append(pipe("or", [(r_ * (1 + .020 * (1 if (i + j) % 2 else -1)) * COS(t), r_ * (1 + .020 * (1 if (i + j) % 2 else -1)) * SIN(t), z) for i, t in enumerate(np.linspace(0, 2 * PI, 41))], .0085, hs, 6))
    q.append(pipe("kulp", [(-.16, 0, .14), (-.15, 0, .27), (0, 0, .335), (.15, 0, .27), (.16, 0, .14)], .010, hs, 8, 24)); yp = flat("yun_p", col("E88AA8"), .95, .7, 200); y2 = flat("yun_k", col("F3E4CC"), .95, .7, 200); q += ipli("yn", (-.055, -.02, .165), .070, yp) + ipli("yn", (.070, .02, .160), .062, y2) + ipli("yn", (.01, .07, .175), .056, yp)
    for s in (-1, 1): q += [pipe("sis", [(.02 + s * .02, -.03, .16), (.02 + s * .12, -.06, .40)], .0042, kr, 8), lathe("sb", [(0, -.007), (.008, -.004), (.008, .004), (0, .007)], (.02 + s * .1215, -.0605, .404), M["kirmizi"], 12)]
    ns, ms = 40, 12; vs = []
    for i in range(ns):
        t = i / (ns - 1); cy = -.115 - .055 * min(1, t * 3) - .10 * max(0, t - .62) * 2; cz = .172 - max(0, t - .12) * .30; cz = max(.010 + .004 * SIN(i * 1.2), cz)
        for j in range(ms): x = (j / (ms - 1) - .5) * .13; vs.append((x - .02 + .012 * SIN(t * 7), cy + .003 * ((i + j) % 2), cz + .0025 * SIN(j * PI) + .003 * (j % 2)))
    at = make_obj("atki", np.array(vs), [(i * ms + j, i * ms + j + 1, (i + 1) * ms + j + 1, (i + 1) * ms + j) for i in range(ns - 1) for j in range(ms - 1)]); at.data.materials.append(yp); apply_mod(at, 'SOLIDIFY', thickness=.009, offset=0); q.append(at); R["orgu"] = q
    # --- bahce cucesi
    def cf(P):
        M_ = mir(P); x, y, z = P[..., 0], P[..., 1], P[..., 2]; d = ellipsoid(P, (0, 0, .125), (.080, .072, .100)); d = smin(d, sphere(P, (0, -.010, .245), .055), .02); d = smin(d, cone(P, (0, .008, .275), (.010, .030, .430), .060, .010), .012); d = smin(d, smax(np.abs(z - .272) - .008, np.hypot(x, y) - .066, .006), .006); d = smin(d, ellipsoid(P, (0, -.062, .195), (.050, .030, .075)), .012) - .0025 * np.sin(x * 260) * (z < .25) * (y < -.05)
        d = smin(d, sphere(P, (0, -.072, .245), .0165), .004); d = smin(d, ellipsoid(M_, (.026, -.066, .222), (.026, .014, .011)), .004); d = smin(d, tube(M_, [(.070, -.01, .185), (.098, -.030, .135), (.060, -.075, .125)], [.026, .024, .020], .01), .012); d = smin(d, ellipsoid(M_, (.040, -.035, .020), (.032, .058, .024)), .01); d = smin(d, cone(M_, (.036, 0, .02), (.036, 0, .09), .034, .040), .02); return smin(d, smax(np.hypot(x, y) - .112, np.abs(z - .006) - .007, .004), .004)
    def cc(P, N):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]; A_ = np.abs(x); c = np.tile(col("2F6FA8"), (len(P), 1)); c[z > .262] = col("D13A35"); yuz_ = (z > .205) & (z < .264); c[yuz_] = col("E9B08A"); sk = ((ellipsoid(P, (0, -.062, .195), (.055, .036, .080)) < .003) & (y < -.045) & (z < .236)); c[sk] = col("F4EFE4"); c[(np.linalg.norm(P - V(0, -.072, .245), axis=1) < .0185)] = col("E08A6A"); c[(np.hypot(A_ - .022, z - .254) < .0062) & (y < -.04)] = col("1A1310"); c[(z < .045) & (np.hypot(x, y) < .125)] = col("5A3A24"); c[z < .0135] = col("6F9A55"); c[(np.abs(z - .105) < .010) & (np.hypot(x, y) > .070) & (A_ < .085)] = col("2A1E16"); c[(np.linalg.norm(P - np.stack([np.sign(x) * .060, np.full(len(x), -.078), np.full(len(x), .125)], 1), axis=1) < .025)] = col("E9B08A"); return c
    c = sdf_obj("cuce", cf, (-.14, -.14, -.004), (.14, .14, .45), .0030, 7500, attr_mat("m_cuce", .30, .2, 80), cc); q = [c, pipe("fn", [(.075, -.085, .06), (.075, -.085, .235), (.075, -.105, .250), (.075, -.115, .235)], .0045, M["pirinc"], 8, 10), lathe("fnr", [(0, .058), (.018, .055), (.020, .045), (.016, .010), (.020, 0), (0, 0)], (.075, -.115, .172), M["sari"], 14)]; R["cuce"] = q
    # --- mangal
    q = [lathe("mng", [(0, .40), (.10, .405), (.185, .455), (.215, .525), (.222, .528), (.222, .536), (.208, .534), (.178, .465), (.09, .415), (0, .412)], (0, 0, 0), siy, 40), lathe("kor", [(0, .492), (.12, .490), (.188, .488)], (0, 0, 0), flat("kor_", col("D8481E"), .9, .9, 60), 30)] + [pipe("ay", [(.10 * COS(a), .10 * SIN(a), .43), (.20 * COS(a), .20 * SIN(a), 0)], .010, siy, 9) for a in (.52, 2.61, 4.71)] + [pipe("izg", halka((0, 0, .530), .205, 40), .0042, kr, 6)] + [pipe("tl", [(x, -math.sqrt(.205 ** 2 - x * x), .530), (x, math.sqrt(.205 ** 2 - x * x), .530)], .0026, kr, 5) for x in np.linspace(-.18, .18, 13)]
    RS = np.random.RandomState(3)
    for i in range(26): a, r_ = RS.rand() * 6.3, .165 * math.sqrt(RS.rand()); q.append(bx("kmr", (r_ * COS(a), r_ * SIN(a), .492 + .012 * RS.rand()), (.036, .030, .026), M["koyu"] if i % 3 else M["_tur"], .007, 2, tuple(RS.rand(3) * 90)))
    ssc = flat("sucuk", col("9A3520"), .35, .4, 60); tv = flat("tavuk", col("D58A3A"), .5, .7, 60)
    for i, x in enumerate((-.12, -.075, -.03)): q.append(pipe("scs", [(x, -.10, .547), (x + .006, -.03, .552), (x, .05, .547)], .0145, ssc, 12, 10, [.5, .9, 1, 1, 1, 1, 1, 1, 1, .9, .5]))
    for j, y in enumerate((-.055, .055)):
        q.append(pipe("sis", [(.0, y, .548), (.30, y - .02, .560)], .0028, kr, 6))
        for i in range(5): q.append(bx("et", (.03 + i * .034, y - i * .0022, .550 + i * .0012), (.028, .034, .028), tv if i % 2 == 0 else (M["kirmizi"] if i == 1 else M["yaprak"]), .009, 3, (i * 20, 0, 0)))
    q += [pipe("ms", [(-.22, 0, .50), (-.30, 0, .505)], .010, M["mese"], 10), bx("yelp", (-.05, -.235, .30), (.20, .006, .15), M["_kr"], .002, rot_=(-14, 8, 0))]; R["mangal"] = q
    # --- mendil + pembe dizi
    art = np.empty((256, 512, 3), np.float32); art[:] = rgb("F3C6D0")
    for i in range(9): blob(art := np.pad(art, ((0, 256), (0, 0), (0, 0))) if art.shape[0] == 256 else art, 30 + i * 58, 60 + 130 * (i % 2), 26, 18, i, rgb("D9566A"), wob=.15, shade=.2)
    kt = yuz(bx("mendil", (0, 0, .055), (.24, .12, .11), pb, .005), art[:256], .24, .11, 0, 0, .5, "mendilk"); q = [kt, bx("yr", (0, 0, .1105), (.13, .035, .002), siy, 0), text("t", "HIÇKIRIK", (0, -.0612, .060), .034, M["kirmizi"], .0005, "Georgia Bold.ttf")]
    def burus(c, r, sd): return sdf_obj("burusuk", lambda P: sphere(P, (0, 0, 0), r) - r * .34 * vnoise(P, 2.6 / r * .55, sd) - r * .14 * vnoise(P, 6 / r * .55, sd + 3), (-r * 1.6,) * 3, (r * 1.6,) * 3, r * .11, 420, by), c
    for c_, r_, sd in (((.0, 0, .150), .042, 1), ((-.20, -.07, .030), .034, 2), ((-.13, -.135, .028), .031, 3), ((.17, -.115, .032), .036, 4), ((.06, -.165, .026), .029, 5), ((-.27, -.13, .026), .030, 7)): o, c0 = burus(c_, r_, sd); o.location = c0; q.append(o)
    dv = yer_([bx("dv", (0, 0, .095), (.135, .016, .19), M["_lac"], .002), bx("dvk", (0, -.0085, .110), (.125, .002, .12), pb, 0), text("t", "PEMBE", (0, -.010, .140), .030, by, .0004, "Georgia Bold.ttf"), text("t", "YALI", (0, -.010, .108), .036, by, .0004, "Georgia Bold.ttf"), text("t", "96 BÖLÜM", (0, -.0095, .028), .018, M["sari"], .0004, "Arial Bold.ttf")], (.215, .02, 0), -18); R["mendil"] = q + dv
    return R

def grup_b():
    M = ortak(palette_mats()); R = {}; siy = M["siyah"]; by = M["beyaz"]; al = M["_altin"]; kr = M["_krom"]; tr = M["_tur"]; tah = M["_tahta"]
    # --- trafik konisi + levha
    q = [bx("koni", (0, 0, .015), (.34, .34, .03), siy, .010, 3), lathe("kn", [(.140, .028), (.130, .05), (.030, .56), (.024, .565), (.020, .56)], (0, 0, 0), tr, 34)] + [lathe("sr", [(.0015 + .130 - (a - .05) * .196, a), (.0015 + .130 - (b - .05) * .196, b)], (0, 0, 0), by, 34) for a, b in ((.17, .26), (.34, .42))]
    q += yer_([pipe("dg", [(0, .012, 0), (0, .012, .86)], .011, M["gri"], 10), lathe("lv", [(0, .006), (.165, .006), (.170, .003), (.170, 0), (0, 0)], (0, 0, .74), M["kirmizi"], 8, 'Y'), lathe("lv2", [(.150, .0075), (.158, .0075), (.158, .006)], (0, 0, .74), by, 8, 'Y'), text("t", "DUR", (0, -.0080, .74), .105, by, .0008, "Arial Black.ttf")], (.23, .10, 0), 5, 'Y'); R["koni"] = q
    # --- pizza kutulari
    RS = np.random.RandomState(5); q = []; h = .046
    for i in range(8):
        w = .34; g = [bx("pizza", (0, 0, h / 2), (w, w, h - .003), M["_kr"] if i % 2 else by, .003), text("t", ("PİZZA PARDON", "BOL SOSLU", "GECE PİZZA")[i % 3], (0, -w / 2 - .0008, h / 2), .026, M["kirmizi"], .0004, "Arial Black.ttf")]; q += yer_(g, ((RS.rand() - .5) * .04, (RS.rand() - .5) * .03, i * h), (RS.rand() - .5) * 22)
    z = 8 * h; ham = flat("hamr", col("D9A45A"), .75, .7, 60); pey = flat("peynir", col("F0C04E"), .4, .5, 50); q += [bx("kpk", (0, .165, z + .15), (.34, .012, .30), M["_kr"], .003, rot_=(-16, 0, 0)), bx("dib", (0, 0, z + .006), (.34, .33, .012), M["_kr"], .003), lathe("pz", [(0, .024), (.128, .022), (.135, .034), (.150, .030), (.152, .014), (0, .013)], (0, -.005, z), ham, 40), lathe("py", [(0, .027), (.127, .026)], (0, -.005, z), pey, 30)]
    for i in range(9): a, r_ = i * 2.4, .030 + .010 * i; q.append(lathe("scs", [(0, .004), (.018, .0045), (.021, .002), (.021, 0)], (r_ * COS(a), -.005 + r_ * SIN(a), z + .026), M["kirmizi"], 14)); q.append(lathe("zyt", [(.004, 0), (.006, .005), (.009, .004), (.010, 0)], (r_ * COS(a + .5), -.005 + r_ * SIN(a + .5), z + .026), siy, 10))
    R["pizza"] = q
    # --- gitar + amfi
    iz = flat("izgara", col("3A3430"), .95, .9, 260); q = [bx("amfi", (0, 0, .20), (.42, .22, .40), siy, .014, 3), bx("iz", (0, -.112, .165), (.37, .006, .27), iz, .004), bx("pn", (0, -.112, .355), (.38, .008, .052), al, .003), text("t", "GÜM", (.12, -.1165, .075), .042, by, .0006, "Arial Black.ttf"), pipe("tt", [(-.09, 0, .40), (-.08, 0, .425), (.08, 0, .425), (.09, 0, .40)], .009, siy, 8, 12)] + [lathe("dg", [(0, .016), (.009, .015), (.011, 0)], (-.15 + i * .048, -.115, .355), siy, 12, 'Y') for i in range(6)] + [lathe("ko", [(0, .010), (.03, .008), (.09, .001), (.115, .004), (.118, 0)], (-.02, -.114, .165), iz, 30, 'Y')]
    def gf(P): x, y, z = P[..., 0], P[..., 1], P[..., 2]; d2 = np.minimum(np.hypot((x) / 1.0, (z - .15)) - .148, 9); d2 = smin(d2, np.hypot(x, z - .335) - .102, .10); d2 = smax(d2, -(np.hypot(x - .115, z - .43) - .060), .02); d2 = smax(d2, -(np.hypot(x + .125, z - .425) - .050), .02); return smax(d2, np.abs(y) - .020, .016)
    gt = sdf_obj("gvd", gf, (-.18, -.03, -.01), (.18, .03, .46), .0042, 2600, flat("gitar_k", col("B8322E"), .12, .05)); g = [gt, bx("sp", (0, -.022, .62), (.046, .022, .46), M["pervaz"], .006), bx("bs", (.006, -.018, .905), (.074, .018, .13), siy, .010, 3, (6, 4, 0)), bx("plk", (.03, -.0215, .20), (.10, .003, .20), by, .001, rot_=(0, 12, 0)), bx("kp", (0, -.028, .085), (.075, .014, .024), kr, .004)] + [bx("mn", (0, -.026, zz), (.070, .012, .018), siy, .004) for zz in (.15, .24)] + [pipe("tel", [(x, -.036, .085), (x * .8, -.036, .86)], .0011, kr, 4) for x in (-.016, -.0095, -.003, .003, .0095, .016)] + [lathe("br", [(0, -.012), (.008, -.012), (.008, .012), (0, .012)], (s * .046, -.012, .87 + i * .030), kr, 8, 'X') for s in (-1, 1) for i in range(3)] + [bx("pr", (0, -.034, .47 + i * .040 * (1 - i * .018)), (.044, .003, .003), kr, 0) for i in range(11)]
    yer_(g, (0, 0, 0), -13, 'X'); q += yer_(g, (.33, -.03, 0), -7, 'Z') + [pipe("kbl", [(.33, -.06, .10), (.28, -.16, .02), (.12, -.21, .006), (-.02, -.19, .006), (-.12, -.16, .05), (-.15, -.118, .355)], .0045, siy, 7, 30)]; R["gitar"] = q
    # --- market arabasi
    q = []; X0, X1, Z0, Z1, Z2 = -.27, .30, .32, .60, .68; P0 = lambda u, v, w: (X0 + (X1 - X0) * u + (.05 * (1 - w) * (1 - u)), (v - .5) * (.30 + .12 * u) * (.80 + .20 * w), Z0 + ((Z1 + (Z2 - Z1) * u) - Z0) * w)
    for w in (0, .25, .5, .75, 1): q.append(pipe("tel", [P0(0, 0, w), P0(1, 0, w), P0(1, 1, w), P0(0, 1, w), P0(0, 0, w)], .0048 if w in (0, 1) else .0024, kr, 6))
    for v in (0, 1): q += [pipe("tel", [P0(u, v, 0), P0(u, v, 1)], .0022, kr, 5) for u in np.linspace(.06, .94, 13)]
    for u in (0, 1): q += [pipe("tel", [P0(u, v, 0), P0(u, v, 1)], .0022, kr, 5) for v in np.linspace(.1, .9, 7)]
    q += [pipe("tel", [P0(0, v, 0), P0(1, v, 0)], .0022, kr, 5) for v in np.linspace(.1, .9, 7)]
    for s in (-1, 1): q += [pipe("sasi", [(.36, s * .20, .74), (.32, s * .19, .62), (.27, s * .18, .34), (.22, s * .18, .13), (-.24, s * .15, .11)], .010, kr, 9, 24), pipe("sasi2", [(.27, s * .18, .34), (-.18, s * .14, .30)], .008, kr, 8)] + [lathe("tk", [(0, -.012), (.034, -.012), (.044, -.008), (.044, .008), (.034, .012), (0, .012)], (x, s * (.15 if x < 0 else .18), .045), siy, 16, 'Y') for x in (-.22, .22)] + [pipe("ct", [(x, s * (.15 if x < 0 else .18), .115), (x, s * (.15 if x < 0 else .18), .045)], .009, M["gri"], 8) for x in (-.22, .22)]
    q += [pipe("tut", [(.36, -.21, .74), (.36, .21, .74)], .015, tr, 12), bx("mk", (-.05, 0, .42), (.16, .20, .17), M["_kr"], .005), text("t", "MAKARNA", (-.05, -.1012, .43), .028, M["kirmizi"], .0004, "Arial Black.ttf"), bx("mk2", (.13, -.02, .40), (.12, .16, .13), M["sari"], .02, 3), lathe("sise", [(0, 0), (.036, 0), (.038, .01), (.038, .13), (.014, .19), (.014, .215), (.018, .22), (.018, .235), (0, .236)], (.10, .05, .47), M["yaprak"], 18)]; R["market"] = yer_(q, (0, 0, 0), 24, 'Z', .92)
    # --- disko topu + hoparlor
    ay_ = metal("ayna_", col("C9D2DC"), .06, .1); q = [bx("hop", (0, 0, .24), (.34, .26, .48), siy, .012, 3)] + [lathe("hk", [(0, .012), (r_ * .28, .012), (r_ * .32, -.012), (r_ * .86, .004), (r_, .010), (r_ * 1.10, .008), (r_ * 1.12, 0)], (0, -.131, zz), (iz if r_ > .06 else M["gri"]), 30, 'Y') for r_, zz in ((.105, .165), (.055, .375))] + [pipe("hc", halka((0, -.138, zz), r_, 34, 'Y'), .005, tr, 7) for r_, zz in ((.120, .165), (.064, .375))]
    n1, n2 = 15, 28; vs, fs = [], []; rr = .135
    for i in range(n1):
        for j in range(n2):
            la, lb = -PI / 2 + PI * i / n1, -PI / 2 + PI * (i + 1) / n1; oa, ob = 2 * PI * j / n2, 2 * PI * (j + 1) / n2; g_ = .06; la, lb = la + (lb - la) * g_, lb - (lb - la) * g_; oa, ob = oa + (ob - oa) * g_, ob - (ob - oa) * g_; b0 = len(vs); vs += [(rr * COS(l) * COS(o), rr * COS(l) * SIN(o), rr * SIN(l)) for l, o in ((la, oa), (la, ob), (lb, ob), (lb, oa))]; fs.append((b0, b0 + 1, b0 + 2, b0 + 3))
    dt = make_obj("disko", np.array(vs), fs, False); at_ = attr_mat("m_disko", .06, .02, 30); cs = np.repeat(np.array([[.42 + .5 * RS.rand()] * 3 for _ in fs]) * np.array((.95, 1.0, 1.08)), 4, 0); cs[np.repeat(RS.rand(len(fs)) > .93, 4)] = col("F2A93B"); cs[np.repeat(RS.rand(len(fs)) > .95, 4)] = col("D9566A"); set_col(dt, cs); dt.data.materials.append(at_); dt.location = (0, 0, .632); bpy.ops.mesh.primitive_uv_sphere_add(segments=26, ring_count=14, radius=.1335, location=(0, 0, .632)); sp = bpy.context.object; sp.data.materials.append(siy); q += [dt, sp, lathe("sk", [(.07, .478), (.078, .486), (.055, .515), (.048, .515), (.06, .486)], (0, 0, 0), al, 26), lathe("sk2", [(.012, .762), (.018, .766), (.012, .785), (0, .786)], (0, 0, 0), al, 14)]
    q += [lathe("spk", [(.085, 0), (.080, .004), (.004, .175), (0, .176)], (-.27, -.04, 0), M["_pembe"], 22)] + [pipe("sps", [((.083 - .0800 * f) * COS(f * 14) - .27, (.083 - .0800 * f) * SIN(f * 14) - .04, .004 + f * .165) for f in np.linspace(0, 1, 40)], .0042, M["sari"], 5)]; R["disko"] = q
    # --- dis fircalari
    q = [lathe("tabure", [(0, .30), (.130, .30), (.140, .312), (.140, .325), (.130, .335), (0, .335)], (0, 0, 0), M["_lac"], 30)] + [pipe("tb_a", [(.085 * COS(a), .085 * SIN(a), .31), (.125 * COS(a), .125 * SIN(a), 0)], .013, M["_lac"], 10) for a in (.8, 2.4, 3.9, 5.5)]; em = flat("emaye", col("E9EEF0"), .15, .05); g = [lathe("kupa", [(0, .004), (.052, .004), (.056, .010), (.056, .115), (.060, .120), (.055, .121), (.050, .114), (.050, .012), (0, .010)], (0, 0, 0), em, 28), pipe("kk", halka((0, 0, .119), .0575, 30), .0030, M["mavi"], 6), pipe("klp", [(.055, 0, .095), (.092, 0, .090), (.092, 0, .040), (.055, 0, .032)], .0065, em, 8, 14)]
    for i, c_ in enumerate((M["kirmizi"], M["acikmavi"], M["sari"], M["yaprak2"], M["_pembe"], tr)): a = i * 1.05 + .3; b0 = np.array((.018 * COS(a), .018 * SIN(a), .012)); t_ = np.array((.074 * COS(a), .060 * SIN(a), .235)); d = (t_ - b0) / np.linalg.norm(t_ - b0); g += [pipe("fr", [b0, b0 + (t_ - b0) * .6, t_], .0058, c_, 8, 8, [1.1, 1.1, 1, .8, .7, .7, .8, .9, 1]), bx("kl", tuple(t_ + d * .008 + np.array((0, -.010, 0))), (.013, .016, .034), by, .002, 1, (0, math.degrees(math.atan2(d[0], d[2])), 0))]
    q += yer_(g, (0, 0, .335), 0, 'Z', 1.35) + yer_([bx("macun", (0, 0, .014), (.13, .034, .026), by, .010, 3), bx("mc", (-.03, -.0, .0275), (.05, .030, .002), M["kirmizi"], 0), lathe("kpk", [(0, 0), (.013, 0), (.012, .020), (0, .020)], (.064, 0, .014), M["kirmizi"], 12, 'X')], (-.02, -.105, .336), -14); R["firca"] = q
    # --- okey masasi
    cu_ = flat("cuha", col("2F6B4A"), .95, .6, 200); q = [bx("masa", (0, 0, .44), (.56, .42, .030), M["mese"], .008), bx("ch", (0, 0, .4565), (.50, .36, .004), cu_, .001)] + [pipe("ba", [(s * .25, t * .18, .43), (-s * .23, t * .18, 0)], .012, M["mese"], 8) for s in (-1, 1) for t in (-1, 1)]
    fd = flat("tas", col("F3EAD2"), .25, .05); rk = [M["kirmizi"], M["mavi"], siy, M["sari"]]
    def tas(x, y, z, n_, r_, rx=0, a=0): return yer_([bx("tas", (0, 0, .019), (.026, .010, .038), fd, .0025), text("t", str(n_), (0, -.0053, .024), .018, r_, .0003, "Arial Black.ttf"), lathe("nk", [(0, .0004), (.0038, .0004), (.0038, 0)], (0, -.005, .008), r_, 8, 'Y')], (x, y, z), a)
    for (yy, a_) in ((-.125, 0), (.125, 180)):
        g = [bx("ist", (0, .014, .012), (.36, .050, .012), M["pervazX"], .003), bx("ist2", (0, .030, .034), (.36, .010, .050), M["pervazX"], .003, rot_=(-16, 0, 0))]
        for i in range(11): g += tas(-.155 + i * .031, .006, .018, (i * 5 + 3) % 13 + 1, rk[(i // 3) % 4])
        q += yer_(g, (0, yy, .457), a_)
    for i, (x, y) in enumerate(((-.06, .0), (-.025, .012), (.03, -.01), (.075, .008))): q += yer_(tas(0, 0, 0, (i * 4 + 2) % 13 + 1, rk[i]), (x, y - .018, .4635), -90, 'X')
    q += cay_b((.215, -.02, .458), M) + cay_b((-.215, .03, .458), M); R["okey"] = q
    # --- asansor yedek parca sandigi
    q = []
    for i in range(5): z = .045 + i * .098; q += [bx("yedek", (0, s * .17, z), (.60, .018, .090), tah, .003) for s in (-1, 1)] + [bx("yn", (s * .30, 0, z), (.018, .34, .090), tah, .003) for s in (-1, 1)]
    q += [bx("ic", (0, 0, .24), (.57, .32, .46), M["koyu"], 0)] + [bx("kp", (0, -.142 + i * .071, .497), (.62, .066, .016), tah, .003) for i in range(5)] + [bx("dk", (s * .265, -.184, .245), (.055, .016, .49), tah, .003) for s in (-1, 1)] + [text("t", "ASANSÖR", (0, -.1805, .335), .072, siy, .0005, "Arial Black.ttf"), text("t", "YEDEK PARÇA", (0, -.1805, .240), .050, siy, .0005, "Arial Black.ttf"), text("t", "ACİL!", (.03, -.1805, .145), .070, M["kirmizi"], .0005, "Arial Black.ttf", (90, -7, 0)), bx("trh", (-.12, -.1808, .060), (.16, .002, .060), M["kagit"], 0, rot_=(0, -4, 0)), text("t", "GELİŞ: 2019", (-.12, -.1825, .060), .022, siy, .0003, "Courier New Bold.ttf", (90, -4, 0))] + [lathe("cv", [(0, .003), (.006, .002), (.006, 0)], (s * .265, -.192, z), kr, 8, 'Y') for s in (-1, 1) for z in (.045, .143, .241, .339, .437)]
    ag_ = flat("orumcek", col("E8E6DE"), .9, .1); c0 = np.array((.30, -.196, .505)); dirs = [np.array((-COS(a), 0, -SIN(a))) for a in np.linspace(.05, 1.5, 6)]; q += [pipe("ag", [c0, c0 + d * .20], .0011, ag_, 4) for d in dirs] + [pipe("ag", [c0 + d * r_ * (1 - .10 * (k % 2)) for k, d in enumerate(dirs)], .0009, ag_, 4) for r_ in (.05, .085, .12, .155, .185)]; R["yedek"] = q
    # --- sezlong + kokteyl
    bz = np.empty((256, 512, 3), np.float32); bz[:] = rgb("F3E9D2"); bz[:, (np.arange(512) // 32) % 2 == 0] = rgb("2F8F9A"); pr = [(-.52, .30), (-.20, .24), (.12, .28), (.34, .52), (.46, .80)]; pp = curve_pts([(a, 0, b) for a, b in pr], 24); vs = [(p[0], (v - .5) * .40, p[2] - .035 * SIN(i / 24 * PI) * (1 - (2 * v - 1) ** 2)) for i, p in enumerate(pp) for v in np.linspace(0, 1, 9)]; nn = len(pp); b_ = make_obj("sezlong", np.array(vs), [(i * 9 + j, (i + 1) * 9 + j, (i + 1) * 9 + j + 1, i * 9 + j + 1) for i in range(nn - 1) for j in range(8)]); planar_uv(b_, lambda p: p.y / .40 + .5, lambda p: p.x + .5); b_.data.materials.append(image_mat("branda", np.vstack([bz, bz]), bump_=.1)); apply_mod(b_, 'SOLIDIFY', thickness=.006); q = [b_]
    for s in (-1, 1): q += [pipe("sz", [(-.54, s * .215, .31), (.10, s * .215, .27)], .013, M["mese"], 9), pipe("sz", [(.08, s * .215, .27), (.47, s * .215, .82)], .013, M["mese"], 9), pipe("sz", [(-.42, s * .225, .31), (-.20, s * .225, 0)], .012, M["mese"], 9), pipe("sz", [(.06, s * .225, .28), (.30, s * .225, 0)], .012, M["mese"], 9), pipe("sz", [(.30, s * .235, .58), (.12, s * .235, .02)], .010, M["mese"], 9)]
    q += [pipe("sz", [(x, -.215, z), (x, .215, z)], .012, M["mese"], 9) for x, z in ((-.54, .31), (.47, .82), (-.20, .015), (.30, .015))]; pf_ = flat("kokteyl", col("F28A3A"), .1, .03); q += yer_([lathe("kd", [(0, 0), (.045, 0), (.047, .004), (.008, .010), (.006, .075), (.012, .085), (.055, .150), (.052, .150), (.010, .088)], (0, 0, 0), M["_cam"], 22), lathe("ks", [(0, .088), (.046, .140), (0, .140)], (0, 0, 0), pf_, 20), lathe("sms", [(.075, .205), (.04, .222), (0, .235)], (.02, 0, 0), M["_pembe"], 10), pipe("smc", [(.0, 0, .10), (.021, 0, .233)], .0022, M["mese"], 5), pipe("pp", [(-.01, 0, .10), (-.045, 0, .215), (-.070, 0, .225)], .0038, M["kirmizi"], 6)], (-.36, -.32, .20), 0, 'Z', 1.25) + [bx("kasa", (-.36, -.32, .10), (.26, .20, .20), tah, .006)]; R["sezlong"] = yer_(q, (0, 0, 0), 0, 'Z', .82)
    # --- kurek takimi
    q = []; 
    for s, cl in ((-1, M["_lac"]), (1, M["kirmizi"])): g = [pipe("kurek", [(0, 0, .40), (0, 0, 1.55)], .017, M["mese"], 12), pipe("tt", [(-.075, 0, 1.56), (.075, 0, 1.56)], .014, M["mese"], 10), bx("plk", (0, 0, .24), (.165, .020, .44), cl, .009, 4), bx("srt", (0, -.0105, .10), (.166, .004, .05), by, .001), pipe("omg", [(0, -.012, .05), (0, -.014, .44)], .008, cl, 8)]; q += yer_(g, (s * .19, -.02 * s, .02), -s * 14, 'Y')
    ye = flat("yelek", col("E8702E"), .8, .4, 90)
    def yf(P): x, y, z = P[..., 0], P[..., 1], P[..., 2]; d = box(mir(P), (.085, 0, .22), (.075, .040, .20), .035); d = smin(d, box(P, (0, .030, .16), (.14, .022, .13), .02), .03); d = smax(d, -(np.hypot(x, z - .46) - .085), .03); return d - .004 * np.sin(z * 80)
    y_ = sdf_obj("yelek", yf, (-.20, -.07, 0), (.20, .08, .46), .0050, 2400, ye); q += yer_([y_] + [bx("ky", (0, -.045, z), (.33, .012, .028), siy, .003) for z in (.13, .25)] + [bx("tk", (0, -.053, z), (.045, .010, .036), by, .004) for z in (.13, .25)], (0, -.13, 0), -8, 'X'); q += [bx("ett", (0, -.215, .345), (.13, .003, .05), M["kagit"], 0, rot_=(-8, 5, 0)), text("t", "AİDATLA ALINDI", (0, -.2175, .345), .0135, siy, .0003, "Arial Bold.ttf", (82, 5, 0))]; R["kurek"] = q
    # --- iki tabak
    q = [bx("kasa", (0, 0, .14), (.46, .30, .025), tah, .004)] + [bx("kk", (s * .20, 0, .065), (.025, .28, .13), tah, .004) for s in (-1, 1)] + [bx("ort", (0, 0, .1545), (.44, .28, .003), M["kirmizi"], 0)]
    kf = flat("kuru", col("B5562E"), .35, .6, 90); pl = flat("pilav", col("F4EDDA"), .8, .9, 220)
    for s in (-1, 1): q += [lathe("tabak", [(0, .004), (.050, .004), (.082, .016), (.088, .016), (.055, 0), (0, 0)], (s * .115, -.03, .156), by, 32), lathe("pl", [(0, .030), (.026, .026), (.036, .008), (.036, .005)], (s * .115 - .018, -.022, .156), pl, 22), lathe("kf", [(0, .016), (.024, .014), (.032, .008), (.033, .005)], (s * .115 + .026, -.040, .156), kf, 22), pipe("ct", [(s * .115 + .10 * s, -.08, .160), (s * .115 + .10 * s, .02, .163)], .0032, kr, 6), bx("ctu", (s * .115 + .10 * s, .032, .163), (.017, .030, .003), kr, .001)]; q += [lathe("fas", [(0, .006), (.005, .004), (.006, 0)], (s * .115 + .026 + .018 * COS(i * 1.9), -.040 + .018 * SIN(i * 1.9), .168), M["_tur"], 7) for i in range(6)]
    q += cay_b((-.05, .09, .156), M, .95) + cay_b((.05, .085, .156), M, .95) + [lathe("sgn", [(0, 0), (.020, .003), (.026, .018), (.018, .034), (.006, .040), (0, .048)], (0, -.095, .156), M["kumas3"], 16)]; R["tabak"] = q
    # --- para cantasi
    dr = flat("cnt", col("5E3320"), .4, .4, 60); pa = np.empty((256, 512, 3), np.float32); pa[:] = rgb("8FA05E"); pa[14:242, 14:498] = rgb("D5D9A8"); pa[24:232, 24:488] = rgb("8AA86A"); pa = np.pad(pa, ((0, 256), (0, 0), (0, 0))); blob(pa, 256, 128, 76, 84, 0, rgb("E9EBC8")); blob(pa, 256, 116, 34, 42, 0, rgb("5E7A4A")); blob(pa, 256, 196, 58, 40, 0, rgb("5E7A4A")); pa = pa[:256]; pm = image_mat("para", pa, bump_=.05); q = [bx("canta", (0, 0, .055), (.50, .34, .11), dr, .014, 3), bx("ic", (0, 0, .1105), (.46, .30, .004), M["kumas3"], 0)] + yer_([bx("kpk", (0, 0, .17), (.50, .060, .34), dr, .014, 3), bx("kpi", (0, -.031, .17), (.46, .003, .30), M["kumas3"], 0)], (0, .185, .10), -14, 'X') + [pipe("tt", [(-.07, -.17, .06), (-.06, -.205, .06), (.06, -.205, .06), (.07, -.17, .06)], .010, dr, 9, 12)] + [bx("kl", (s * .15, -.174, .085), (.040, .010, .034), al, .003) for s in (-1, 1)]
    for r_ in range(3):
        for c_ in range(3):
            for k_ in range(2 if (r_ + c_) % 2 == 0 else 1):
                z = .127 + k_ * .030; d = bx("dst", (0, 0, 0), (.135, .078, .028), M["kagit"], .002); d.data.materials.clear(); planar_uv(d, lambda p: p.x / .135 + .5, lambda p: p.y / .078 + .5); d.data.materials.append(pm); q += yer_([d, bx("bn", (0, 0, 0), (.026, .080, .030), M["kirmizi"], .001)], (-.15 + c_ * .15, -.095 + r_ * .092, z), RS.rand() * 8 - 4)
    q += yer_([bx("pr", (0, 0, 0), (.135, .078, .001), M["kagit"], 0)], (.27, -.21, .004), 30); q[-1].data.materials.clear(); planar_uv(q[-1], lambda p: p.x / .135 + .5, lambda p: p.y / .078 + .5); q[-1].data.materials.append(pm); R["canta"] = q
    # --- plaj cantasi + bilet + palet
    hs = flat("hasir2", col("D2A866"), .88, .5, 60); q = []
    for j in range(13): z = .012 + j * .021; r_ = 1 + .16 * (z / .27); q.append(pipe("hs", [(.165 * r_ * (1 + .014 * (1 if (i + j) % 2 else -1)) * COS(t), .095 * r_ * (1 + .02 * (1 if (i + j) % 2 else -1)) * SIN(t), z) for i, t in enumerate(np.linspace(0, 2 * PI, 45))], .0108, hs if j not in (4, 5, 9) else M["kirmizi"], 6))
    q += [lathe("ic", [(0, .01), (.85, .01), (1.0, .27), (.94, .27), (.8, .02)], (0, 0, 0), hs, 40)]; q[-1].scale = (.165 * 1.12, .095 * 1.12, 1); q += [pipe("kl", [(-.10, s * .10, .26), (-.09, s * .11, .38), (0, s * .115, .43), (.09, s * .11, .38), (.10, s * .10, .26)], .0085, M["pervaz"], 8, 20) for s in (-1, 1)]
    pl_ = flat("palet", col("2F8F9A"), .4, .2)
    for s in (-1, 1): f = kagit("plt", [(-.035, 0, 0), (.035, 0, 0), (.040, 0, .10), (.085, 0, .36), (.045, 0, .385), (0, 0, .365), (-.045, 0, .385), (-.085, 0, .36), (-.040, 0, .10)], pl_, .012); q += yer_([f, pipe("ns", [(-.030, -.008, .10), (-.070, -.008, .35)], .006, pl_, 6), pipe("ns", [(.030, -.008, .10), (.070, -.008, .35)], .006, pl_, 6)], (s * .075, .04, .17), s * 12, 'Y')
    q += [pipe("sn", [(-.125, -.03, .16), (-.135, -.03, .42), (-.120, -.035, .455), (-.095, -.04, .450)], .012, tr, 10, 16)]; bl = flat("bilet", col("F3EAD2"), .7, .1)
    q += yer_([bx("blt", (0, 0, .10), (.105, .003, .20), bl, 0), bx("blb", (0, -.0022, .175), (.105, .001, .040), M["_lac"], 0), text("t", "TEK YÖN", (0, -.0032, .175), .021, by, .0003, "Arial Black.ttf"), text("t", "MALDİVLER", (0, -.0022, .125), .0165, siy, .0003, "Arial Bold.ttf"), text("t", "CEVAT B.", (0, -.0022, .098), .0165, siy, .0003, "Courier New Bold.ttf")] + [bx("br", (-.04 + i * .0082, -.002, .040), (.0025 + .003 * (i * 7 % 3) / 2, .001, .040), siy, 0) for i in range(11)], (.055, -.118, .155), 9, 'Y') + yer_([bx("psp", (0, 0, .065), (.095, .010, .13), M["kumas3"], .003), text("t", "PASAPORT", (0, -.0055, .095), .0155, al, .0003, "Arial Bold.ttf"), lathe("am", [(0, .0008), (.018, .0008), (.018, 0)], (0, -.005, .050), al, 18, 'Y')], (.21, -.10, 0), -20); R["plaj"] = q
    return R

if __name__ == "__main__":
    G_, MODE = sys.argv[-2], sys.argv[-1]; sc = reset(); R = (grup_a if G_ == "a" else grup_b)(); D = os.path.join(ROOT, "..", "SayinKatMalikleri", "Assets", "Sanat", "Ipucu"); J = {}; bpy.context.view_layer.update()
    for k, obs in R.items():
        for o in obs:
            if o.data.users > 1: o.data = o.data.copy()
            active(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        o = join(obs, "IP_" + k); me = o.data; uv = me.uv_layers.new(name="Atlas"); me.uv_layers.active = uv; uv.active_render = True; J[k] = o
    log("ucgen", {k: sum(len(p.vertices) - 2 for p in o.data.polygons) for k, o in J.items()})
    if MODE == "bak":
        B = {k: max(o.dimensions.x, o.dimensions.z * .8) for k, o in J.items()}
        for i, (k, o) in enumerate(J.items()): o.location = ((i % 4 - 1.5) * 1.0, -(i // 4) * 1.15, 0); s = .74 / B[k]; o.scale = (s,) * 3
        studio((0, -1.2, .3), 2.4); bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(Mat("z").set(col("B9AF9C"), .8)); shot(f"{PREV}/ipuclari_{G_}.png", cam((0, -9, 4.6), (0, -1.15, .28), 76), (1500, 1250), 24); sys.exit(0)
    obs = list(J.values()); S = 2048
    for o in obs: active(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
    def alls(): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    alls(); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); W = dict(papagan=1.5, cuce=1.4, kek=1.4, tren=1.4, mendil=1.3, firca=1.2, okey=1.2, tabak=1.4, canta=1.3, plaj=1.3, durbun=1.1)
    for k, o in J.items(): u = o.data.uv_layers["Atlas"]; a = np.empty(len(o.data.loops) * 2, np.float32); u.data.foreach_get("uv", a); u.data.foreach_set("uv", a * W.get(k, 1.0))
    alls(); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0016, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); log("uv"); b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = False; b.use_pass_color = True; b.margin = 6; b.margin_type = 'EXTEND'; b.use_clear = False; out = {}
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, "use", d.type == 'METAL') for d in p.devices]; sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'
    for k, t, smp in (("A", 'DIFFUSE', 10), ("N", 'NORMAL', 6), ("R", 'ROUGHNESS', 4), ("O", 'AO', 64)):
        im = bpy.data.images.new("b" + k, S, S, alpha=False); im.colorspace_settings.name = "sRGB" if k == "A" else "Non-Color"; im.generated_color = dict(A=(.4, .35, .3, 1), N=(.5, .5, 1, 1), R=(.7, .7, .7, 1), O=(1, 1, 1, 1))[k]; sc.cycles.samples = smp
        for mt in {m for o in obs for m in o.data.materials if m}: nt = mt.node_tree; nd = nt.nodes.new("ShaderNodeTexImage"); nd.image = im; u = nt.nodes.new("ShaderNodeUVMap"); u.uv_map = "Atlas"; nt.links.new(u.outputs[0], nd.inputs[0]); nt.nodes.active = nd
        for o in obs:
            for p_ in obs: p_.hide_render = p_ is not o
            active(o); bpy.ops.object.bake(type=t)
        a = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(a); out[k] = a.reshape(S, S, 4)[::-1, :, :3].copy(); log("bake", k)
    np_image("a", out["A"], f"{D}/T_ipucu_{G_}_A.png"); np_image("n", out["N"], f"{D}/T_ipucu_{G_}_N.png", False); np_image("m", np.stack([out["O"][..., 0], 1 - out["R"][..., 0], np.zeros((S, S))], -1), f"{D}/T_ipucu_{G_}_M.png", False); mt = bpy.data.materials.new("M_ipucu_" + G_)
    for o in obs:
        [o.data.uv_layers.remove(u) for u in [u for u in o.data.uv_layers if u.name != "Atlas"]]; [o.data.color_attributes.remove(c) for c in list(o.data.color_attributes)]; o.data.materials.clear(); o.data.materials.append(mt); [setattr(p_, "material_index", 0) for p_ in o.data.polygons]; apply_mod(o, 'TRIANGULATE'); o.hide_render = False
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.ops.export_scene.fbx(filepath=f"{D}/Ipuclari_{G_}.fbx", use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', use_space_transform=True, bake_space_transform=True, mesh_smooth_type='FACE', use_tspace=True, bake_anim=False); log("bitti")
