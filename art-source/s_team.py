exec(open("common.py").read()); world("#ffffff", .42); floor("#FFFFFF", .8, shadow_only=True)
M = dict(rough=.5, coat=.18, sss=.12)
T = [(0, 0, "#00C972", 1.0, 0, (0, 0)), (-2.35, .7, "#6B4DFF", .86, 12, (.03, 0)), (2.35, .65, "#2563EB", .9, -12, (-.03, 0)), (-4.3, 1.8, "#F59E0B", .8, 18, (.04, 0)), (4.35, 1.9, "#ECEFF0", .82, -18, (-.04, 0))]
for x, y, c, s, r, l in T: bot(x, y, c, s, r, look=l, m=dict(M))
light("k", (5, -6, 8), (0, 0, 1), 900, 5, "#fffdf8"); light("f", (-7, -5, 4), (0, 0, 1), 160, 7, "#f2fbff"); light("t", (0, 5, 7), (0, 0, 1), 260, 6)
