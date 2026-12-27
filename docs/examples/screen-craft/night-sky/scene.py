"""Night scene for after.html.   python scene.py sky | ground | comp   (ground needs bpy)

sky    numpy: the real sky facing south-east, 48 N, at the hour Jupiter stands 48 deg high.
       Star positions are approximate, not checked against a catalogue; the Milky Way follows the true galactic plane.
ground Blender/Cycles: telescope, lantern, grass and trees, on a transparent film.
comp   numpy: puts both together, grades the text zones, writes scene.jpg and landmarks.json.
"""
import sys, json, math
import numpy as np
W, H = 390, 844                 # CSS pixels
HOR = 545.0                     # y of the horizon
K = 4.9                         # px per degree of azimuth
AZ0 = 106.0                     # azimuth at x = 0
F = K * 180 / math.pi           # focal length of the matching camera, in px
LAT, LST = math.radians(48), 5.1   # Orion culminates at 23:30, so 23:00 is half an hour before
JUP_AZ, JUP_ALT = 122.0, 48.0      # source: South-east, 48 deg
S = 2                           # output pixel ratio

def project(az, alt):           # upright Mercator: flat horizon, true constellation shapes
    a = np.radians(alt)
    return (np.asarray(az) - AZ0) * K, HOR - F * np.log(np.tan(np.pi / 4 + a / 2))

def altaz(ra, dec):
    h = np.radians((LST - np.asarray(ra)) * 15); d = np.radians(dec)
    x = np.cos(LAT) * np.sin(d) - np.sin(LAT) * np.cos(d) * np.cos(h)
    y = -np.cos(d) * np.sin(h)
    z = np.sin(LAT) * np.sin(d) + np.cos(LAT) * np.cos(d) * np.cos(h)
    return np.degrees(np.arctan2(y, x)) % 360, np.degrees(np.arcsin(z))

# name: RA hours, Dec deg, magnitude, B-V colour
STARS = {
 'betelgeuse':(5.9195,7.407,.45,1.85),'rigel':(5.2423,-8.202,.13,-.03),'bellatrix':(5.4189,6.35,1.64,-.2),
 'mintaka':(5.5334,-.299,2.2,-.2),'alnilam':(5.6036,-1.202,1.69,-.18),'alnitak':(5.6793,-1.943,1.77,-.2),
 'saiph':(5.7959,-9.67,2.07,-.17),'hatsya':(5.5905,-5.91,2.77,-.2),'meissa':(5.5856,9.934,3.3,-.18)}
MORE = """5.408 -2.397 3.36 -.2;5.6456 -2.6 3.8 -.2;4.8307 6.961 3.19 .45;4.8534 5.605 3.69 -.1;4.9042 2.441 3.72 -.1;4.8435 8.9 4.35 0
4.9758 1.714 4.47 1.4;4.915 10.15 4.65 .1;6.0397 9.647 4.1 .1;6.1989 14.21 4.45 -.1;6.126 14.77 4.4 -.1;5.906 20.276 4.4 .6;5.2934 -6.844 3.6 -.1
5.5455 -17.822 2.58 .2;5.4707 -20.759 2.84 .8;5.0911 -22.371 3.19 1.5;5.2155 -16.205 3.31 -.1;5.7826 -14.822 3.55 .1;5.7411 -22.448 3.6 .5;5.94 -14.168 3.7 .3;5.855 -20.879 3.8 1
6.7525 -16.716 -1.46 0;6.3783 -17.956 1.98 -.2;7.1399 -26.393 1.83 .7;6.9771 -28.972 1.5 -.2;7.4016 -29.303 2.45 -.1;6.3386 -30.063 3.02 -.2;7.0504 -23.833 3.02 -.1
6.9022 -24.184 3.87 1.7;6.8307 -32.51 3.9 -.2;7.0286 -27.935 3.47 1.7;7.0626 -15.633 4.1 -.1;6.9031 -12.039 4.07 1.4;6.611 -19.256 3.95 1;6.531 -23.418 4.3 -.2;7.2468 -26.773 4 -.1
7.655 5.225 .34 .42;7.4525 8.289 2.89 -.1;7.5767 31.888 1.58 .03;7.7553 28.026 1.14 1;6.6285 16.399 1.92 0;7.3354 21.982 3.5 .35;6.7322 25.131 3 1.4;7.0685 20.57 3.9 .8
6.3827 22.514 2.87 1.6;6.248 22.507 3.3 1.6;7.3016 16.54 3.58 .1;6.7548 12.896 3.35 .4;7.741 24.398 3.57 .9;7.4288 27.798 3.8 1;7.5987 26.896 4.06 1.5;7.1857 30.245 4.4 1.2;6.8798 33.961 3.6 .1
5.4382 28.608 1.65 -.1;5.6274 21.143 3 -.2;4.5987 16.509 .85 1.5;7.6874 -9.551 3.93 1;6.4803 -7.033 3.74 -.1;6.2476 -6.275 3.98 1.3;7.1977 -.493 4.15 0;8.1432 -2.984 4.34 1;6.396 4.593 4.4 .2
8.0597 -40.003 2.25 -.3;7.2857 -37.097 2.7 1.6;8.1257 -24.304 2.8 .4;7.8216 -24.86 3.3 1.2;5.6608 -34.074 2.65 -.1;5.8493 -35.768 3.12 1.2;6.3686 -33.436 3.85 .9
9.4598 -8.659 1.98 1.4;8.9232 5.946 3.11 1;8.7796 6.419 3.38 .7;8.6276 5.704 4.14 0;8.7204 3.399 4.3 -.2;8.646 3.341 4.4 1.2;9.2394 2.314 3.88 -.1;8.2753 9.186 3.5 1.5;8.7448 18.154 3.94 1.1;8.7214 21.469 4.66 0;5.9954 37.213 2.6 -.1"""
MORE = [tuple(map(float, s.split())) for l in MORE.splitlines() for s in l.split(';')]

def tint(bv):
    bv = np.asarray(bv, float)[..., None]; t = np.clip((bv + .3) / 2.1, 0, 1)
    p = np.array([0, .3, .55, 1.]); c = np.array([[.60,.76,1.],[1,.97,.92],[1,.80,.55],[1,.56,.28]])
    return np.concatenate([np.interp(t, p, c[:, i]) for i in range(3)], -1)

def fbm(x, y, seed, octaves=6, gain=.55):
    r = np.random.default_rng(seed); out = 0; amp = 1; tot = 0
    for o in range(octaves):
        g = r.random((257, 257)); f = 2 ** o
        u, v = x * f + 37.1 * o, y * f + 11.7 * o
        i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j
        a, b = a*a*(3-2*a), b*b*(3-2*b); G = lambda p, q: g[p % 257, q % 257]
        out = out + amp * ((G(i,j)*(1-a)+G(i+1,j)*a)*(1-b) + (G(i,j+1)*(1-a)+G(i+1,j+1)*a)*b)
        tot += amp; amp *= gain
    return out / tot

def splat(img, x, y, flux, rad, col):       # gaussian point, coordinates in image px
    r = int(rad * 4 + 2); xi, yi = int(round(x)), int(round(y)); h, w, _ = img.shape
    x0, x1, y0, y1 = max(xi-r,0), min(xi+r+1,w), max(yi-r,0), min(yi+r+1,h)
    if x0 >= x1 or y0 >= y1: return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    img[y0:y1, x0:x1] += (flux * np.exp(-((xx-x)**2 + (yy-y)**2) / (2*rad*rad)))[..., None] * col

def sky():
    w, h = W * S, H * S
    yy, xx = np.mgrid[0:h, 0:w] / S
    az = xx / K + AZ0; m = (HOR - yy) / F
    alt = np.degrees(2 * np.arctan(np.exp(m)) - np.pi / 2)
    # pixel -> equatorial -> galactic
    A, a = np.radians(az), np.radians(alt)
    sd = np.sin(LAT)*np.sin(a) + np.cos(LAT)*np.cos(a)*np.cos(A); dec = np.arcsin(sd)
    ha = np.arctan2(-np.sin(A)*np.cos(a), np.cos(LAT)*np.sin(a) - np.sin(LAT)*np.cos(a)*np.cos(A))
    ra = np.radians(LST * 15) - ha
    dp, rp = np.radians(27.128), np.radians(192.859)
    b = np.arcsin(np.sin(dp)*sd + np.cos(dp)*np.cos(dec)*np.cos(ra - rp))
    l = np.radians(122.932) - np.arctan2(np.cos(dec)*np.sin(ra - rp), np.cos(dp)*sd - np.sin(dp)*np.cos(dec)*np.cos(ra - rp))
    B = np.degrees(b); L = np.degrees(l) % 360
    u, v = L / 14, B / 14
    n1, n2 = fbm(u, v, 3), fbm(u*2.2 + 5, v*2.2, 8, 7, .6)
    wob = B + 7 * (fbm(u*.7, v*.7, 21, 3) - .5)
    band = np.exp(-(np.abs(wob)/9.5)**1.6)*.75 + np.exp(-(wob/19)**2)*.35
    cloud = np.clip(.42 + 4.2*(n1 - .47) + 1.5*(n2 - .5), .05, 1.9)
    lane = np.exp(-((wob + 2.2 + 9*(n2-.5))/2.6)**2) * np.clip((n1-.35)*4, 0, 1)
    dust = 1 - .72*lane - .55*np.clip((fbm(u*3+9, v*3, 13, 6, .62) - .53)*5, 0, 1)*np.exp(-(wob/12)**2)
    mw = band * cloud * np.clip(dust, .06, 1)
    e = np.clip(alt, 0, 90)
    base = np.array([.0018,.0050,.0135]) + np.exp(-e/6.5)[...,None]*np.array([.085,.046,.018]) + np.exp(-e/19)[...,None]*np.array([.001,.017,.026])
    ext = np.clip(1 - np.exp(-(e + 1.5)/9), 0, 1)              # haze dims stars near the horizon
    warm = np.clip(n2*2-.55, 0, 1)[...,None]
    img = base + (mw*ext)[...,None] * ((1-warm)*np.array([.034,.064,.118]) + warm*np.array([.128,.080,.056]))
    # hydrogen glow: Barnard's Loop side of Orion, Rosette
    for r0, d0, rad, fl in ((5.588,-5.4,1.6,.20),(6.53,4.95,1.5,.06),(5.68,-1.9,2.6,.035),(5.58,9.9,4.2,.018)):
        d = np.degrees(np.arccos(np.clip(np.sin(dec)*math.sin(math.radians(d0)) + np.cos(dec)*math.cos(math.radians(d0))*np.cos(ra-math.radians(r0*15)),-1,1)))
        img += (fl*np.exp(-(d/rad)**2*2.2)*(.4+1.2*n2))[...,None]*np.array([1,.30,.36])
    # faint stars, denser along the band
    r = np.random.default_rng(12); N = 150000
    px, py = r.random(N)*w, r.random(N)*HOR*S; ix, iy = px.astype(int), py.astype(int)
    keep = r.random(N) < (.10 + .75*np.clip(mw[iy,ix],0,1.2))*ext[iy,ix]
    px, py = px[keep], py[keep]; n = len(px)
    mag = 9.0 + np.log10(np.clip(r.random(n), 1e-5, 1)) / .50; mag = np.maximum(mag, 4.3)
    col = tint(np.clip(r.normal(.5,.5,n), -.3, 1.6)); fl = 10**(-.4*(mag-4.3))
    for i in range(n):
        q = ext[int(py[i]), int(px[i])]
        splat(img, px[i], py[i], (.016 + .95*fl[i]**1.12)*q, .58 + .34*fl[i]**.5, .25 + .75*col[i])
    # catalogue stars
    for R, D, M, bv in list(STARS.values()) + MORE:
        z, t = altaz(R, D); x, y = project(z, t)
        if not (-20 < x < W+20) or t < 1: continue
        q = float(np.clip(1-math.exp(-(t+1.5)/9), 0, 1)); f = 10**(-.4*(M-2.0)); c = tint(np.array(bv))
        x, y = x*S, y*S; s = f**.40
        splat(img, x, y, 1.5*min(s,1.6)*q, .95 + .62*s, .30 + .70*c)
        splat(img, x, y, .16*s*q, 3.4 + 2.6*s, c)
        splat(img, x, y, .030*s*q, 13 + 8*s, c)
    # Jupiter: brightest thing in the picture, steady and slightly warm
    x, y = project(JUP_AZ, JUP_ALT); x, y = x*S, y*S; c = np.array([1,.90,.72])
    for fl, rad in ((3.2,3.1),(.42,8.5),(.105,24),(.026,62)): splat(img, x, y, fl, rad, c)
    np.save('/tmp/sky.npy', img.astype(np.float32))
    return img

def ground(scale=S, samples=96, blades=52000):
    """Foreground on a transparent film. Same horizon and focal length as the sky."""
    import bpy
    from mathutils import Vector
    Y0 = 400; CAM = .52                      # top row of this render, camera height in metres
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; r = np.random.default_rng(5)
    px = lambda x, y, d: Vector(((x-195)/F*d, d, CAM + (HOR-y)/F*d))      # screen point at distance d
    def mat(name, col, rough=.5, metal=0, emit=0, ecol=None):
        m = bpy.data.materials.new(name); m.use_nodes = True
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough
        p.inputs['Metallic'].default_value = metal
        if emit: p.inputs['Emission Color'].default_value = (*ecol, 1); p.inputs['Emission Strength'].default_value = emit
        return m
    def add(name, v, f, m, smooth=False):
        me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist() if not isinstance(f, list) else f)
        me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
        if smooth: me.shade_smooth()
        return o
    def rod(a, b, ra, m, rb=None, n=28, bevel=.0):
        a, b = Vector(a), Vector(b); d = b - a
        bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=ra, radius2=ra if rb is None else rb, depth=d.length, location=(a+b)/2)
        o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
        o.data.materials.append(m)
        if bevel:
            k = o.modifiers.new('b', 'BEVEL'); k.width = bevel; k.segments = 3
        o.data.shade_smooth(); k = o.modifiers.new('e', 'EDGE_SPLIT'); return o
    # land
    hill = lambda x, y: .035*np.sin(x*1.7+.6)*np.cos(y*1.1) + .02*np.sin(x*4.1+y*3.3) - .0022*np.clip(y-4, 0, 60)**1.55
    gx, gy = np.meshgrid(np.linspace(-1, 1, 160), np.linspace(0, 1, 200)); gy = .3 + 30*gy**2.2; gx = gx*(1.2+gy*1.1)
    v = np.stack([gx, gy, hill(gx, gy)], -1).reshape(-1, 3)
    q = np.arange(199*160).reshape(199, 160)[:, :-1].ravel()
    add('land', v, np.stack([q, q+1, q+161, q+160], 1), mat('soil', (.028,.03,.018), 1), True)
    # telescope, aimed at the drawn Jupiter
    enamel, black, wood = mat('enamel', (.80,.79,.74), .28), mat('black', (.02,.02,.022), .4), mat('wood', (.24,.11,.045), .45)
    brass, glassm = mat('brass', (.75,.52,.24), .28, 1), mat('lens', (.03,.05,.09), .05)
    D = 2.55; P = px(152, 472, D)
    jx, jy = project(JUP_AZ, JUP_ALT); u = Vector(((jx-195)/F, 1, (HOR-jy)/F)).normalized()
    side = u.cross(Vector((0,0,1))).normalized(); up = side.cross(u).normalized(); T = P + up*.10
    at = lambda s, o=0, z=0: T + u*s + up*z + side*o
    rod(at(-.42), at(.40), .063, enamel); rod(at(.36), at(.62), .078, enamel, bevel=.003); rod(at(.60), at(.625), .081, black)
    rod(at(.27), at(.365), .064, enamel, .078); rod(at(.36), at(.385), .0805, brass); rod(at(-.44), at(-.41), .066, brass); rod(at(-.55), at(-.43), .030, black, .040)
    rod(at(-.64), at(-.54), .021, brass); rod(at(-.665), at(-.625), .026, black)
    rod(at(-.65), at(-.65, 0, .10), .020, black); rod(at(-.65, 0, .09), at(-.65, 0, .155), .025, black, bevel=.004)
    for s in (-.16, .12): rod(at(s-.014), at(s+.014), .071, black, bevel=.003)
    rod(at(-.16, 0, -.076), at(.12, 0, -.076), .012, black)
    rod(at(-.33, .02, .105), at(-.08, .02, .105), .015, black); rod(at(-.10, .02, .105), at(-.05, .02, .105), .021, black)
    for s in (-.28, -.13): rod(at(s, .015, .045), at(s, .02, .10), .006, black)
    for sgn in (-1, 1): rod(at(-.47, sgn*.03), at(-.47, sgn*.062), .015, brass)
    head = Vector((P.x, P.y, P.z - .10))
    rod(P + Vector((0,0,-.02)), P + up*.03, .034, black); rod(head, P, .030, black, .036); rod(head-Vector((0,0,.05)), head+Vector((0,0,.02)), .062, black, bevel=.006)
    rod(P + side*-.07, P + side*.09, .018, brass)
    feet = []
    for a in (205, 325, 85):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        f = Vector((P.x + .43*c, P.y + .43*s, 0)); f.z = float(hill(f.x, f.y)) - .02; feet.append(f)
        t = head + Vector((.05*c, .05*s, -.03)); mid = t.lerp(f, .55); w = Vector((-s, c, 0))*.021
        rod(t+w, mid+w, .011, wood); rod(t-w, mid-w, .011, wood); rod(t.lerp(f,.42), f, .0125, wood, .009)
        rod(mid-w*1.5, mid+w*1.5, .014, brass); rod(mid, Vector((P.x, P.y, mid.z+.02)), .005, black)
    zt = head.lerp(feet[0], .55).z; rod((P.x, P.y, zt+.01), (P.x, P.y, zt+.022), .10, black)
    # red lantern
    LP = px(222, 600, 2.45); LP.z = float(hill(LP.x, LP.y)) + .015; z = lambda h: LP + Vector((0,0,h))
    rod(z(0), z(.035), .052, black, .046, bevel=.004); rod(z(.15), z(.18), .046, black, .030, bevel=.004); rod(z(.18), z(.20), .016, black)
    rod(z(.036), z(.15), .036, mat('glow', (.5,.03,.01), .3, 0, 2.3, (1,.050,.012)))
    for a in range(4):
        w = Vector((.045*math.cos(a*math.pi/2+.5), .045*math.sin(a*math.pi/2+.5), 0)); rod(z(.03)+w, z(.155)+w, .003, black, n=8)
    pts = [z(.17) + Vector((.05*math.cos(t), 0, .085*math.sin(t))) for t in np.linspace(0, math.pi, 15)]
    for p, q2 in zip(pts, pts[1:]): rod(p, q2, .0026, black, n=8)
    def light(kind, loc, power, col, size):
        l = bpy.data.lights.new('l', kind); l.energy = power; l.color = col
        o = bpy.data.objects.new('l', l); o.location = loc; sc.collection.objects.link(o)
        if kind == 'AREA': l.size = size; o.rotation_euler = (P - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        else: l.shadow_soft_size = size
        return o
    light('POINT', z(.095), 46, (1,.075,.016), .05)
    light('AREA', (-2.6, 5.4, 4.6), 30, (.55,.75,1), 2.5)       # starlight from the bright side of the sky
    # grass, spread evenly over the screen rather than over the land
    gy = 1/np.interp(r.random(blades), [0, .5, 1], [1/9, 1/2.1, 1/.42]); gx = (r.random(blades)-.5)*2*(.80*gy)
    gz = hill(gx, gy); near = np.exp(-(((gx-LP.x)/.20)**2 + ((gy-LP.y+.05)/.26)**2))
    ht = r.gamma(6, .0165, blades)*(1-.78*near)*np.clip(gy/1.0, .55, 1); ang = r.random(blades)*2*np.pi
    lean = ht*r.normal(.45, .25, blades); wd = r.uniform(.0014, .0032, blades)
    V, Fc = [], []
    fx, fy = np.cos(ang), np.sin(ang); ax, ay = -fy, fx
    for k, (s, bend) in enumerate(((0,0),(.4,.14),(.75,.5),(1,1))):
        c = np.stack([gx + fx*lean*bend, gy + fy*lean*bend, gz - .01 + ht*s*(1-.18*bend)], -1); o = np.stack([ax, ay, ax*0], -1)*(wd*(1-s*.93))[:, None]
        V += [c-o, c+o]
    V = np.stack(V, 1).reshape(-1, 3); b0 = np.arange(blades)*8
    Fc = np.concatenate([np.stack([b0+2*k, b0+2*k+1, b0+2*k+3, b0+2*k+2], 1) for k in range(3)])
    add('grass', V, Fc, mat('grass', (.085,.105,.035), .7))
    # conifers, silhouettes at 26 to 60 m
    vs, fs = [], []
    def tree(x, d, ht):
        base = float(hill(np.array(x), np.array(d))) - .4; n = int(ht*13); start = len(vs)
        lean = r.normal(0, .012)
        def tri(a, b, c):
            i = len(vs); vs.extend([a, b, c]); fs.append([i, i+1, i+2])
        tri((x-.13, d, base), (x+.13, d, base), (x+lean*ht, d, base+ht))
        for k in range(n):
            t = .10 + .89*(k/n)**.92; rr = ht*.19*(1-t)**.85*r.uniform(.55, 1.12) + .06; zc = base + ht*t; xc = x + lean*ht*t
            for sg in (-1, 1):
                e = rr*r.uniform(.75, 1.1); dz = -e*r.uniform(.25, .55); th = ht*.030*(1.15-t)
                tri((xc, d, zc+th), (xc, d, zc-th*.6), (xc+sg*e, d, zc+dz))
                for q3 in (.35, .55, .75, .9):
                    xs = xc+sg*e*q3; zs = zc+dz*q3; ln = th*r.uniform(.8, 1.7)*(1.25-q3)
                    tri((xs-sg*ln*.5, d, zs+.03), (xs+sg*ln*.35, d, zs), (xs+sg*ln*.45, d, zs-ln*1.25))
    for x0, x1, n, lo, hi in ((-30, 118, 17, 24, 62), (268, 430, 21, 26, 78), (118, 268, 16, 9, 20)):
        for i in range(n):
            xs = x0 + (x1-x0)*(i + r.uniform(.1,.9))/n; d = r.uniform(26, 42)
            edge = (1 - xs/118) if x1 == 118 else ((xs-268)/122 if x0 == 268 else .5)
            hpx = (lo + (hi-lo)*np.clip(edge, 0, 1)**1.1)*r.uniform(.68, 1.12)
            X = (xs-195)/F*d; tree(X, d, hpx/F*d + CAM - float(hill(np.array(X), np.array(d))) + .4)
    for d in (27, 24):                       # undergrowth closes the gap below the trees
        xs = np.linspace(-30, 430, 420); top = 536 - 9*fbm(xs/60, xs*0+d, d, 5, .6) - 5*np.abs((xs-195)/200)**2
        for x, y in zip(xs, top):
            i = len(vs); X = (x-195)/F*d; w = 1.3/F*d
            vs.extend([(X-w, d, -3), (X+w, d, -3), (X+w*.7, d, CAM+(HOR-y-r.uniform(-1.5,1.5))/F*d), (X-w*.7, d, CAM+(HOR-y)/F*d)]); fs.append([i, i+1, i+2, i+3])
    add('trees', vs, fs, mat('trees', (.006,.010,.010), 1))
    # world, camera, render
    wd_ = bpy.data.worlds.new('w'); sc.world = wd_; wd_.use_nodes = True
    bg = next(n for n in wd_.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30,.52,.85,1); bg.inputs[1].default_value = .065
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    co.location = (0, 0, CAM); co.rotation_euler = (math.pi/2, 0, 0); cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36
    cam.lens = 36*F/W; cam.shift_y = -((Y0+H)/2 - HOR)/W; cam.clip_start = .05; cam.clip_end = 300
    cam.dof.use_dof = True; cam.dof.focus_distance = 2.6; cam.dof.aperture_fstop = 3.2
    c = sc.render; c.engine = 'CYCLES'; c.resolution_x = int(W*scale); c.resolution_y = int((H-Y0)*scale); c.film_transparent = True
    c.threads_mode = 'FIXED'; c.threads = 3; cy = sc.cycles; cy.samples = samples; cy.use_denoising = True; cy.max_bounces = 4
    sc.view_settings.view_transform = 'Raw'; c.image_settings.file_format = 'OPEN_EXR'; c.image_settings.color_depth = '32'
    c.filepath = '/tmp/ground.exr'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load('/tmp/ground.exr'); a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[::-1]
    np.save('/tmp/ground.npy', a); print('ground', a.shape, a[...,:3].max())

def film(img):                              # soft shoulder, then sRGB
    x = np.clip(img, 0, None); x = 1 - np.exp(-1.9*x)
    return np.where(x <= .0031308, 12.92*x, 1.055*np.power(np.maximum(x,1e-9), 1/2.4) - .055)

def comp():
    from PIL import Image
    import os
    sky_ = np.load('/tmp/sky.npy'); g = np.load('/tmp/ground.npy'); h = (H - 400)*S
    if g.shape[:2] != (h, W*S):
        g = np.stack([np.array(Image.fromarray(g[...,i]).resize((W*S, h), Image.BICUBIC)) for i in range(4)], -1)
    yy, xx = np.mgrid[0:H*S, 0:W*S] / S
    # thin ground mist behind the telescope, caught by the glow of the horizon
    n = fbm(xx/70, yy/16, 40, 5); mist = np.exp(-(np.abs(yy-547)/np.where(yy < 547, 9, 15))**2)*np.clip(.1+1.2*n, 0, 1)
    img = sky_.copy(); img[400*S:] = img[400*S:]*(1-g[...,3:]) + g[...,:3]
    near = np.zeros((H*S, W*S)); near[400*S:] = np.clip((g[...,0] - 1.3*g[...,2])/.006, 0, 1)      # lamp-lit things stand in front
    img += (mist*(1-near*.9))[...,None]*np.array([.0056,.0086,.0112])
    # grade: calm sky under the key value, dark grass under the details
    top = np.clip((232-yy)/120, 0, 1); top = top*top*(3-2*top)
    img *= (1 - .70*top)[...,None]
    # behind lettering keep the glow of the sky but take the small stars out
    soft = np.stack([np.array(Image.fromarray(img[...,i].astype(np.float32)).resize((W*S//26, H*S//26), Image.BOX).resize((W*S, H*S), Image.BICUBIC)) for i in range(3)], -1)
    for x0, y0, x1, y1, k, dim in ((24,60,366,178,.86,.80), (112,268,226,300,.97,.60), (222,202,366,226,.97,.60)):
        d = np.hypot(np.maximum(np.maximum(x0-xx, xx-x1), 0), np.maximum(np.maximum(y0-yy, yy-y1), 0))
        m = np.clip(1 - d/44, 0, 1)**.8; m = (k*m*m*(3-2*m))[...,None]; img = img*(1-m) + np.clip(soft, 0, None)*dim*m
    low = np.clip((yy-606)/46, 0, 1); low = low*low*(3-2*low); img *= (1 - .62*low)[...,None]
    img += low[...,None]*np.array([.0021,.0015,.0016])
    out = film(img)
    r = np.random.default_rng(1); out = out + r.normal(0, .0045, out.shape[:2])[...,None]
    im = Image.fromarray((out*255).clip(0,255).astype(np.uint8)); im.save('/tmp/scene.png')
    for q in range(90, 50, -2):
        im.save('scene.jpg', quality=q, optimize=True, progressive=True, subsampling=0 if q > 80 else 2)
        if os.path.getsize('scene.jpg') < 390_000: break
    print('scene.jpg', q, os.path.getsize('scene.jpg'))
    P = {k: [round(float(c), 1) for c in project(*altaz(v[0], v[1]))] for k, v in STARS.items()}
    P['jupiter'] = [round(float(c), 1) for c in project(JUP_AZ, JUP_ALT)]
    P['orion_belt_az_alt'] = [round(float(c), 1) for c in altaz(5.6036, -1.202)]
    json.dump(P, open('landmarks.json', 'w'), indent=1); print(P)

if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'sky': sky()
    if a == 'ground': ground(*(float(x) if i == 0 else int(x) for i, x in enumerate(sys.argv[2:])))
    if a == 'comp': comp()
