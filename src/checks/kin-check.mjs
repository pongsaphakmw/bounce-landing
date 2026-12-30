// characters: they move, they stand still under Reduce Motion, nothing is cut, feet share one line, pictures fit their cards
import { chromium } from "/Users/taawunmw/Desktop/Programming/local-llm/harness-engineering/bounce-bot/rakazo-bounce-wt-landing/apps/web/node_modules/@playwright/test/index.mjs";
const U = "http://127.0.0.1:4330/bot/", b = await chromium.launch(); let bad = 0; const say = (ok, t) => { console.log(ok ? "ok  " : "FAIL", t); if (!ok) bad++; };
const names = ["lai", "lod", "khu", "loi", "ohb", "won", "deed"];
await Promise.all([false, true].map(async (calm) => {
  const c = await b.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: calm ? "reduce" : "no-preference" }), p = await c.newPage(); await p.goto(U, { waitUntil: "networkidle" });
  for (const n of names) { const e = p.locator(`.k-${n} img`); await e.scrollIntoViewIfNeeded(); await p.waitForTimeout(400); const s = []; for (let i = 0; i < 4; i++) { s.push((await e.screenshot({ animations: "allow" })).toString("base64")); await p.waitForTimeout(430); } const same = new Set(s).size === 1; say(calm ? same : !same, `${n} ${calm ? "still under Reduce Motion" : "moves"}`); }
  if (calm) say(await p.evaluate(() => [...document.querySelectorAll(".kin img,.rail .on")].every((e) => /-still\.svg$/.test(e.currentSrc))), "all 12 use the still file under Reduce Motion");
  if (!calm) for (const n of ["lod", "khu", "ohb", "lai", "won"]) { const e = p.locator(`.rail .on[src*=${n}]`); await e.evaluate((x) => x.scrollIntoView({ block: "center", inline: "center", behavior: "instant" })); await p.waitForTimeout(500); const a = await e.screenshot({ animations: "allow" }); await p.waitForTimeout(730); say(!a.equals(await e.screenshot({ animations: "allow" })), `${n} on its card moves`); }
}));
await Promise.all([360, 390, 768, 1024, 1280, 1440, 1920].map(async (w) => {
  const p = await b.newPage({ viewport: { width: w, height: 900 } }); await p.goto(U, { waitUntil: "networkidle" });
  const r = await p.evaluate(() => { const q = (s) => [...document.querySelectorAll(s)], R = (e) => e.getBoundingClientRect(), out = [];
    const foot = (e) => R(e).top + R(e).height * 206 / 232, body = (e) => [R(e).left + R(e).width * 28 / 232, R(e).right - R(e).width * 28 / 232];
    const rows = {}; for (const e of q(".kin img")) { const k = Math.round(R(e.closest("li")).bottom); (rows[k] ||= []).push(foot(e)); const [l, r] = body(e); if (l < 0 || r > innerWidth) out.push("off screen " + e.src.slice(-8)); }
    for (const k in rows) if (Math.max(...rows[k]) - Math.min(...rows[k]) > 1.5) out.push("feet uneven " + rows[k].map((v) => v.toFixed(1)));
    for (const li of q(".rail li")) { const c = R(li.querySelector(".pic")), i = li.querySelector(".pic img"), m = R(i), o = li.querySelector(".on"); if (Math.abs(foot(o) - c.top) > 3) out.push("not standing on card " + (foot(o) - c.top).toFixed(1)); if (!i.matches(".p-rt") && (m.top < c.top || m.bottom > c.bottom)) out.push("picture cut " + i.className); if (m.left < c.left || m.right > c.right) out.push("picture wide " + i.className); if (Math.abs(m.width / m.height - i.naturalWidth / i.naturalHeight) > .02 && i.currentSrc === i.src) out.push("stretched " + i.className); if (R(o).top + R(o).height * 13 / 232 < R(li.parentElement).top) out.push("head cut"); }
    return out; }); say(!r.length, `${w}px layout ${r.join("; ")}`); }));
await b.close(); process.exit(bad ? 1 : 0);
