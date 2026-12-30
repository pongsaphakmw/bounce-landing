# Bounce mascot in 3D. blender -b -P bot.py -- '<json shot>'
import bpy, bmesh, math, json, sys
import numpy as np
from mathutils import Vector
A = json.loads(sys.argv[sys.argv.index("--") + 1])
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

H, ZM = 2.04, .90   # height, height of the widest point
def prof(n):
    t = np.linspace(0, math.pi/2, n); e = 2.2; top = (np.sin(t)**(2/e), ZM + (H-ZM)*np.cos(t)**(2/e)); e = 3.1; low = (np.cos(t)**(2/e), ZM - ZM*np.sin(t)**(2/e))
    r = np.r_[top[0], low[0][1:]]; z = np.r_[top[1], low[1][1:]]; return r, z
R, Z = prof(4000)
s_ = np.clip(1 - (R/.36)**2, 0, 1); Z = Z - np.where(Z > ZM, .17 * s_**1.5, 0)      # crown dimple
d = np.r_[0, np.cumsum(np.hypot(np.diff(R), np.diff(Z)))]; NV = 1000; q = np.linspace(0, d[-1], NV); R = np.interp(q, d, R); Z = np.interp(q, d, Z)
for _ in range(30): R[1:-1] = (R[:-2] + 2*R[1:-1] + R[2:]) / 4; Z[1:-1] = (Z[:-2] + 2*Z[1:-1] + Z[2:]) / 4
R[0] = R[-1] = 0
NU = 1500
def body(name, mats, eyes=True, squash=1.0, look=(0, 0), lid=0.0):
    # denser columns around the face (-Y)
    u = np.linspace(-1, 1, NU, endpoint=False); th = -math.pi/2 + math.pi * (u - .28*np.sin(math.pi*u)/math.pi*1.6)
    x = np.outer(R[1:-1], np.cos(th)); y = np.outer(R[1:-1], np.sin(th)) * .94; z = np.repeat(Z[1:-1][:, None], NU, 1)
    dark = np.zeros_like(x)
    if eyes:
        hw, hh = .108, max(.235 * (1 - lid), .034); hw = min(hw, max(hh, .034)) if lid < .8 else .108; zc = 1.13 + look[1]; ins = []
        for ex in (-.325 + look[0], .325 + look[0]):
            sd = (np.hypot(x - ex, np.maximum(np.abs(z - zc) - max(hh - hw, 0), 0)) - hw) if hh >= hw else (np.hypot(np.maximum(np.abs(x - ex) - (hw - hh), 0), z - zc) - hh)
            front = y < -.2
            lip = .05; t = np.clip((lip - sd) / lip, 0, 1); lipd = .02 * t*t*(3-2*t)
            w = np.clip(-sd / .02, 0, 1); wall = .16 * w*w*(3-2*w)
            push = np.where(front, lipd + wall, 0); y = y + push; ins.append((ex, zc, hw, hh))
    vs = np.stack([x, y, z], -1).reshape(-1, 3); vs = np.vstack([vs, [[0, 0, Z[0]], [0, 0, Z[-1]]]]); nr = NV - 2
    i = np.arange(nr - 1)[:, None] * NU + np.arange(NU)[None]; j = np.arange(nr - 1)[:, None] * NU + (np.arange(NU)[None] + 1) % NU
    quads = np.stack([i, i + NU, j + NU, j], -1).reshape(-1, 4)
    k = np.arange(NU); top = np.stack([np.full(NU, nr*NU), k, (k+1) % NU], -1); bot = np.stack([np.full(NU, nr*NU+1), (nr-1)*NU + (k+1) % NU, (nr-1)*NU + k], -1)
    me = bpy.data.meshes.new(name); loops = np.concatenate([quads.ravel(), top.ravel(), bot.ravel()]); nq, nt = len(quads), 2*NU
    me.vertices.add(len(vs)); me.vertices.foreach_set("co", vs.ravel()); me.loops.add(len(loops)); me.loops.foreach_set("vertex_index", loops)
    me.polygons.add(nq + nt); me.polygons.foreach_set("loop_start", np.r_[np.arange(nq)*4, nq*4 + np.arange(nt)*3])
    df = dark.reshape(-1); mi = np.r_[(df[quads].mean(1) > .5).astype(int), np.zeros(nt, int)]
    me.polygons.foreach_set("material_index", mi); me.polygons.foreach_set("use_smooth", np.ones(nq + nt, bool)); me.update(calc_edges=True)
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.scale = (1/math.sqrt(squash), 1/math.sqrt(squash), squash); 
    if eyes:
        for ex, zc, hw, hh in ins:
            e = insert(ex, zc, hw + .012, hh + .012, mats[1]); e.parent = o
    return o
def insert(ex, zc, hw, hh, m, depth=.05):
    # capsule outline, extruded and bevelled, set just inside the body surface
    n = 48; r = min(hw, hh); lx, lz = hw - r, hh - r; pts = []
    for k in range(4*n):
        a = 2*math.pi*k/(4*n); cx = lx if math.cos(a) >= 0 else -lx; cz = lz if math.sin(a) >= 0 else -lz; pts.append((ex + cx + r*math.cos(a), zc + cz + r*math.sin(a)))
    rr = np.interp(zc, Z[::-1], R[::-1]) if True else 1
    ys = -math.sqrt(max(rr**2 - ex**2, .01)) * .94
    bm = bmesh.new(); vs = [bm.verts.new((px, ys + depth, pz)) for px, pz in pts]; f = bm.faces.new(vs); ex_ = bmesh.ops.extrude_face_region(bm, geom=[f]); vv = [g for g in ex_["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in vv: v.co.y += .10
    # follow the curve of the body so the insert sits flush all over
    for v in bm.verts:
        rz = np.interp(v.co.z, Z[::-1], R[::-1]); v.co.y += -math.sqrt(max(rz**2 - v.co.x**2, .01))*.94 - ys
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("eye"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new("eye", me); sc.collection.objects.link(o); return o
def mat(name, col, rough=.46, coat=.22, sss=.22, metal=0, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; c = lin(col)
    b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .32; b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (c[0]+.05, c[1], c[2]); b.inputs["Subsurface Scale"].default_value = .25
    return m
def light(kind, loc, target, energy, size, col="#ffffff", sy=None):
    l = bpy.data.lights.new("l", "AREA"); l.energy = energy; l.size = size; l.color = lin(col)[:3]
    if sy: l.shape = "RECTANGLE"; l.size_y = sy
    o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; return o
def orb(loc, m, r=.25):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=96, radius=r, location=loc); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o

EYE = mat("eye", "#0C0E10", .55, 0, 0, spec=.25)
exec(open(A["scene"]).read())

cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
co.location = A["cam"]; co.rotation_euler = (Vector(A["aim"]) - Vector(A["cam"])).to_track_quat("-Z", "Y").to_euler(); cam.lens = A.get("lens", 70); cam.shift_x = A.get("sx", 0); cam.shift_y = A.get("sy", 0)
if A.get("dof"): cam.dof.use_dof = True; cam.dof.focus_distance = A["dof"][0]; cam.dof.aperture_fstop = A["dof"][1]
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.get_devices()
for dv in pr.devices: dv.use = dv.type == "METAL"
sc.cycles.device = "GPU"; sc.cycles.samples = A.get("samples", 64); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
sc.render.resolution_x, sc.render.resolution_y = A["res"]; sc.render.film_transparent = A.get("alpha", False); sc.view_settings.view_transform = "Khronos PBR Neutral"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA" if A.get("alpha") else "RGB"; sc.render.filepath = A["out"]; bpy.ops.render.render(write_still=True)
