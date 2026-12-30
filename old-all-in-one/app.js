const still = matchMedia("(prefers-reduced-motion: reduce)").matches, $$ = (s, r = document) => [...r.querySelectorAll(s)], $ = (s, r = document) => r.querySelector(s);
// blink
const blink = (b) => { b.classList.add("b1"); setTimeout(() => b.classList.replace("b1", "b2"), 60); setTimeout(() => b.classList.replace("b2", "b1"), 170); setTimeout(() => b.classList.remove("b1"), 230); };
if (!still) $$("[data-blink]").forEach((b) => setInterval(() => !document.hidden && blink(b), 4700));
// one job, three rounds: the ball lands once per check, then rests on the bot
const proof = $(".proof"), track = $(".rounds"), rounds = $$(".round"), ball = $(".floor .ball"), marks = $$(".floor button"), floor = $(".floor"), end = $(".floor .bot"), stops = [0.12, 0.42, 0.72];
let done = false;
const place = () => {
  if (!proof.classList.contains("pin")) return;
  const r = track.getBoundingClientRect(), p = Math.min(1, Math.max(0, (68 - r.top) / (r.height - innerHeight + 68))), W = floor.clientWidth, endX = W - 56, endY = -(112 * 1465 / 1400) + 6;
  // hold on each round, then bounce on: 0-.22 hold 1, .22-.36 move, .36-.56 hold 2, .56-.70 move, .70-.86 hold 3, .86-.97 up onto the bot
  const X = stops.map((s) => s * W), seg = [[.22, .36, X[0], X[1], 0, 0, 104], [.56, .70, X[1], X[2], 0, 0, 104], [.86, .97, X[2], endX, 0, endY, 40]];
  let x = X[0], y = 0, sq = 1; if (p < .08) { const t = p / .08; y = -118 * (1 - t * t); }
  for (const [a, b, x0, x1, y0, y1, h] of seg) if (p >= a) { const t = Math.min(1, (p - a) / (b - a)); x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t - 4 * h * t * (1 - t); }
  for (const c of [.08, .36, .70]) { const d = Math.abs(p - c); if (d < .012) sq = 1 - .16 * (1 - d / .012); }
  ball.style.transform = `translate(${x}px,${y}px) scale(${1 / Math.sqrt(sq)},${sq})`; ball.style.transformOrigin = "50% 100%";
  const n = p < .29 ? 0 : p < .63 ? 1 : 2; rounds.forEach((e, i) => e.classList.toggle("on", i === n)); marks.forEach((e, i) => e.setAttribute("aria-current", i === n));
  if (p >= .97 && !done) { done = true; blink(end); } if (p < .9) done = false;
};
const size = () => { proof.classList.toggle("pin", !still && innerWidth > 1100 && innerHeight > 640); place(); };
marks.forEach((m, i) => m.addEventListener("click", () => { const r = track.getBoundingClientRect(); scrollTo({ top: scrollY + r.top - 68 + [.12, .46, .78][i] * (r.height - innerHeight + 68), behavior: "smooth" }); }));
addEventListener("scroll", () => requestAnimationFrame(place), { passive: true }); addEventListener("resize", size); size();
// gallery
const rail = $(".rail"), go = $$(".ctl button"), sync = () => { go[0].disabled = rail.scrollLeft < 8; go[1].disabled = rail.scrollLeft > rail.scrollWidth - rail.clientWidth - 8; };
go.forEach((b) => b.addEventListener("click", () => rail.scrollBy({ left: b.dataset.go * (rail.firstElementChild.offsetWidth + 20), behavior: still ? "auto" : "smooth" }))); rail.addEventListener("scroll", sync, { passive: true }); sync();
// terminal
$$(".steps button").forEach((b, i, all) => b.addEventListener("click", () => { all.forEach((o) => o.setAttribute("aria-pressed", o === b)); $$(".term .s").forEach((s) => (s.inert = +s.dataset.i !== i)); }));
// Pomu clip: plays only while on screen, never on its own when motion is reduced
const v = $(".pomu video"), vb = $(".pomu .v button"); let held = still; const label = () => (vb.textContent = v.paused ? "เล่นวิดีโอ" : "หยุดวิดีโอ"); v.addEventListener("play", label); v.addEventListener("pause", label);
vb.addEventListener("click", () => { held = !v.paused; v.paused ? v.play() : v.pause(); });
new IntersectionObserver(([e]) => { if (e.isIntersecting) { if (!held) v.play().catch(() => {}); } else v.pause(); }, { threshold: .35 }).observe(v);
