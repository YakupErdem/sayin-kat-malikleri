"""Arayuz parcalari: hepsi gercek malzemeyle modellenip tepeden render edilir (saydam zemin). 1 birim = 100 px. Kullanim: arayuz.py grup1|grup2|grup3"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mekan import *
from desen import rgb
D = os.path.join(ROOT, "..", "SayinKatMalikleri", "Assets", "Resources", "Arayuz"); os.makedirs(D, exist_ok=True); YZ = os.path.join(ROOT, "..", "SayinKatMalikleri", "Assets", "Yazi")
sc = reset(); sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35
def lights_ui():
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.80, .84, .92, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
    area((-7, 9, 11), (0, 0, 0), 5, 1900, (1, .90, .76)); area((9, -4, 9), (0, 0, 0), 7, 420, (.78, .88, 1))
def T(s, x, y, z, size, mat, ext=.02, kalin=True, align='CENTER', bev=.0, rot_=0, sp=1.0):
    cu = bpy.data.curves.new("t", 'FONT'); cu.body = s; cu.size = size; cu.extrude = ext; cu.bevel_depth = bev; cu.align_x = align; cu.align_y = 'CENTER'; cu.space_character = sp; cu.font = bpy.data.fonts.load(f"{YZ}/KatMaliki{'-Kalin' if kalin else ''}.ttf", check_existing=True); o = bpy.data.objects.new("t", cu); sc.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, math.radians(rot_)); cu.materials.append(mat); return o
def clear(): [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type in ('MESH', 'CURVE', 'FONT', 'CAMERA')]
def render(name, w, h, samples=48, golge=.42, pad=.0, off=(5, 9), blur=9):
    if os.environ.get("SADECE") and name not in os.environ["SADECE"].split(","): clear(); return
    """w,h piksel; kenarda golge payi icin nesne biraz kucuk cizilir"""
    c = cam((0, 0, 30), (0, 0, 0), 50); c.rotation_euler = (0, 0, 0); c.data.type = 'ORTHO'; c.data.ortho_scale = max(w, h) / 100; shot(f"{D}/{name}.png", c, (w, h), samples)
    im = bpy.data.images.load(f"{D}/{name}.png"); a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1].copy(); bpy.data.images.remove(im)
    if golge:
        s = np.zeros((h, w), np.float32); s[off[1]:, off[0]:] = a[:h - off[1], :w - off[0], 3]
        for ax in (0, 1):
            for _ in range(3): k = np.ones(blur) / blur; s = np.apply_along_axis(lambda r: np.convolve(r, k, 'same'), ax, s)
        s *= golge; al = a[..., 3] + s * (1 - a[..., 3]); rgb_ = a[..., :3] * a[..., 3:4] + np.array(rgb("241A18")) * (s * (1 - a[..., 3]))[..., None]; a = np.dstack([rgb_ / np.maximum(al, 1e-5)[..., None], al])
    o = bpy.data.images.new("o", w, h, alpha=True); o.pixels.foreach_set(np.clip(a, 0, 1)[::-1].astype(np.float32).ravel()); o.filepath_raw = f"{D}/{name}.png"; o.file_format = 'PNG'; o.save(); bpy.data.images.remove(o); clear(); log(name)
def plate(w, h, t, mat, r=.18, z=0, x=0, y=0, bev=.05):
    n = 9; pts = []; hw, hh = w / 2, h / 2; r = min(r, hw, hh)
    for cx, cy, a0 in ((hw - r, hh - r, 0), (-hw + r, hh - r, 90), (-hw + r, -hh + r, 180), (hw - r, -hh + r, 270)): pts += [(cx + r * math.cos(math.radians(a0 + 90 * k / n)), cy + r * math.sin(math.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    m = len(pts); vs = []; pr = [(0, 0), (0, t - bev)] + [(bev * (1 - math.cos(a)), t - bev + bev * math.sin(a)) for a in np.linspace(.3, math.pi / 2, 4)]
    for ins, zz in pr: kx, ky = (hw - ins) / hw, (hh - ins) / hh; vs += [(px * kx, py * ky, zz) for px, py in pts]
    fs = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(len(pr) - 1) for k in range(m)] + [tuple(range((len(pr) - 1) * m, len(pr) * m))]; o = make_obj("plate", np.array(vs), fs); apply_mod(o, 'WEIGHTED_NORMAL', keep_sharp=True); o.location = (x, y, z); o.data.materials.append(mat); return o
def screw(x, y, z, r=.13, mat=None): lathe("vida", [(0, r * .45), (r * .6, r * .42), (r * .95, r * .2), (r, 0)], (x, y, z), mat, 24); a = RNG.rand() * 180; bx("yarik", (x, y, z + r * .42), (r * 1.5, r * .22, r * .12), KOYU, 0, rot_=(0, 0, a))
def paper_mat(name, c, lines=None, sc_=1.0, kir=.35):
    m = Mat(name); p = m.n("ShaderNodeNewGeometry").outputs["Position"]; n = m.noise(.9 * sc_, 7, .65, p); f = m.noise(16, 4, .7, p); cc = m.mix(kir, c, m.ramp(n, [(.30, (.80, .70, .54)), (.62, (1.04, 1.03, 1.0))]), 'MULTIPLY'); cc = m.mix(.22, cc, m.ramp(f, [(.3, .82), (.7, 1.08)]), 'MULTIPLY')
    if lines: sx = m.n("ShaderNodeSeparateXYZ"); m.l(p, sx.inputs[0]); g = m.math('LESS_THAN', m.math('FRACT', m.math('DIVIDE', m.math('ADD', sx.outputs[1], 50.0), lines)), .045); cc = m.mix(m.math('MULTIPLY', g, .45), cc, col("6E93A8"))
    return m.set(cc, .9, m.bump(f, .25, .02, m.bump(n, .3, .06)))
PIR = None
def brushed(name, c):
    m = Mat(name); p = m.n("ShaderNodeNewGeometry").outputs["Position"]; mp = m.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.7, 38, 1); m.l(p, mp.inputs[0]); s = m.noise(1, 4, .6, mp.outputs[0]); n = m.noise(.8, 7, .7, p); cc = m.mix(.45, c, m.ramp(s, [(.3, .66), (.7, 1.15)]), 'MULTIPLY'); cc = m.mix(m.ramp(n, [(.50, 0), (.72, .75)]), cc, tuple(np.array(c) * np.array((.42, .36, .30)))); cc = m.mix(m.math('MULTIPLY', m.edge(.05), .6), cc, tuple(np.clip(np.array(c) * 1.6 + .08, 0, 1))); return m.set(cc, m.ramp(n, [(.4, .30), (.7, .62)]), m.bump(s, .12, .01), Metallic=.55)
KOYU = Mat("k").set(col("1B1614"), .8); PIR = brushed("pirinc_f", col("C4933E")); EMAY = Mat("emaye"); _p = EMAY.n("ShaderNodeNewGeometry").outputs["Position"]; _n = EMAY.noise(1.1, 8, .74, _p); _e = EMAY.math('MAXIMUM', EMAY.ramp(_n, [(.665, 0), (.675, 1)]), EMAY.math('MULTIPLY', EMAY.edge(.09), EMAY.ramp(EMAY.noise(2.3, 6, .7, _p), [(.52, 0), (.56, 1)]))); EMAY.set(EMAY.mix(_e, EMAY.mix(.3, col("23508C"), EMAY.ramp(_n, [(.3, .72), (.6, 1.1)]), 'MULTIPLY'), col("5A3422")), EMAY.ramp(_e, [(0, .10), (1, .85)]), EMAY.bump(EMAY.math('SUBTRACT', 1.0, _e), .6, .03, EMAY.bump(EMAY.noise(.7, 2, .5, _p), .10, .08))); EMAY = EMAY.m
BEY = Mat("emaye_b").set(col("F4EFE2"), .12); KAG = paper_mat("kagit1", col("F0E5CA")); KAG2 = paper_mat("kagit2", col("F0E5CA"), .46); KRA = paper_mat("kraft", col("C49A63"), None, 1.3); KIR = flat("bak", col("B8322F"), .28, .05, 6); MUR = flat("mur", col("2A3550"), .7); SIY = flat("siy", col("2A2422"), .6); YES = flat("yes", col("5E8A5A"), .4, .05); GRI = paint("panogri", col("C9C6B8"), .38, tuple(col("7D7466")), .10, .35, .5, .5); SED = flat("sedef", col("EDE3CF"), .22, .05, 5); AMB = flat("amber", col("F0A63A"), .25, .05, 5)

def zil_dugme(on):
    lathe("cerceve", [(.86, 0), (.86, .10), (.80, .17), (.70, .17), (.64, .10), (.64, 0)], (0, 0, 0), PIR, 56); z = -.10 if on else .06; lathe("dgm", [(0, .20), (.30, .19), (.50, .14), (.585, .05), (.60, -.05), (.60, -.15)], (0, 0, z), AMB if on else SED, 56)
def etiket(w, h, mat): plate(w, h, .10, PIR, .16); plate(w - .22, h - .22, .06, KOYU, .10, .055); plate(w - .30, h - .30, .03, mat, .06, .10, bev=.01)
G = sys.argv[-1]; lights_ui()
if G == "grup1":
    # LOGO: emaye apartman tabelasi
    plate(9.6, 5.1, .16, EMAY, .55, bev=.10); 
    for k, (w, h) in enumerate(((9.12, 4.62),)): o = plate(w, h, .03, BEY, .42, .150, bev=.012); q = plate(w - .20, h - .20, .034, EMAY, .34, .152, bev=.012)
    T("SAYIN", 0, 1.42, .19, 1.02, BEY, .012, sp=1.12); T("KAT MALİKLERİ", 0, .10, .19, 1.30, BEY, .012, sp=.98); bx("cz", (0, -.92, .192), (7.6, .045, .01), BEY, 0); T("ESEN APARTMANI YÖNETİMİ", 0, -1.44, .19, .50, BEY, .010, False, sp=1.08); [screw(x, y, .16, .16, PIR) for x in (-4.25, 4.25) for y in (-2.0, 2.0)]; render("logo", 1024, 580, 96)
    # zil paneli
    plate(8.9, 8.5, .30, PIR, .42, bev=.10); plate(8.35, 7.95, .02, PIR, .34, .29, bev=.01); [screw(x, y, .30, .17, GRI) for x in (-4.0, 4.0) for y in (-3.8, 3.8)]; render("panel_zil", 960, 920, 64)
    for on in (0, 1): zil_dugme(on); render("zil_dugme" + ("_b" if on else ""), 200, 200, 64)
    for nm, m in (("etiket", KAG), ("etiket_y", paper_mat("ky", col("F5D382")))): etiket(5.9, 1.36, m); render(nm, 620, 168, 64)
    # duraklat / geri / ayar: kucuk emaye plaka
    for nm in ("dur", "geri", "ayar", "devam"):
        plate(1.22, 1.22, .12, EMAY, .30, bev=.06); plate(1.04, 1.04, .02, BEY, .22, .112, bev=.008); plate(.96, .96, .024, EMAY, .19, .113, bev=.008)
        if nm == "dur": [plate(.15, .50, .04, BEY, .04, .13, x, 0, .01) for x in (-.15, .15)]
        elif nm == "ayar": [plate(.56, .085, .04, BEY, .04, .13, 0, y, .01) for y in (-.19, 0, .19)]; [lathe("t", [(0, .06), (.085, .055), (.095, .03), (.095, 0)], (x, y, .14), AMB, 20) for x, y in ((-.12, .19), (.13, 0), (-.05, -.19))]
        else: s = 1 if nm == "devam" else -1; make_obj("ok", np.array([(-.17 * s, .27, .15), (.27 * s, 0, .15), (-.17 * s, -.27, .15)]), [(0, 2, 1) if s > 0 else (0, 1, 2)], False).data.materials.append(BEY)
        render("ikon_" + nm, 144, 144, 48)
if G == "grup2":
    # kagit kart (9 dilim), kenari yirtik makbuz
    def torn(w, h, mat, tooth=.13, z=0, t=.02):
        up = [(x, h / 2 - (.055 if i % 2 else 0) + .012 * RNG.randn()) for i, x in enumerate(np.arange(-w / 2, w / 2 + .001, tooth))]; dn = [(x, -h / 2 + (.055 if i % 2 else 0) + .012 * RNG.randn()) for i, x in enumerate(np.arange(w / 2, -w / 2 - .001, -tooth))]; p = dn[::1] + up[::1]; p = p[::-1]; n = len(p); vs = [(a, b, z + t) for a, b in p] + [(a, b, z) for a, b in p]; o = make_obj("m", np.array(vs), [tuple(range(n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], False); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.materials.append(mat); return o
    torn(5.9, 1.9, KAG); render("kart", 640, 240, 48); torn(5.9, 1.9, paper_mat("kart_s", col("F4CF7C"))); render("kart_sari", 640, 240, 48); torn(5.9, 1.9, paper_mat("kart_k", col("E9B3A4"))); render("kart_kirmizi", 640, 240, 48); torn(5.9, 1.9, paper_mat("kart_m", col("B9D0C4"))); render("kart_yesil", 640, 240, 48)
    plate(5.7, 2.7, .05, paper_mat("balon", col("FAF4E4"), kir=.12), .62, bev=.03); render("balon", 640, 340, 48, .34, off=(3, 7)); o = make_obj("kuyruk", np.array([(-.42, .5, .04), (.36, .5, .04), (.02, -.52, .04)]), [(0, 2, 1)], False); o.data.materials.append(bpy.data.materials["balon"]); render("balon_kuyruk", 120, 120, 32, .30, off=(3, 7))
    # defter sayfasi
    plate(9.0, 13.2, .10, paper_mat("kapakd", col("6E2A30"), None, 1, .5), .30, bev=.05); 
    for k in range(3): plate(8.56 - .04 * k, 12.7, .05, KAG2, .12, .10 + .05 * k, .05, 0, .02)
    bx("marj", (-3.3, 0, .262), (.035, 12.6, .004), KIR, 0)
    for k in range(17): y = 5.9 - k * .74; pipe("sp", [(-4.05, y, .24), (-4.18, y, .46), (-4.42, y, .50), (-4.56, y, .20), (-4.50, y, -.05)], .055, GRI, 10, 12); lathe("dl", [(0, .002), (.10, .002)], (-4.02, y, .262), KOYU, 16)
    render("defter", 960, 1380, 48)
    # telefon
    plate(8.2, 14.6, .5, SIY, .95, bev=.22); plate(7.72, 13.5, .02, flat("ekr", col("E8DDC4"), .5, .02), .55, .485, bev=.005); plate(7.72, 1.35, .02, flat("bar", col("4C7C6C"), .5, .02), .5, .495, 0, 6.05, .005); bx("barx", (0, 5.62, .5054), (7.72, .66, .02), flat("bar2", col("4C7C6C"), .5, .02), 0); plate(1.3, .10, .02, KOYU, .05, .50, 0, 6.98, .005); render("telefon", 900, 1540, 48)
    for nm, c in (("mesaj_g", "FBF7EC"), ("mesaj_b", "CFE3C2")): plate(5.6, 1.7, .05, flat(nm, col(c), .7, .05, 8), .34, bev=.03); render(nm, 600, 210, 32, .26, off=(1, 4), blur=5)
    # muhurler: murekkep dokulu
    def stamp(name, txt, sub, c, w, h):
        ink = Mat("ink"); p = ink.n("ShaderNodeNewGeometry").outputs["Position"]; a = ink.ramp(ink.noise(5.5, 6, .75, p), [(.36, .12), (.47, 1)]); ink.set(col(c), 1.0); ink.l(a, ink.bsdf.inputs["Alpha"]); m = ink.m
        for g, tk in ((0, .15), (.26, .05)):
            for s in (-1, 1): bx("k", (0, s * (h / 2 - g), 0), (w - 2 * g + tk, tk, .01), m, 0); bx("k", (s * (w / 2 - g), 0, 0), (tk, h - 2 * g - tk - .002, .01), m, 0)
        T(txt, 0, .12 if sub else -.05, 0, h * .50, m, .002); T(sub, 0, -h * .27, 0, h * .14, m, .002) if sub else None; render(name, int(w * 100 + 60), int(h * 100 + 60), 32, 0)
    stamp("muhur_yakala", "YAKALADIN!", "ESEN APT. YÖNETİMİ", "B8322F", 7.6, 2.5); stamp("muhur_odendi", "ÖDENDİ", None, "2F6B4F", 4.4, 1.7); stamp("muhur_borc", "BORÇLU", None, "B8322F", 4.4, 1.7); stamp("muhur_kacti", "KAPI DUVAR", "YİNE GEL", "2A3550", 7.0, 2.5)
if G == "grup3":
    # sigorta kutusu
    plate(9.2, 12.6, .55, GRI, .32, bev=.12); plate(8.5, 11.9, .03, GRI, .22, .54, bev=.015); plate(8.0, 11.3, .02, paint("ic", col("A9A698"), .5, None, .1, .4), .12, .565, bev=.005); [screw(x, y, .55, .15, PIR) for x in (-4.35, 4.35) for y in (-6.05, 6.05)]
    [bx("ray", (0, y, .60), (7.4, .10, .05), PIR, .01) for y in (-1.35, -1.75)]; render("panel_sigorta", 980, 1320, 64)
    for on in (0, 1):
        plate(1.75, 2.5, .42, SED, .14, bev=.07); bx("yuva", (0, .05, .42), (.72, 1.30, .04), KOYU, .02); bx("mandal", (0, .33 if on else -.24, .62), (.56, .62, .46), SIY, .07, 4, (-24 if on else 24, 0, 0)); bx("isik", (0, 1.0, .43), (.40, .16, .06), YES if on else KIR, .02); render("salter" + ("_acik" if on else "_kapali"), 220, 300, 64)
    plate(6.4, .34, .10, KOYU, .16, bev=.03); [bx("cz", (x, .33, 0), (.035, .16 if i % 5 else .26, .02), SIY, 0) for i, x in enumerate(np.linspace(-3, 3, 21))]; render("surgu_ray", 700, 130, 48, .15); plate(6.4, .22, .10, AMB, .10, bev=.03); render("surgu_dolu", 700, 130, 32, 0); plate(.66, 1.02, .42, KIR, .16, bev=.12); [bx("tr", (0, y, .43), (.44, .05, .04), KOYU, .01) for y in (-.2, 0, .2)]; render("surgu_kol", 130, 150, 64)
    # cay bardagi (hatir) dolu/bos: yandan ince belli, alti kirmizi cizgili tabak
    def egri(p, n=10):
        p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
        for a in range(1, len(q) - 2):
            for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * q[a] + (q[a + 1] - q[a - 1]) * t + (2 * q[a - 1] - 5 * q[a] + 4 * q[a + 1] - q[a + 2]) * t * t + (3 * q[a] - q[a - 1] - 3 * q[a + 1] + q[a + 2]) * t ** 3))
        return np.array(o + [p[-1]])
    def dolgu(pts, mat, z, kal, bev):
        o = make_obj("b", np.array([(x, y, z) for x, y in pts]), [tuple(range(len(pts)))[::-1]], False); o.data.materials.append(mat); apply_mod(o, 'SOLIDIFY', thickness=kal); apply_mod(o, 'BEVEL', width=bev, segments=4, limit_method='ANGLE'); return o
    elips = lambda cx, cy, a, b: [(cx + a * math.cos(t), cy + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)[::-1]]
    ayna = lambda p: [(r, y) for r, y in p] + [(-r, y) for r, y in p[::-1]]
    for dolu in (1, 0):
        dolgu(elips(0, -.78, .68, .155), SED, .06, .08, .03); dolgu(elips(0, -.765, .60, .115), KIR, .09, .02, .005); dolgu(elips(0, -.760, .565, .098), SED, .11, .02, .005)
        prof = egri([(.29, -.80), (.385, -.62), (.40, -.40), (.31, -.06), (.265, .14), (.31, .44), (.40, .82)]); dolgu(ayna(prof), flat("camb" + str(dolu), col("E4EAE2") if dolu else col("AEBBB4"), .06, .02), .22, .10, .045)
        ic = prof[(prof[:, 1] > -.70) & (prof[:, 1] < (.56 if dolu else .74))]; ic = np.c_[ic[:, 0] - .055, ic[:, 1]]; dolgu(ayna(ic), flat("cayd" + str(dolu), col("A8330F") if dolu else col("7F8F88"), .08, .02), .28, .06, .03)
        pr = prof[(prof[:, 1] > -.52) & (prof[:, 1] < .46)]; dolgu(([(-r + .10, y) for r, y in pr] + [(-r + .155, y) for r, y in pr[::-1]])[::-1], BEY, .34, .01, .003); render("cay_dolu" if dolu else "cay_bos", 160, 210, 48, .3, off=(2, 4), blur=5)
    # banknot, bozuk, zarf, buyutec
    m = paper_mat("bank", col("9DB8A2"), None, 2); plate(3.0, 1.45, .02, m, .05, bev=.005); plate(2.76, 1.22, .02, paper_mat("bank2", col("7E9F8C"), None, 2), .04, .012, bev=.005); lathe("dr", [(0, .02), (.42, .02), (.43, 0)], (.55, 0, .03), m, 40); T("100", -.62, 0, .035, .62, MUR, .002); T("₺", .55, .0, .055, .62, MUR, .002); render("banknot", 330, 180, 48, .25, off=(1, 3), blur=5)
    lathe("para", [(0, .07), (.50, .07), (.56, .11), (.64, .11), (.68, .06), (.68, 0)], (0, 0, 0), PIR, 56); T("₺", 0, 0, .075, .92, PIR, .03, bev=.012); render("bozuk", 170, 170, 48, .3, off=(1, 4), blur=5)
    lathe("byt", [(.86, 0), (.86, .10), (.78, .18), (.70, .10), (.70, 0)], (-.3, .3, 0), PIR, 56); pipe("sap", [(.34, -.34, .08), (1.10, -1.10, .08)], .13, bpy.data.materials["siy"], 14); render("buyutec", 280, 280, 48, .3)
    plate(5.0, 3.1, .06, KRA, .10, bev=.03); o = make_obj("kp", np.array([(-2.46, 1.5, .07), (2.46, 1.5, .07), (0, -.35, .13)]), [(0, 2, 1)], False); o.data.materials.append(paper_mat("kra2", col("B0854F"), None, 1.3)); lathe("mhr", [(0, .10), (.30, .11), (.42, .08), (.45, 0)], (0, -.25, .12), KIR, 32); T("5", 0, -.25, .225, .44, KIR, .02, bev=.01); render("zarf", 560, 370, 48); plate(5.0, 3.1, .06, KRA, .10, bev=.03); plate(4.2, 1.9, .03, KAG, .04, .06, 0, 1.0, .01); plate(5.0, 2.2, .05, bpy.data.materials["kra2"], .10, .10, 0, -.45, .03); render("zarf_acik", 560, 470, 48)
    # is ilerleme cizelgesi zemini + kapi seridi
    plate(6.2, .62, .10, PIR, .16, bev=.04); plate(5.96, .38, .03, KOYU, .10, .08, bev=.01); render("cubuk", 660, 100, 48, .3, off=(1, 4), blur=5); plate(5.96, .36, .05, AMB, .09, bev=.02); render("cubuk_dolu", 660, 100, 32, 0)
