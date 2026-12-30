exec(open("common.py").read()); world("#ffffff", .62); floor("#FFFFFF", .85, shadow_only=True)
# Project M's logo (logo/mark.svg), cut thick, lying on a pad of paper
import random; random.seed(4); PM = mat("paper", "#FFFFFF", rough=.8, coat=0, sss=.1)
N = 26
for k in range(N):
    n = 80; w, h = 1.65, 2.15; xs = np.linspace(-w, w, n); ys = np.linspace(-h, h, n); X, Y = np.meshgrid(xs, ys)
    zz = k*.034 + (.05*(X/w)**2*(Y/h)**2)*(k/N); a = math.radians(random.uniform(-1.6, 1.6)); ox, oy = random.uniform(-.03, .03), random.uniform(-.03, .03)
    V = np.stack([X*math.cos(a)-Y*math.sin(a)+ox, X*math.sin(a)+Y*math.cos(a)+oy, zz + .02], -1).reshape(-1, 3); F = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(n-1) for j in range(n-1)]
    me = bpy.data.meshes.new("p"); me.from_pydata(V.tolist(), [], F); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(PM); o = bpy.data.objects.new("p", me); sc.collection.objects.link(o); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .012
def arc(p0, r, large, sweep, p1, n=90):  # SVG arc, circles only
    (x0, y0), (x1, y1) = p0, p1; mx, my = (x0+x1)/2, (y0+y1)/2; dx, dy = x1-x0, y1-y0; q = math.hypot(dx, dy); r = max(r, q/2); hh = math.sqrt(max(r*r - q*q/4, 0)); s = 1 if large != sweep else -1
    cx, cy = mx - s*hh*dy/q, my + s*hh*dx/q; a0, a1 = math.atan2(y0-cy, x0-cx), math.atan2(y1-cy, x1-cx)
    if sweep and a1 < a0: a1 += 2*math.pi
    if not sweep and a1 > a0: a1 -= 2*math.pi
    return [(cx + r*math.cos(a0+(a1-a0)*t), cy + r*math.sin(a0+(a1-a0)*t)) for t in np.linspace(0, 1, n)]
seg = lambda a, b, n=40: [(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t) for t in np.linspace(0, 1, n)]
P = [(254, 746), (254, 399), (396.5, 338.7), (579.6, 516.4), (444.4, 516.4), (627.5, 338.7), (770, 399), (770, 746)]
path = seg(P[0], P[1]) + arc(P[1], 84, 0, 1, P[2])[1:] + seg(P[2], P[3])[1:] + arc(P[3], 97, 1, 1, P[4])[1:] + seg(P[4], P[5])[1:] + arc(P[5], 84, 0, 1, P[6])[1:] + seg(P[6], P[7])[1:]
S = 2.15/598; TOP = N*.034 + .012; T = .17; at = lambda x, y, z=0: ((x-512)*S + .04, -(y-542)*S - .05, TOP + z)
INK = mat("ink", "#17191A", rough=.62, coat=0, sss=0, spec=.3); YEL = mat("yel", A.get("yel", "#FFE02E"), rough=.55, coat=.08, sss=0)
def ribbon(pts, width, closed=False, z=0, t=T, bev=.022):
    p = np.array(pts); d = np.gradient(p, axis=0) if not closed else (np.roll(p, -1, 0) - np.roll(p, 1, 0)); d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1); hw = width/2*S
    prof = [(-hw, 0), (-hw, t-bev)] + [(-hw+bev-bev*math.cos(a), t-bev+bev*math.sin(a)) for a in np.linspace(0, math.pi/2, 8)[1:]] ; prof += [(-u, v) for u, v in prof[::-1]]
    V = []; m = len(prof)
    for (x, y), (nx, ny) in zip(p, nn):
        X, Y, Z = at(x, y, z)
        for u, v in prof: V.append((X + nx*u, Y - ny*u, Z + v))
    L = len(p); F = [(i*m+j, i*m+(j+1)%m, ((i+1)%L)*m+(j+1)%m, ((i+1)%L)*m+j) for i in range(L if closed else L-1) for j in range(m)]
    if not closed: F += [tuple(range(m)), tuple((L-1)*m+j for j in range(m))[::-1]]
    me = bpy.data.meshes.new("r"); me.from_pydata(V, [], F); me.materials.append(INK); o = bpy.data.objects.new("r", me); sc.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for q in me.polygons: q.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(40)); return o
half = len(path)//2; ribbon(path[:half+1], 82); ribbon(path[half:], 82, z=.0006)   # one stroke; the second half sits a hair higher so the crossing stays clean
ribbon([(512+105*math.cos(a), 586+105*math.sin(a)) for a in np.linspace(0, 2*math.pi, 220, endpoint=False)], 68, True, z=.0009)
bpy.ops.mesh.primitive_cylinder_add(vertices=256, radius=74*S, depth=T*1.16, location=at(512, 586, T*.58)); d_ = bpy.context.object; d_.data.materials.append(YEL); bv = d_.modifiers.new("b", "BEVEL"); bv.width = .03; bv.segments = 6; bv.limit_method = "ANGLE"; [setattr(p, "use_smooth", True) for p in d_.data.polygons]; d_.data.set_sharp_from_angle(angle=math.radians(40))
light("k", (-5, -3, 6), (0, 0, .4), 900, 3.5, "#fffdf8"); light("f", (6, -5, 5), (0, 0, .4), 240, 7, "#f4f8ff"); light("s", (-1.5, 6, 4), (0, 0, 1), 260, 3, "#ffffff")
