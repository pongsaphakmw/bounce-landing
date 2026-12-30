"""Turns a recording of the real terminal into small line-by-line changes the page can play back."""
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + "/"
ns = {}; exec(open(D + "tui/tohtml.py").read().split("res={}")[0], ns)
def replay(file):
    d = json.load(open(D + "tui/" + file)); rows = d["rows"]; out = []; prev = [""] * rows; marks = {}; clock = 0; last = 0
    # the first lines are a notice about this Mac's settings; the page starts below it
    for n, f in enumerate(d["frames"]):
        f = dict(f, label="x"); lines = ns["frame"]({"frames": [f]}, "x").split("\n"); lines += [""] * (rows - len(lines))
        ch = {i: l for i, l in enumerate(lines[:rows]) if l != prev[i]}; prev = lines[:rows]
        gap = f["t"] - last; last = f["t"]; clock += min(gap, 1.1); lab = d["frames"][n].get("label")
        if lab: marks[lab] = len(out) if ch or not out else len(out) - 1
        if ch: out.append([round(clock * 1000), ch])
    return {"cols": d["cols"], "rows": rows, "f": out, "marks": marks}
if __name__ == "__main__":
    for f in ("main-out.json", "narrow-out.json"):
        r = replay(f); s = json.dumps(r, ensure_ascii=False, separators=(",", ":")); print(f, r["cols"], r["rows"], len(r["f"]), "frames", r["f"][-1][0] / 1000, "s", len(s) // 1024, "KB", r["marks"])
