"""Ortak modelleme araclari: SDF ile kil gibi yontma, yuzey cikarma, retopo, UV, bake, onizleme."""
import bpy, bmesh, math, os, sys, time
import numpy as np
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(ROOT, "doku")
PREV = os.path.join(ROOT, "onizleme")

# ---------------------------------------------------------------- palet (tek renk kaynagi)
HEX = dict(
    krem="EADFC8", mint="86A48C", ceviz="7B4A2C", karo="CDBFA6", bordo="A23B3F",
    golge="3B4A5C", amber="F2A93B", ten="E0A27C", kina="A4502A", basma="35506B",
    yemeni="F3EAD6", pirinc="C79A45", corap="B48A6C", gul="D9656A", yaprak="5E8059",
)

def srgb2lin(c):
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def col(name_or_hex):
    h = HEX.get(name_or_hex, name_or_hex)
    return srgb2lin([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

# ---------------------------------------------------------------- sdf
def V(*a): return np.array(a, dtype=np.float32)

def sphere(P, c, r): return np.linalg.norm(P - V(*c), axis=-1) - r

def rot(rx=0, ry=0, rz=0):
    m = Matrix.Rotation(math.radians(rz), 3, 'Z') @ Matrix.Rotation(math.radians(ry), 3, 'Y') @ Matrix.Rotation(math.radians(rx), 3, 'X')
    return np.array(m, dtype=np.float32)

def ellipsoid(P, c, r, R=None):
    q = P - V(*c)
    if R is not None: q = q @ R
    r = V(*r)
    k0 = np.linalg.norm(q / r, axis=-1)
    k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)

def cone(P, a, b, ra, rb):
    """iki ucu farkli kalinlikta yuvarlak kapsul"""
    a, b = V(*a), V(*b)
    ba = b - a
    h = np.clip(((P - a) @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(P - a - h[..., None] * ba, axis=-1) - (ra + (rb - ra) * h)

def box(P, c, half, r=0.0, R=None):
    q = P - V(*c)
    if R is not None: q = q @ R
    q = np.abs(q) - (V(*half) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r

def tube(P, pts, radii, k=0.0):
    d = None
    for i in range(len(pts) - 1):
        e = cone(P, pts[i], pts[i + 1], radii[i], radii[i + 1])
        d = e if d is None else (np.minimum(d, e) if k == 0 else smin(d, e, k))
    return d

def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25

def smax(a, b, k): return -smin(-a, -b, k)
def ssub(a, b, k): return smax(a, -b, k)

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def curve_pts(ctrl, n=16):
    """Catmull-Rom"""
    c = np.array(ctrl, dtype=np.float64)
    c = np.vstack([2 * c[0] - c[1], c, 2 * c[-1] - c[-2]])
    out = []
    seg = len(c) - 3
    for i in range(seg):
        p0, p1, p2, p3 = c[i:i + 4]
        m = max(2, n // seg)
        for j in range(m + (1 if i == seg - 1 else 0)):
            t = j / m
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return np.array(out)

_rng = np.random.RandomState(7)
_lat = _rng.rand(32, 32, 32).astype(np.float32)

def vnoise(P, scale, seed=0):
    q = P * scale + seed * 11.37 + 100.0
    i = np.floor(q).astype(np.int64); f = (q - i).astype(np.float32)
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * _lat[(i[..., 0] + dx) & 31, (i[..., 1] + dy) & 31, (i[..., 2] + dz) & 31]
    return out * 2 - 1

def fbm(P, scale, oct=3, seed=0):
    s, a = 0, 0.5
    for o in range(oct):
        s = s + a * vnoise(P, scale * 2 ** o, seed + o); a *= 0.5
    return s

# ---------------------------------------------------------------- yuzey aglari
def mesh_sdf(fn, lo, hi, h):
    lo, hi = np.array(lo, dtype=np.float32), np.array(hi, dtype=np.float32)
    n = np.ceil((hi - lo) / h).astype(int) + 1
    ax = [lo[i] + np.arange(n[i], dtype=np.float32) * h for i in range(3)]
    F = np.empty(tuple(n), dtype=np.float32)
    step = 24
    for s in range(0, n[0], step):
        X, Y, Z = np.meshgrid(ax[0][s:s + step], ax[1], ax[2], indexing='ij')
        F[s:s + step] = fn(np.stack([X, Y, Z], -1))
    for ax_ in range(3):                      # alan sinirinda agi kapat: hep manifold
        for e_ in (0, -1):
            sl = [slice(None)] * 3; sl[ax_] = e_; F[tuple(sl)] = np.maximum(F[tuple(sl)], h * .5)
    return surface_nets(F, lo, h)

def surface_nets(F, lo, h):
    S = F < 0
    c = np.zeros(tuple(np.array(F.shape) - 1), dtype=np.int8)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                c += S[dx:F.shape[0] - 1 + dx, dy:F.shape[1] - 1 + dy, dz:F.shape[2] - 1 + dz]
    act = np.argwhere((c > 0) & (c < 8))
    idx = np.full(c.shape, -1, dtype=np.int64)
    idx[act[:, 0], act[:, 1], act[:, 2]] = np.arange(len(act))
    acc = np.zeros((len(act), 3)); cnt = np.zeros(len(act))
    corners = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]
    val = {q: F[act[:, 0] + q[0], act[:, 1] + q[1], act[:, 2] + q[2]] for q in corners}
    for a in corners:
        for ax in range(3):
            if a[ax] == 0:
                b = list(a); b[ax] = 1; b = tuple(b)
                fa, fb = val[a], val[b]
                m = (fa < 0) != (fb < 0)
                t = np.where(m, fa / np.where(m, fa - fb, 1), 0)
                p = np.array(a, dtype=np.float64)[None] + t[:, None] * (np.array(b) - np.array(a))
                acc[m] += p[m]; cnt[m] += 1
    verts = (acc / cnt[:, None] + act) * h + lo
    quads = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        sl0 = [slice(None)] * 3; sl1 = [slice(None)] * 3
        sl0[ax] = slice(0, -1); sl1[ax] = slice(1, None)
        A, B = S[tuple(sl0)], S[tuple(sl1)]
        e = np.argwhere(A != B)
        e = e[(e[:, u] > 0) & (e[:, v] > 0) & (e[:, u] < F.shape[u] - 1) & (e[:, v] < F.shape[v] - 1)]
        inside = A[e[:, 0], e[:, 1], e[:, 2]]
        def cell(du, dv):
            q = e.copy(); q[:, u] -= du; q[:, v] -= dv
            return idx[q[:, 0], q[:, 1], q[:, 2]]
        q = np.stack([cell(1, 1), cell(0, 1), cell(0, 0), cell(1, 0)], 1)
        q[~inside] = q[~inside][:, ::-1]
        quads.append(q)
    return verts, np.vstack(quads)

# ---------------------------------------------------------------- blender nesneleri
def make_obj(name, verts, faces, smooth=True, coll=None):
    me = bpy.data.meshes.new(name)
    verts = np.asarray(verts, dtype=np.float32)
    if isinstance(faces, np.ndarray):
        k = faces.shape[1]
        me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.ravel())
        me.loops.add(faces.size); me.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
        me.polygons.add(len(faces)); me.polygons.foreach_set("loop_start", np.arange(0, faces.size, k, dtype=np.int32))
        me.update(calc_edges=True)
    else:
        me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if smooth: me.shade_smooth()
    return ob

def get_co(ob):
    a = np.empty(len(ob.data.vertices) * 3, dtype=np.float32); ob.data.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def set_co(ob, co):
    ob.data.vertices.foreach_set("co", np.asarray(co, dtype=np.float32).ravel()); ob.data.update()
def get_no(ob):
    a = np.empty(len(ob.data.vertices) * 3, dtype=np.float32); ob.data.vertices.foreach_get("normal", a); return a.reshape(-1, 3)

def displace(ob, d): set_co(ob, get_co(ob) + get_no(ob) * np.asarray(d)[:, None])

def set_col(ob, rgb, name="Col"):
    at = ob.data.color_attributes.get(name) or ob.data.color_attributes.new(name, 'FLOAT_COLOR', 'POINT')
    n = len(ob.data.vertices)
    a = np.ones((n, 4), dtype=np.float32); a[:, :3] = rgb
    at.data.foreach_set("color", a.ravel())

def cyl_uv(ob, center=(0, 0), su=1.0, sv=1.0, name="UVMap"):
    """silindirik uv; dikis yuzey bazinda duzeltilir"""
    me = ob.data; uv = me.uv_layers.get(name) or me.uv_layers.new(name=name)
    co = get_co(ob); li = np.empty(len(me.loops), dtype=np.int32); me.loops.foreach_get("vertex_index", li)
    ls = np.empty(len(me.polygons), dtype=np.int32); me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(len(me.polygons), dtype=np.int32); me.polygons.foreach_get("loop_total", lt)
    ang = np.arctan2(co[:, 0] - center[0], co[:, 1] - center[1]) / (2 * np.pi) + 0.5
    u = ang[li]; first = np.repeat(u[ls], lt); u = u - np.round(u - first)
    out = np.stack([u * su, co[li, 2] * sv], 1).astype(np.float32)
    uv.data.foreach_set("uv", out.ravel()); return uv

def active(ob):
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob

def apply_mod(ob, type_, **kw):
    active(ob); m = ob.modifiers.new("m", type_)
    for k, v in kw.items(): setattr(m, k, v)
    bpy.ops.object.modifier_apply(modifier=m.name)

def join(obs, name):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; ob.name = name; ob.data.name = name
    return ob

def copy_obj(ob, name):
    c = ob.copy(); c.data = ob.data.copy(); c.name = name; bpy.context.scene.collection.objects.link(c); return c

# ---------------------------------------------------------------- malzeme
class Mat:
    """Kisa node yazimi"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.nt = s.m.node_tree; s.bsdf = s.nt.nodes["Principled BSDF"]; s.out = s.nt.nodes["Material Output"]
    def n(s, t, **kw):
        nd = s.nt.nodes.new(t)
        for k, v in kw.items():
            if k.startswith("i_"):
                key = k[2:].replace("_", " "); nd.inputs[int(key) if key.isdigit() else key].default_value = v
            else: setattr(nd, k, v)
        return nd
    def l(s, a, b): s.nt.links.new(a, b); return s
    def math(s, op, a, b=0.0):
        nd = s.n("ShaderNodeMath", operation=op)
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)): nd.inputs[i].default_value = x
            else: s.l(x, nd.inputs[i])
        return nd.outputs[0]
    def mix(s, fac, a, b, blend='MIX'):
        nd = s.n("ShaderNodeMix", data_type='RGBA', blend_type=blend)
        for sock, x in ((nd.inputs[0], fac), (nd.inputs[6], a), (nd.inputs[7], b)):
            if hasattr(x, "links"): s.l(x, sock)
            elif isinstance(x, (int, float)): sock.default_value = x
            else: sock.default_value = (*x[:3], 1)
        return nd.outputs[2]
    def ramp(s, fac, stops):
        nd = s.n("ShaderNodeValToRGB"); s.l(fac, nd.inputs[0]); e = nd.color_ramp.elements
        while len(e) < len(stops): e.new(0.5)
        for el, (p, c) in zip(e, stops):
            el.position = p; el.color = (c, c, c, 1) if isinstance(c, (int, float)) else (*c[:3], 1)
        return nd.outputs[0]
    def coord(s, out="Object"): return s.n("ShaderNodeTexCoord").outputs[out]
    def noise(s, scale, detail=4, rough=0.55, vec=None, dist=0.0):
        nd = s.n("ShaderNodeTexNoise"); nd.inputs["Scale"].default_value = scale; nd.inputs["Detail"].default_value = detail
        nd.inputs["Roughness"].default_value = rough; nd.inputs["Distortion"].default_value = dist
        s.l(vec if vec is not None else s.coord(), nd.inputs["Vector"]); return nd.outputs[0]
    def bump(s, height, strength=0.3, dist=0.002, prev=None):
        nd = s.n("ShaderNodeBump"); nd.inputs["Strength"].default_value = strength; nd.inputs["Distance"].default_value = dist
        s.l(height, nd.inputs["Height"])
        if prev is not None: s.l(prev, nd.inputs["Normal"])
        return nd.outputs[0]
    def edge(s, r=.006, lo=.02, hi=.16):
        """disbukey+icbukey kenar maskesi (bevel dugumu)"""
        b = s.n("ShaderNodeBevel", samples=6); b.inputs["Radius"].default_value = r; g = s.n("ShaderNodeNewGeometry"); d = s.n("ShaderNodeVectorMath", operation='DOT_PRODUCT'); s.l(b.outputs[0], d.inputs[0]); s.l(g.outputs["Normal"], d.inputs[1])
        return s.ramp(s.math('SUBTRACT', 1.0, d.outputs["Value"]), [(lo, 0), (hi, 1)])
    def cavity(s, dist=.03, lo=.35, hi=.85):
        a = s.n("ShaderNodeAmbientOcclusion", samples=8); a.inputs["Distance"].default_value = dist; return s.ramp(a.outputs["AO"], [(lo, 1), (hi, 0)])
    def set(s, base=None, rough=None, normal=None, **kw):
        for key, x in (("Base Color", base), ("Roughness", rough), ("Normal", normal)):
            if x is None: continue
            if hasattr(x, "links"): s.l(x, s.bsdf.inputs[key])
            elif key == "Base Color": s.bsdf.inputs[key].default_value = (*x[:3], 1)
            else: s.bsdf.inputs[key].default_value = x
        for k, v in kw.items(): s.bsdf.inputs[k.replace("_", " ")].default_value = v
        return s.m

def np_image(name, arr, path=None, srgb=True):
    """arr: (h,w,3|4) 0..1, ust satir once. srgb=True ise degerler sRGB kodludur"""
    h, w = arr.shape[:2]
    a = np.ones((h, w, 4), dtype=np.float32); a[..., :arr.shape[2]] = arr
    im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=False)
    im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    im.pixels.foreach_set(a[::-1].ravel()); im.update()
    if path: im.filepath_raw = path; im.file_format = 'PNG'; im.save()
    else: im.pack()
    return im

# ---------------------------------------------------------------- sahne ve render
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    sc.cycles.device = 'GPU'; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    return sc

def cam(loc, target, lens=70):
    c = bpy.data.cameras.new("cam"); c.lens = lens; o = bpy.data.objects.new("cam", c)
    bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def area(loc, target, size, power, color=(1, 1, 1)):
    l = bpy.data.lights.new("a", 'AREA'); l.size = size; l.energy = power; l.color = color
    o = bpy.data.objects.new("a", l); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def studio(center=(0, 0, 0.8), s=1.0):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.36, 0.42, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.45
    c = Vector(center)
    area(c + Vector((-1.6, -2.0, 1.7)) * s, c, 0.9 * s, 75 * s * s, (1, .86, .68))
    area(c + Vector((2.0, -1.2, .4)) * s, c, 1.6 * s, 16 * s * s, (.62, .76, 1))
    area(c + Vector((1.0, 1.8, 1.5)) * s, c, .7 * s, 60 * s * s, (1, .8, .55))

def shot(path, camera, res=(700, 900), samples=48):
    sc = bpy.context.scene; sc.camera = camera; sc.render.resolution_x, sc.render.resolution_y = res
    sc.cycles.samples = samples; sc.render.filepath = path; bpy.ops.render.render(write_still=True)

T0 = time.time()
def log(*a): print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)
