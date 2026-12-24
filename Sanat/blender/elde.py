"""Elde tutulanlar: durbun, parfum sisesi (pompali), telefon ahizesi. Tepe renkli tek malzeme."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ipucu import *
sc = reset(); D = os.path.join(ROOT, "..", "SayinKatMalikleri", "Assets", "Sanat", "Ipucu"); mt = bpy.data.materials.new("M_ek")
def vc(o, c, k=.10): active(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); P = get_co(o); n = get_no(o); set_col(o, np.clip(np.tile(np.array(col(c)), (len(P), 1)) * (1 + k * np.sin(P[:, 0] * 260 + P[:, 2] * 310) + .16 * n[:, 2])[:, None], 0, 1)); o.data.materials.clear(); o.data.materials.append(mt); return o
q = []; m0 = flat("g", (.5, .5, .5), .5)
for s in (-1, 1): q += [vc(lathe("tp", [(0, .150), (.046, .150), (.050, .144), (.050, .092), (.038, .060), (.032, -.010), (.026, -.030), (.026, -.045), (.030, -.050), (.030, -.066), (.018, -.066), (0, -.060)][::-1], (s * .066, 0, 0), m0, 26, 'Y'), "4F5B3A"), vc(lathe("mr", [(0, .012), (.026, .008), (.040, 0)], (s * .066, 0, 0), m0, 24, 'Y'), "3E6E8E"), vc(pipe("bz", [(s * .066 + .0475 * math.cos(a), 0, .0475 * math.sin(a)) for a in np.linspace(0, 6.2832, 29)], .0045, m0, 6), "C4933E")]
for o in q: o.data.transform(__import__("mathutils").Matrix.Identity(4))
def don(o, tersi): P = get_co(o); P[:, 1] = -P[:, 1] if tersi else P[:, 1]; set_co(o, P)
for o in q:
    P = get_co(o)
    if o.name.startswith("mr"): P[:, 1] = -.152 - np.abs(P[:, 1])
    elif o.name.startswith("bz"): P[:, 1] -= .148
    set_co(o, P); active(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
q += [vc(bx("kp", (0, -.03, .008), (.085, .070, .022), m0, .007), "4F5B3A"), vc(lathe("nt", [(0, -.030), (.014, -.030), (.016, -.02), (.016, .02), (.014, .030), (0, .030)], (0, -.005, .022), m0, 18, 'Y'), "2A2422")]; a = join(q, "EL_durbun")
q = [vc(lathe("ss", [(0, -.045), (.026, -.045), (.040, -.036), (.044, -.010), (.036, .022), (.016, .034), (.013, .040), (.013, .050), (0, .050)], (0, 0, 0), m0, 28), "E79AB0", .06), vc(lathe("bs", [(.016, .040), (.019, .044), (.019, .060), (.012, .064), (0, .064)], (0, 0, 0), m0, 24), "C4933E"), vc(lathe("agz", [(0, -.030), (.006, -.030), (.008, -.012), (.008, 0), (0, 0)], (0, -.012, .056), m0, 14, 'Y'), "C4933E"), vc(pipe("hrt", [(0, .016, .056), (0, .036, .052), (.004, .052, .030)], .004, m0, 8, 12), "8E3B52"), vc(lathe("pmp", [(0, -.026), (.014, -.020), (.022, 0), (.014, .020), (0, .026)], (.004, .058, .008), m0, 20), "8E3B52"), vc(bx("et", (0, -.043, -.012), (.034, .004, .022), m0, .002), "F0E5CA")]; b = join(q, "EL_parfum")
q = [vc(pipe("sp", [(0, .016, -.080), (0, .030, -.045), (0, .034, 0), (0, .030, .045), (0, .016, .080)], .0155, m0, 14, 24), "E7D9BE", .05)] + [vc(lathe("kl", [(0, -.026), (.030, -.026), (.034, -.020), (.032, -.004), (.020, .010), (0, .012)], (0, .006, s * .084), m0, 26, 'Y'), "E7D9BE", .05) for s in (-1, 1)] + [vc(pipe("kb", [(0, .02, -.100), (.02, .03, -.150), (-.02, .05, -.200), (.02, .06, -.26), (0, .08, -.34)], .0045, m0, 8, 40), "8E3B52")]; c = join(q, "EL_ahize")
for o in (a, b, c): apply_mod(o, 'TRIANGULATE')
log({o.name: (len(o.data.polygons), [round(x, 3) for x in o.dimensions]) for o in (a, b, c)}); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in (a, b, c)]; bpy.ops.export_scene.fbx(filepath=f"{D}/Elde.fbx", use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', use_space_transform=True, bake_space_transform=True, mesh_smooth_type='FACE', colors_type='SRGB' if False else 'LINEAR', bake_anim=False)
b.location.x = .25; c.location.x = -.25; studio((0, 0, 0), .4); m = Mat("vv"); at = m.n("ShaderNodeVertexColor"); at.layer_name = "Col"; m.set(at.outputs[0], .4)
for o in (a, b, c): o.data.materials.clear(); o.data.materials.append(m.m)
shot(f"{PREV}/elde.png", cam((-.5, -1.3, .5), (0, 0, 0), 62), (900, 500), 24)
