def world(col="#0b1512", k=.5):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; n = w.node_tree.nodes["Background"]; n.inputs[0].default_value = lin(col); n.inputs[1].default_value = k
def bot(x=0, y=0, col="#00C972", s=1, rot=0, orbz=2.50, eye=None, **k):
    G = mat("m" + col, col, **k.pop("m", {})); b = body("bot", [G, eye or EYE], **k); b.location = (x, y, 0); b.scale = tuple(v*s for v in b.scale); b.rotation_euler = (0, 0, math.radians(rot))
    if orbz: o = orb((x, y, orbz*s), G, .27*s); return b, o
    return b, None
def floor(col, rough=.6, shadow_only=False, size=60, z=0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z)); f = bpy.context.object; f.data.materials.append(mat("floor", col, rough=rough, coat=0, sss=0)); f.is_shadow_catcher = shadow_only; return f
