"""Yuvarlak emaye zeminde komsu portresi. blender -b <ad>_rig.blend --python portre.py"""
import bpy, sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import cam, area, shot, col
ad = os.path.basename(bpy.data.filepath).split("_")[0]; sc = bpy.context.scene; kit.sc = sc; D = os.path.join(kit.ROOT, "..", "SayinKatMalikleri", "Assets", "Resources", "Arayuz")
Z = dict(nurten="4C7C6C", necla="8E3B52", sukru="5C6B47", kaan="3A4C78", riza="A8562C", cevat="2F7F8C")[ad]; KE = dict(nurten=-14, necla=-10, sukru=-6, kaan=-4, riza=-12, cevat=-26)[ad]; AG = dict(nurten="gulus", necla="gulus", sukru="kapali", kaan="gulus", riza="kahkaha", cevat="gergin")[ad]
[bpy.data.objects.remove(o) for o in list(sc.objects) if o.type in ('LIGHT', 'CAMERA') or o.type == 'MESH' and not (o.name.startswith(("Agiz_", "Goz_")) or o.name.lower().startswith(ad))]
for o in sc.objects:
    if o.type == 'MESH': o.hide_render = o.name.startswith("Agiz_") and o.name != "Agiz_" + AG
    o.hide_viewport = False
A_ = os.path.join(kit.ROOT, "..", "SayinKatMalikleri", "Assets", "Sanat", ad.capitalize()); on = "T_Nurten_" if ad == "nurten" else f"T_{ad}_"
def mal(n, tex=None, nor=None, r=.6):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = r
    if tex: t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{A_}/{tex}")
    else: t = nt.nodes.new("ShaderNodeAttribute"); t.attribute_name = "Col"
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    if nor: q = nt.nodes.new("ShaderNodeTexImage"); q.image = bpy.data.images.load(f"{A_}/{nor}"); q.image.colorspace_settings.name = "Non-Color"; nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(q.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    if n == "kafa": b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Scale"].default_value = .02
    return m
MK, MG, MS, MZ = mal("kafa", on + "kafa_A.png", on + "kafa_N.png", .55), mal("govde", on + "govde_A.png", on + "govde_N.png", .8), mal("sus", None, None, .35), mal("goz", "T_Goz.png" if ad == "nurten" else on + "Goz.png", None, .08)
for o in sc.objects:
    if o.type == 'MESH':
        m = MZ if o.name.startswith("Goz") else MG if "Govde" in o.name else MS if "Susler" in o.name else MK
        for i in range(len(o.data.materials)): o.data.materials[i] = m
        if not o.data.materials: o.data.materials.append(m)
ar = next(o for o in sc.objects if o.type == 'ARMATURE'); ez = (ar.matrix_world @ ar.data.bones["goz_L"].head_local).z; kf = ar.pose.bones["kafa"]; kf.rotation_mode = 'XYZ'; kf.rotation_euler = (0, 0, math.radians(dict(nurten=6, necla=-8, sukru=0, kaan=9, riza=-6, cevat=7)[ad])); T = ez - .055
for t in 'LR': pb = ar.pose.bones['kapak_' + t]; Q = ar.data.bones['kapak_' + t].matrix_local.to_3x3(); from mathutils import Euler; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (Q.inverted() @ Euler((math.radians(KE), 0, 0)).to_matrix() @ Q).to_quaternion()
sc.world = bpy.data.worlds.new("wp"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.8, .85, .95, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .55
area((-1.6, -2.2, T + 1.5), (0, 0, T), 1.0, 62, (1, .88, .72)); area((1.9, -1.4, T + .4), (0, 0, T), 1.4, 16, (.7, .84, 1)); area((.9, 1.6, T + 1.0), (0, 0, T), .8, 46, (1, .82, .6))
sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; sc.render.engine = 'CYCLES'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .25
c = cam((.0, -4.2, T + .10), (0, 0, T), 50); c.data.type = 'ORTHO'; c.data.ortho_scale = .74; f = f"{D}/yuz_{ad}.png"; n = 420; shot(f, c, (n, n), 72)
im = bpy.data.images.load(f); a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n, n, 4)[::-1].copy(); y, x = np.mgrid[0:n, 0:n]; r = np.hypot(x - n / 2 + .5, y - n / 2 + .5); R = n * .455; daire = np.clip(R - r + .5, 0, 1); lin = np.array([int(Z[i:i + 2], 16) / 255 for i in (0, 2, 4)]); bg = lin * (1.18 - .42 * (y / n))[..., None] * (1 - .10 * np.clip((r / R), 0, 1) ** 3)[..., None]; isn = np.arctan2(y - n * .62, x - n / 2); bg *= (1 + .07 * (np.sin(isn * 12) > 0))[..., None]
kal = np.where(y < n * .5, 1.0, daire); pa = a[..., 3] * kal; al = pa + daire * (1 - pa); rgb = (a[..., :3] * pa[..., None] + bg * (daire * (1 - pa))[..., None]) / np.maximum(al, 1e-5)[..., None]; o = bpy.data.images.new("o", n, n, alpha=True); o.pixels.foreach_set(np.clip(np.dstack([rgb, al]), 0, 1)[::-1].astype(np.float32).ravel()); o.filepath_raw = f; o.file_format = 'PNG'; o.save(); print("PORTRE", ad)
