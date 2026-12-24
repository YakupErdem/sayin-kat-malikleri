"""arayuz.py ile ayni malzeme ve isik; arayuz2 buradan alir"""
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
