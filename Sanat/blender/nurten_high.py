"""Nurten Teyze: 2. asama, yuksek detayli model + malzeme/boyama."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import nurten_form as F

def img(name, srgb=True):
    im = bpy.data.images.get(name) or bpy.data.images.load(f"{TEX}/{name}.png"); im.name = name
    im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"; return im

def fingerprint(m, vec):
    """her hucrede ayri bir parmak izi girdabi"""
    vo = m.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 15; vo.inputs["Randomness"].default_value = 1; m.l(vec, vo.inputs["Vector"])
    sub = m.n("ShaderNodeVectorMath", operation='SUBTRACT'); m.l(vec, sub.inputs[0]); m.l(vo.outputs["Position"], sub.inputs[1])
    w = m.n("ShaderNodeTexWave", wave_type='RINGS', rings_direction='SPHERICAL'); m.l(sub.outputs[0], w.inputs["Vector"])
    w.inputs["Scale"].default_value = 82; w.inputs["Distortion"].default_value = 5; w.inputs["Detail"].default_value = 1; w.inputs["Detail Scale"].default_value = 14 / 82
    near = m.ramp(vo.outputs["Distance"], [(.18, 1), (.42, 0)])
    pick = m.ramp(m.noise(9, 1, vec=vec), [(.50, 0), (.60, 1)])
    return m.math('MULTIPLY', m.math('MULTIPLY', w.outputs[1], near), pick)

def clay(name, rough=.56, fp=.32, attr=True, base=None):
    m = Mat(name); o = m.coord()
    if attr: a = m.n("ShaderNodeAttribute", attribute_name="Col"); c = a.outputs[0]
    else: c = base
    n1 = m.noise(9, 5, vec=o); n2 = m.noise(70, 3, vec=o)
    c = m.mix(.55, c, m.ramp(n1, [(.30, (.80, .72, .72)), (.70, (1.08, 1.06, 1.02))]), 'MULTIPLY')
    c = m.mix(.35, c, m.ramp(n2, [(.35, .86), (.65, 1.06)]), 'MULTIPLY')
    pt = m.n("ShaderNodeNewGeometry").outputs["Pointiness"]
    c = m.mix(m.ramp(pt, [(.40, .75), (.485, 0)]), c, (.30, .10, .06), 'MIX')
    c = m.mix(m.ramp(pt, [(.53, 0), (.62, .28)]), c, (1, .84, .68), 'MIX')
    b = m.bump(m.noise(38, 4, .6, o), .30, .0022); b = m.bump(m.noise(170, 2, .5, o), .22, .0008, b)
    if fp: b = m.bump(fingerprint(m, o), fp, .0007, b)
    return m.set(c, m.ramp(n2, [(.3, rough - .08), (.7, rough + .10)]), b)

def weave(m, vec, period=.0042):
    k = .314 / period; w = []
    for ax in ('X', 'Z'):
        nd = m.n("ShaderNodeTexWave", wave_type='BANDS', bands_direction=ax); nd.inputs["Scale"].default_value = k; nd.inputs["Distortion"].default_value = .6
        nd.inputs["Detail Scale"].default_value = .15; m.l(vec, nd.inputs["Vector"]); w.append(nd.outputs[1])
    return m.math('MULTIPLY', w[0], w[1])

def cloth(name, image=None, base=None, tile=.42, attr=False, stripes=None, rough=.86, wv=.45, wrinkle=.35):
    m = Mat(name); o = m.coord()
    if image:
        mp = m.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile,) * 3; m.l(o, mp.inputs[0])
        t = m.n("ShaderNodeTexImage", image=img(image), projection='BOX', projection_blend=.12); m.l(mp.outputs[0], t.inputs[0]); c = t.outputs[0]
    else: c = m.mix(0, base, base)
    if attr: a = m.n("ShaderNodeAttribute", attribute_name="Col"); c = m.mix(1, c, a.outputs[0], 'MULTIPLY')
    wv_n = weave(m, o)
    c = m.mix(.30, c, m.ramp(wv_n, [(0, .74), (.5, 1.08)]), 'MULTIPLY')
    c = m.mix(.45, c, m.ramp(m.noise(7, 5, vec=o), [(.32, .78), (.68, 1.08)]), 'MULTIPLY')
    pt = m.n("ShaderNodeNewGeometry").outputs["Pointiness"]
    c = m.mix(m.ramp(pt, [(.42, .55), (.49, 0)]), c, (.42, .40, .46), 'MULTIPLY')
    c = m.mix(m.ramp(pt, [(.515, 0), (.58, .30)]), c, (1, .97, .9), 'SCREEN') if image != "yemeni" else c
    b = m.bump(m.noise(26, 4, .6, o, .6), wrinkle, .004); b = m.bump(wv_n, wv, .0011, b)
    m.set(c, rough, b); return m.m

def knit_mat(name, zlo, zhi):
    m = Mat(name); uv = m.n("ShaderNodeUVMap", uv_map="UVMap").outputs[0]
    t = m.n("ShaderNodeTexImage", image=img("orgu_renk")); h = m.n("ShaderNodeTexImage", image=img("orgu_h", False))
    m.l(uv, t.inputs[0]); m.l(uv, h.inputs[0]); o = m.coord()
    a = m.n("ShaderNodeAttribute", attribute_name="Col")
    c = m.mix(.5, t.outputs[0], m.ramp(m.noise(8, 4, vec=o), [(.3, .76), (.7, 1.1)]), 'MULTIPLY'); c = m.mix(1, c, a.outputs[0], 'MULTIPLY')
    c = m.mix(m.ramp(m.noise(420, 2, .7, o), [(.55, 0), (.75, .20)]), c, (.9, .72, .62))     # tuylenme
    b = m.bump(h.outputs[0], .95, .0055); b = m.bump(m.noise(300, 3, .7, o), .35, .0010, b)
    return m.set(c, .93, b)

def hairmat(name, c1, c2, k=1.0):
    m = Mat(name); o = m.coord(); mp = m.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (22 * k, 60 * k, 210 * k); m.l(o, mp.inputs[0])
    n = m.noise(1.0, 3, .6, mp.outputs[0]); c = m.mix(m.ramp(n, [(.35, 0), (.65, 1)]), c1, c2)
    pt = m.n("ShaderNodeNewGeometry").outputs["Pointiness"]; c = m.mix(m.ramp(pt, [(.42, .9), (.5, 0)]), c, tuple(np.array(c1) * .25))
    return m.set(c, .55, m.bump(n, .7, .0022))

def g(P, c, r): return np.exp(-((np.linalg.norm(P - V(*c), axis=-1) / r) ** 2))
def paint_skin(ob, kind):
    P = get_co(ob); M = F.mir(P); c = np.tile(col("DFA07A"), (len(P), 1))
    def to(w, h): nonlocal c; w = np.clip(w, 0, 1)[:, None]; c = c * (1 - w) + col(h) * w
    if kind == "head":
        to(.80 * g(M, (.112, -.150, 1.092), .046), "CE5F50"); to(.70 * g(P, (0, -.255, 1.130), .040), "CF6653"); to(.45 * g(M, (.036, -.205, 1.122), .026), "C65A4A")
        to(.45 * g(P, (0, -.165, 1.004), .034), "D07A62"); to(.55 * g(M, (.068, -.170, 1.158), .024), "B27468"); to(.40 * g(M, (.066, -.165, 1.225), .030), "C07E70")
        to(.30 * g(P, (0, -.18, 1.27), .06), "EBB48C"); to(.9 * g(P, (.084, -.166, 1.052), .0068), "6B3A2A")
        to(.35 * smoothstep(1.0, .93, P[:, 2]), "B87858")
    else:
        q = (P - V(*F.WR)) @ F.HF
        for a, b, e, r in F.FING: to(.60 * g(q, e, .020), "D4745C"); to(.35 * g(q, b, .014), "CB7660")
        to(.25 * g(q, (0, -.02, .06), .03), "C98468")
        for (a, b, e, r) in F.FING:          # tirnak
            n = np.array(e) + np.array((0, -.0118, .004)); to(.75 * (g(q, n, .0088) > .55), "F0C4B0")
    set_col(ob, c)

def rim_curve(n):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + .5 * 2 * np.pi / n; d = np.stack([.600 * np.cos(a), -np.ones(n), np.where(np.sin(a) > 0, .655, .560) * np.sin(a)], 1)
    lo, hi = np.zeros(n), np.full(n, .5); C = np.array((0, .115, 1.128))
    for _ in range(30):
        t = (lo + hi) / 2; ins = F._hood((C + d * t[:, None]).astype(np.float32), .033) < 0; lo = np.where(ins, t, lo); hi = np.where(ins, hi, t)
    return C + d * lo[:, None]

def oya():
    """yemeni kenari: igne oyasi cicekleri (dogrudan dusuk poligon geometri, tepe rengi)"""
    pts = rim_curve(400); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([pts, pts[:1]]), axis=0), axis=1))]; L = seg[-1]; N = int(L / .0165)
    vs, fs, cs = [], [], []; cols = ["D9566A", "F2E3C0", "E3A03A", "F2E3C0"]; ring = np.vstack([pts, pts[:1]])
    for i in range(N):
        s = (i + .5) * L / N; p = np.array([np.interp(s, seg, ring[:, k]) for k in range(3)]); p2 = np.array([np.interp((s + .003) % L, seg, ring[:, k]) for k in range(3)])
        if p[2] < .985 and abs(p[0]) < .07: continue
        tan = Vector(p2 - p).normalized(); out = Vector(p - np.array((0, .02, 1.128))).normalized(); inw = (Vector((0, -.05, 1.128)) - Vector(p)); inw = (inw - inw.dot(tan) * tan).normalized()
        nrm = (Vector((0, -1, 0)) * .75 + out * .5).normalized(); u = tan; w = nrm.cross(u).normalized(); u = w.cross(nrm)
        c0 = Vector(p) + nrm * .004 + inw * (.004 + .003 * (i % 2)); r = .0094 if i % 2 == 0 else .0068; base = len(vs); c = col(cols[i % 4]); rng = i * .7
        vs.append(c0 + nrm * .0022); cs.append(col("E9B64C") if i % 2 == 0 else col("5E8A5A"))
        S = 20
        for k in range(S):
            t = k / S * 2 * math.pi + rng; f = abs(math.cos(2.5 * k / S * 2 * math.pi)) ** .55; vs.append(c0 + (u * math.cos(t) + w * math.sin(t)) * r * (.46 + .54 * f) + nrm * (.0006 + .0026 * f)); cs.append(c * (.55 + .45 * f))
        for k in range(S): fs.append((base, base + 1 + k, base + 1 + (k + 1) % S))
    ob = make_obj("oya", np.array(vs), fs); set_col(ob, np.array(cs)); return ob

def buttons():
    vs, fs, cs = [], [], []; prof = [(0, .0030), (.0045, .0026), (.0085, .0046), (.0112, .0036), (.0118, .0006), (.0110, -.002)]
    for z in (.70, .635, .57, .505):
        x = .021 + .10 * max(.60 - z, 0) + .008; y = -.3
        for _ in range(400):
            if F.vest(np.array([[x, y, z]], np.float32))[0] < .0: break
            y += .0008
        e = .002; f = lambda dx, dz: F.vest(np.array([[x + dx, y, z + dz]], np.float32))[0]; n = Vector((f(e, 0) - f(-e, 0), -2.2 * e, f(0, e) - f(0, -e))).normalized(); q = n.to_track_quat('Z', 'Y').to_matrix(); b = len(vs); S = 14
        for i, (r, h) in enumerate(prof):
            for k in range(S): t = k / S * 2 * math.pi; vs.append(Vector((x, y, z)) + q @ Vector((r * math.cos(t), r * math.sin(t), h + .001))); cs.append(col("E9D6AE") * (.62 if i == 1 else 1))
        for i in range(len(prof) - 1):
            for k in range(S): fs.append((b + i * S + k, b + i * S + (k + 1) % S, b + (i + 1) * S + (k + 1) % S, b + (i + 1) * S + k)[::-1])
        for sx in (-1, 1):
            b = len(vs); o = Vector((x, y, z)) + q @ Vector((sx * .0026, 0, .0046))
            for k in range(6): t = k / 6 * 2 * math.pi; vs.append(o + q @ Vector((.0013 * math.cos(t), .0013 * math.sin(t), 0))); cs.append(col("5A3420"))
            fs.append(tuple(range(b, b + 6)))
    ob = make_obj("dugme", np.array(vs), fs); set_col(ob, np.array(cs)); return ob

def vcol_mat(name, rough):
    m = Mat(name); a = m.n("ShaderNodeAttribute", attribute_name="Col"); return m.set(a.outputs[0], rough)

def eye_texture(n=512):
    from desen import rgb
    X, Y = np.meshgrid((np.arange(n) + .5) / n * 2 - 1, (np.arange(n) + .5) / n * 2 - 1); r = np.hypot(X, Y); th = np.arctan2(Y, X)
    a = np.empty((n, n, 3), np.float32); a[:] = rgb("F6EEDC"); a = a * (1 - .16 * smoothstep(.55, 1, r))[..., None] + np.array([.05, .0, .0]) * smoothstep(.6, 1, r)[..., None]
    def lay(mask, c): nonlocal a; mask = np.clip(mask, 0, 1)[..., None]; a = a * (1 - mask) + np.asarray(c) * mask
    R = .47; e = n * .5
    streak = .5 + .5 * np.sin(th * 23 + 3 * np.sin(th * 5)) ; ir = rgb("6E4522") * (1 - streak[..., None] * .35) + rgb("B98240") * (streak * .55 * smoothstep(.2, .42, r))[..., None]
    lay((R - r) * e / 1.5 + .5, ir); lay(((R - r) * e / 1.5 + .5) * smoothstep(.38, .47, r), rgb("2E1A10")); lay((.255 - r) * e / 1.5 + .5, rgb("140C0A"))
    lay((.085 - np.hypot(X + .15, Y + .17)) * e / 1.5 + .5, (1, 1, 1)); lay(((.040 - np.hypot(X - .15, Y - .15)) * e / 1.5 + .5) * .7, (1, .95, .85))
    return np.clip(a, 0, 1)

def eye_obj(s):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=F.EYE_R, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0)); bpy.ops.object.transform_apply(rotation=True)
    o = bpy.context.object; o.name = "goz_L" if s > 0 else "goz_R"; o.data.shade_smooth(); uv = o.data.uv_layers[0]; co = get_co(o)
    for l in o.data.loops:
        p = co[l.vertex_index]; k = .5 / (F.EYE_R * 1.02) * (1.0 if p[1] < 0 else .0); q = (p[0], p[2]) if p[1] < 0 else (.98 * F.EYE_R, 0); uv.data[l.index].uv = (.5 + q[0] * .5 / (F.EYE_R * 1.02), .5 + q[1] * .5 / (F.EYE_R * 1.02))
    m = Mat("goz"); t = m.n("ShaderNodeTexImage", image=bpy.data.images.get("goz") or np_image("goz", eye_texture(), f"{TEX}/goz.png")); m.set(t.outputs[0], .09); o.data.materials.append(m.m)
    o.location = (s * F.EYE_C[0], F.EYE_C[1], F.EYE_C[2]); o.rotation_euler = (0, 0, math.radians(s * 5)); return o

def mirror(ob, name, move=None):
    c = copy_obj(ob, name); co = get_co(c); co[:, 0] *= -1; set_co(c, co); c.data.flip_normals(); c.location.x *= -1; return c

def mouth_high(name, mat, h=.0011):
    w = F.MOUTHS[name][0]; lo, hi = (-w - .014, -.215, F.MC[1] - .052), (w + .014, -.150, F.MC[1] + .034); fld = {}
    def fn(P):
        ds = F.mouth_fields(P, name); d = ds[0]
        for e in ds[1:]:
            if e is not None: d = np.minimum(d, e)
        return d
    v, q = mesh_sdf(fn, lo, hi, h); ob = make_obj("agiz_" + name, v, q); P = get_co(ob)
    # her tepe hangi parcaya ait: tek tek uzaklik
    gx = P[:, None, :].astype(np.float32)
    ds = []
    ys = F.surf_y(P[:, 0], P[:, 2])
    c = np.tile(col("BE5B55"), (len(P), 1)); wd, up, dn, lip, teeth, tongue = F.MOUTHS[name]
    if dn is not None:
        x, z = P[:, 0], P[:, 2] - F.MC[1]; t = np.clip(x / wd, -1, 1); line = np.linspace(-1, 1, 41)
        dl = np.min(np.hypot(x[:, None] - line * wd, z[:, None] - up(line)), 1); dl = np.minimum(dl, np.min(np.hypot(x[:, None] - line * wd, z[:, None] - dn(line)), 1))
        inside = (z < up(t)) & (z > dn(t)) & (np.abs(x) < wd) & (dl > lip * .82 * (.55 + .55 * np.sqrt(1 - t * t)))
        c[inside] = col("3A1214")
        if teeth: k = inside & (z > up(t) - .0125) & (P[:, 1] < ys - .0012); c[k] = col("F1E4C6"); k2 = k & (x > .0135 * .5) & (x < .0135 * 1.5); c[k2] = col("E2A93A")
        if tongue: r = ((x / (wd * .64)) ** 2 + ((z - dn(np.zeros(1))[0] - .003) / .0135) ** 2) < 1; c[inside & r] = col("CF6A66")
    set_col(ob, c); ob.data.materials.append(mat); return ob

def build_high(only=None):
    hi = {}
    M = dict(kafa=lambda: clay("m_ten"), el=lambda: bpy.data.materials.get("m_ten") or clay("m_ten"), yemeni=lambda: cloth("m_yemeni", "yemeni", tile=.30, wrinkle=.22, wv=.35, attr=True), dugum=lambda: bpy.data.materials.get("m_yemeni"),
             sac=lambda: hairmat("m_sac", col("7E3516"), col("C56A34")), kas=lambda: hairmat("m_kas", col("3E2519"), col("7A4A30"), 2.4), elbise=lambda: cloth("m_basma", "basma", tile=.46), yelek=lambda: knit_mat("m_orgu", 0, 0),
             kol=lambda: cloth("m_bluz", base=col("E7D7B8"), attr=True, wrinkle=.5), bacak=lambda: cloth("m_corap", base=col("A87C60"), wv=.6), ayak=lambda: cloth("m_patik", base=col("F0E4CB"), attr=True, wv=.9), taban=lambda: clay("m_taban", .7, 0, False, col("5B3726")),
             terlik=lambda: cloth("m_kece", base=col("8E3038"), attr=True, rough=.95), kapak=lambda: clay("m_kapak", .55, .15, False, col("D08B6E")))
    for p in [k for k in F.PARTS if not only or k in only]:
        v, q = F.build(p); ob = make_obj(p, v, q); P = get_co(ob); ob.data.materials.append(M[p]())
        if p == "kafa": paint_skin(ob, "head")
        elif p == "el": paint_skin(ob, "hand")
        elif p in ("yemeni", "dugum"):
            c = np.ones((len(P), 3))
            if p == "yemeni": r = F.rim(P); band = lambda a, b: np.clip(np.minimum(r - a, b - r) / .0026 + .5, 0, 1)[:, None]; w = band(.0125, .0180); c = c * (1 - w) + w * col("C9565E") / col("F1E7D2"); w = band(.0235, .0260); c = c * (1 - w) + w * col("4E7E9A") / col("F1E7D2")
            set_col(ob, c)
        elif p == "yelek":
            cyl_uv(ob, (0, 0)); uv = ob.data.uv_layers[0]; a = np.empty(len(ob.data.loops) * 2, np.float32); uv.data.foreach_get("uv", a); a = a.reshape(-1, 2); a[:, 1] = (a[:, 1] - .452) / (.052 * 8.6); uv.data.foreach_set("uv", a.ravel())
            pat = (F.vest_open(P) < .024) & (P[:, 1] < .0); c = np.ones((len(P), 3)); c[pat] = (.52, .42, .50); set_col(ob, c)
        elif p == "kol":
            ax = (F.WR - F.SH) / np.linalg.norm(F.WR - F.SH); t = (P - V(*F.SH)) @ ax; s = (np.abs(((np.arctan2(P[:, 1] - .0, (P[:, 0] - F.SH[0]) * ax[2] - (P[:, 2] - F.SH[2]) * ax[0])) * 9 / np.pi) % 1 - .5) < .09)
            c = np.ones((len(P), 3)); c[s] = (.62, .52, .55); set_col(ob, c)
        elif p == "ayak":
            k = np.floor((P[:, 2] + .35 * P[:, 1]) / .011).astype(int) % 4; cc = np.array([(1, 1, 1), (.72, .22, .20), (1, 1, 1), (.22, .42, .40)]); set_col(ob, cc[k])
        elif p == "terlik":
            Q = F.mir(P); q2 = (Q - V(.093, -.040, 0)) @ rot(0, 0, 8); d = np.hypot(q2[:, 0], q2[:, 1] + .062); th = np.arctan2(q2[:, 0], q2[:, 1] + .062); fl = (d < .022 * (.68 + .32 * np.cos(th * 6))) & (q2[:, 2] > .03); c = np.ones((len(P), 3)); c[fl] = np.array(col("EBD3A0")) / col("8E3038"); c[(d < .0055) & (q2[:, 2] > .03)] = np.array(col("D98F2E")) / col("8E3038"); set_col(ob, c)
        if p == "kapak": ob.location = F.EYE_C; ob.rotation_euler = (math.radians(-14), 0, 0)
        hi[p] = ob
    log("yuksek model hazir"); return hi

def preview_set(hi, mouth="kapali"):
    lipm = clay("m_dudak", .42, 0); hi["agiz_" + mouth] = mouth_high(mouth, lipm)
    for p in ("kol", "el", "kas", "kapak"):
        if p in hi: o = mirror(hi[p], p + "_R"); o.rotation_euler = hi[p].rotation_euler
    o = oya(); o.data.materials.append(vcol_mat("m_oya", .8)); b = buttons(); b.data.materials.append(vcol_mat("m_dugme", .3)); eye_obj(1); eye_obj(-1)

if __name__ == "__main__":
    sc = reset(); mode = sys.argv[-1]
    if mode == "agiz":
        hi = build_high(["kafa", "kas", "kapak"]); lipm = clay("m_dudak", .42, 0)
        for p in ("kas", "kapak"): o = mirror(hi[p], p + "_R"); o.rotation_euler = hi[p].rotation_euler
        eye_obj(1); eye_obj(-1); studio((0, 0, 1.1), .8); c = cam((-.25, -2.0, 1.16), (0, 0, 1.13), 150); c.data.shift_y = 0; ms = []
        for n in F.MOUTHS:
            for o in ms: o.hide_render = True
            o = mouth_high(n, lipm); ms.append(o); shot(f"{PREV}/_a_{n}.png", c, (380, 420), 20)
        ims = [bpy.data.images.load(f"{PREV}/_a_{n}.png") for n in F.MOUTHS]; A = [np.array(i.pixels[:]).reshape(420, 380, 4)[::-1, :, :3] for i in ims]
        np_image("g", np.vstack([np.hstack(A[:4]), np.hstack(A[4:])]), f"{PREV}/agizlar.png"); [os.remove(f"{PREV}/_a_{n}.png") for n in F.MOUTHS]
    else:
        hi = build_high(); bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/nurten_high.blend"); preview_set(hi, "gulus"); studio((0, 0, .8), 1.0)
        bpy.ops.mesh.primitive_plane_add(size=8); bpy.context.object.data.materials.append(Mat("z").set(col("B9AF9C"), .8))
        shot(f"{PREV}/high_yuz.png", cam((-.35, -2.4, 1.2), (0, 0, 1.12), 110), (800, 900), 40); shot(f"{PREV}/high_genel.png", cam((-.9, -3.6, 1.05), (0, 0, .74), 78), (750, 1000), 40)
