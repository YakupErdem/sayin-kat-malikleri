"""Yeni daireler: her biri kendi sahanligi, kapisi ve holuyle. daire.py <necla|sukru|kaan|riza> [kapali]  -> onizleme"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mekan import *
import mekan as MK
from desen import rgb, blob, leaf
SIN, COS, PI = math.sin, math.cos, math.pi
DY, DTH = .085, .045; FY = DY - DTH / 2; RY = DY + DTH / 2; KW = 2 * W2 - .012; YB, IZ = 2.35, 2.55; OX0, OX1, OH = -.86, -.10, 2.02
PROF = [(.0, 0), (.0, .022), (.008, .026), (.022, .026), (.028, .019), (.058, .017), (.064, .024), (.082, .024), (.088, .016), (.088, 0)]
def tuval(w, h, c): a = np.empty((h, w, 3), np.float32); a[:] = rgb(c); return a
def bl(a, *k, **q):          # dikdortgen tuvale blob
    h, w = a.shape[:2]; n = max(h, w); b = np.pad(a, ((0, n - h), (0, n - w), (0, 0))); blob(b, *k, **q); a[:] = b[:h, :w]
def kut(a, x0, y0, x1, y1, c): a[int(y0):int(y1), int(x0):int(x1)] = rgb(c)
def duvar_mat(name, art, olc=1.6, rough=.85, bump_=.15):
    m = Mat(name); t = m.n("ShaderNodeTexImage", image=np_image(name, art), projection='BOX', projection_blend=.05); mp = m.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (olc,) * 3; ps = m.n("ShaderNodeNewGeometry").outputs["Position"]; m.l(ps, mp.inputs[0]); m.l(mp.outputs[0], t.inputs[0]); m.set(m.mix(.45, t.outputs[0], m.ramp(m.noise(2, 6, .6, ps), [(.3, .72), (.7, 1.06)]), 'MULTIPLY'), rough, m.bump(t.outputs[0], bump_, .002)); return m.m
def resim(name, art, w, h, c, kal=.004, rough=.6, rot_=None, bump_=.04):
    o = bx(name, c, (w, kal, h), art if hasattr(art, "node_tree") else None or bpy.data.materials.new("x"), 0, rot_=rot_); o.data.materials.clear(); planar_uv(o, lambda p: p.x / w + .5, lambda p: p.z / h + .5); o.data.materials.append(image_mat(name + str(len(bpy.data.images)), art, bump_=bump_, rough=rough)); return o
def yatay(name, art, w, d, c, kal=.012, rough=.95, bump_=.4): o = bx(name, c, (w, d, kal), bpy.data.materials.new("x"), .003); o.data.materials.clear(); planar_uv(o, lambda p: p.x / w + .5, lambda p: p.y / d + .5); o.data.materials.append(image_mat(name + str(len(bpy.data.images)), art, bump_=bump_, rough=rough)); return o
def daire_yol(c, R0, n=40, ax='Z', kx=1, ky=1): return [(c[0] + R0 * kx * COS(t), c[1] + R0 * ky * SIN(t), c[2]) if ax == 'Z' else (c[0] + R0 * kx * COS(t), c[1], c[2] + R0 * ky * SIN(t)) for t in np.linspace(0, 2 * PI, n + 1)]
def cerceve(x, z, w_, h_, art, mat, y=YB, pr=((0, .004), (.004, .016), (.016, .020), (.024, .014), (.028, 0))): return [profile_frame("cer", list(pr), w_, h_, y, mat, x, z, True), resim("res", art, w_, h_, (x, y - .003, z + h_ / 2))]
def ceket(nm, x, z, h, w_, mat, sd, y=YB):
    n, mm = 30, 22; vs = []
    for j in range(mm):
        f = j / (mm - 1); ww = w_ * (.34 + .66 * min(1, f * 3.2) ** .6 + .10 * f)
        for i in range(n): a = i / n * 2 * PI; r = 1 + .13 * f ** .7 * SIN(a * 6 + sd + 2 * f) + .05 * SIN(a * 11 + sd); vs.append((x + ww / 2 * r * COS(a), y - .115 + .075 * (.4 + .6 * min(1, f * 4)) * r * SIN(a), z - f * h + .012 * SIN(a * 3 + sd) * (f > .97)))
    fs = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(mm - 1) for i in range(n)] + [tuple(range(n)), tuple(range((mm - 1) * n, mm * n))[::-1]]; o = make_obj(nm, np.array(vs), fs); o.data.materials.append(mat); return o
def perde(x0, x1, y, z0, z1, mat, gen=.035, sik=.75): n, m_ = 90, 6; vs = [(x0 + i / (n - 1) * (x1 - x0), y + gen * SIN(i * sik) + gen * .35 * SIN(i * 1.9), z0 + j / (m_ - 1) * (z1 - z0)) for j in range(m_) for i in range(n)]; o = make_obj("perde", np.array(vs), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m_ - 1) for i in range(n - 1)]); o.data.materials.append(mat); return o
def yastik(c, s, mat, rot_=(0, 0, 0)):
    n = 14; vs = []; fs = []
    for sg in (1, -1):
        b = len(vs)
        for j in range(n):
            for i in range(n): u, v = i / (n - 1) * 2 - 1, j / (n - 1) * 2 - 1; k = (1 - u ** 4) * (1 - v ** 4); vs.append((u * s[0] / 2 * (1 - .06 * v * v), v * s[1] / 2 * (1 - .06 * u * u), sg * s[2] / 2 * k ** .5))
        for j in range(n - 1):
            for i in range(n - 1): q = (b + j * n + i, b + j * n + i + 1, b + (j + 1) * n + i + 1, b + (j + 1) * n + i); fs.append(q if sg > 0 else q[::-1])
    o = make_obj("yastik", np.array(vs), fs); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); o.rotation_euler = [math.radians(a) for a in rot_]; o.location = c; o.data.materials.append(mat); return o
def cicek(c, r, mat, orta, n=6, yon='Y'):
    o = []; 
    for i in range(n): a = i / n * 2 * PI; p = lathe("yp", [(0, .004), (r * .32, .004), (r * .46, .001), (r * .46, -.002)], (c[0] + r * .52 * COS(a), c[1], c[2] + r * .52 * SIN(a)), mat, 10, 'Y'); o.append(p)
    return o + [lathe("yo", [(0, .010), (r * .22, .008), (r * .30, 0)], c, orta, 10, 'Y')]
def saksi(c, r, h, mat): return lathe("saksi", [(0, .006), (r * .62, 0), (r * .66, .004), (r * .88, h * .78), (r, h * .80), (r * 1.02, h), (r * .90, h * 1.01), (r * .84, h * .86), (0, h * .82)], c, mat, 28)

# ------------------------------------------------------------------ ortak govde
def taban(M, o):
    G = dict(sahanlik=[], hol=[], kapi=[]); A = G["sahanlik"].append; I = G["hol"].append; X0, ZC, HF = 1.75, 2.78, 1.32; dw = W2 + .015
    wall = lambda nm, x0, x1, z0, z1, mat, y=0, t=WALL_T: bx(nm, ((x0 + x1) / 2, y + t / 2, (z0 + z1) / 2), (x1 - x0, t, z1 - z0), mat, 0)
    for s in (-1, 1):
        a, b = sorted((s * dw, s * X0)); A(wall("d_alt", a, b, 0, HF, o["alt"], -.006)); A(bx("serit", ((a + b) / 2 + s * .045, -.009, HF), (b - a - .09, .006, o.get("serit_h", .022)), o["serit"], .002)); A(bx("supurgelik", ((a + b) / 2 + s * .048, -.016, .055), (b - a - .09, .026, .11), M["karo2"], .005))
    A(ust_duvar(X0, dw, HF, DOOR_H + .015, ZC, WALL_T, o["ust"])); A(bx("zemin", (0, -1.9, -.02), (3.5, 3.84, .04), o["zemin"], 0)); A(bx("tavan", (0, -1.9, ZC + .02), (3.5, 3.84, .04), o["tavan"], 0)); A(bx("esik", (0, .045, .006), (2 * dw, .19, .024), M["karo2"], .005))
    P, PX = o["kasa"], o.get("kasaX", o["kasa"]); A(profile_frame("pervaz", o.get("prof", PROF), 2 * W2, DOOR_H, 0, P))
    for s in (-1, 1): A(bx("kasa", (s * (W2 + .008), .06, DOOR_H / 2), (.016, .14, DOOR_H), P, .002)); A(bx("citak", (s * (W2 - .006), .118, DOOR_H / 2), (.022, .018, DOOR_H), P, .002))
    A(bx("kasa_u", (0, .06, DOOR_H + .008), (2 * W2 + .03, .14, .016), PX, .002))
    if o.get("tac", True): A(bx("tac", (0, -.022, DOOR_H + .112), (1.24, .052, .034), PX, .008))
    # zil, otomat, lamba (kodda sabit yerde)
    A(bx("zil", (-.735, -.014, 1.42), (.070, .018, .105), M["beyaz"], .007, 3)); A(lathe("zil_d", [(.0, .010), (.012, .009), (.017, .004), (.018, 0)], (-.735, -.022, 1.440), M["kirmizi"], 20, 'Y')); A(bx("isimlik", (-.735, -.0255, 1.395), (.054, .003, .020), M["kagit"], .001)); A(text("isim", o["isim"], (-.735, -.0274, 1.395), o.get("isim_b", .0135), M["siyah"], .0003, "Bradley Hand Bold.ttf")); A(bx("otomat", (-.735, -.013, 1.22), (.082, .016, .082), M["beyaz"], .007, 3)); A(lathe("otomat_d", [(0, .010), (.017, .009), (.021, .004), (.022, 0)], (-.735, -.020, 1.22), M["neon"], 22, 'Y'))
    if not o.get("lamba"): A(lathe("lamba_t", [(.0, 0), (.125, 0), (.128, -.012), (.120, -.030), (.0, -.030)], (-.25, -1.05, ZC), M["pirinc"], 28)); A(lathe("lamba_c", [(.112, -.028), (.128, -.060), (.120, -.098), (.085, -.128), (.040, -.142), (0, -.146)], (-.25, -1.05, ZC), M["lamba"], 28))
    # korkuluk
    if o.get("korkuluk", True):
        rx = lambda k: -1.45 + k * .12
        for k in range(8): A(bx("dikme", (rx(k), -1.15, .47), (.016, .016, .90), M["demir"], .002))
        for k in range(7): x = rx(k) + .06; sp = [(x + .036 * COS(t) * (1 - t / 14), -1.15, .56 + .075 * SIN(t) * (1 - t / 14)) for t in np.linspace(0, 9.4, 26)]; A(pipe("kivrim", sp, .0048, M["demir"], 6)); A(pipe("kivrim2", [(p[0], p[1], .80 - p[2] * .72) for p in sp], .0048, M["demir"], 6))
        A(bx("alt_lama", (-1.03, -1.15, .10), (.86, .014, .022), M["demir"], .002)); A(bx("ust_lama", (-1.03, -1.15, .905), (.86, .014, .022), M["demir"], .002)); A(bx("kupeste", (-1.05, -1.15, .945), (.98, .062, .050), M["cevizX"], .020, 4)); A(lathe("baba", [(.030, 0), (.034, .02), (.024, .05), (.024, .84), (.034, .88), (.036, .93), (.030, .955), (.022, .965), (.034, .985), (.042, 1.02), (.034, 1.055), (0, 1.068)], (-.585, -1.15, 0), M["ceviz"], 20))
    # hol kabugu
    wp = o["wp"]; I(bx("i_zemin", (-.2, 2.45, -.02), (3.0, 4.70, .04), o["parke"], 0)); I(bx("i_tavan", (-.2, 2.45, IZ + .02), (3.0, 4.70, .04), o.get("i_tavan", M["tavan"]), 0)); I(wall("i_on_l", -1.2, -W2 - .016, 0, IZ, wp, WALL_T, .01)); I(wall("i_on_r", W2 + .016, 1.0, 0, IZ, wp, WALL_T, .01)); I(wall("i_on_u", -1.2, 1.0, DOOR_H + .016, IZ, wp, WALL_T, .01)); I(bx("i_sol", (-1.21, 1.24, IZ / 2), (.02, 2.24, IZ), wp, 0)); I(bx("i_sag", (1.01, 1.24, IZ / 2), (.02, 2.24, IZ), wp, 0))
    I(wall("ib_l", -1.2, OX0, 0, IZ, wp, YB, .1)); I(wall("ib_r", OX1, 1.0, 0, IZ, wp, YB, .1)); I(wall("ib_u", OX0, OX1, OH, IZ, wp, YB, .1)); ip = o.get("i_pervaz", P)
    if o.get("i_kapi", True): I(profile_frame("ib_p", PROF, OX1 - OX0, OH, YB, ip, (OX0 + OX1) / 2)); 
    I(bx("ib_s", ((OX1 + 1.0) / 2 + .045, YB - .012, .06), (1.0 - OX1 - .09, .022, .12), ip, .004)); I(bx("i_ss", (-1.19, 1.24, .06), (.022, 2.2, .12), ip, .004)); I(bx("s_ark", (-.3, 4.80, IZ / 2), (3.0, .02, IZ), o.get("salon", M["krem"]), 0)); return G, A, I, G["kapi"].append
def tesisat(M, A, boru, yazi="DOĞALGAZ"):
    A(pipe("boru", [(.86, -.045, 2.78), (.86, -.045, 1.98), (.86, -.045, 1.95), (.86, -.045, 1.90)], .0135, boru)); A(pipe("boru2", [(.86, -.045, 2.50), (.80, -.045, 2.50), (.30, -.045, 2.50), (-1.7, -.045, 2.50)], .0135, boru))
    for p in [(.86, 2.50), (.86, 2.66), (.30, 2.50), (-.45, 2.50)]: A(lathe("mans", [(.018, -.016), (.020, -.012), (.020, .012), (.018, .016)], (p[0], -.045, p[1]), boru, 14, 'X' if p[0] != .86 or p[1] == 2.5 else 'Z', True))
    for x in (.05, -.75): A(bx("kelepce", (x, -.024, 2.50), (.016, .046, .034), M["gri"], .003))
    A(bx("sayac", (.86, -.085, 1.76), (.21, .15, .27), M["gri"], .022, 4)); A(bx("sayac_c", (.86, -.163, 1.80), (.15, .012, .09), M["beyaz"], .005)); A(bx("sayac_r", (.86, -.171, 1.80), (.10, .006, .028), M["siyah"], .002)); A(text("rakam", "0 8 1 4 2", (.86, -.1755, 1.80), .021, M["beyaz"], .0004, "Courier New Bold.ttf")); A(text("sk", yazi, (.86, -.1615, 1.70), .017, M["kirmizi"], .0004, "Arial Bold.ttf")); A(lathe("vana", [(.017, -.02), (.022, 0), (.017, .02)], (.86, -.045, 1.955), M["pirinc"], 14, 'Z', True)); A(bx("vana_kol", (.895, -.075, 1.955), (.075, .012, .016), M["kirmizi"], .004))
def ilan(M, A, satir, x=-.93, z=1.72, eg=2.2, zem=None, w=.20, h=.27):
    A(bx("ilan", (x, -.003, z), (w, .003, h), zem or M["kagit"], 0, rot_=(0, eg, 0)))
    for t, s, dz, r in satir: A(text("ilan_y", t, (x + dz * math.sin(math.radians(eg)), -.0052, z + dz), s, r, .0003, "Arial Bold.ttf", (90, eg, 0)))
    for q in (-1, 1): A(bx("bant", (x + q * w * .42, -.0065, z + h * .47), (.05, .001, .016), M["mese"], 0, rot_=(0, -q * 28, 0)))
def paspas(M, A, yazi, c1, c2, boy=.088, font="Arial Black.ttf"): a, b = flat("ps1" + yazi, col(c1), .98, .9, 160), flat("ps2" + yazi, col(c2), .98, .9, 160); A(bx("paspas", (0, -.36, .009), (.78, .46, .018), a, .006)); A(bx("paspas_k1", (0, -.36, .0115), (.70, .38, .018), b, .004)); A(bx("paspas_k2", (0, -.36, .013), (.675, .355, .018), a, .004)); A(text("hg", yazi, (0, -.36, .0235), boy, b, .002, font, (0, 0, 0)))
def kapi_govde(D, m, mx, th=DTH): D(bx("kanat", (0, DY, DOOR_H / 2), (KW, th - .014, DOOR_H - .012), m, .002))
def kapi_pano(D, m, mx, cita, gob, zs=((.194, .855), (1.005, DOOR_H - .154)), xs=(-.19, .19), pw=.345):
    kapi_govde(D, m, mx)
    for s in (-1, 1): D(bx("seren", (s * (KW / 2 - .060), DY, DOOR_H / 2), (.120, DTH, DOOR_H - .012), m, .004))
    for z, h in ((.10, .188), (.93, .150), (DOOR_H - .080, .148)): D(bx("kayit", (0, DY, z), (KW - .24, DTH, h), mx, .004))
    pn = [(.0, 0), (.004, .010), (.014, .013), (.022, .006), (.034, .004)]
    for z0, z1 in zs:
        for s in (1, -1):
            for x in xs:
                f = profile_frame("cita", [(-a, b) for a, b in pn], pw, z1 - z0, 0, cita, x, z0, True); f.location = (0, DY - s * (DTH / 2 - .0085), 0)
                if s < 0: f.rotation_euler = (0, 0, PI); apply_mod(f, 'TRIANGULATE')
                D(f); D(bx("gobek", (x, DY - s * (DTH / 2 - .006), (z0 + z1) / 2), (pw - .09, .010, z1 - z0 - .090), gob, .0045, 3))
        if len(xs) > 1: D(bx("orta", (0, DY, (z0 + z1) / 2), (.034, DTH, z1 - z0), m, .003))
def kapi_kolu(M, D, mt, no=None, no_z=1.66, no_b=.066, plaka=None, goz=1.50):
    D(bx("rozet", (-.415, FY - .003, 1.02), (.044, .008, .215), mt, .004, 3)); D(pipe("kol", [(-.415, FY - .004, 1.055), (-.415, FY - .050, 1.055), (-.395, FY - .058, 1.055), (-.300, FY - .054, 1.049)], .0095, mt, 12, 14)); D(lathe("anahtar", [(0, .004), (.008, .004), (.010, 0)], (-.415, FY - .006, .965), M["siyah"], 14, 'Y')); D(lathe("kilit2", [(0, .012), (.018, .012), (.024, .006), (.025, 0)], (-.415, FY, 1.26), mt, 24, 'Y'))
    if goz: D(lathe("goz", [(.0, .004), (.007, .004), (.009, .010), (.014, .010), (.016, 0)], (0, FY, goz), mt, 20, 'Y'))
    if no: D(lathe("no_p", [(0, .006), (.040, .006), (.046, .003), (.047, 0)], (0, FY, no_z), plaka or mt, 32, 'Y')); D(text("no", no, (0, FY - .0075, no_z), no_b, M["siyah"], .0015, "Georgia Bold.ttf"))
    D(bx("ic_rozet", (-.415, RY + .003, 1.02), (.044, .008, .215), mt, .004, 3)); D(pipe("ic_kol", [(-.415, RY + .004, 1.055), (-.415, RY + .050, 1.055), (-.395, RY + .056, 1.055), (-.300, RY + .054, 1.049)], .0095, mt, 12, 14)); D(bx("zincir_y", (-.40, RY + .005, 1.36), (.12, .010, .026), mt, .003))

# ------------------------------------------------------------------ 3 NUMARA: NECLA
def damask(c1, c2, c3, n=512):
    a = tuval(n, n, c1); Y, X = np.mgrid[0:n, 0:n]
    for cx, cy in ((n / 4, n / 4), (3 * n / 4, 3 * n / 4)):
        for s in (-1, 1): leaf(a, cx + s * 4, cy + 30, 92, PI / 2 + s * .75, rgb(c2)); leaf(a, cx + s * 4, cy - 12, 84, -PI / 2 + s * .70, rgb(c2)); leaf(a, cx, cy, 58, PI / 2 + s * .28, rgb(c2)); leaf(a, cx, cy - 16, 54, -PI / 2 + s * .25, rgb(c2))
        blob(a, cx, cy + 6, 15, 20, 0, rgb(c3)); blob(a, cx, cy - 58, 7, 9, 0, rgb(c3)); blob(a, cx, cy + 74, 8, 10, 0, rgb(c3))
    return a
def leopar_art(n=512): import desen; a = desen.leopar(); return a[:n, :n]
def portre(w=320, h=400):
    a = tuval(w, h, "C9A0A8"); Y = np.linspace(0, 1, h)[:, None, None]; a *= 1.15 - .4 * Y; T = rgb
    bl(a, 160, 395, 150, 110, 0, T("C98F3E"), wob=.05); bl(a, 160, 310, 92, 34, 0, T("E88AA8"), wob=.12); bl(a, 160, 130, 104, 112, 0, T("E9C66E"), wob=.05); bl(a, 72, 220, 34, 30, 0, T("E9C66E")); bl(a, 248, 220, 34, 30, 0, T("E9C66E")); bl(a, 160, 272, 26, 40, 0, T("DDA583")); bl(a, 160, 196, 66, 72, 0, T("E6B08E"))
    for s in (-1, 1): bl(a, 160 + s * 28, 186, 24, 20, 0, T("7A1F38")); bl(a, 160 + s * 28, 186, 18, 15, 0, T("F4EFE4")); bl(a, 160 + s * 28 + 3, 187, 7, 9, 0, T("2F5A4A")); bl(a, 160 + s * 28, 175, 18, 7, 0, T("6F8FB0")); bl(a, 160 + s * 40, 220, 15, 12, 0, T("D8566A"))
    bl(a, 160, 240, 22, 9, 0, T("B5223A")); bl(a, 160, 212, 8, 10, 0, T("D9967A")); bl(a, 108, 106, 60, 34, -.6, T("F3DA92"), wob=.1); return a
def necla(M):
    gul = paint("gul_duvar", col("C08487"), .28, tuple(col("E0CDB8")), .10, .45); altin = metal("altin_", col("D8A648"), .2, .2); krm = paint("krem_kapi", col("EFE2C6"), .22, None, .05, .12); krmx = krm; pud = flat("pudra", col("E3A6A8"), .35, .15); lc = flat("lake", col("F2EADB"), .2, .08); pem = flat("pembe", col("D9688A"), .5, .2); wp = duvar_mat("damask", damask("6E2438", "8E3A4C", "D8A648"), 2.5, .7)
    G, A, I, D = taban(M, dict(alt=gul, serit=altin, ust=M["krem"], zemin=M["karo"], tavan=M["tavan"], kasa=krm, isim="N. GÜL", wp=wp, parke=wood("parke_a", tuple(col("9A6A3E")), tuple(col("CFA068")), 'Y', .22), salon=flat("salon_p", col("D9A9A6"), .8)))
    tesisat(M, A, M["krem"]); paspas(M, A, "MERHABA TATLIM", "C24E70", "F4DDC8", .062, "Georgia Bold Italic.ttf")
    [A(o) for o in cerceve(-.985, 1.60, .26, .33, portre(), altin, 0, ((0, .004), (.004, .020), (.020, .030), (.034, .020), (.046, .024), (.052, 0)))]; [A(o) for o in cicek((-.985, -.030, 1.985), .035, pem, altin)]
    # konsol
    cx = .815; mr = terrazzo("mermer", col("EDE4DA"), [col("D8C2BC"), col("F6F0EA"), col("BFA7A2")], False); A(bx("ks", (cx, -.170, .785), (.46, .31, .030), mr, .010, 3)); A(bx("ks_k", (cx, -.175, .715), (.40, .26, .11), lc, .008)); A(bx("ks_c", (cx, -.308, .715), (.34, .008, .075), lc, .004)); A(lathe("ks_t", [(0, .022), (.010, .020), (.013, .012), (.007, .005), (.009, 0)], (cx, -.312, .715), altin, 14, 'Y'))
    for s in (-1, 1): A(pipe("ks_kz", [(cx + s * .165, -.310, .752), (cx + s * .165, -.313, .678)], .0035, altin, 6))
    for x in (-1, 1):
        for y in (-.285, -.075): A(pipe("bacak", [(cx + x * .175, y, .67), (cx + x * .200, y, .50), (cx + x * .150, y, .22), (cx + x * .185, y, .02)], .020, lc, 12, 18, np.linspace(1.35, .60, 19))); A(lathe("bck", [(0, 0), (.018, 0), (.022, .012), (.014, .03), (0, .03)], (cx + x * .185, y, 0), altin, 12))
    A(bx("raf", (cx, -.18, .20), (.34, .23, .018), lc, .005)); [A(bx("dergi", (cx - .04 + .008 * SIN(i * 3), -.18, .219 + i * .017), (.20, .15, .015), (pem, M["acikmavi"], lc, M["sari"], pem)[i], .002, rot_=(0, 0, 5 * SIN(i * 2.2)))) for i in range(5)]
    A(lathe("vazo", [(0, 0), (.035, 0), (.058, .04), (.062, .08), (.040, .14), (.030, .17), (.040, .20), (.034, .20), (.024, .17), (0, .16)], (cx + .03, -.165, .800), pud, 28)); [A(pipe("vz", daire_yol((cx + .03, -.165, .800 + z), r, 24), .0028, altin, 6)) for z, r in ((.142, .040), (.20, .038), (.012, .040))]
    RS = np.random.RandomState(2); gl = [flat("gul%d" % i, col(c), .6, .4, 60) for i, c in enumerate(("E0708F", "F3C3C9", "B8324E"))]
    for i in range(11):
        a = i * 2.4; r = .035 + .010 * i; tp = np.array((cx + .03 + r * COS(a), -.165 + r * SIN(a) * .8, 1.115 + .10 * math.sqrt(max(0, 1 - i / 13)) + .02 * RS.rand())); A(pipe("sap", [(cx + .03, -.165, .97), tuple((np.array((cx + .03, -.165, .97)) + tp) / 2 + (0, 0, .02)), tuple(tp)], .0032, M["yaprak"], 6, 8)); r0 = .032
        for q in range(4): A(lathe("gul", [(r0 * (.25 + .22 * q), -.004 * q + .010), (r0 * (.36 + .24 * q), .016 - .006 * q), (r0 * (.32 + .24 * q), .030 - .010 * q)], tuple(tp + (0, 0, -.004)), gl[i % 3], 12))
        A(lathe("gul_a", [(0, -.012), (r0 * .8, 0), (r0 * .95, .010), (r0 * .5, .018), (0, .020)], tuple(tp), gl[i % 3], 12))
    for i in range(9): a = i * .7 + .3; s_ = np.array((cx + .03 + .075 * COS(a), -.165 + .06 * SIN(a), 1.03 + .02 * SIN(i * 2))); sd = np.array((COS(a), SIN(a) * .8, .25)); yn = np.array((-SIN(a), COS(a), 0)); lf = make_obj("yp", np.array([s_, s_ + sd * .035 + yn * .018, s_ + sd * .08 - (0, 0, .015), s_ + sd * .035 - yn * .018]), [(0, 1, 2, 3)], False); lf.data.materials.append(M["yaprak"]); apply_mod(lf, 'SOLIDIFY', thickness=.002); A(lf)
    # kapi
    kapi_pano(D, krm, krm, altin, pud); kapi_kolu(M, D, altin, "3", 1.86, .056, None, 1.755)
    ce = (0, FY - .035, 1.46); D(pipe("celenk", daire_yol((0, FY - .022, 1.46), .150, 36, 'Y'), .024, M["yaprak"], 10))
    for i in range(46): a = i * 2.399; r = .150 + .030 * SIN(i * 1.7); q = np.array((r * COS(a), ce[1] - .004 * (i % 3), 1.46 + r * SIN(a))); d = np.array((COS(a + SIN(i) * .9), -.25, SIN(a + SIN(i) * .9))); yn = np.array((-d[2], 0, d[0])); lf = make_obj("yp", np.array([q, q + d * .022 + yn * .013, q + d * .052, q + d * .022 - yn * .013]), [(0, 1, 2, 3)], False); lf.data.materials.append(M["yaprak" if i % 3 else "yaprak2"]); apply_mod(lf, 'SOLIDIFY', thickness=.0018); D(lf)
    for i in range(9): a = i * .698 + .2; [D(o) for o in cicek((.150 * COS(a), FY - .050, 1.46 + .150 * SIN(a)), .036 if i % 2 else .028, gl[i % 3], altin)]
    for s in (-1, 1): D(yastik((s * .045, FY - .050, 1.300), (.090, .056, .030), pem, (90, s * 20, 0))); D(pipe("krd", [(s * .008, FY - .050, 1.30), (s * .035, FY - .052, 1.24), (s * .055, FY - .048, 1.17)], .011, pem, 8, 8, [1, 1.1, 1.2, 1.3, 1.3, 1.2, 1.2, 1.1, 1]))
    # hol: makyaj masasi (sol duvar) + ampullu ayna
    I(bx("mm", (-1.05, 1.15, .70), (.30, .74, .035), lc, .010)); I(bx("mm_c", (-1.05, 1.15, .62), (.27, .68, .12), lc, .006)); [I(pipe("mm_a", [(-1.05 + a * .11, 1.15 + b * .31, .57), (-1.05 + a * .12, 1.15 + b * .32, .30), (-1.05 + a * .10, 1.15 + b * .30, 0)], .016, altin, 10, 10, np.linspace(1.1, .6, 11))) for a in (-1, 1) for b in (-1, 1)]
    I(bx("ay", (-1.185, 1.15, 1.18), (.020, .62, .78), altin, .010, 3)); I(bx("ay2", (-1.172, 1.15, 1.18), (.010, .54, .70), M["ayna"], .004)); I(lathe("fircal", [(0, 0), (.028, 0), (.032, .09), (.028, .09), (0, .01)], (-1.02, .93, .718), pud, 16)); [I(pipe("frc", [(-1.02, .93, .74), (-1.02 + .03 * COS(i), .93 + .03 * SIN(i), .88)], .004, (altin, pem, lc)[i % 3], 6)) for i in range(5)]; [I(lathe("prf", [(0, 0), (.022, 0), (.026, .03), (.018, .06), (.008, .065), (.008, .075), (.013, .078), (.013, .10), (0, .104)], (-1.02 + .03 * (i % 2), 1.05 + i * .075, .718), (pem, altin, M["acikmavi"])[i], 14)) for i in range(3)]
    # mantolar: kurk + leopar
    px = .28; I(bx("pm", (px, YB - .02, 1.66), (.56, .036, .13), lc, .010)); [I(pipe("kanca", [(px + x, YB - .035, 1.68), (px + x, YB - .085, 1.665), (px + x, YB - .105, 1.695)], .006, altin, 8, 8)) for x in (-.18, 0, .18)]
    lp = duvar_mat("leo_k", leopar_art(), 3.4, .7); kr = flat("kurk", col("E7A9B8"), .98, 1.0, 55); I(ceket("m1", px - .18, 1.70, .98, .26, kr, 1)); I(ceket("m2", px + .01, 1.70, .74, .23, lp, 3)); I(ceket("m3", px + .19, 1.70, .90, .24, M["siyah"], 6)); I(lathe("spk", [(0, .075), (.055, .070), (.075, .02), (.080, 0), (.165, -.008), (.170, -.012), (.0, -.004)], (px + .0, YB - .13, 1.775), pem, 30)); I(pipe("spk_k", daire_yol((px, YB - .13, 1.785), .080, 24), .009, M["siyah"], 6))
    [I(o) for o in cerceve(.06, 1.96, .20, .25, portre()[::-1, ::-1][::-1], altin)]; [I(o) for o in cerceve(.40, 1.98, .24, .22, MK.landscape_art(), altin)]
    # beyaz tuylu hali
    hl = flat("post", col("F1E6DA"), .98, 1.0, 46); n = 90; vs = [(0, 0, .034)]; 
    for j in range(1, 7):
        for i in range(n): a = i / n * 2 * PI; r = j / 6 * (.52 + .035 * SIN(a * 9 + 1) + .02 * SIN(a * 23)); vs.append((r * COS(a) * .95, r * SIN(a) * 1.35, .034 * (1 - (j / 6) ** 4) + .007 * SIN(a * 31 + j * 2.1) * (j < 6) + .004))
    fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(5) for i in range(n)]; h = make_obj("post", np.array(vs), fs); h.location = (-.22, 1.20, 0); h.data.materials.append(hl); I(h)
    # salon: pembe kanepe, abajur, perde, boncuk perde
    kd = flat("kadife", col("C24E70"), .55, .5, 90); y = 4.1; I(bx("kn", (-.52, y, .24), (1.30, .62, .26), kd, .07, 5)); I(bx("kn_s", (-.52, y + .26, .60), (1.36, .20, .70), kd, .09, 6)); [I(bx("kn_k", (-.52 + s * .66, y - .02, .36), (.18, .62, .42), kd, .08, 5)) for s in (-1, 1)]; [I(yastik((-.80 + i * .34, y - .02, .52), (.36, .36, .15), (lp, altin, kr)[i], (72, 0, 12 - i * 12))) for i in range(3)]; [I(lathe("dgm", [(0, .012), (.014, .008), (.018, 0)], (-.98 + i * .23, y + .155, .74), altin, 10, 'Y')) for i in range(5)]
    I(pipe("abj", [(-1.02, 3.0, 0), (-1.02, 3.0, 1.30)], .012, altin, 10)); I(lathe("abj_s", [(.10, 1.52), (.19, 1.26), (.185, 1.26), (.095, 1.52)], (-1.02, 3.0, 0), pem, 26)); I(perde(-1.7, 1.1, 4.70, .05, 2.4, flat("perde", col("B8788A"), .7, .4, 90))); I(bx("sehpa", (-.42, 3.35, .30), (.46, .32, .030), M["ayna"], .008)); [I(pipe("sh", [(-.42 + a * .19, 3.35 + b * .12, .29), (-.42 + a * .19, 3.35 + b * .12, 0)], .010, altin, 8)) for a in (-1, 1) for b in (-1, 1)]
    for i in range(13):
        x = OX0 + .03 + i * .0585; L = .95 + .30 * abs(i - 6) / 6 * 1.6
        for k in range(int(L / .055)): I(lathe("bnc", [(0, .017), (.011, .010), (.013, 0), (.011, -.010), (0, -.017)], (x + .004 * SIN(k * .6 + i), YB + .05, OH - .02 - k * .055), (pem, altin, pud)[(i + k) % 3], 8))
    I(pipe("av_z", [(-.25, 1.30, IZ), (-.25, 1.30, IZ - .16)], .006, altin, 8)); I(lathe("av_g", [(0, -.14), (.03, -.15), (.045, -.18), (.02, -.21), (.03, -.24), (0, -.27)], (-.25, 1.30, IZ), altin, 18))
    for i in range(6): a = i * PI / 3; I(pipe("av_k", [(-.25, 1.30, IZ - .19), (-.25 + .09 * COS(a), 1.30 + .09 * SIN(a), IZ - .235), (-.25 + .17 * COS(a), 1.30 + .17 * SIN(a), IZ - .19)], .006, altin, 8, 12)); [I(lathe("krs", [(0, .014), (.008, 0), (0, -.016)], (-.25 + .17 * COS(a + q * .26), 1.30 + .17 * SIN(a + q * .26), IZ - .235 - .02 * q), M["ayna"], 6)) for q in range(3)]
    E = dict(avize=[lathe("avize", [(0, .055), (.010, .040), (.016, .020), (.010, 0), (0, 0)], (-.25 + .17 * COS(i * PI / 3), 1.30 + .17 * SIN(i * PI / 3), IZ - .185), M["lamba"], 12) for i in range(6)], tv_e=[lathe("tv_e", [(0, .026), (.014, .020), (.019, .008), (.014, 0), (0, 0)], (-1.160, 1.15 + yy, zz), M["lamba"], 12) for yy, zz in [(s * .295, 1.18 + k * .155) for s in (-1, 1) for k in (-2, -1, 0, 1, 2)] + [(k * .15, 1.555) for k in (-1, 0, 1)]])
    for o in E["tv_e"]: o.rotation_euler = (0, PI / 2, 0)
    L = lambda: dict(ev=[nokta((-.25, 1.30, 2.12), 20, .16), area((.1, 3.3, 2.4), (-.4, 3.8, 0), .8, 24), nokta((-1.02, 3.0, 1.36), 5, .1)], tv=[area((-1.05, 1.15, 1.20), (.2, .6, 1.0), .55, 13)]); return G, E, L
def nokta(c, e, r): p = bpy.data.lights.new("p", 'POINT'); p.energy = e; p.shadow_soft_size = r; o = bpy.data.objects.new("p", p); o.location = c; bpy.context.scene.collection.objects.link(o); return o

# ------------------------------------------------------------------ 7 NUMARA: ALBAY
def cizgili(c1, c2, c3, n=512):
    a = tuval(n, n, c1); X = np.arange(n); a[:, X % 64 < 30] = rgb(c2); a[:, X % 64 < 2] = rgb(c3); a[:, np.abs(X % 64 - 30) < 1.2] = rgb(c3); return a
def harita(w=512, h=360):
    a = tuval(w, h, "BFD0C6"); Y, X = np.mgrid[0:h, 0:w]; f = np.full((h, w), -.6)
    for x, y, rx, ry in ((130, 180, 92, 74), (240, 165, 110, 80), (350, 175, 98, 84), (425, 200, 60, 56), (200, 235, 90, 40), (90, 160, 40, 52)): f = np.maximum(f, 1 - ((X - x) / rx) ** 2 - ((Y - y) / ry) ** 2)
    f += .10 * np.sin(X * .11 + 2 * np.sin(Y * .07)) + .08 * np.sin(Y * .16 + X * .03); a[f > .0] = rgb("E4D3A2"); a[f > .35] = rgb("D3BC84"); a[f > .62] = rgb("B99D66"); a[np.abs(f) < .035] = rgb("6B5236")
    a[(X % 64 < 1) | (Y % 60 < 1)] *= .8
    for i, (x, y) in enumerate(((120, 160), (220, 210), (330, 150), (400, 210), (270, 170))): bl(a, x, y, 6, 6, 0, rgb("C23B3E")); 
    P = [(120, 160), (220, 210), (270, 170), (330, 150), (400, 210)]
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        for t in np.linspace(0, 1, 90): 
            if int(t * 12) % 2 == 0: kut(a, x0 + (x1 - x0) * t - 1, y0 + (y1 - y0) * t - 1, x0 + (x1 - x0) * t + 2, y0 + (y1 - y0) * t + 2, "C23B3E")
    return a
def sukru(M):
    hk = paint("haki", col("72805E"), .30, tuple(col("CFC3A4")), .10, .40); ks = paint("asker", col("44523C"), .42, tuple(col("9AA08A")), .10, .18); koyu = flat("lacivert", col("24303F"), .5); kum = flat("kum", col("C9B68C"), .7); wp = duvar_mat("cizgili", cizgili("B9BFB4", "A8B0A6", "7F8A80"), 1.6); pr = M["pirinc"]
    G, A, I, D = taban(M, dict(alt=hk, serit=koyu, serit_h=.030, ust=M["krem"], zemin=M["karo"], tavan=M["tavan"], kasa=M["pervaz"], kasaX=M["pervazX"], isim="ALB. ŞÜKRÜ", isim_b=.0098, wp=wp, parke=M["parke"], i_pervaz=M["pervaz"])); tesisat(M, A, M["sari"]); paspas(M, A, "AYAĞINI SİL!", "4A5A44", "E6DAB8", .078)
    ilan(M, A, [("NÖBET", .034, .105, koyu), ("ÇİZELGESİ", .024, .066, koyu), ("PZT  ŞÜKRÜ", .0165, .028, M["siyah"]), ("SAL  ŞÜKRÜ", .0165, .002, M["siyah"]), ("ÇAR  ŞÜKRÜ", .0165, -.024, M["siyah"]), ("PER  ŞÜKRÜ", .0165, -.050, M["siyah"]), ("CUM  RIZA (?)", .0165, -.076, M["kirmizi"])], eg=0)
    A(bx("tb", (0, -.010, DOOR_H + .27), (.56, .012, .13), koyu, .004)); A(text("tb", "SAAT 22:00'DEN SONRA", (0, -.017, DOOR_H + .300), .030, M["beyaz"], .0005, "Arial Black.ttf")); A(text("tb", "SES YASAK", (0, -.017, DOOR_H + .248), .050, M["beyaz"], .0005, "Arial Black.ttf")); [A(lathe("vd", [(0, .004), (.006, .003), (.006, 0)], (s * .262, -.016, DOOR_H + .27 + t * .048), pr, 8, 'Y')) for s in (-1, 1) for t in (-1, 1)]
    # sandiklar + hizali kaktusler
    cx = .815; sn = paint("sandik", col("5C6844"), .55, tuple(col("B9A070")), .1, .2)
    for i, z in enumerate((.19, .575)):
        h = .37; A(bx("sn", (cx, -.17, z), (.42, .29, h), sn, .006)); [A(bx("snk", (cx, -.318, z + s * (h / 2 - .035)), (.42, .012, .050), sn, .003)) for s in (-1, 1)]; [A(bx("snd", (cx + s * .19, -.318, z), (.042, .014, h - .02), sn, .003)) for s in (-1, 1)]; [A(bx("mnt", (cx + s * .10, -.324, z + h / 2 - .035), (.034, .012, .062), pr, .003)) for s in (-1, 1)]; A(text("sn", ("ÇORAP", "KONSERVE")[i], (cx, -.3175, z + .010), .052, kum, .0006, "Arial Black.ttf")); A(text("sn", ("40 ÇİFT", "SON ÇARE")[i], (cx, -.3175, z - .055), .024, kum, .0006, "Arial Bold.ttf")); A(pipe("ip", [(cx - .05, -.325, z - .085), (cx - .04, -.350, z - .105), (cx + .04, -.350, z - .105), (cx + .05, -.325, z - .085)], .006, kum, 7, 12))
    kk = flat("kaktus", col("5E8A56"), .6, .5, 60)
    for i, (x, h) in enumerate(((-.135, .10), (0, .10), (.135, .10))):
        c = (cx + x, -.17, .760); A(saksi(c, .054, .085, M["toprak"])); n, m_ = 40, 10; vs = [((.034 * math.sin(max(.08, j / (m_ - 1)) * PI * .93 + .12) ** .55 * (1 + .13 * COS(k / n * 2 * PI * 10))) * COS(k / n * 2 * PI) + c[0], (.034 * math.sin(max(.08, j / (m_ - 1)) * PI * .93 + .12) ** .55 * (1 + .13 * COS(k / n * 2 * PI * 10))) * SIN(k / n * 2 * PI) + c[1], c[2] + .068 + j / (m_ - 1) * h) for j in range(m_) for k in range(n)]
        o = make_obj("kaktus", np.array(vs), [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(m_ - 1) for k in range(n)] + [tuple(range((m_ - 1) * n, m_ * n))]); o.data.materials.append(kk); A(o); [A(o_) for o_ in (cicek((c[0], c[1] - .012, c[2] + .068 + h + .008), .022, M["kirmizi"], M["sari"]) if i == 1 else [])]
    # kapi: percinli celik, duzgun plaka
    kapi_govde(D, ks, ks, DTH + .006); [D(bx("ck", (0, DY, z), (KW - .186, DTH + .012, .085), ks, .004)) for z in (.10, .74, 1.24, DOOR_H - .09)]; [D(bx("ckd", (s * (KW / 2 - .050), DY, DOOR_H / 2), (.080, DTH + .012, DOOR_H - .03), ks, .004)) for s in (-1, 1)]
    for s in (-1, 1):
        for k in range(17): D(lathe("pr", [(0, .006), (.007, .005), (.010, 0)], (s * (KW / 2 - .050), FY - .006, .12 + k * .115), ks, 10, 'Y'))
    for z in (.10, .74, 1.24, DOOR_H - .09): [D(lathe("pr", [(0, .006), (.007, .005), (.010, 0)], (-.30 + k * .10, FY - .006, z), ks, 10, 'Y')) for k in range(7)]
    D(bx("pl", (0, FY - .002, 1.40), (.40, .010, .115), pr, .005, 3)); D(text("pl", "E. ALBAY", (0, FY - .0085, 1.425), .028, M["siyah"], .0005, "Georgia Bold.ttf")); D(text("pl", "ŞÜKRÜ DEMİR", (0, FY - .0085, 1.380), .041, M["siyah"], .0005, "Georgia Bold.ttf")); D(bx("em", (0, FY - .001, .99), (.34, .006, .20), M["beyaz"], .003)); [D(text("em", t, (0, FY - .0055, .99 + dz), b, r, .0004, "Arial Black.ttf")) for t, dz, b, r in (("ÜÇ KEZ VUR", .050, .040, M["kirmizi"]), ("ESAS DURUŞTA", .0, .028, M["siyah"]), ("BEKLE", -.050, .040, M["kirmizi"]))]
    kapi_kolu(M, D, pr, "7", 1.80, .066, None, 1.60)
    # hol: harita, kilic, saat, sapkalik, postallar, dolap
    [I(o) for o in cerceve(.42, 1.42, .74, .50, harita(), M["pervaz"])]; sl = metal("celik", col("C9CDD0"), .15, .15)
    I(pipe("klc", [(.10, YB - .035, 2.10), (.42, YB - .035, 2.055), (.74, YB - .035, 2.10)], .009, sl, 8, 24)); I(pipe("klc_s", [(.70, YB - .035, 2.093), (.84, YB - .035, 2.125)], .013, M["siyah"], 10)); I(lathe("klc_t", [(0, .012), (.026, .010), (.030, 0)], (.71, YB - .030, 2.095), pr, 16, 'Y')); I(pipe("ppk", [(.84, YB - .035, 2.125), (.86, YB - .04, 2.06), (.85, YB - .04, 2.00)], .007, M["kirmizi"], 7, 10))
    I(bx("pm", (.40, YB - .02, 1.20), (.78, .036, .10), M["pervazX"], .008)); [I(pipe("kanca", [(x, YB - .035, 1.21), (x, YB - .085, 1.20), (x, YB - .105, 1.23)], .006, pr, 8, 8)) for x in (.12, .30, .48, .66)]
    def kasket(x, c): I(lathe("ksk", [(0, .055), (.080, .050), (.112, .030), (.112, .020), (.085, .002), (.085, -.030), (0, -.030)], (x, YB - .125, 1.225), c, 30)); I(pipe("ksb", daire_yol((x, YB - .125, 1.205), .087, 26), .007, M["siyah"], 6)); I(lathe("ksr", [(0, .010), (.012, .008), (.015, 0)], (x, YB - .215, 1.222), pr, 14, 'Y')); I(bx("kss", (x, YB - .225, 1.190), (.13, .075, .008), M["siyah"], .003, 2, (18, 0, 0)))
    kasket(.12, hk); kasket(.48, koyu); I(ceket("m1", .30, 1.23, .86, .24, flat("haki_k", col("5E6848"), .95, .6, 120), 1)); I(ceket("m2", .66, 1.23, .80, .24, flat("lac_k", col("2A3548"), .95, .6, 120), 4))
    dg = lambda x: [bx("pst", (x, YB - .15, .11), (.085, .10, .20), M["siyah"], .024, 4), bx("pst2", (x, YB - .20, .045), (.088, .20, .085), M["siyah"], .030, 4), bx("pst3", (x, YB - .20, .012), (.092, .21, .024), M["pervaz"], .008)]
    [I(o) for x in (.16, .27, .42, .53, .68, .79) for o in dg(x)]
    I(bx("dlp", (-1.06, 1.15, .36), (.28, .72, .70), M["ceviz"], .008)); I(bx("dlp_u", (-1.06, 1.15, .725), (.31, .76, .028), M["ceviz"], .008)); [I(bx("dlp_k", (-.915, 1.15 + s * .175, .36), (.014, .32, .60), M["pervaz"], .006)) for s in (-1, 1)]; I(bx("tel", (-1.05, 1.02, .770), (.15, .18, .055), M["siyah"], .016, 4)); I(pipe("ahize", [(-1.05, .915, .815), (-1.05, .935, .843), (-1.05, 1.02, .849), (-1.05, 1.105, .843), (-1.05, 1.125, .815)], .016, M["siyah"], 12, 16, [1.5, 1.5, 1.3] + [.8] * 11 + [1.3, 1.5, 1.5])); [I(bx("ktp", (-1.06, 1.28 + i * .036, .84 - .01 * (i % 3)), (.15, .032, .20 - .02 * (i % 3)), (hk, koyu, M["kumas3"], kum)[i % 4], .003)) for i in range(6)]
    I(bx("saat", (-1.17, 1.15, 1.72), (.07, .26, .58), M["ceviz"], .012, 3)); o = lathe("sk", [(0, .004), (.092, .004), (.100, .010), (.106, 0)], (-1.133, 1.15, 1.84), M["beyaz"], 28); o.rotation_euler = (0, PI / 2, 0); I(o); [I(pipe("ak", [(-1.124, 1.15, 1.84), (-1.124, 1.15 + dy_, 1.84 + dz_)], .004, M["siyah"], 6)) for dy_, dz_ in ((.045, .045), (-.02, .08))]; I(pipe("srk", [(-1.128, 1.15, 1.70), (-1.128, 1.17, 1.56)], .003, pr, 6)); o = lathe("skt", [(0, .004), (.030, .003), (.032, 0)], (-1.128, 1.172, 1.545), pr, 20); o.rotation_euler = (0, PI / 2, 0); I(o)
    hl = tuval(256, 512, "4A5A44"); Y, X = np.mgrid[0:512, 0:256]; e = np.minimum(np.minimum(X, 255 - X), np.minimum(Y, 511 - Y)); hl[(e > 14) & (e < 22)] = rgb("C9B68C"); hl[(e > 30) & (e < 33)] = rgb("C9B68C"); I(yatay("hali", hl, .80, 1.75, (-.28, 1.35, .008)))
    # salon: pembe diziye bakan koltuk + tv
    ty = 4.35; I(bx("tvu", (-.56, ty, .33), (1.05, .42, .56), M["ceviz"], .010)); I(bx("tv_g", (-.56, ty + .02, .90), (.74, .40, .56), M["siyah"], .030, 4)); I(bx("tv_b", (-.56, ty - .176, .905), (.62, .02, .48), M["gri"], .010)); [I(bx("ant", (-.56, ty + .02, 1.20), (.10, .10, .03), M["siyah"], .008))]; [I(pipe("ant", [(-.56, ty + .02, 1.21), (-.56 + s * .22, ty + .06, 1.55)], .004, sl, 6)) for s in (-1, 1)]
    kl = flat("deri_k", col("5A3326"), .35, .4, 60); I(bx("klt", (-.22, 3.30, .26), (.56, .52, .24), kl, .06, 5)); I(bx("klt_s", (-.22, 3.06, .56), (.60, .14, .74), kl, .07, 5)); [I(bx("klt_k", (-.22 + s * .29, 3.30, .40), (.12, .52, .28), kl, .05, 4)) for s in (-1, 1)]; I(perde(-1.7, 1.1, 4.70, .05, 2.4, flat("perde", col("5E6B5A"), .95, .4, 90))); I(lathe("avize_t", [(0, 0), (.06, 0), (.06, -.02), (.008, -.03), (.008, -.22), (.05, -.23), (.16, -.33), (.165, -.335), (.155, -.33), (.04, -.235)], (-.25, 1.30, IZ), ks, 28))
    E = dict(avize=[lathe("avize", [(0, -.36), (.030, -.345), (.044, -.30), (.030, -.255), (0, -.25)], (-.25, 1.30, IZ), M["lamba"], 18)], tv_e=[bx("tv_e", (-.60, ty - .186, .915), (.54, .020, .42), M["tv"], .009, 4)]); return G, E, None

# ------------------------------------------------------------------ 8 NUMARA: OGRENCI EVI
def poster(i, w=256, h=360):
    a = tuval(w, h, ("1E2A44", "E2B23C", "D9563E", "2F6F6B", "EFE6D2", "5A3A6E")[i % 6]); T = rgb
    if i % 6 == 0:
        bl(a, 128, 150, 78, 78, 0, T("F2A93B")); [kut(a, 40, 130 + k * 16, 216, 134 + k * 16 + k, "1E2A44") for k in range(6)]; kut(a, 20, 270, 236, 276, "F2A93B"); [bl(a, 40 + k * 44, 310, 14, 14, 0, T("E2574C")) for k in range(5)]
    elif i % 6 == 1:
        bl(a, 128, 190, 66, 88, 0, T("2B2522"), wob=.1); bl(a, 128, 130, 40, 44, 0, T("E3AB86")); bl(a, 128, 96, 56, 40, 0, T("5A3320"), wob=.2); [kut(a, 30 + k * 26, 300, 46 + k * 26, 330 - 6 * (k % 3), "D9563E") for k in range(8)]
    elif i % 6 == 2:
        [bl(a, 128, 180, 110 - k * 18, 110 - k * 18, 0, T(("EFE6D2", "D9563E")[k % 2])) for k in range(6)]; kut(a, 24, 312, 232, 336, "EFE6D2")
    elif i % 6 == 3:
        [bl(a, 128 + 70 * SIN(s * .5), 230 - 78 * COS(s * .5), 15, 74, s * .5, T("8FC08A")) for s in (-2, -1, 0, 1, 2)]; kut(a, 96, 230, 160, 300, "D98A45")
    elif i % 6 == 4:
        kut(a, 24, 30, 232, 60, "C23B3E"); [kut(a, 30, 90 + k * 22, 226 - 30 * (k % 3), 98 + k * 22, "2B2522") for k in range(9)]; kut(a, 60, 300, 196, 334, "2F7FA8")
    else:
        [bl(a, 60 + 130 * (k % 2), 90 + 70 * (k // 2), 44, 30, k, T(("F2A93B", "E2574C", "7FC0E0")[k % 3]), wob=.2) for k in range(6)]
    a *= .94 + .1 * RNG.rand(h, w, 1); return a
def kaan(M):
    tl = paint("petrol", col("5B8A8C"), .32, tuple(col("D8CDB4")), .16, .45); kp = wood("kontra", tuple(col("9A7248")), tuple(col("C89E68")), 'Z', .5); ks = paint("mavi_kasa", col("3F6E8C"), .45, tuple(col("C9B08A")), .16, .25); bz = paint("beyaz_duvar", col("E6E0D2"), .85, None, .14, .45); T_ = [flat("st%d" % i, col(c), .4, .05) for i, c in enumerate(("E2574C", "F2A93B", "2F8F9A", "5A3A6E", "EFE6D2", "24211F", "7BA05A"))]
    G, A, I, D = taban(M, dict(alt=tl, serit=ks, ust=M["krem"], zemin=M["karo"], tavan=M["tavan"], kasa=ks, isim="KAAN+5", isim_b=.0125, wp=bz, parke=wood("lamine", tuple(col("A88258")), tuple(col("CDAA7C")), 'Y', .4), salon=flat("salon_m", col("4A6378"), .8))); tesisat(M, A, M["sari"]); paspas(M, A, "ÖNCE MESAJ AT", "3E4650", "F2A93B", .066)
    for i, (x, z, e, k) in enumerate(((-1.03, 1.80, -6, 0), (-.88, 1.68, 5, 2), (-1.02, 1.53, 4, 4), (-1.24, 1.66, -3, 3))): A(resim("pst", poster(k), .17, .24, (x, -.004 - i * .001, z), .002, .7, (0, e, 0))); [A(bx("bant", (x + s * .07, -.0085 - i * .001, z + .115), (.045, .001, .015), M["sari"], 0, rot_=(0, 30 * s, 0))) for s in (-1, 1)]
    # kasa kuleleri + ayakkabi yigini + kurumus cicek
    cx = .815; pl = [flat("pls%d" % i, col(c), .45, .1) for i, c in enumerate(("C9413F", "2F6F8C", "E2A73A"))]
    for i, z in enumerate((.0, .265, .53)):
        for s in (-1, 1): A(bx("ks", (cx + s * .195, -.17, z + .13), (.014, .29, .25), pl[i], .004)); [A(bx("ksy", (cx, -.17 + s * .138, z + zz), (.39, .012, .055), pl[i], .004)) for zz in (.035, .115, .222)]
        A(bx("kst", (cx, -.17, z + .010), (.39, .28, .014), pl[i], .003))
    from ipucu import pair, attr_mat; am = attr_mat("m_spor", .5)
    for i, (c, s_, x, y, z, a, e) in enumerate((("E9E2D2", "C9413F", -.07, -.02, .055, 20, 0), ("2F4C66", "E8E2D4", .10, .02, .058, -70, 0), ("C9413F", "F3EAD2", .02, -.01, .32, 95, 0), ("24211F", "EFE6D2", -.06, 0, .585, -30, 0), ("E2A73A", "2B2F36", .09, .0, .60, 60, 12))):
        ck = pair("sp", c, s_, am, .045, 9, L=.120, W=.044, topz=.070)
        if i % 2: bpy.data.objects.remove(ck.pop())
        for o in ck: o.matrix_world = Matrix.Translation((cx + x, -.17 + y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(math.radians(e), 4, 'X') @ Matrix.LocRotScale(o.location, o.rotation_euler, None); A(o)
    A(bx("tht", (cx, -.17, .800), (.44, .31, .022), kp, .004)); A(saksi((cx + .07, -.165, .811), .062, .10, M["toprak"])); kr = flat("kuru", col("9A7A4A"), .9)
    for i in range(7): a = i * .9; b = np.array((cx + .07, -.165, .90)); A(pipe("dal", [b, b + (.04 * COS(a), .03 * SIN(a), .14), b + (.13 * COS(a), .09 * SIN(a), .12 - .03 * (i % 3))], .0035, kr, 6, 10)); [A(bx("yp", tuple(b + (.13 * COS(a) + .012 * k, .09 * SIN(a), .10 - .03 * (i % 3) - .02 * k)), (.028, .003, .040), kr, 0, rot_=(20, 40 * k + 30 * i, 10))) for k in range(2)]
    A(bx("not", (cx + .07, -.232, .87), (.075, .002, .045), M["sari"], 0, rot_=(-8, 4, 0))); A(text("nt", "SULA", (cx + .07, -.2345, .87), .021, M["siyah"], .0003, "Bradley Hand Bold.ttf", (82, 4, 0)))
    R0, c = .30, (1.18, -.10, .31); A(pipe("lst", daire_yol(c, R0, 44, 'Y'), .016, M["siyah"], 9)); A(pipe("jnt", daire_yol(c, R0 - .022, 44, 'Y'), .008, M["gri"], 7)); [A(pipe("tel", [c, (c[0] + (R0 - .02) * COS(k * PI / 9), c[1], c[2] + (R0 - .02) * SIN(k * PI / 9))], .0016, M["gri"], 4)) for k in range(18)]
    # kapi: yipranmis kontrplak, cikartmalar
    kapi_govde(D, kp, kp, DTH + .004); D(bx("ym", (.20, FY - .003, .22), (.40, .008, .30), M["gri"], .002, rot_=(0, 2, 0))); [D(lathe("vd", [(0, .004), (.006, .003), (.006, 0)], (.20 + s * .18, FY - .008, .22 + t * .13), M["siyah"], 8, 'Y')) for s in (-1, 1) for t in (-1, 1)]
    RS = np.random.RandomState(9); D(resim("kpst", poster(1), .30, .42, (.17, FY - .004, .80), .003, .7, (0, -3, 0))); D(resim("kpst", poster(5), .22, .31, (-.16, FY - .0045, .62), .003, .7, (0, 5, 0)))
    for i in range(15):
        x, z = -.32 + .64 * RS.rand(), 1.10 + .86 * RS.rand(); k = i % 3; 
        if abs(x) < .15 and 1.42 < z < 1.80 or x < -.24 and z < 1.35: continue
        r = .030 + .022 * RS.rand(); m = T_[i % 7]; D(lathe("ck", [(0, .002), (r, .002), (r, 0)], (x, FY - .002, z), m, 20, 'Y') if k == 0 else bx("ck", (x, FY - .003, z), (r * 2.4, .002, r * 1.5), m, 0, rot_=(0, -20 + 40 * RS.rand(), 0))); t = ("WİFİ YOK", "VİZE VAR", "UYUYORUZ", "GÜM!", "%100")[i % 5]
        if k: D(text("cy", t, (x, FY - .0045, z), r * .42, T_[(i + 4) % 7], .0003, "Arial Black.ttf", (90, 0, 0)))
    D(bx("krt", (0, FY - .004, 1.36), (.34, .004, .17), flat("krt", col("B98A56"), .9, .4, 90), 0, rot_=(0, -3, 0))); [D(text("kr", t, (0 + dz * -.05, FY - .0075, 1.36 + dz), b, M["siyah"], .0004, "Bradley Hand Bold.ttf", (90, -3, 0))) for t, dz, b in (("ZİL BOZUK", .040, .046), ("BAĞIR ABİ", -.030, .046))]
    kapi_kolu(M, D, M["gri"], None, goz=1.56); D(text("no", "8", (.0, FY - .004, 1.72), .17, T_[5], .002, "Arial Black.ttf", (90, -9, 0)))
    # hol: posterler, camasir ipi, minder, konsol
    for i, (x, z, k, e) in enumerate(((.14, 1.86, 0, -3), (.40, 1.92, 3, 2), (.66, 1.82, 2, -2), (.24, 1.45, 5, 3), (.54, 1.46, 1, -4))): I(resim("hp", poster(k), .24, .34, (x, YB - .004 - i * .0006, z), .002, .7, (0, e, 0)))
    ip = curve_pts([(-1.19, 1.75, 2.12), (-.2, 1.70, 1.98), (1.0, 1.72, 2.10)], 24); I(pipe("ip", ip, .004, M["beyaz"], 6)); CM = [flat("cms%d" % i, col(c), .95, .5, 120) for i, c in enumerate(("E2574C", "EFE6D2", "2F8F9A", "F2A93B", "5A3A6E"))]
    for i in range(9):
        f = .10 + i * .098; p = ip[int(f * (len(ip) - 1))]; 
        if i % 3 != 1: I(pipe("crp", [(p[0], p[1] - .004, p[2] + .004), (p[0], p[1] - .008, p[2] - .11), (p[0] + .008, p[1] - .010, p[2] - .16), (p[0] + .055, p[1] - .012, p[2] - .185)], .023, CM[i % 5], 9, 12, [.7, .9, .9, .9, .95, 1, 1.05, 1.1, 1.1, 1.05, 1, .9, .6]))
        else: n = 9; vs = [(p[0] + (u - .5) * .20 * (1 + .1 * v), p[1] - .006 + .010 * SIN(u * 13 + v * 3), p[2] - v * .26) for v in np.linspace(0, 1, n) for u in np.linspace(0, 1, n)]; o = make_obj("tsr", np.array(vs), [(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(n - 1) for k in range(n - 1)]); o.data.materials.append(CM[i % 5]); apply_mod(o, 'SOLIDIFY', thickness=.004); I(o)
        I(bx("mnd", (p[0], p[1] - .012, p[2] + .002), (.008, .016, .040), M["mese"], .001))
    for j in range(2): [I(bx("plt", (-1.02, 1.15 + (k - 2) * .15, .10 + j * .34), (.30, .10, .020), M["mese"], .002)) for k in range(5)]; [I(bx("pltb", (-1.02 + s * .12, 1.15, .06 + j * .34), (.05, .70, .09), M["mese"], .002)) for s in (-1, 1)]
    I(bx("knsl", (-1.02, 1.15, .665), (.30, .72, .024), kp, .003)); [I(bx("bck", (-1.02 + s * .11, 1.15 + t * .28, .56), (.05, .05, .20), M["mese"], .002)) for s in (-1, 1) for t in (-1, 1)]; [I(lathe("kutu", [(0, 0), (.030, 0), (.033, .004), (.033, .11), (.028, .116), (0, .114)], (-1.02 + .05 * SIN(i * 2), .92 + i * .085, .677), T_[(i * 2) % 7], 16)) for i in range(5)]; I(bx("kb", (-1.06, 1.42, .74), (.10, .13, .13), M["kagit"], .003)); hl = np.vstack([np.hstack([tuval(64, 64, ("C9413F", "EFE6D2", "2F6F8C", "E2A73A", "5A3A6E")[(i * 2 + j * 3) % 5]) for i in range(4)]) for j in range(8)]); I(yatay("hali", hl, .80, 1.60, (-.24, 1.30, .008))); I(yastik((.52, 1.62, .20), (.62, .62, .46), CM[2], (0, 0, 20)))
    # salon: ranza + masa + monitor
    y = 4.30; [I(pipe("rnz", [(-1.05 + a * .9, y + b * .30, 0), (-1.05 + a * .9, y + b * .30, 1.75)], .020, M["demir"], 8)) for a in (0, 1) for b in (-1, 1)]
    for z, c_ in ((.42, 3), (1.28, 0)): I(bx("ytk", (-.60, y, z), (.92, .58, .16), CM[1], .05, 4)); I(bx("yrg", (-.50, y - .03, z + .08), (.72, .64, .12), CM[c_], .055, 5)); I(yastik((-.93, y, z + .15), (.26, .44, .14), CM[1])); I(bx("rnz_k", (-.60, y - .30, z - .06), (.92, .03, .05), M["demir"], .004))
    I(perde(-1.7, 1.1, 4.70, .05, 2.4, flat("perde", col("3A4A66"), .95, .4, 90)))
    led = [(OX0 - .045, YB - .034, .06), (OX0 - .045, YB - .034, OH + .045), (OX1 + .045, YB - .034, OH + .045), (OX1 + .045, YB - .034, .06)]; I(pipe("led_y", led, .013, M["beyaz"], 6)); I(pipe("av", [(-.25, 1.30, IZ), (-.25, 1.30, IZ - .24)], .005, M["siyah"], 6)); I(lathe("avd", [(0, -.22), (.018, -.225), (.020, -.27), (0, -.27)], (-.25, 1.30, IZ), M["siyah"], 14))
    E = dict(avize=[lathe("avize", [(0, -.265), (.018, -.275), (.040, -.32), (.034, -.36), (0, -.375)], (-.25, 1.30, IZ), M["lamba"], 18)], tv_e=[pipe("tv_e", [(a, b - .010, c) for a, b, c in led], .011, M["lamba"], 6)])
    L = lambda: dict(ev=[nokta((-.25, 1.30, 2.12), 22, .07), area((.3, 3.5, 2.4), (.0, 3.6, 0), .8, 16)], tv=[area((-.48, YB - .06, 2.04), (-.3, 0, .8), .5, 9), nokta((OX0 - .02, YB - .10, 1.0), 3.2, .15), nokta((OX1 + .02, YB - .10, 1.0), 3.2, .15), nokta((-.48, YB - .10, 1.9), 3.2, .15)]); return G, E, L

# ------------------------------------------------------------------ BODRUM: RIZA
def tugla(n=512, c=("9A4E38", "8A4230", "A85A40", "7A3C2E")):
    a = tuval(n, n, "B9AB98"); RS = np.random.RandomState(4); h, w = 32, 64
    for j in range(n // h):
        for i in range(-1, n // w + 1):
            x = i * w + (w // 2 if j % 2 else 0); cc = rgb(c[RS.randint(4)]) * (.85 + .3 * RS.rand()); x0, x1 = x + 3, x + w - 3
            for lo, hi in ((max(0, x0), min(n, x1)), (max(0, x0 + n), min(n, x1 + n)) if x0 < 0 else (0, 0)): a[j * h + 3:j * h + h - 3, lo:hi] = cc
    return a * (.92 + .16 * RS.rand(n, n, 1))
def riza(M):
    yg = paint("yagli", col("66756E"), .30, tuple(col("B9AC92")), .18, .55); bt = paint("beton", col("B7AFA0"), .92, None, .22, .7); cl = paint("celik_kapi", col("5E7486"), .40, tuple(col("A0522D")), .14, .25); wp = duvar_mat("tugla", tugla(), 1.25, .92, .5); zm = paint("sap", col("8E867A"), .75, None, .25, .6); bk = metal("bakir", col("B8643A"), .28, .35); ps = paint("pasli", col("6A4A3A"), .6, tuple(col("A0522D")), .2, .4); kz = paint("kazan", col("7E3A2E"), .45, tuple(col("2E2622")), .15, .4); sr = M["sari"]; si = M["siyah"]
    G, A, I, D = taban(M, dict(alt=yg, serit=sr, serit_h=.034, ust=bt, zemin=zm, tavan=bt, kasa=cl, isim="RIZA", wp=wp, parke=zm, i_tavan=bt, tac=False, i_pervaz=ps, salon=wp, prof=[(.0, 0), (.0, .020), (.070, .020), (.076, .012), (.076, 0)]))
    # borular: bodrumun kendisi
    for z, m, r in ((2.62, bk, .030), (2.50, M["gri"], .040), (2.39, bk, .020)):
        A(pipe("br", [(-1.7, -.075, z), (1.7, -.075, z)], r, m, 16)); [A(lathe("mn", [(r * 1.0, -.026), (r * 1.28, -.022), (r * 1.28, .022), (r * 1.0, .026)], (x, -.075, z), m, 16, 'X', True)) for x in (-1.1, -.28, .62)]; [A(bx("klp", (x, -.035, z), (.022, .075, r * 2.5), M["demir"], .003)) for x in (-.66, .26, 1.1)]
    A(pipe("dik", [(.86, -.075, 2.50), (.86, -.075, 1.98)], .030, M["gri"], 14)); A(lathe("mno", [(0, .030), (.092, .030), (.104, .022), (.104, -.02), (.09, -.03), (0, -.03)], (.86, -.090, 1.86), M["pirinc"], 34, 'Y')); A(lathe("mnk", [(0, .001), (.086, .001), (.086, 0)], (.86, -.1205, 1.86), M["beyaz"], 30, 'Y')); [A(bx("mnc", (.86 + .070 * COS(t), -.1225, 1.86 + .070 * SIN(t)), (.004, .002, .018), M["kirmizi"] if t < .6 else si, 0, rot_=(0, 90 - math.degrees(t), 0))) for t in np.linspace(-.7, 3.84, 10)]; A(pipe("ibr", [(.86 - .02, -.124, 1.86 - .014), (.86 + .058, -.124, 1.86 + .030)], .0036, M["kirmizi"], 6)); A(text("bar", "BAR", (.86, -.1225, 1.822), .022, si, .0003, "Arial Bold.ttf"))
    vc = (.86, -.135, 1.62); A(pipe("vb", [(.86, -.075, 1.76), (.86, -.075, 1.45)], .026, bk, 14)); A(pipe("vs", [(.86, -.075, 1.62), (.86, -.14, 1.62)], .012, M["pirinc"], 10)); A(pipe("vh", daire_yol(vc, .075, 30, 'Y'), .011, M["kirmizi"], 9)); [A(pipe("vk", [vc, (vc[0] + .072 * COS(a), vc[1], vc[2] + .072 * SIN(a))], .007, M["kirmizi"], 7)) for a in np.arange(5) * 1.257]
    A(pipe("dik2", [(.86, -.075, 1.45), (.86, -.075, 1.30), (1.02, -.075, 1.26), (1.7, -.075, 1.26)], .022, bk, 12, 18))
    ilan(M, A, [("DİKKAT!", .036, .095, M["kirmizi"]), ("KAZAN", .030, .050, si), ("SICAKTIR", .026, .015, si), ("RIZA DAHA", .019, -.030, si), ("SICAKTIR", .026, -.060, M["kirmizi"])], eg=-3, zem=flat("srk", col("E9C25A"), .8)); A(lathe("lmb_i", [(0, .012), (.05, .010), (.055, 0)], (-1.30, -.012, 1.95), si, 18, 'Y')); paspas(M, A, "BEŞ DAKİKAYA GELİRİM", "A8794A", "3A2C20", .046)
    # alet dolabi
    cx = .815; dl = paint("dolap", col("B23A34"), .35, tuple(col("8A8078")), .1, .15); A(bx("ad", (cx, -.17, .42), (.42, .29, .70), dl, .010, 3)); A(bx("adu", (cx, -.17, .785), (.45, .32, .028), dl, .008)); [A(bx("adk", (cx, -.320, .15 + i * .155), (.36, .012, .135), dl, .006)) for i in range(4)]; [A(pipe("adt", [(cx - .11, -.328, .19 + i * .155), (cx - .11, -.346, .19 + i * .155), (cx + .11, -.346, .19 + i * .155), (cx + .11, -.328, .19 + i * .155)], .006, M["gri"], 7)) for i in range(4)]; [A(lathe("tk", [(0, -.012), (.028, -.012), (.032, -.008), (.032, .008), (.028, .012), (0, .012)], (cx + x, y, .032), si, 14, 'X')) for x in (-.16, .16) for y in (-.27, -.07)]
    A(bx("tkt", (cx - .06, -.17, .855), (.26, .15, .11), sr, .010, 3)); A(bx("tktk", (cx - .06, -.17, .915), (.27, .16, .020), si, .006)); A(pipe("tkts", [(cx - .14, -.17, .92), (cx - .13, -.17, .965), (cx + .01, -.17, .965), (cx + .02, -.17, .92)], .009, si, 8, 14)); A(lathe("fnr", [(0, 0), (.050, 0), (.055, .02), (.048, .05), (.030, .06), (.030, .07), (.040, .085), (.046, .115), (.034, .150), (.030, .155), (.036, .165), (.030, .185), (0, .195)], (cx + .145, -.165, .799), M["pirinc"], 24)); A(pipe("fnrt", [(cx + .10, -.165, .84), (cx + .092, -.165, .97), (cx + .145, -.165, 1.035), (cx + .198, -.165, .97), (cx + .19, -.165, .84)], .004, si, 6, 20)); A(pipe("anh", [(cx - .10, -.31, .802), (cx + .06, -.29, .802)], .008, M["gri"], 8)); A(lathe("ank", [(.009, -.005), (.018, -.005), (.018, .005), (.009, .005)], (cx + .072, -.288, .804), M["gri"], 6))
    # kapi: celik kazan dairesi kapisi
    kapi_govde(D, cl, cl, DTH + .004); [D(bx("kc", (0, DY, z), (KW - .154, DTH + .014, .07), cl, .004)) for z in (.08, 1.04, DOOR_H - .08)]; [D(bx("kcd", (s * (KW / 2 - .040), DY, DOOR_H / 2), (.07, DTH + .014, DOOR_H - .02), cl, .004)) for s in (-1, 1)]; D(pipe("cp", [(-.40, FY - .002, .14), (.40, FY - .002, .97)], .016, cl, 6)); [D(lathe("pr", [(0, .007), (.008, .005), (.011, 0)], (s * (KW / 2 - .040), FY - .007, .14 + k * .15), cl, 10, 'Y')) for s in (-1, 1) for k in range(13)]
    for k in range(9): D(bx("uy", (-.42 + k * .105, FY - .0005, 1.135), (.052, .004, .062), sr if k % 2 else si, 0, rot_=(0, 28, 0)))
    D(bx("lv", (0, FY - .003, 1.62), (.56, .008, .25), M["beyaz"], .004)); [D(text("lv", t, (0, FY - .0082, 1.62 + dz), b, r, .0005, "Arial Black.ttf")) for t, dz, b, r in (("KAZAN DAİRESİ", .070, .052, M["kirmizi"]), ("GİRMEK YASAKTIR", .012, .036, si), ("(ÇAY VAR)", -.058, .044, M["kirmizi"]))]; D(bx("mz", (0, FY - .004, 1.35), (.34, .008, .12), M["koyu"], .004)); [D(bx("mzk", (0, FY - .010, 1.31 + i * .020), (.33, .012, .010), cl, .002, 1, (28, 0, 0))) for i in range(5)]; kapi_kolu(M, D, M["gri"], None, goz=None); D(bx("srg", (-.36, FY - .016, 1.44), (.16, .020, .030), M["demir"], .004)); D(pipe("srgk", [(-.40, FY - .026, 1.44), (-.40, FY - .055, 1.44), (-.40, FY - .058, 1.41)], .008, M["demir"], 8))
    # hol: kazan, borular, komur, raf, camasir
    K = (.46, 1.98); I(lathe("kzn", [(0, .10), (.36, .10), (.375, .13), (.375, 1.30), (.36, 1.34), (.26, 1.46), (.12, 1.53), (.12, 1.60), (0, 1.60)], (K[0], K[1], 0), kz, 44)); [I(pipe("knb", daire_yol((K[0], K[1], z), .378, 44), .014, ps, 8)) for z in (.24, .92, 1.24)]; [I(lathe("prc", [(0, .008), (.009, .006), (.012, 0)], (K[0] + .388 * COS(a), K[1] + .388 * SIN(a), z), ps, 8, 'Y')) for z in (.24, .92, 1.24) for a in np.linspace(-2.6, -.55, 11)]; [I(bx("kay", (K[0] + a * .26, K[1] + b * .24, .06), (.08, .08, .12), M["demir"], .006)) for a in (-1, 1) for b in (-1, 1)]
    I(pipe("bca", [(K[0], K[1], 1.58), (K[0], K[1], 1.95), (K[0] - .05, K[1] + .15, 2.15), (K[0] - .05, K[1] + .40, 2.18)], .115, M["gri"], 20, 22)); fr = (K[0] - .16, K[1] - .345, .60); I(bx("kfr", (fr[0], fr[1] - .012, fr[2]), (.34, .050, .30), M["demir"], .020, 4, (0, 0, -24))); [I(bx("kfz", (fr[0] + (i - 2) * .046 * .91, fr[1] - .052 - (i - 2) * -.021 * 1.0 * -1, fr[2]), (.014, .016, .20), M["demir"], .004, 2, (0, 0, -24))) for i in range(5)]; I(lathe("kmn", [(0, .02), (.058, .018), (.064, 0)], (K[0] - .13, K[1] - .368, 1.08), M["pirinc"], 24, 'Y')); I(lathe("kmk", [(0, .001), (.05, .001), (.05, 0)], (K[0] - .13, K[1] - .389, 1.08), M["beyaz"], 22, 'Y'))
    for x, z, r, m in ((-1.10, 2.36, .045, bk), (-1.02, 2.22, .030, M["gri"])): I(pipe("hb", [(x, .20, z), (x, 2.2, z)], r, m, 14)); I(pipe("hb2", [(x, 2.10, z), (x + .30, 2.24, z - .02), (.30, 2.24, z - .05)], r, m, 14, 20))
    RS = np.random.RandomState(6)
    for i in range(70): r, a = .30 * math.sqrt(RS.rand()), RS.rand() * 6.3; I(bx("kmr", (.66 + r * COS(a) * .8, 1.18 + r * SIN(a) * .9, .03 + (.30 - r) * .55 * RS.rand()), (.06 + .04 * RS.rand(), .055, .05), M["koyu"], .012, 2, tuple(RS.rand(3) * 90)))
    for z in (.42, .74): I(bx("raf", (-1.06, 1.15, z), (.27, .80, .028), M["mese"], .004))
    [I(bx("rfb", (-1.06 + a * .11, 1.15 + b * .37, .37), (.035, .035, .74), M["mese"], .003)) for a in (-1, 1) for b in (-1, 1)]; [I(lathe("bya", [(0, 0), (.058, 0), (.060, .004), (.060, .12), (.063, .124), (.052, .124), (.050, .115), (0, .115)], (-1.05, .86 + i * .135, .434), (M["gri"], M["kirmizi"], M["gri"], M["acikmavi"], M["gri"])[i], 20)) for i in range(5)]
    I(bx("rdy", (-1.05, 1.02, .845), (.12, .28, .17), M["mese"], .020, 4)); o = lathe("rdh", [(0, .004), (.055, .004), (.060, 0)], (-.989, .96, .845), si, 22); o.rotation_euler = (0, PI / 2, 0); I(o); I(pipe("rda", [(-1.05, 1.14, .92), (-1.02, 1.30, 1.22)], .003, M["gri"], 5)); cy = flat("cay_", col("9A3414"), .1, .02); [I(lathe("dml", [(0, 0), (.060, 0), (.070, .03), (.066, .08), (.045, .11), (.045, .115), (0, .125)], (-1.05, 1.34, .754 + k * .125), M["gri"] if k == 0 else M["beyaz"], 24)) for k in range(2)]; I(pipe("dmls", [(-.99, 1.34, .93), (-.94, 1.34, .96), (-.92, 1.34, .985)], .010, M["beyaz"], 8, 10))
    # salon: yatak kosesi + yamali yorgan
    y = 4.2; I(bx("ytk", (-.55, y, .30), (1.20, .70, .20), M["kagit"], .05, 4)); I(bx("krl", (-.55, y, .16), (1.24, .74, .10), M["mese"], .006)); ym = np.vstack([np.hstack([tuval(64, 64, ("A8383F", "3E5A78", "D9A93E", "6E8A5A", "E6D2A4", "8A5632")[(i * 5 + j * 3) % 6]) for i in range(6)]) for j in range(4)]); ym[(np.arange(256) % 64 < 3)] = rgb("EFE6D2"); ym[:, (np.arange(384) % 64 < 3)] = rgb("EFE6D2"); o = bx("yrg", (-.48, y - .02, .40), (1.04, .78, .14), M["kagit"], .06, 5); o.data.materials.clear(); planar_uv(o, lambda p: p.x / 1.04 + .5, lambda p: (p.y + p.z) / .92 + .5); o.data.materials.append(image_mat("yama", ym, bump_=.3)); I(o); I(yastik((-1.0, y, .46), (.34, .50, .18), M["beyaz"])); I(resim("tkv", poster(4), .26, .36, (-.40, 4.785, 1.45), .003)); I(bx("snd", (-.05, 3.4, .22), (.40, .34, .42), M["mese"], .006))
    I(pipe("av", [(-.25, 1.30, IZ), (-.25, 1.30, IZ - .30)], .005, si, 6)); I(lathe("avd", [(0, -.28), (.020, -.285), (.022, -.33), (0, -.33)], (-.25, 1.30, IZ), si, 14)); I(lathe("avs", [(.030, -.285), (.13, -.335), (.128, -.340), (.028, -.292)], (-.25, 1.30, IZ), M["demir"], 24))
    E = dict(avize=[lathe("avize", [(0, -.325), (.018, -.335), (.040, -.38), (.034, -.42), (0, -.435)], (-.25, 1.30, IZ), M["lamba"], 18)], tv_e=[bx("tv_e", (fr[0], fr[1] - .034, fr[2]), (.25, .020, .205), M["lamba"], .006, 2, (0, 0, -24))])
    L = lambda: dict(ev=[nokta((-.25, 1.30, 2.06), 20, .07), area((.0, 3.4, 2.4), (-.3, 3.8, 0), .7, 14)], tv=[area((fr[0] - .02, fr[1] - .09, fr[2]), (-.35, .3, .55), .30, 13), nokta((fr[0] - .05, fr[1] - .16, fr[2]), 3, .12)]); return G, E, L

DAIRE = dict(necla=necla, sukru=sukru, kaan=kaan, riza=riza)
def kur(ad, M):
    MK.RNG = np.random.RandomState(5); G, E, L = DAIRE[ad](M)
    for v in E.values(): G["hol"] += v
    log("daire", ad, {k: len(v) for k, v in G.items()}); return G, E, L
def isiklar(L):
    B = lights()
    if L:
        for k, v in L().items(): [bpy.data.objects.remove(o) for o in B[k]]; B[k] = v
    return B
ISIK_T = {}
def isik_tarif(ad):
    fr = (.46 - .16, 1.98 - .345, .60)
    return dict(necla=lambda: dict(ev=[nokta((-.25, 1.30, 2.12), 20, .16), area((.1, 3.3, 2.4), (-.4, 3.8, 0), .8, 24), nokta((-1.02, 3.0, 1.36), 5, .1)], tv=[area((-1.05, 1.15, 1.20), (.2, .6, 1.0), .55, 13)]), sukru=None, kaan=lambda: dict(ev=[nokta((-.25, 1.30, 2.12), 22, .07), area((.3, 3.5, 2.4), (.0, 3.6, 0), .8, 16)], tv=[area((-.48, YB - .06, 2.04), (-.3, 0, .8), .5, 9), nokta((OX0 - .02, YB - .10, 1.0), 3.2, .15), nokta((OX1 + .02, YB - .10, 1.0), 3.2, .15), nokta((-.48, YB - .10, 1.9), 3.2, .15)]), riza=lambda: dict(ev=[nokta((-.25, 1.30, 2.06), 20, .07), area((.0, 3.4, 2.4), (-.3, 3.8, 0), .7, 14)], tv=[area((fr[0] - .02, fr[1] - .09, fr[2]), (-.35, .3, .55), .30, 13), nokta((fr[0] - .05, fr[1] - .16, fr[2]), 3, .12)]))[ad]
TV_RENK = dict(necla=(1, .74, .72), sukru=(1, .55, .75), kaan=(.72, .30, 1), riza=(1, .42, .12))
if __name__ == "__main__":
    ad = [a for a in sys.argv if a in DAIRE][0]; sc = reset(); M = palette_mats(); G, E, L_ = kur(ad, M); L = isiklar(L_); T = dict(TINT, tv=TV_RENK[ad])
    for k, ls in L.items():
        for l in ls: l.data.color = T[k]
    sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.35, .42, .55, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .10
    tv = Mat("tvp"); tv.set((.1, .1, .1), .3)
    for o in E["tv_e"]: o.data.materials.clear(); o.data.materials.append(tv.m)
    for mt, c, e in ((M["lamba"], TINT["lamba"], 5), (tv.m, TV_RENK[ad], 6), (M["neon"], (1, .4, .1), .8)): b = mt.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = e
    c = cam((0, -3.75, 1.30), (0, 0, 1.13), 50); c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36; c.data.lens = 36 / (2 * math.tan(math.radians(31))); c.data.clip_start = .05; B = []
    for k in ("kapali", "acik"):
        if k == "acik": piv = Vector((W2 - .006, .085, 0)); Rm = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-84), 4, 'Z') @ Matrix.Translation(-piv); bpy.context.view_layer.update(); [setattr(o, "matrix_world", Rm @ o.matrix_world) for o in G["kapi"]]
        shot(f"{PREV}/_d_{ad}.png", c, (460, 997), 36); i = bpy.data.images.load(f"{PREV}/_d_{ad}.png", check_existing=False); B.append(np.array(i.pixels[:]).reshape(997, 460, 4)[::-1, :, :3])
    np_image("d", np.hstack(B), f"{PREV}/daire_{ad}.png"); os.remove(f"{PREV}/_d_{ad}.png")
