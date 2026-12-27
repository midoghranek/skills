"""Skerra Crossing: one 3D scene, two states.
usage: python scene.py day|night [width] [samples] [out.png]
The sea level against the road is the data: day = 0.9 m below, night = 1.4 m above.
"""
import sys, math, json, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, noise
from bpy_extras.object_utils import world_to_camera_view

MODE = sys.argv[1] if len(sys.argv) > 1 else "day"
W = int(sys.argv[2]) if len(sys.argv) > 2 else 260
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 24
OUT = sys.argv[4] if len(sys.argv) > 4 else f"test-{MODE}.png"
H = round(W * 844 / 390)
NIGHT = MODE == "night"
WATER_Z = 1.4 if NIGHT else -0.9
random.seed(7); rng = np.random.default_rng(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection

# ---------------------------------------------------------------- helpers
def new_obj(name, verts, faces, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    if mat: me.materials.append(mat)
    return ob

def mat_new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out

def N(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n

def L(nt, a, b): nt.links.new(a, b)

def principled(nt, out, **kw):
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    for k, v in kw.items(): p.inputs[k].default_value = v
    L(nt, p.outputs[0], out.inputs[0])
    return p

def ramp(nt, fac, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    els = r.color_ramp.elements
    while len(els) < len(stops): els.new(0.5)
    for e, (pos, c) in zip(els, stops):
        e.position = pos; e.color = (*c, 1) if len(c) == 3 else c
    L(nt, fac, r.inputs[0]); return r

def bump(nt, height, strength=0.5, dist=0.1, normal=None):
    b = N(nt, "ShaderNodeBump"); b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = dist
    L(nt, height, b.inputs["Height"])
    if normal: L(nt, normal, b.inputs["Normal"])
    return b

def noise_tex(nt, scale, detail=8, rough=0.6, vec=None, dist=0.0):
    n = N(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough; n.inputs["Distortion"].default_value = dist
    if vec: L(nt, vec, n.inputs["Vector"])
    return n

def emit_mat(name, color, strength):
    m, nt, out = mat_new(name)
    e = N(nt, "ShaderNodeEmission"); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength
    L(nt, e.outputs[0], out.inputs[0]); return m

def simple_mat(name, color, rough=0.6, **kw):
    m, nt, out = mat_new(name); principled(nt, out, **{"Base Color": (*color, 1), "Roughness": rough, **kw}); return m

def smoothstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- road path
P = [np.array(p, float) for p in [(-1, -70), (-15, 40), (-26, 150), (22, 236)]]
def bez(t):
    t = np.asarray(t)[..., None]
    return ((1 - t) ** 3) * P[0] + 3 * ((1 - t) ** 2) * t * P[1] + 3 * (1 - t) * t * t * P[2] + t ** 3 * P[3]
TS = np.linspace(0, 1, 420)
PATH = bez(TS)
seg = np.linalg.norm(np.diff(PATH, axis=0), axis=1)
SLEN = np.concatenate([[0], np.cumsum(seg)])
TAN = np.gradient(PATH, axis=0); TAN /= np.linalg.norm(TAN, axis=1)[:, None]
NRM = np.stack([TAN[:, 1], -TAN[:, 0]], axis=1)  # right-hand side

def road_z(y):
    y = np.asarray(y, float)
    return 4.2 * smoothstep((-y + 6) / 50.0) + 7.0 * smoothstep((y - 188) / 46.0)
ROADZ = road_z(PATH[:, 1])

# ---------------------------------------------------------------- materials
def m_sand():
    m, nt, out = mat_new("sand")
    geo = N(nt, "ShaderNodeNewGeometry"); sep = N(nt, "ShaderNodeSeparateXYZ"); L(nt, geo.outputs["Position"], sep.inputs[0])
    n1 = noise_tex(nt, 0.35, 6, 0.6)
    zz = N(nt, "ShaderNodeMath", operation="ADD"); L(nt, sep.outputs["Z"], zz.inputs[0])
    mm = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, n1.outputs["Fac"], mm.inputs[0]); mm.inputs[1].default_value = 0.18
    L(nt, mm.outputs[0], zz.inputs[1])
    # wet -> damp -> dry sand -> shore turf
    colr = ramp(nt, N(nt, "ShaderNodeMapRange").outputs[0], [])
    mr = colr.inputs[0].links[0].from_node
    L(nt, zz.outputs[0], mr.inputs["Value"]); mr.inputs["From Min"].default_value = -1.3; mr.inputs["From Max"].default_value = 6.0
    def pz(z): return (z + 1.3) / 7.3
    els = colr.color_ramp.elements
    stops = [(pz(-1.2), (0.10, 0.075, 0.05)), (pz(-0.72), (0.17, 0.125, 0.08)), (pz(-0.35), (0.36, 0.27, 0.17)),
             (pz(1.6), (0.33, 0.25, 0.16)), (pz(2.6), (0.09, 0.085, 0.045)), (pz(5), (0.06, 0.075, 0.03))]
    while len(els) < len(stops): els.new(0.5)
    for e, (p_, c) in zip(els, stops): e.position = p_; e.color = (*c, 1)
    rr = N(nt, "ShaderNodeMapRange"); L(nt, zz.outputs[0], rr.inputs["Value"])
    rr.inputs["From Min"].default_value = -0.9; rr.inputs["From Max"].default_value = -0.45
    rr.inputs["To Min"].default_value = 0.1; rr.inputs["To Max"].default_value = 0.72
    # ripples
    wv = N(nt, "ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 2.2; wv.inputs["Distortion"].default_value = 5.0
    wv.inputs["Detail"].default_value = 3; wv.inputs["Detail Scale"].default_value = 0.6
    n2 = noise_tex(nt, 14, 6, 0.7)
    b1 = bump(nt, wv.outputs["Fac"], 0.22, 0.05); b2 = bump(nt, n2.outputs["Fac"], 0.25, 0.02, b1.outputs[0])
    p = principled(nt, out)
    L(nt, colr.outputs[0], p.inputs["Base Color"]); L(nt, rr.outputs[0], p.inputs["Roughness"]); L(nt, b2.outputs[0], p.inputs["Normal"])
    return m

def m_water():
    m, nt, out = mat_new("water")
    n1 = noise_tex(nt, 2.4 if NIGHT else 1.6, 5, 0.55); n2 = noise_tex(nt, 9.0, 4, 0.6)
    b1 = bump(nt, n1.outputs["Fac"], 0.16 if NIGHT else 0.12, 0.15); b2 = bump(nt, n2.outputs["Fac"], 0.12 if NIGHT else 0.06, 0.03, b1.outputs[0])
    p = principled(nt, out, **{"Base Color": (0.55, 0.75, 0.72, 1) if not NIGHT else (0.3, 0.5, 0.6, 1), "Roughness": 0.015,
                               "IOR": 1.333, "Transmission Weight": 1.0})
    L(nt, b2.outputs[0], p.inputs["Normal"])
    return m

def m_rock(name="rock", tide=True):
    m, nt, out = mat_new(name)
    geo = N(nt, "ShaderNodeNewGeometry"); sep = N(nt, "ShaderNodeSeparateXYZ"); L(nt, geo.outputs["Position"], sep.inputs[0])
    nsep = N(nt, "ShaderNodeSeparateXYZ"); L(nt, geo.outputs["Normal"], nsep.inputs[0])
    # strata: stretch noise along z
    mp = N(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.06, 0.06, 0.5); L(nt, geo.outputs["Position"], mp.inputs[0])
    ns = noise_tex(nt, 1.0, 10, 0.65, mp.outputs[0], 0.6)
    nf = noise_tex(nt, 1.3, 10, 0.7)
    vor = N(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); vor.inputs["Scale"].default_value = 0.22
    base = ramp(nt, ns.outputs["Fac"], [(0.3, (0.035, 0.03, 0.028)), (0.5, (0.12, 0.10, 0.085)), (0.68, (0.24, 0.20, 0.16)), (0.8, (0.30, 0.27, 0.22))])
    # lichen / turf on up-facing surfaces
    up = N(nt, "ShaderNodeMapRange"); L(nt, nsep.outputs["Z"], up.inputs["Value"]); up.inputs["From Min"].default_value = 0.72; up.inputs["From Max"].default_value = 0.9
    hz = N(nt, "ShaderNodeMapRange"); L(nt, sep.outputs["Z"], hz.inputs["Value"]); hz.inputs["From Min"].default_value = 5.0; hz.inputs["From Max"].default_value = 9.0
    upm = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, up.outputs[0], upm.inputs[0]); L(nt, hz.outputs[0], upm.inputs[1])
    turfc = ramp(nt, nf.outputs["Fac"], [(0.35, (0.05, 0.07, 0.02)), (0.7, (0.13, 0.13, 0.04))])
    mix1 = N(nt, "ShaderNodeMixRGB"); L(nt, upm.outputs[0], mix1.inputs[0]); L(nt, base.outputs[0], mix1.inputs[1]); L(nt, turfc.outputs[0], mix1.inputs[2])
    # tide band: dark weed below the high-water mark
    td = N(nt, "ShaderNodeMapRange"); L(nt, sep.outputs["Z"], td.inputs["Value"])
    td.inputs["From Min"].default_value = 1.6; td.inputs["From Max"].default_value = 2.6; td.inputs["To Min"].default_value = 1.0; td.inputs["To Max"].default_value = 0.0
    mix2 = N(nt, "ShaderNodeMixRGB"); L(nt, td.outputs[0], mix2.inputs[0]); L(nt, mix1.outputs[0], mix2.inputs[1]); mix2.inputs[2].default_value = (0.022, 0.026, 0.014, 1)
    rg = N(nt, "ShaderNodeMapRange"); L(nt, td.outputs[0], rg.inputs["Value"]); rg.inputs["To Min"].default_value = 0.75; rg.inputs["To Max"].default_value = 0.22
    b1 = bump(nt, ns.outputs["Fac"], 0.9, 1.2); b2 = bump(nt, vor.outputs["Distance"], 0.5, 0.6, b1.outputs[0]); b3 = bump(nt, nf.outputs["Fac"], 0.5, 0.25, b2.outputs[0])
    p = principled(nt, out)
    L(nt, mix2.outputs[0], p.inputs["Base Color"]); L(nt, rg.outputs[0], p.inputs["Roughness"]); L(nt, b3.outputs[0], p.inputs["Normal"])
    return m

def m_asphalt():
    m, nt, out = mat_new("asphalt")
    uv = N(nt, "ShaderNodeUVMap"); sep = N(nt, "ShaderNodeSeparateXYZ"); L(nt, uv.outputs[0], sep.inputs[0])
    n1 = noise_tex(nt, 0.25, 6, 0.65); n2 = noise_tex(nt, 30, 4, 0.7)
    base = ramp(nt, n1.outputs["Fac"], [(0.3, (0.03, 0.034, 0.045)), (0.7, (0.07, 0.076, 0.09))])
    # edge lines only (u in 0..1 across), worn
    a = N(nt, "ShaderNodeMath", operation="ABSOLUTE"); s = N(nt, "ShaderNodeMath", operation="SUBTRACT"); L(nt, sep.outputs[0], s.inputs[0]); s.inputs[1].default_value = 0.5
    L(nt, s.outputs[0], a.inputs[0])
    e1 = N(nt, "ShaderNodeMath", operation="GREATER_THAN"); L(nt, a.outputs[0], e1.inputs[0]); e1.inputs[1].default_value = 0.405
    e2 = N(nt, "ShaderNodeMath", operation="LESS_THAN"); L(nt, a.outputs[0], e2.inputs[0]); e2.inputs[1].default_value = 0.435
    em = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, e1.outputs[0], em.inputs[0]); L(nt, e2.outputs[0], em.inputs[1])
    wear = N(nt, "ShaderNodeMapRange"); L(nt, n2.outputs["Fac"], wear.inputs["Value"]); wear.inputs["From Min"].default_value = 0.35; wear.inputs["From Max"].default_value = 0.6
    em2 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, em.outputs[0], em2.inputs[0]); L(nt, wear.outputs[0], em2.inputs[1])
    mix = N(nt, "ShaderNodeMixRGB"); L(nt, em2.outputs[0], mix.inputs[0]); L(nt, base.outputs[0], mix.inputs[1]); mix.inputs[2].default_value = (0.5, 0.48, 0.42, 1)
    # wet patches -> glossy
    rr = ramp(nt, n1.outputs["Fac"], [(0.35, (0.5,) * 3), (0.62, (0.85,) * 3)] if not NIGHT else [(0.35, (0.2,) * 3), (0.62, (0.55,) * 3)])
    b = bump(nt, n2.outputs["Fac"], 0.3, 0.02)
    p = principled(nt, out, **{"Specular IOR Level": 0.5 if NIGHT else 0.0})   # wet and mirror-like by night; by day matt, or the low sun glazes it the colour of the sand
    L(nt, mix.outputs[0], p.inputs["Base Color"]); L(nt, rr.outputs[0], p.inputs["Roughness"]); L(nt, b.outputs[0], p.inputs["Normal"])
    return m

M_SAND, M_WATER, M_ROCK, M_ASPH = m_sand(), m_water(), m_rock(), m_asphalt()
M_WHITE = simple_mat("limewash", (0.72, 0.70, 0.66), 0.55)
M_DARK = simple_mat("darkmetal", (0.02, 0.022, 0.025), 0.4, Metallic=0.6)
M_SLATE = simple_mat("slate", (0.035, 0.04, 0.05), 0.5)
M_TIMBER = simple_mat("timber", (0.05, 0.035, 0.022), 0.8)
M_RED = simple_mat("oxide", (0.30, 0.035, 0.02), 0.5)
M_GLASS, _nt, _o = mat_new("glass"); principled(_nt, _o, **{"Base Color": (1, 1, 1, 1), "Roughness": 0.0, "Transmission Weight": 1.0, "IOR": 1.45})
M_WINDOW = emit_mat("window", (1.0, 0.55, 0.2), 36.0 if NIGHT else 0.0) if NIGHT else simple_mat("windowday", (0.02, 0.025, 0.03), 0.1)
M_MARK = emit_mat('marker', (1.0, 0.72, 0.35), 150.0)
M_LAMP = emit_mat("lamp", (1.0, 0.86, 0.6), 4000.0 if NIGHT else 6.0)

# ---------------------------------------------------------------- tidal flats + mainland shore
def build_terrain():
    nx, ny = 460, 620
    xs = np.linspace(-300, 300, nx); ys = np.linspace(-110, 520, ny)
    X, Y = np.meshgrid(xs, ys)
    pts = np.stack([X.ravel(), Y.ravel()], 1)
    # distance to road centreline
    sub = PATH[::6]
    d = np.full(len(pts), 1e9); zi = np.zeros(len(pts))
    for i in range(0, len(pts), 40000):
        dd = np.linalg.norm(pts[i:i + 40000, None, :] - sub[None], axis=2)
        d[i:i + 40000] = dd.min(1)
        zi[i:i + 40000] = road_z(sub[dd.argmin(1), 1])
    d = d.reshape(X.shape); zi = zi.reshape(X.shape)
    # sand bars: warped sums of sines, long axis roughly across the tide flow
    wx = X + 14 * np.sin(Y * 0.021 + 1.3) + 9 * np.sin(X * 0.017 + Y * 0.013)
    wy = Y + 12 * np.sin(X * 0.019 + 0.7)
    bars = np.zeros_like(X)
    for k in range(9):
        ang = rng.uniform(-0.5, 0.5) + (0.35 if k % 2 else -0.2); f = rng.uniform(0.018, 0.11); ph = rng.uniform(0, 6.28)
        bars += np.sin((wx * math.cos(ang) + wy * math.sin(ang)) * f * 6.28 / 6.0 + ph) * (0.42 / (1 + k * 0.55))
    bars /= 1.6
    h = -0.93 + 0.50 * bars - 0.0024 * np.clip(d - 25, 0, 400)
    h += 0.5 * np.exp(-(d / 9.0) ** 2)                      # apron along the causeway
    # mainland shore
    shore = smoothstep((-Y + 7 + 10 * np.sin(X * 0.03) + 0.05 * np.abs(X)) / 55.0)
    lump = np.sin(X * 0.11 + 2) * np.sin(Y * 0.13) * 0.5 + np.sin(X * 0.31) * np.sin(Y * 0.27 + 1) * 0.25
    h = h * (1 - shore) + shore * (5.2 + lump * 1.4)
    k = smoothstep((d - 4.5) / 9.0) * 0 + smoothstep((d - 4.5) / 9.0)
    h = np.where(zi > 0.3, (zi - 0.45) * (1 - k) + h * k, h)
    verts = np.stack([X.ravel(), Y.ravel(), h.ravel()], 1)
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    return new_obj("flats", verts, faces, M_SAND)

def build_road():
    hw, sh = 2.9, 6.2
    vr, fr, uv = [], [], []
    ve, fe = [], []
    for i, (p, n, z, s) in enumerate(zip(PATH, NRM, ROADZ, SLEN)):
        l = p - n * hw; r = p + n * hw
        vr += [(l[0], l[1], z + 0.02), (r[0], r[1], z + 0.02)]; uv += [(0, s / 6), (1, s / 6)]
        lo = p - n * sh; ro = p + n * sh
        ve += [(lo[0], lo[1], z - 2.4), (l[0] - n[0] * 0.5, l[1] - n[1] * 0.5, z - 0.12), (l[0], l[1], z + 0.02),
               (r[0], r[1], z + 0.02), (r[0] + n[0] * 0.5, r[1] + n[1] * 0.5, z - 0.12), (ro[0], ro[1], z - 2.4)]
        if i:
            a = 2 * (i - 1); fr.append((a, a + 1, a + 3, a + 2))
            b = 6 * (i - 1)
            for k in (0, 1, 3, 4): fe.append((b + k, b + k + 1, b + k + 7, b + k + 6))
    road = new_obj("road", vr, fr, M_ASPH)
    ul = road.data.uv_layers.new(name="UVMap")
    for lp in road.data.loops: ul.data[lp.index].uv = uv[lp.vertex_index]
    new_obj("embankment", ve, fe, m_rock("rock_bank"))

# ---------------------------------------------------------------- rocks
def rock_mesh(name, seed, sub=3):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    off = Vector((seed * 13.1, seed * 7.7, seed * 3.3))
    for v in bm.verts:
        p = v.co.copy()
        c = noise.voronoi(p * 1.4 + off, distance_metric='DISTANCE', exponent=2.5)[0]
        f = noise.fractal(p * 1.2 + off, 1.0, 2.0, 4)
        v.co = p * (0.72 + 0.5 * (c[1] - c[0]) + 0.22 * f)
        v.co.z *= 0.7
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
    me.materials.append(M_ROCK); return me

def scatter_rocks():
    vars_ = [rock_mesh(f"rk{i}", i + 1) for i in range(5)]
    def put(x, y, z, s, sq=1.0):
        ob = bpy.data.objects.new("rock", random.choice(vars_)); col.objects.link(ob)
        ob.location = (x, y, z); ob.scale = (s * random.uniform(0.8, 1.3), s * random.uniform(0.8, 1.3), s * sq * random.uniform(0.7, 1.1))
        ob.rotation_euler = (random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), random.uniform(0, 6.28))
    # armour stone on both flanks of the causeway
    for i in range(4, len(PATH) - 6, 1):
        p, n, z = PATH[i], NRM[i], ROADZ[i]
        for side in (-1, 1):
            for row in range(3):
                if random.random() < 0.82:
                    off = 3.5 + row * 1.0 + random.uniform(-0.3, 0.3)
                    q = p + n * side * off + TAN[i] * random.uniform(-0.5, 0.5)
                    put(q[0], q[1], z - 0.25 - row * 0.62 + random.uniform(-0.1, 0.1), random.uniform(0.45, 0.85))
    # skerries off the island and loose stones on the flats
    for _ in range(46):
        a = random.uniform(0, 6.28); r = random.uniform(58, 120)
        x, y = ISLAND[0] + math.cos(a) * r * 1.1, ISLAND[1] + math.sin(a) * r * 0.8
        s = random.uniform(1.5, 6.5) * (1.4 if r < 80 else 1)
        put(x, y, -1.3 + s * 0.15, s, 0.8)
    for _ in range(140):
        x = random.uniform(-120, 110); y = random.uniform(-25, 190)
        put(x, y, -1.15, random.uniform(0.25, 0.9), 0.6)
    # shore boulders in the foreground
    for _ in range(90):
        x = random.uniform(-60, 60); y = random.uniform(-62, -8)
        if abs(x - float(np.interp(y, PATH[:, 1], PATH[:, 0]))) < 5: continue
        zt = ground_z(x, y)
        put(x, y, zt + 0.1, random.uniform(0.4, 1.6), 0.7)

def ground_z(x, y):
    hit, loc, *_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, 200)), Vector((0, 0, -1)))
    return loc.z if hit else 0.0

# ---------------------------------------------------------------- island
ISLAND = (30.0, 292.0)
def build_island():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1.0)
    R = Vector((76, 56, 40))
    for v in bm.verts:
        d = v.co.normalized()
        p = Vector((d.x * R.x, d.y * R.y, d.z * R.z))
        q = p * 0.02
        big = noise.fractal(q * 1.6 + Vector((3, 1, 7)), 1.0, 2.1, 5)
        cell = noise.voronoi(p * 0.045, distance_metric='DISTANCE', exponent=2.5)[0]
        crag = (cell[1] - cell[0])
        ridged = 1 - abs(noise.fractal(Vector((q.x * 3, q.y * 3, q.z * 9)) + Vector((9, 2, 4)), 1.0, 2.0, 5))
        s = 0.78 + 0.26 * big + 0.34 * crag + 0.07 * ridged
        p = p * s
        # steep sea cliffs: push mid heights outward, flatten the top into a plateau
        cap = 11 + 21 * smoothstep_f((p.x + 20) / 60.0)
        if p.z > cap: p.z = cap + (p.z - cap) * 0.3
        p.z += 2.2 * noise.noise(Vector((p.x * 0.03, p.y * 0.03, 0.0)))
        # stepped ledges
        k = p.z / 3.2; p.z = (math.floor(k) + smoothstep_f((k - math.floor(k)) * 1.6)) * 3.2 * 0.6 + p.z * 0.4
        v.co = p
    me = bpy.data.meshes.new("island"); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(M_ROCK)
    ob = bpy.data.objects.new("island", me); col.objects.link(ob); ob.location = (ISLAND[0], ISLAND[1], -5.0)
    return ob

def smoothstep_f(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- built things
def lathe(name, profile, mat, segs=40, loc=(0, 0, 0)):
    verts, faces = [], []
    for (r, z) in profile:
        for s in range(segs):
            a = 2 * math.pi * s / segs; verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(profile) - 1):
        for s in range(segs):
            a = i * segs + s; b = i * segs + (s + 1) % segs
            faces.append((a, b, b + segs, a + segs))
    ob = new_obj(name, verts, faces, mat); ob.location = loc
    em = ob.modifiers.new("e", "EDGE_SPLIT"); em.split_angle = math.radians(40)
    return ob

def box(name, size, loc, mat, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.object; ob.name = name; ob.scale = size; ob.rotation_euler.z = rot
    ob.data.materials.append(mat); return ob

def cyl(name, r, h, loc, mat, v=12):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v, location=(loc[0], loc[1], loc[2] + h / 2))
    ob = bpy.context.object; ob.name = name; ob.data.materials.append(mat)
    for p in ob.data.polygons: p.use_smooth = True
    ob.modifiers.new("e", "EDGE_SPLIT").split_angle = math.radians(40)
    return ob

def house(x, y, z, w, d, h, rot, lit=True):
    box("house", (w, d, h), (x, y, z + h / 2 - 0.6), M_WHITE, rot)
    # pitched roof
    hw, hd, rh = w / 2 + 0.25, d / 2 + 0.25, d * 0.42
    v = [(-hw, -hd, 0), (hw, -hd, 0), (hw, hd, 0), (-hw, hd, 0), (-hw, 0, rh), (hw, 0, rh)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
    r = new_obj("roof", v, f, M_SLATE, smooth=False); r.location = (x, y, z + h - 0.6); r.rotation_euler.z = rot
    c, s = math.cos(rot), math.sin(rot)
    box("chimney", (0.6, 0.6, 1.6), (x + c * (w / 2 - 0.8), y + s * (w / 2 - 0.8), z + h + rh * 0.6), M_WHITE, rot)
    if lit:
        for u in (-w * 0.26, w * 0.24):
            for face in (-1, 1):
                wx, wy = u, face * (d / 2 + 0.03)
                box("win", (0.85, 0.06, 1.0), (x + c * wx - s * wy, y + s * wx + c * wy, z + h * 0.5 - 0.3), M_WINDOW, rot)

def build_lighthouse(x, y, z):
    Ht = 31.0
    prof = [(4.6, -3.0), (4.6, 0.0), (4.3, 0.6), (3.9, 0.6)]
    for i in range(13):
        t = i / 12; prof.append((3.9 - 1.45 * (t ** 0.8), 0.6 + t * (Ht - 0.6)))
    lathe("lh_tower", prof, M_WHITE, loc=(x, y, z))
    # one broad oxide band, no lettering
    band = [(3.9 - 1.45 * ((t) ** 0.8) + 0.03, 0.6 + t * (Ht - 0.6)) for t in (0.42, 0.5, 0.58, 0.66)]
    lathe("lh_band", band, M_RED, loc=(x, y, z))
    # gallery
    lathe("lh_corbel", [(2.45, Ht - 0.9), (3.5, Ht), (3.5, Ht + 0.25), (2.3, Ht + 0.25)], M_DARK, loc=(x, y, z))
    for s in range(20):
        a = 2 * math.pi * s / 20
        cyl("rail", 0.035, 1.15, (x + 3.38 * math.cos(a), y + 3.38 * math.sin(a), z + Ht + 0.25), M_DARK, 6)
    lathe("lh_rail", [(3.42, Ht + 1.36), (3.42, Ht + 1.44), (3.34, Ht + 1.44), (3.34, Ht + 1.36), (3.42, Ht + 1.36)], M_DARK, loc=(x, y, z))
    # lantern room
    lathe("lh_murette", [(1.95, Ht + 0.25), (1.95, Ht + 1.2)], M_WHITE, loc=(x, y, z))
    lathe("lh_glass", [(1.85, Ht + 1.2), (1.85, Ht + 4.0)], M_GLASS, 16, loc=(x, y, z)).visible_shadow = False
    for s in range(8):
        a = 2 * math.pi * s / 8 + 0.2
        cyl("astragal", 0.05, 2.8, (x + 1.88 * math.cos(a), y + 1.88 * math.sin(a), z + Ht + 1.2), M_DARK, 6)
    lathe("lh_dome", [(2.15, Ht + 4.0), (2.15, Ht + 4.25), (1.9, Ht + 4.9), (1.2, Ht + 5.6), (0.35, Ht + 6.0), (0.3, Ht + 6.5), (0.0, Ht + 6.9)], M_DARK, loc=(x, y, z))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55, location=(x, y, z + Ht + 2.6), segments=16, ring_count=8)
    bpy.context.object.data.materials.append(M_LAMP); bpy.context.object.visible_shadow = False
    # small windows up the shaft
    for t, a in ((0.2, -1.9), (0.78, -1.6)):
        r = 3.9 - 1.45 * (t ** 0.8) + 0.02
        box("lh_win", (0.5, 0.12, 1.1), (x + r * math.cos(a), y + r * math.sin(a), z + 0.6 + t * (Ht - 0.6)), M_WINDOW, a + math.pi / 2)
    return Vector((x, y, z + Ht + 2.6))

def build_posts():
    """Tide posts on the right-hand shoulder: banded so the eye can count height. They are what is left of the road at high water."""
    anchors = []
    s_next = 42.0
    for i in range(len(PATH)):
        if SLEN[i] < s_next or PATH[i][1] > 200: continue
        s_next += 15.0
        q = PATH[i] + NRM[i] * 3.25; z = ROADZ[i]
        cyl("post", 0.15, 4.6, (q[0], q[1], z - 0.4), M_TIMBER, 8)
        cyl("post_band", 0.17, 0.6, (q[0], q[1], z + 3.2), M_WHITE, 8)
        cyl("post_band2", 0.17, 0.3, (q[0], q[1], z + 1.9), M_WHITE, 8)
        if NIGHT: cyl("post_light", 0.12, 0.14, (q[0], q[1], z + 4.2), M_MARK, 8)
        anchors.append((q[0], q[1], z))
    return anchors

def build_refuge(i):
    """A raised refuge hut beside the road, as tidal causeways have."""
    q = PATH[i] - NRM[i] * 6.0; z = ROADZ[i]; rot = math.atan2(TAN[i][1], TAN[i][0])
    for dx in (-1.2, 1.2):
        for dy in (-1.2, 1.2):
            cyl("stilt", 0.13, 7.6, (q[0] + dx, q[1] + dy, z - 1.6), M_TIMBER, 8)
    box("deck", (3.6, 3.6, 0.18), (q[0], q[1], z + 5.9), M_TIMBER)
    box("hut", (2.8, 2.8, 2.0), (q[0], q[1], z + 7.0), M_WHITE)
    v = [(-1.7, -1.7, 0), (1.7, -1.7, 0), (1.7, 1.7, 0), (-1.7, 1.7, 0), (0, 0, 1.1)]
    r = new_obj("hutroof", v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], M_SLATE, smooth=False); r.location = (q[0], q[1], z + 8.0)
    box("hutwin", (0.7, 0.06, 0.6), (q[0], q[1] - 1.42, z + 7.2), M_WINDOW)
    # ladder to the road side
    for k in range(13):
        box("rung", (0.6, 0.06, 0.06), (q[0] + 1.75, q[1], z + 0.2 + k * 0.45), M_TIMBER)
    for dy in (-0.3, 0.3):
        cyl("stile", 0.04, 6.2, (q[0] + 1.75, q[1] + dy, z - 0.2), M_TIMBER, 6)

def build_barrier():
    """Road gate at the mainland end: lifted while the crossing is open, down across the road when it is closed."""
    i = int(np.argmin(np.abs(PATH[:, 1] + 19)))
    p, n, z = PATH[i], NRM[i], ROADZ[i]
    rot = math.atan2(n[1], n[0])
    piv = Vector((*(p - n * 3.5), z + 1.15))
    cyl("gatepost", 0.2, 1.35, (piv.x, piv.y, z), M_DARK, 10)
    box("gatebox", (0.5, 0.5, 0.6), (piv.x, piv.y, z + 1.0), M_DARK, rot)
    lift = math.radians(0 if NIGHT else 78)
    d = Vector((n[0] * math.cos(lift), n[1] * math.cos(lift), math.sin(lift)))
    lamp = emit_mat("gatelamp", (1.0, 0.08, 0.03), 160.0)
    for k in range(8):
        c = piv + d * (0.45 + k * 0.82)
        seg = box("gatearm", (0.82, 0.12, 0.2), c, M_RED if k % 2 else M_WHITE)
        seg.rotation_euler = (0, -lift, rot)
        if NIGHT and k in (1, 4, 7):
            box("gl", (0.18, 0.18, 0.16), c + Vector((0, 0, 0.18)), lamp)

# ---------------------------------------------------------------- water
def build_water():
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-300, -110, WATER_Z))
    ob = bpy.context.object; ob.name = "sea"
    mod = ob.modifiers.new("ocean", "OCEAN")
    mod.geometry_mode = "GENERATE"; mod.spatial_size = 130; mod.size = 1.0
    mod.resolution = 16; mod.repeat_x = 5; mod.repeat_y = 5
    mod.wind_velocity = 5.0 if NIGHT else 3.0; mod.wave_scale = 0.42 if NIGHT else 0.045
    mod.choppiness = 0.9; mod.wave_scale_min = 0.02; mod.wave_alignment = 0.5; mod.wave_direction = math.radians(250)
    mod.random_seed = 4; mod.time = 3.2; mod.depth = 6
    ob.data.materials.append(M_WATER); ob.visible_shadow = False
    for p in ob.data.polygons: p.use_smooth = True
    # far sea out to the horizon
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1500, WATER_Z - 0.03))
    far = bpy.context.object; far.scale = (9000, 9000, 1); far.data.materials.append(M_WATER); far.visible_shadow = False
    # deep bed far out so the horizon water has something dark below
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1500, -9))
    bed = bpy.context.object; bed.scale = (9000, 9000, 1); bed.data.materials.append(simple_mat("bed", (0.015, 0.03, 0.035), 0.9))

# ---------------------------------------------------------------- light, sky, air
def build_world(lantern):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes["Background"]
    if not NIGHT:
        sky = nt.nodes.new("ShaderNodeTexSky")
        for t in ("MULTIPLE_SCATTERING", "NISHITA"):
            try: sky.sky_type = t; break
            except Exception: pass
        sky.sun_elevation = math.radians(7.5); sky.sun_rotation = math.radians(-11.0)
        sky.sun_size = math.radians(0.9); sky.sun_intensity = 1.3
        for k, v in (("air_density", 1.2), ("aerosol_density", 1.2), ("dust_density", 0.6), ("ozone_density", 3.0)):
            if hasattr(sky, k): setattr(sky, k, v)
        L(nt, sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.22
    else:
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(nt, tc.outputs["Generated"], sep.inputs[0])
        g = ramp(nt, sep.outputs["Z"], [(0.0, (0.020, 0.034, 0.060)), (0.12, (0.012, 0.022, 0.048)), (0.6, (0.003, 0.006, 0.018))])
        st = nt.nodes.new("ShaderNodeTexVoronoi"); st.inputs["Scale"].default_value = 260; L(nt, tc.outputs["Generated"], st.inputs["Vector"])
        sr = ramp(nt, st.outputs["Distance"], [(0.0, (1, 1, 1)), (0.035, (0, 0, 0))])
        sn = noise_tex(nt, 90, 2, 0.5, tc.outputs["Generated"]); sm = N(nt, "ShaderNodeMath", operation="GREATER_THAN"); L(nt, sn.outputs["Fac"], sm.inputs[0]); sm.inputs[1].default_value = 0.56
        hi = N(nt, "ShaderNodeMapRange"); L(nt, sep.outputs["Z"], hi.inputs["Value"]); hi.inputs["From Min"].default_value = 0.08; hi.inputs["From Max"].default_value = 0.4
        m1 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, sr.outputs[0], m1.inputs[0]); L(nt, sm.outputs[0], m1.inputs[1])
        m2 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, m1.outputs[0], m2.inputs[0]); L(nt, hi.outputs[0], m2.inputs[1])
        m3 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, m2.outputs[0], m3.inputs[0]); m3.inputs[1].default_value = 0.9
        add = N(nt, "ShaderNodeMixRGB", blend_type="ADD"); add.inputs[0].default_value = 1.0; L(nt, g.outputs[0], add.inputs[1]); L(nt, m3.outputs[0], add.inputs[2])
        L(nt, add.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
        # moon: a key light and a visible disc on the same bearing
        az, el = math.radians(9.5), math.radians(15.0)
        dvec = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
        ld = bpy.data.lights.new("moon", "SUN"); ld.energy = 0.5; ld.color = (0.62, 0.75, 1.0); ld.angle = math.radians(1.5)
        lo = bpy.data.objects.new("moon", ld); col.objects.link(lo); lo.rotation_euler = (-dvec).to_track_quat("-Z", "Y").to_euler()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=62, location=CAM_POS + dvec * 5200, segments=32, ring_count=16)
        mo = bpy.context.object; mo.data.materials.append(emit_mat("moondisc", (0.92, 0.95, 1.0), 40.0)); mo.visible_shadow = False
        # lighthouse: two opposed beams from the lantern
        for k, ang in enumerate((math.radians(205), math.radians(25))):
            sd = bpy.data.lights.new("beam", "SPOT"); sd.energy = 1.6e9 if k == 0 else 7e8; sd.spot_size = math.radians(5.2); sd.spot_blend = 0.55
            sd.shadow_soft_size = 0.4; sd.color = (1.0, 0.9, 0.72)
            so = bpy.data.objects.new("beam", sd); col.objects.link(so); so.location = lantern
            dv = Vector((math.cos(ang), math.sin(ang), -0.05 if k == 0 else 0.03)); so.rotation_euler = dv.to_track_quat("-Z", "Y").to_euler()
        pl = bpy.data.lights.new("lanternglow", "POINT"); pl.energy = 30000; pl.color = (1.0, 0.85, 0.6); pl.shadow_soft_size = 0.5
        po = bpy.data.objects.new("lanternglow", pl); col.objects.link(po); po.location = lantern
    # high streaked cloud, painted into the sky so the wet sand and the sea mirror it
    tc2 = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(nt, tc2.outputs["Generated"], sp.inputs[0])
    den = N(nt, "ShaderNodeMath", operation="ADD"); L(nt, sp.outputs["Z"], den.inputs[0]); den.inputs[1].default_value = 0.10
    dx = N(nt, "ShaderNodeMath", operation="DIVIDE"); L(nt, sp.outputs["X"], dx.inputs[0]); L(nt, den.outputs[0], dx.inputs[1])
    dy = N(nt, "ShaderNodeMath", operation="DIVIDE"); L(nt, sp.outputs["Y"], dy.inputs[0]); L(nt, den.outputs[0], dy.inputs[1])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); L(nt, dx.outputs[0], cb.inputs[0]); L(nt, dy.outputs[0], cb.inputs[1])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.28, 1.25, 1.0); mp.inputs["Rotation"].default_value = (0, 0, math.radians(-14)); L(nt, cb.outputs[0], mp.inputs[0])
    cn = noise_tex(nt, 1.15, 9, 0.62, mp.outputs[0], 0.35)
    cd = ramp(nt, cn.outputs["Fac"], [(0.46, (0, 0, 0)), (0.70, (1, 1, 1))])
    fz = N(nt, "ShaderNodeMapRange"); L(nt, sp.outputs["Z"], fz.inputs["Value"]); fz.inputs["From Min"].default_value = 0.0; fz.inputs["From Max"].default_value = 0.09
    cm = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, cd.outputs[0], cm.inputs[0]); L(nt, fz.outputs[0], cm.inputs[1])
    cm2 = N(nt, "ShaderNodeMath", operation="MULTIPLY"); L(nt, cm.outputs[0], cm2.inputs[0]); cm2.inputs[1].default_value = 0.92 if not NIGHT else 0.5
    ldir = (-0.19, 0.97, 0.13) if not NIGHT else (0.16, 0.95, 0.26)
    dt = N(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT"); L(nt, tc2.outputs["Generated"], dt.inputs[0]); dt.inputs[1].default_value = ldir
    if not NIGHT:
        cc = ramp(nt, dt.outputs["Value"], [(0.35, (0.8, 0.75, 0.95)), (0.8, (3.5, 1.9, 1.2)), (0.97, (10, 5, 2.2))])
    else:
        cc = ramp(nt, dt.outputs["Value"], [(0.5, (0.006, 0.010, 0.024)), (0.9, (0.02, 0.03, 0.055)), (0.99, (0.16, 0.2, 0.28))])
    src = bg.inputs[0].links[0].from_socket
    mixc = N(nt, "ShaderNodeMixRGB"); L(nt, cm2.outputs[0], mixc.inputs[0]); L(nt, src, mixc.inputs[1]); L(nt, cc.outputs[0], mixc.inputs[2])
    L(nt, mixc.outputs[0], bg.inputs[0])
    # sea haze: one homogeneous slab of air over the whole bay
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 400, 95)); air = bpy.context.object; air.scale = (3000, 1900, 200)
    m, mnt, out = mat_new("air")
    vs = N(mnt, "ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = 0.00022 if not NIGHT else 0.0002
    vs.inputs["Anisotropy"].default_value = 0.72; vs.inputs["Color"].default_value = (0.9, 0.93, 1.0, 1) if NIGHT else (1, 0.96, 0.9, 1)
    L(mnt, vs.outputs[0], out.inputs["Volume"]); air.data.materials.append(m)
    air.visible_shadow = False

# ---------------------------------------------------------------- build
CAM_POS = Vector((-1.0, -64.0, 20.0))
build_terrain(); build_road()
isl = build_island()
bpy.context.view_layer.update()
scatter_rocks()
def top_at(x, y):
    hit, loc, *_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, 300)), Vector((0, 0, -1)))
    return loc.z if hit else 10.0
lx, ly = ISLAND[0] + 16, ISLAND[1] - 2
LANTERN = build_lighthouse(lx, ly, top_at(lx, ly) - 0.5)
for (dx, dy, w, d, h, rot) in ((-2, -20, 9, 5.5, 4.2, 0.25), (-22, -14, 7, 5, 3.8, -0.3), (-36, -4, 6, 4.5, 3.4, 0.1), (5, 6, 6, 5, 3.6, 1.2)):
    hx, hy = ISLAND[0] + dx, ISLAND[1] + dy
    house(hx, hy, top_at(hx, hy), w, d, h, rot)
POSTS = build_posts()
build_refuge(int(np.argmin(np.abs(PATH[:, 1] - 96))))
build_barrier()
build_water()

cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); col.objects.link(cam); sc.camera = cam
cam_d.sensor_fit = "VERTICAL"; cam_d.sensor_height = 36; cam_d.lens = 29; cam_d.clip_end = 20000
cam.location = CAM_POS
target = Vector((-6.0, 300.0, -4.0))
cam.rotation_euler = (target - CAM_POS).to_track_quat("-Z", "Y").to_euler()
cam_d.shift_y = -0.07
cam_d.dof.use_dof = True; cam_d.dof.focus_distance = 220; cam_d.dof.aperture_fstop = 1.4 if NIGHT else 2.0
build_world(LANTERN)

# ---------------------------------------------------------------- render
sc.render.engine = "CYCLES"; cy = sc.cycles
cy.device = "CPU"; cy.samples = SAMPLES; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.use_denoising = True
try: cy.denoiser = "OPENIMAGEDENOISE"
except Exception: pass
cy.max_bounces = 8; cy.diffuse_bounces = 2; cy.glossy_bounces = 4; cy.transmission_bounces = 6; cy.volume_bounces = 1
cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 6.0
sc.render.threads_mode = "FIXED"; sc.render.threads = 4
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "16"
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
sc.view_settings.exposure = 1.3 if NIGHT else -1.5
sc.render.filepath = OUT

# screen anchors for the interface (fractions of the frame, y from the top)
def proj(v):
    c = world_to_camera_view(sc, cam, Vector(v)); return [round(c.x, 4), round(1 - c.y, 4)]
bpy.context.view_layer.update()
p0 = POSTS[1]
json.dump({"post_road": proj(p0), "post_water": proj((p0[0], p0[1], WATER_Z)), "post_top": proj((p0[0], p0[1], p0[2] + 3.8)),
           "lantern": proj(LANTERN), "horizon": proj((0, 9000, 0)),
           "posts": [proj((p[0], p[1], max(p[2], WATER_Z))) for p in POSTS]}, open(f"anchors-{MODE}.json", "w"))
if "--anchors-only" not in sys.argv:
    bpy.ops.render.render(write_still=True)
