"""Builds the separate product sites into ../site. Run: python3 build.py"""
import json, os, re, shutil, html as H
from replay import replay, ns
D = os.path.dirname(os.path.abspath(__file__)) + "/"; OUT = D + "../site/"
# ---- settings -------------------------------------------------------------
BOT = "https://bounce-bot.twan-journey.com"   # where Bounce Bot runs
RELEASE = "soon"                               # "open" once install.sh is on a public release
URLS = {"U_BOT": "bot/", "U_BOUNCE": "bounce/", "U_PM": "project-m/", "U_POMU": "https://pomu.twan-journey.com"}  # as seen from the first page
PAGES = {"index": "", "bot": "bot/", "bounce": "bounce/", "project-m": "project-m/"}
NAMES = {"bot": ("U_BOT", "Bounce Bot", "ฝากงาน"), "bounce": ("U_BOUNCE", "bounce", "เขียนโค้ด"), "project-m": ("U_PM", "Project M", "จดโน้ต"), "pomu": ("U_POMU", "Pomu", "จับเวลาโฟกัส")}
# Chrome can split these words in the middle; keep them whole in running text
WORDS = "โอเพนซอร์ส|ทุกรอบ|แชต|ขออนุญาต|คืบหน้า|คำสั่ง|บอท|กำลัง|กระดาน|เป้าหมาย|สมุดจด|สัญญาอนุญาต|เซลปีใหม่|แซนด์บ็อกซ์|เทอร์มินัล|ซอร์สโค้ด|เบราว์เซอร์|เซิร์ฟเวอร์|เทสต์|กดส่ง|โปรเจกต์|โฟลเดอร์|ฐานข้อมูล|แผนผัง|ลิงก์มาหา|ครั้งเดียว|ไฮไลต์"
# ---------------------------------------------------------------------------
fr = ns["frame"]; rec = lambda f: json.load(open(D + "tui/" + f)); squeeze = lambda t: re.sub(r"\n(?:[ \t]*\n){2,}", "\n\n", t).strip("\n")
bare = lambda l: re.sub("<[^>]+>", "", l)
def met(f): r = replay(f); rows = [""] * r["rows"]; [rows.__setitem__(i, l) for _, ch in r["f"][: r["marks"]["met"] + 1] for i, l in ch.items()]; return "\n".join(rows)
def ask(f):
    L = fr(rec(f), "ask-run").split("\n"); a = next(i for i, l in enumerate(L) if "Would you like" in l) - 1; b = next(i for i, l in enumerate(L) if "No (n" in l); return "\n".join(L[a : b + 1])
def link(f):
    d = rec(f); q, a = (fr(d, l).split("\n") for l in ("ask", "answer")); q = q[next(i for i, l in enumerate(q) if "what am I" in l):]; q = q[: next(i for i, l in enumerate(q) if "No (n" in l) + 1]
    a = a[next(i for i, l in enumerate(a) if "allowed" in l) + 1:]; end = [i for i, l in enumerate(a) if bare(l).startswith("&gt;")]; return squeeze("\n".join(q + [""] + (a[: end[0]] if end else a)))
def diff():
    L = open(D + "tui/diff.txt").read().rstrip().split("\n")[5:]; return "".join(f'<span{" class=ad" if l[:1] == "+" else " class=rm" if l[:1] == "-" else ""}>{H.escape(l)}</span>' for l in L)
trace = lambda: H.escape("\n".join(open(D + "tui/trace.txt").read().rstrip().split("\n")[1:]))
FILL = {"METW": lambda: met("main-out.json"), "METN": lambda: met("narrow-out.json"), "ASKW": lambda: ask("main-out.json"), "ASKN": lambda: ask("narrow-out.json"), "LINKW": lambda: link("link-out.json"), "LINKN": lambda: link("link-narrow.json"), "DIFF": diff, "TRACE": trace, "BOT": lambda: BOT}
def keep(body):
    parts = re.split(r"(<pre.*?</pre>|<h[123].*?</h[123]>|<summary.*?</summary>|<button.*?</button>)", body, flags=re.S)
    return "".join(p if i % 2 else re.sub(r"(>)([^<>]+)", lambda m: m[1] + re.sub(f"({WORDS})", r'<span class="nw">\1</span>', m[2]), p) for i, p in enumerate(parts))
def kin(a, to):  # brand files as they are, in a wider frame (two balls leave the original one); "-still" has no motion
    t = open(D + "art/" + a.replace("-still", "")).read().replace('viewBox="0 0 200 200"', 'viewBox="-16 -16 232 232"')
    open(to + a, "w").write(re.sub(r"<style>.*?</style>", "", t, flags=re.S) if "-still" in a else t)
# not every browser is known to pass Reduce Motion on to a picture, so the page picks the still file itself
STILL = lambda t: re.sub(r'<img [^>]*src="art/(kin-\w+)\.svg"[^>]*>', r'<picture><source media="(prefers-reduced-motion: reduce)" srcset="art/\1-still.svg">\g<0></picture>', t)
shutil.rmtree(OUT, ignore_errors=True); css = open(D + "style.css").read(); js = open(D + "app.js").read()
for name, folder in PAGES.items():
    raw = open(D + f"pages/{name}.html").read(); meta = dict(re.findall(r"^(\w+): (.*)$", raw.split("-->")[0], re.M)); body, foot = raw.split("-->", 1)[1].split("<!-- foot -->")
    up = "" if not folder else "../"; url = lambda k: URLS[k] if URLS[k].startswith("http") else up + URLS[k]
    others = '<nav class="oth" aria-label="ผลิตภัณฑ์อื่น">' + "".join(f'<a href="{url(k)}"><b>{n}</b>{d}</a>' for p, (k, n, d) in NAMES.items() if p != name) + "</nav>"
    nav = ""
    if "brand" in meta:
        cta, label = meta["cta"].split(" ", 1); links = "".join('<a class="l" href="{}">{}</a>'.format(*x.split(" ", 1)) for x in meta["nav"].split("|"))
        nav = f'<header class="nav {"light" if meta.get("theme") == "light" else "dark"}"><div class="wrap"><a class="brand" href="#top">{meta["brand"]}</a>{links}<a class="btn" href="{cta}">{label}</a></div></header>\n'
    doc = nav + f'<main id="top">{body}</main>\n' + (f'<footer class="foot"><div class="wrap">{foot.strip()}</div></footer>\n' if foot.strip() else "")
    doc = doc.replace("@@OTHERS@@", others); doc = re.sub(r"@@(U_\w+)@@", lambda m: url(m[1]), doc); doc = re.sub(r"@@([A-Z]+)@@", lambda m: FILL[m[1]](), doc); assert "@@U_" not in doc
    tape = '<script src="tape.js" defer></script>' if name == "bounce" else ""
    head = f'''<!doctype html>
<html lang="th" data-release="{RELEASE}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{meta["title"]}</title>
<meta name="description" content="{meta["desc"]}">
<link rel="icon" href="art/{meta.get("icon", "mark.svg")}" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@500;600&family=IBM+Plex+Sans+Thai:wght@300;400;500;600&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">{tape}<script src="app.js" defer></script>
</head>
<body{' class="ink-t"' if name == "project-m" else ""}>
'''
    out = OUT + folder; os.makedirs(out + "art", exist_ok=True); page = head + STILL(keep(doc)).replace(" ๆ", "\u00a0ๆ") + "</body>\n</html>\n"
    open(out + "index.html", "w").write(page); open(out + "style.css", "w").write(css); open(out + "app.js", "w").write(js)
    if tape: open(out + "tape.js", "w").write("window.TAPE=" + json.dumps({"wide": replay("main-out.json"), "narrow": replay("narrow-out.json")}, ensure_ascii=False, separators=(",", ":")))
    for a in sorted(set(re.findall(r"art/([\w.-]+)", page))): (kin if a[:4] == "kin-" else lambda a, to: shutil.copy(D + "art/" + a, to + a))(a, out + "art/")
    print(name, len(page), "sections", page.count("<section"))
