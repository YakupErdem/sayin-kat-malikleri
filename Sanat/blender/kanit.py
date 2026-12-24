"""Kanit simgeleri: oyundaki pismis esyalarin kendisi, tek isikta fotograf gibi. Televizyon burada modellenir."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arayuz_ortak import *
U = os.path.join(ROOT, "..", "SayinKatMalikleri", "Assets", "Sanat", "Ipucu"); [bpy.data.objects.remove(o) for o in list(sc.objects)]
w = bpy.data.worlds.get("w"); w.node_tree.nodes["Background"].inputs[1].default_value = .7
ESKI = dict(IP_erkek_ayakkabi="ayakkabi", IP_misafir_ayakkabi="misafir", IP_kargo_kutulari="kargo", IP_altin_bilezik="altin")
def cek(o, ad):
    for q in sc.objects: q.hide_render = q.type == 'MESH' and q is not o
    P = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]); c = (P.max(0) + P.min(0)) / 2; yon = np.array((-.50, -1.0, .52)); yon /= np.linalg.norm(yon); R = np.linalg.norm(P - c, axis=1).max()
    cm = cam(tuple(c + yon * R * 9), tuple(c), 50); cm.data.type = 'ORTHO'; bpy.context.view_layer.update(); M_ = np.array(cm.matrix_world.inverted()); q = P @ M_[:3, :3].T + M_[:3, 3]; mn, mx = q[:, :2].min(0), q[:, :2].max(0); m = cm.matrix_world; k = (mn + mx) / 2; cm.location = tuple(np.array(cm.location) + np.array(m.col[0][:3]) * k[0] + np.array(m.col[1][:3]) * k[1]); cm.data.ortho_scale = (mx - mn).max() * 1.20
    L = [area(tuple(c + np.array((-3, -4, 5.)) * R), tuple(c), 2.2 * R, 900 * R * R, (1, .90, .76)), area(tuple(c + np.array((4, -2, 2.)) * R), tuple(c), 3 * R, 220 * R * R, (.75, .86, 1))]
    f = f"{D}/kanit_{ad}.png"; n = 300; shot(f, cm, (n, n), 64); [bpy.data.objects.remove(l) for l in L if l]; [bpy.data.objects.remove(l) for l in list(sc.objects) if l.type in ('LIGHT', 'CAMERA')]
    im = bpy.data.images.load(f); a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n, n, 4)[::-1].copy(); bpy.data.images.remove(im); s = np.zeros((n, n), np.float32); s[7:, 4:] = a[:-7, :-4, 3]
    for ax in (0, 1):
        for _ in range(3): s = np.apply_along_axis(lambda r: np.convolve(r, np.ones(7) / 7, 'same'), ax, s)
    s *= .5; al = a[..., 3] + s * (1 - a[..., 3]); c_ = (a[..., :3] * a[..., 3:4] + np.array(rgb("1A0F10")) * (s * (1 - a[..., 3]))[..., None]) / np.maximum(al, 1e-5)[..., None]; o_ = bpy.data.images.new("o", n, n, alpha=True); o_.pixels.foreach_set(np.clip(np.dstack([c_, al]), 0, 1)[::-1].astype(np.float32).ravel()); o_.filepath_raw = f; o_.file_format = 'PNG'; o_.save(); bpy.data.images.remove(o_); log(ad)
for g in G.split(","):
    if g == "tv":
        M = palette_mats(); q = [bx("k", (0, 0, .42), (1.0, .34, .72), flat("tvk", col("2A2422"), .4, .1), .05, 4), bx("e", (0, -.172, .44), (.86, .02, .56), flat("cim", col("4F9A3C"), .35, .1), .01), bx("s", (0, -.185, .44), (.012, .004, .56), flat("bz", col("F4EFE2"), .6), 0), lathe("yv", [(.09, 0), (.10, .004), (.115, .004), (.12, 0)], (0, -.184, .44), bpy.data.materials["bz"], 32, 'Y'), bx("a", (0, 0, .04), (.5, .26, .08), flat("tva", col("4A3F38"), .5), .02)] + [pipe("an", [(s * .04, .02, .78), (s * .30, .02, 1.12)], .010, PIR, 8) for s in (-1, 1)] + [lathe("t", [(0, .03), (.03, .03), (.035, 0)], (x, -.185, .60), bpy.data.materials["amber"], 16, 'Y') for x in (-.2, .25)]
        for o in q: active(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        cek(join(q, "tv"), "tv"); continue
    x = "" if g == "0" else "_" + g; once = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f"{U}/Ipuclari{x}.fbx"); yeni = [o for o in bpy.data.objects if o not in once and o.type == 'MESH']; m = bpy.data.materials.new("mm" + g); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    for k, yer in (("A", "Base Color"), ("M", None), ("N", None)):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{U}/T_ipucu{x}_{k}.png"); t.image.colorspace_settings.name = "sRGB" if k == "A" else "Non-Color"
        if k == "A": nt.links.new(t.outputs[0], bs.inputs[yer])
        elif k == "M": sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(t.outputs[0], sp.inputs[0]); iv = nt.nodes.new("ShaderNodeMath"); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; nt.links.new(sp.outputs[1], iv.inputs[1]); nt.links.new(iv.outputs[0], bs.inputs["Roughness"])
        else: nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], bs.inputs["Normal"])
    for o in yeni: o.data.materials.clear(); o.data.materials.append(m)
    for o in yeni: cek(o, ESKI.get(o.name, o.name.replace("IP_", "")))
log("bitti")
