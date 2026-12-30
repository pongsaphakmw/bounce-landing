import json, html, sys
S="/private/tmp/claude-501/s/540541259456/scratchpad"
FG={"default":"#E8EAED","7f7f7f":"#8D949C","cdcd00":"#E9C46A","00cd00":"#22D68A","cd0000":"#FF6B78","00cdcd":"#4FD1E0","d0d0d0":"#D7DADD","8a8a8a":"#A3A9AF","000000":"#0C0E10"}
BG={"default":None,"303030":"#262A2E","00cdcd":"#5FD9E6"}
def frame(d,label):
    f=next(f for f in d["frames"] if f.get("label")==label)
    out=[]
    for r in f["rows"]:
        line=""
        for text,(fg,bg,b,i,rev,u) in r:
            fc,bc=FG[fg],BG[bg]
            if rev: fc,bc="#0C0E10","#D7DADD"
            if not text.strip() and not bc: line+=text; continue
            st=[]
            if fc!="#E8EAED": st.append(f"color:{fc}")
            if bc: st.append(f"background:{bc}")
            if b: st.append("font-weight:700")
            if u: st.append("text-decoration:underline")
            t=html.escape(text,quote=False)
            line+=f'<span style="{";".join(st)}">{t}</span>' if st else t
        out.append(line.rstrip())
    while out and not out[-1]: out.pop()
    return "\n".join(out)
res={}
for name,file in (("wide","main-out.json"),("narrow","narrow-out.json")):
    d=json.load(open(f"{S}/tui/{file}"))
    res[name]={l:frame(d,l) for l in ("typed","ask-edit","bounced","ask-run","ask-edit-2","met","diff")}
json.dump(res,open(f"{S}/build/tui.json","w"),ensure_ascii=False)
pre=lambda t,fs:f'<pre style="margin:0;background:#0C0E10;color:#E8EAED;padding:20px;font:{fs}px/1.5 \'JetBrains Mono\',Menlo,monospace;border-radius:12px">{t}</pre>'
open(f"{S}/tui/preview.html","w").write('<meta charset=utf-8><body style="background:#777;display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start">'+"".join(pre(res["wide"][l],13) for l in ("bounced","ask-run","met","diff"))+pre(res["narrow"]["ask-run"],12)+pre(res["narrow"]["met"],12))
