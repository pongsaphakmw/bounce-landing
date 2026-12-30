import re, shutil, os
B = "/private/tmp/claude-501/s/540541259456/scratchpad/build/"; O = B + "project/next/"
t = open(B + "terminal.html").read(); part = {}
for m in re.finditer(r"<!-- ==== (wide|narrow) / ([\w-]+) .*?-->\n(.*?)(?=<!-- ====|\Z)", t, re.S): part[m[1], m[2]] = m[3].rstrip()
cut = lambda s: re.sub(r'\A(?:<span style="color:#E9C46A">.*?</span>\s*)+', "", s, flags=re.S); cut0 = cut; cut = lambda s: re.sub(r"\n(?:[ \t]*\n){2,}", "\n\n", cut0(s))
S = [("bounced", "บอกว่าเสร็จ แต่ตรวจไม่ผ่าน"), ("ask-run", "ถามก่อนรันคำสั่ง"), ("met", "ตรวจผ่าน งานจึงจบ"), ("diff", "ดูทุกบรรทัดที่แก้")]
steps = "".join(f'<li><button type="button" aria-pressed="{"true" if i == 0 else "false"}">{l}</button></li>' for i, (_, l) in enumerate(S))
terms = "".join(f'<div class="s" data-i="{i}"{"" if i == 0 else " inert"}><pre class="wd">{cut(part["wide", k])}</pre><pre class="nr">{cut(part["narrow", k])}</pre></div>' for i, (k, _) in enumerate(S))
import json, html as H
src = open(B + "../tui/tohtml.py").read().split("res={}")[0]; ns = {}; exec(src, ns); fr = ns["frame"]
def link(f):
    # two moments of one recording: the question, then the answer. Leading notice and runs of empty rows are left out.
    d = json.load(open(B + "../tui/" + f)); ask, ans = (fr(d, l).split("\n") for l in ("ask", "answer")); st = next(i for i, l in enumerate(ask) if "what am I" in l); ask = ask[st:]
    st = next(i for i, l in enumerate(ans) if "allowed" in l); ans = ans[st + 1:]; end = next(i for i, l in enumerate(ask) if "No (n" in l); ask = ask[:end + 1]; stop = [i for i, l in enumerate(ans) if l.startswith("&gt;") or '>&gt;' in l]; ans = ans[:stop[0]] if stop else ans
    return re.sub(r"\n{3,}", "\n\n", "\n".join(ask + [""] + ans)).strip("\n")
h = open(B + "next-src/page.html").read(); note = open(B + "next-src/note.html").read()
h = h.replace("@@STEPS@@", steps).replace("@@TERMS@@", terms).replace("@@NOTE@@", note).replace("@@LINKW@@", link("link-out.json")).replace("@@LINKN@@", link("link-narrow.json")).replace("@@TOGETHER@@", open(B + "next-src/together.txt").read().strip())
WORDS = "บอท|กำลัง|กระดาน|เป้าหมาย|สมุดจด|สัญญาอนุญาต|เซลปีใหม่|แซนด์บ็อกซ์|เทอร์มินัล|รูทีน|ซอร์ส|โฮสต์|กดส่ง"
def keep(m): return m[1] + re.sub(f"({WORDS})", r'<span class="nw">\1</span>', m[2])
head, body = h.split("<body>"); parts = re.split(r"(<pre.*?</pre>|<h[123].*?</h[123]>)", body, flags=re.S)
h = head + "<body>" + "".join(p if i % 2 else re.sub(r"(>)([^<>]+)", keep, p) for i, p in enumerate(parts))
assert not re.search("@@[A-Z]+@@", h); open(O + "index.html", "w").write(h); [shutil.copy(B + "next-src/" + f, O + f) for f in ("style.css", "app.js")]; print("built", len(h))
