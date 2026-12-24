"""Nurten Teyze: 4. asama, iskelet + agirlik + FBX. Butun kemikler yukari bakar; dinlenme eksenleri karakter eksenidir."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import nurten_form as F, nurten_high as H
sc = reset(); D = os.path.join(ROOT, "..", "SayinKatMalikleri", "Assets", "Sanat", "Nurten")
for g in ("kafa", "govde"):
    with bpy.data.libraries.load(f"{ROOT}/nurten_low_{g}.blend") as (a, b): b.objects = [n for n in a.objects if n.startswith("lo_")]
    for o in b.objects: sc.collection.objects.link(o)
O = {o.name[3:]: o for o in sc.objects}; mk, mg = bpy.data.materials.new("M_Nurten_Kafa"), bpy.data.materials.new("M_Nurten_Govde"); mv = bpy.data.materials.new("M_Nurten_Susler"); me_ = bpy.data.materials.new("M_Nurten_Goz")
KAFA = {"kafa", "yemeni", "dugum", "sac", "kas", "kapak"}
for n, o in O.items(): o.data.materials.clear(); o.data.materials.append(mk if n in KAFA or n.startswith("agiz") else mg)
def baked(o): active(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for n in ("kas", "kapak", "kol", "el"):
    if n == "kapak": O[n].location = F.EYE_C; O[n].rotation_euler = (0, 0, 0)      # acik poz: kapak ekvatorda
    baked(O[n]); O[n + "_R"] = H.mirror(O[n], "lo_" + n + "_R")
oy = H.oya(); oy.data.materials.append(mv); bt = H.buttons(); bt.data.materials.append(mv); O["oya"], O["dugme"] = oy, bt
for s, n in ((1, "goz_L"), (-1, "goz_R")): e = H.eye_obj(s); baked(e); e.data.materials.clear(); e.data.materials.append(me_); O[n] = e

SH, EL, WR = F.SH, F.EL, F.WR; HF = F.HF; fk = WR + HF @ np.array((0, 0, .072)); tk = WR + HF @ np.array((.030, .010, .022)); ix = WR + HF @ np.array((.031, 0, .070))
B = {"kok": ((0, 0, 0), None), "kalca": ((0, .01, .42), "kok"), "govde": ((0, .015, .56), "kalca"), "gogus": ((0, .015, .74), "govde"), "kafa": ((0, .015, .92), "gogus"), "etek": ((0, 0, .50), "kalca")}
for s, t in ((1, "L"), (-1, "R")):
    m = lambda p: (s * p[0], p[1], p[2])
    B[f"kol_{t}"] = (m(SH), "gogus"); B[f"onkol_{t}"] = (m(EL), f"kol_{t}"); B[f"el_{t}"] = (m(WR), f"onkol_{t}"); B[f"parmak_{t}"] = (m(fk), f"el_{t}"); B[f"isaret_{t}"] = (m(ix), f"el_{t}"); B[f"bas_{t}"] = (m(tk), f"el_{t}")
    B[f"bacak_{t}"] = (m((.09, .012, .32)), "kalca"); B[f"ayak_{t}"] = (m((.09, .012, .09)), f"bacak_{t}"); B[f"goz_{t}"] = (m(F.EYE_C), "kafa"); B[f"kapak_{t}"] = (m(F.EYE_C), "kafa"); B[f"kas_{t}"] = (m((.066, -.170, 1.252)), "kafa"); B[f"ucu_{t}"] = (m((.030, -.180, .925)), "kafa")
arm = bpy.data.armatures.new("Nurten_iskelet"); rig = bpy.data.objects.new("Nurten_iskelet", arm); sc.collection.objects.link(rig); active(rig); bpy.ops.object.mode_set(mode='EDIT')
for n, (p, _) in B.items(): b = arm.edit_bones.new(n); b.head = p; b.tail = (p[0], p[1], p[2] + .06); b.roll = 0
for n, (_, q) in B.items():
    if q: arm.edit_bones[n].parent = arm.edit_bones[q]
bpy.ops.object.mode_set(mode='OBJECT')

def weights(ob, W):
    for n, w in W.items():
        w = np.asarray(w, float); g = ob.vertex_groups.new(name=n)
        for i in np.nonzero(w > .004)[0]: g.add([int(i)], float(w[i]), 'REPLACE')
def norm(W): s = sum(W.values()) + 1e-9; return {k: v / s for k, v in W.items()}
def body_w(P):
    z = P[:, 2]; g = smoothstep(.50, .62, z); c = smoothstep(.64, .80, z); return dict(kalca=(1 - g), govde=g * (1 - c), gogus=g * c)
for n, o in O.items():
    if n.startswith("agiz") or n.startswith("goz_") : continue
    P = get_co(o); one = np.ones(len(P)); z = P[:, 2]; t = "R" if n.endswith("_R") else "L"; Q = P * np.array((-1 if t == "R" else 1, 1, 1))
    if n in ("kafa", "sac", "oya"): W = {"kafa": one}
    elif n == "yemeni": k = smoothstep(.862, .925, z); W = {"kafa": k, "gogus": 1 - k}
    elif n == "dugum": u = smoothstep(.930, .885, z); W = {"kafa": 1 - u, "ucu_L": u * (P[:, 0] > 0), "ucu_R": u * (P[:, 0] <= 0)}
    elif n.startswith("kas"): W = {f"kas_{t}": one}
    elif n.startswith("kapak"): W = {f"kapak_{t}": one}
    elif n in ("yelek", "dugme"): W = body_w(P); W["etek"] = 0 * one
    elif n == "elbise": W = body_w(P); e = smoothstep(.52, .34, z); W = {k: v * (1 - e) for k, v in W.items()}; W["etek"] = e
    elif n.startswith("kol"):
        ax1 = (EL - SH) / np.linalg.norm(EL - SH); ax2 = (WR - EL) / np.linalg.norm(WR - EL); s1 = (Q - SH) @ ax1; bis = (ax1 + ax2) / np.linalg.norm(ax1 + ax2); f = smoothstep(-.042, .042, (Q - EL) @ bis); c = smoothstep(.030, -.045, s1) * .75; W = {f"kol_{t}": (1 - f) * (1 - c), f"onkol_{t}": f, "gogus": (1 - f) * c}
    elif n.startswith("el") and n != "elbise":
        q = (Q - WR) @ HF; a = smoothstep(-.050, -.005, q[:, 2]); fi = smoothstep(.060, .084, q[:, 2]) ; th = smoothstep(.030, .046, q[:, 0] + .25 * q[:, 1]) * smoothstep(.098, .080, q[:, 2]) * (q[:, 2] > .012); isx = smoothstep(.0195, .0225, q[:, 0]); fi = fi * (1 - th)
        W = {f"onkol_{t}": 1 - a, f"el_{t}": a * (1 - fi) * (1 - th), f"parmak_{t}": a * fi * (1 - isx), f"isaret_{t}": a * fi * isx, f"bas_{t}": a * th}
    elif n in ("bacak", "ayak", "taban", "terlik"):
        l = P[:, 0] > 0; W = {}
        for s, tt in ((l, "L"), (~l, "R")): k = smoothstep(.15, .09, z) if n in ("bacak", "ayak") else one; W[f"bacak_{tt}"] = s * (1 - k); W[f"ayak_{tt}"] = s * k
    weights(o, norm(W))
def attach(o): m = o.modifiers.new("Armature", 'ARMATURE'); m.object = rig; o.parent = rig
for o in O.values():
    if "Col" in o.data.color_attributes and o.name not in ("oya", "dugme"): o.data.color_attributes.remove(o.data.color_attributes["Col"])
for o in O.values():
    if not o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
kf = join([O[n] for n in ("kafa", "yemeni", "sac", "dugum", "kas", "kas_R", "kapak", "kapak_R")], "Nurten_Kafa"); gv = join([O[n] for n in ("elbise", "yelek", "kol", "kol_R", "el", "el_R", "bacak", "ayak", "taban", "terlik")], "Nurten_Govde"); ss = join([O["oya"], O["dugme"]], "Nurten_Susler")
for o in (kf, gv, ss): attach(o)
for n, o in O.items():
    if n.startswith("agiz") or n.startswith("goz_"):
        bone = "kafa" if n.startswith("agiz") else n; o.name = ("Agiz_" + n[5:]) if n.startswith("agiz") else ("Goz_" + n[4:]); weights(o, {bone: np.ones(len(o.data.vertices))}); attach(o)
log("ucgen", sum(len(p.vertices) - 2 for o in sc.objects if o.type == 'MESH' for p in o.data.polygons), "kemik", len(B))
# agirlik kontrolu: bossuz tepe var mi
for o in sc.objects:
    if o.type == 'MESH':
        bad = sum(1 for v in o.data.vertices if not v.groups); assert bad == 0, (o.name, bad)
bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/nurten_rig.blend")
for o in sc.objects: o.select_set(True)
bpy.ops.export_scene.fbx(filepath=f"{D}/Nurten.fbx", use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', use_tspace=True, add_leaf_bones=False, bake_anim=False, colors_type='LINEAR', primary_bone_axis='Y', secondary_bone_axis='X')
if "poz" in sys.argv:       # deformasyon testi + dokulu gorunum
    for m, g in ((mk, "kafa"), (mg, "govde")):
        k = Mat("t"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        for s, c in (("A", "Base Color"), ("N", "Normal")):
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{D}/T_Nurten_{g}_{s}.png")
            if s == "N": t.image.colorspace_settings.name = "Non-Color"; nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
            else: nt.links.new(t.outputs[0], b.inputs[c])
        b.inputs["Roughness"].default_value = .7
    mv.use_nodes = True; a = mv.node_tree.nodes.new("ShaderNodeAttribute"); a.attribute_name = "Col"; mv.node_tree.links.new(a.outputs[0], mv.node_tree.nodes["Principled BSDF"].inputs[0]); me_.use_nodes = True; t = me_.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images["goz"]; me_.node_tree.links.new(t.outputs[0], me_.node_tree.nodes["Principled BSDF"].inputs[0]); me_.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .1
    for o in sc.objects:
        if o.name.startswith("Agiz_"): o.hide_render = o.name != "Agiz_kahkaha"
    def R(b, x=0, y=0, z=0):          # karakter ekseninde donus
        pb = rig.pose.bones[b]; Q = arm.bones[b].matrix_local.to_3x3(); from mathutils import Euler; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (Q.inverted() @ Euler([math.radians(v) for v in (x, y, z)]).to_matrix() @ Q).to_quaternion()
    for t in "LR": R(f"kapak_{t}", -14)
    studio((0, 0, .8), 1.0); bpy.ops.mesh.primitive_plane_add(size=8); bpy.context.object.data.materials.append(Mat("z").set(col("B9AF9C"), .8)); c = cam((-.8, -3.6, 1.05), (0, 0, .74), 78); shot(f"{PREV}/rig_dinlenme.png", c, (600, 800), 32)
    # bir el belde, digeri isaret; kafa egik
    R("kol_L", 0, 18, -20); R("onkol_L", -20, 95, 30); R("kol_R", -50, 30, 0); R("onkol_R", -75, 0, -20); R("parmak_R", -80); R("kafa", 6, 9, -14); R("gogus", 4, -5, 6); R("kapak_R", 14); R("kas_L", 0, 14, 0); shot(f"{PREV}/rig_poz.png", c, (600, 800), 32)
