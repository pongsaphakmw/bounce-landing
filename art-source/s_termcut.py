exec(open("common.py").read()); world("#0a0f0d", .35)
CUR = bpy.data.materials.new("cur"); CUR.use_nodes = True; p = CUR.node_tree.nodes["Principled BSDF"]; p.inputs["Emission Color"].default_value = lin("#5EFFB0"); p.inputs["Emission Strength"].default_value = 2.2; p.inputs["Base Color"].default_value = lin("#5EFFB0")
b, o = bot(col="#202425", eye=CUR, m=dict(rough=.42, coat=.4, sss=0)); o.data.materials[0] = mat("orbg", "#00C972")
light("r", (-4.4, 2.8, 3.6), (0, 0, 1.3), 700, 1.4, "#dfeee8", 5); light("r2", (4.6, 2.2, 2.8), (0, 0, 1.2), 420, 1.0, "#9fe8c8", 4); light("k", (1.5, -4.5, 6.5), (0, 0, 1.6), 260, 5); light("f", (0, -8, .6), (0, 0, 1), 60, 6, "#bfe9d8")
