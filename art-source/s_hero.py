exec(open("common.py").read()); world("#123a2a", .55)
parts = A.get("parts", "all"); b, o = bot(lid=A.get("lid", 0), look=A.get("look", (0, 0)), orbz=2.50)
if parts == "body": o.visible_camera = False
if parts == "orb": b.visible_camera = False; [setattr(c, "visible_camera", False) for c in b.children]
light("k", (3.4, -4.2, 5.6), (0, 0, 1.3), 620, 5.5, "#f4fff9"); light("r", (-4.6, 2.2, 3.2), (0, 0, 1.4), 420, 1.6, "#c9ffe6", 5); light("f", (-3, -6, 1), (0, 0, 1), 60, 6, "#9fe8c8"); light("t", (0, 1.5, 6.5), (0, 0, 2), 160, 3)
