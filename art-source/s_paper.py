exec(open("common.py").read()); world("#ffffff", .6); floor("#FFFFFF", .85, shadow_only=True)
# a thick pad of paper with the ball resting in it
import random; random.seed(4); PM = mat("paper", "#FFFFFF", rough=.8, coat=0, sss=.1)
N = 26
for k in range(N):
    n = 200; w, h = 1.65, 2.15; xs = np.linspace(-w, w, n); ys = np.linspace(-h, h, n); X, Y = np.meshgrid(xs, ys); rr = np.hypot(X - .25, Y + .2); depth = .62 * np.exp(-(rr/.62)**2) * ((k+1)/N)**1.2
    zz = k*.034 - depth + (.05*(X/w)**2*(Y/h)**2)*(k/N); a = math.radians(random.uniform(-1.6, 1.6)); ox, oy = random.uniform(-.03, .03), random.uniform(-.03, .03)
    V = np.stack([X*math.cos(a)-Y*math.sin(a)+ox, X*math.sin(a)+Y*math.cos(a)+oy, zz + .02], -1).reshape(-1, 3); F = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(n-1) for j in range(n-1)]
    me = bpy.data.meshes.new("p"); me.from_pydata(V.tolist(), [], F); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(PM); o = bpy.data.objects.new("p", me); sc.collection.objects.link(o); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .012
orb((.25, -.2, N*.034 - .62 + .5 + .02), mat("ochre", "#A86400"), .5)
light("k", (-5, -3, 6), (0, 0, .4), 900, 3.5, "#fffaf0"); light("f", (6, -5, 5), (0, 0, .4), 240, 7, "#f4f8ff")
