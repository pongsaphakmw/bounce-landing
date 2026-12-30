exec(open("common.py").read()); world("#ffffff", .42); floor("#FFFFFF", .8, shadow_only=True); M = dict(rough=.5, coat=.18, sss=.12)
# a small meeting: everyone turned toward the middle, seen from a little above
for x, y, c, s, r, l in [(-1.75, .3, "#00C972", 1.0, 52, (.05, -.02)), (1.75, .1, "#2563EB", .95, -56, (-.05, -.02)), (0, 2.3, "#6B4DFF", .95, 0, (0, -.05)), (.15, -1.9, "#F59E0B", .78, 158, (0, 0))]: bot(x, y, c, s, r, look=l, m=dict(M))
light("k", (5, -6, 8), (0, 0, 1), 900, 5, "#fffdf8"); light("f", (-7, -5, 4), (0, 0, 1), 200, 7, "#f2fbff"); light("t", (0, 5, 7), (0, 0, 1), 260, 6)
