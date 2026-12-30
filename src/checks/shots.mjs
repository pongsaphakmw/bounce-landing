// node shots.mjs <width> <y,y,...|full> <prefix> [height]: what a visitor sees at each scroll position
import { chromium } from "/Users/taawunmw/Desktop/Programming/local-llm/harness-engineering/bounce-bot/rakazo-bounce-wt-landing/apps/web/node_modules/@playwright/test/index.mjs";
const [w, ys, out, hh] = process.argv.slice(2), W = +w, H = +(hh || (W < 700 ? 844 : 900)); const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
p.on("pageerror", (e) => console.log("pageerror", e.message)); p.on("requestfailed", (r) => console.log("missing", r.url())); p.on("response", (r) => r.status() >= 400 && console.log(r.status(), r.url()));
await p.goto("http://127.0.0.1:4330/" + (process.env.P || ""), { waitUntil: "networkidle" }); await p.addStyleTag({ content: "html{scroll-behavior:auto!important}" });
const h = await p.evaluate(() => document.documentElement.scrollHeight); console.log(W, "height", h, "scrollWidth", await p.evaluate(() => document.documentElement.scrollWidth));
const list = ys === "full" ? Array.from({ length: Math.ceil(h / H) }, (_, i) => i * H) : ys.split(",").map((y) => (isNaN(+y) ? y : +y));
for (const [i, y] of list.entries()) { if (typeof y === "string") await p.evaluate((y) => { const [s, o] = y.split("+"); scrollTo(0, document.querySelector(s).getBoundingClientRect().top + scrollY + +(o || 0)); }, y); else await p.evaluate((y) => scrollTo(0, y), y); await p.waitForTimeout(650); await p.screenshot({ path: `look/${out}-${String(i).padStart(2, "0")}.jpg`, type: "jpeg", quality: 82 }); }
await b.close();
