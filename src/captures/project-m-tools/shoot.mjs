// Render the clone's production frontend (repo/dist) in WebKit with a stand-in for Tauri `invoke`.
// No server: files are served straight from disk through Playwright routing.
// Answers come from fixtures.json (produced by the real Rust backend), except the ones marked HAND.
import { readFileSync, existsSync, statSync } from "node:fs";
import { join, extname } from "node:path";
import { webkit } from "/Users/taawunmw/Desktop/Programming/Project_P/node_modules/.pnpm/playwright-core@1.61.1/node_modules/playwright-core/index.mjs";

const W = "/private/tmp/claude-501/s/540541259456/scratchpad/pm2";
const DIST = join(W, "repo/dist");
const OUT = join(W, "out");
const fx = JSON.parse(readFileSync(join(W, "fixtures.json"), "utf8"));

// HAND: the throwaway vault's path is replaced by what a default install would show.
const VAULT_PATH = "/Users/dev/Library/Application Support/com.project-m.app/vaults/Local vault";
fx.get_active_vault.path = VAULT_PATH;
for (const v of fx.list_vaults) v.path = VAULT_PATH;

// HAND: the sample story happens on 25 Dec 2026, so every time stamp moves back by the same amount and the clock is fixed there.
const NOW = new Date("2026-12-25T10:24:00+07:00").getTime();
const newest = Math.max(...[...fx.list_notes, ...fx.list_tasks].map((o) => o.updated_at)), back = newest - (NOW - 9 * 60000);
const shift = (v) => { if (Array.isArray(v)) v.forEach(shift); else if (v && typeof v === "object") for (const k in v) { if (/^(created_at|updated_at|last_opened_at)$/.test(k) && typeof v[k] === "number") v[k] -= back; else shift(v[k]); } };
shift(fx);

const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml",
  ".woff2": "font/woff2", ".woff": "font/woff", ".png": "image/png", ".json": "application/json" };

const only = process.argv.slice(2);
const want = (name) => only.length === 0 || only.includes(name);
const idOf = (title) => [...fx.list_notes, ...fx.list_tasks].find((o) => o.title === title).id;

function standIn(fx) {
  let next = 1;
  const callbacks = new Map();
  window.__UNHANDLED__ = [];
  const handlers = {
    list_vaults: () => fx.list_vaults,
    get_active_vault: () => fx.get_active_vault,
    list_notes: () => fx.list_notes,
    list_tasks: () => fx.list_tasks,
    list_folders: () => fx.list_folders,
    list_graph_sources: () => fx.list_graph_sources,
    get_note: (a) => fx.get_note[a.id],
    get_backlinks: (a) => fx.get_backlinks[a.id] ?? [],
    search_vault: (a) => {
      const hit = fx.search_vault[`${a.input.scope ?? "all"}|${a.input.query.trim()}`];
      if (!hit) window.__UNHANDLED__.push(`search_vault:${a.input.query}`);
      return hit ?? [];
    },
    get_vault_graph: () => fx.get_vault_graph,
    graph_get_view: () => fx.graph_get_view,
    graph_get_communities: () => fx.graph_get_communities,
    embedding_get_config: () => fx.embedding_get_config,
    // HAND from here on: runtime state that lives only in the running app.
    llm_get_config: () => ({ configured: false, base_url: "", model: "", api_key_set: false }),
    mcp_get_config: () => ({ endpoint: "http://127.0.0.1:7465/mcp", token: "\u2022".repeat(16) }),
    mcp_status: () => ({ running: true, port: 7465, last_tool: "get_backlinks", last_activity_ms: Date.now() - 120000 }),
    job_status: () => ({ running: false, kind: null, phase: "", done: 0, total: 0, label: null, cancelable: false, vault_id: null, started_at_ms: 0 }),
    list_code_links: () => [],
    get_similar_notes: () => [], // no local model was running, so the app has none to show
    search_code: () => [], // no code repository imported
    list_trash: () => fx.list_trash,
    updater_auth_headers: () => ({}),
    updater_auth_status: () => ({ configured: false }),
    log_updater_event: () => null,
    app_identifier: () => "com.project-m.app",
    "plugin:updater|check": () => null,
    "plugin:event|listen": () => next++,
    "plugin:event|unlisten": () => null,
    "plugin:window|is_fullscreen": () => false,
    "plugin:app|version": () => "0.1.11",
    llm_unused: () => null,
  };
  window.__TAURI_INTERNALS__ = {
    metadata: { currentWindow: { label: "main" }, currentWebview: { label: "main", windowLabel: "main" } },
    transformCallback(cb) { const id = next++; callbacks.set(id, cb); return id; },
    unregisterCallback(id) { callbacks.delete(id); },
    convertFileSrc: (p) => p,
    async invoke(cmd, args = {}) {
      const h = handlers[cmd];
      if (!h) { window.__UNHANDLED__.push(cmd); throw new Error(`unhandled ${cmd}`); }
      return structuredClone(h(args));
    },
  };
  window.__TAURI_EVENT_PLUGIN_INTERNALS__ = { unregisterListener() {} };
}

const browser = await webkit.launch();

async function open(storage = {}, viewport = { width: 1280, height: 800 }) {
  const context = await browser.newContext({ viewport, deviceScaleFactor: 2, colorScheme: "light", locale: "en-US", timezoneId: "Asia/Bangkok" });
  await context.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (url.hostname !== "app.local") return route.abort();
    let file = join(DIST, decodeURIComponent(url.pathname));
    if (!existsSync(file) || statSync(file).isDirectory()) file = join(DIST, "index.html");
    route.fulfill({ body: readFileSync(file), contentType: TYPES[extname(file)] ?? "application/octet-stream" });
  });
  await context.addInitScript(standIn, fx);
  await context.addInitScript((s) => { for (const [k, v] of Object.entries(s)) localStorage.setItem(k, v); }, storage);
  const page = await context.newPage();
  await page.clock.install({ time: NOW }); // starts at NOW and runs on: the graph needs moving time to settle
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => { if (m.type() === "error" || m.type() === "warning") errors.push(m.text()); });
  await page.goto("http://app.local/");
  await page.locator(".side-top").waitFor();
  return { page, context, errors };
}

async function settle(page, ms = 900) {
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(ms);
}

async function finish(name, { page, context, errors }, clip) {
  await settle(page, 600);
  await page.screenshot({ path: join(OUT, `${name}.png`), animations: "disabled", ...(clip ? { clip } : {}) });
  const unhandled = await page.evaluate(() => window.__UNHANDLED__);
  console.log(name, "unhandled:", JSON.stringify(unhandled), "errors:", JSON.stringify(errors.slice(0, 5)));
  await context.close();
}

const tabs = (entries, active) => ({
  [`pm:tabs:v1:${fx.get_active_vault.id}`]: JSON.stringify({ tabs: entries, activeTabId: active, view: "notes" }),
});
const noteId = idOf("กติกาส่วนลดในตะกร้า");
const noteTabs = tabs([{ id: noteId, view: "notes" }], noteId);


const nav = async (p, t) => { await settle(p, 700); await p.locator(".nav-item", { hasText: t }).first().click(); };
const calm = async (p) => { await p.mouse.move(700, 6); await p.evaluate(() => document.activeElement?.blur()); };
const openFolders = async (p) => { await settle(p, 700); for (const f of ["โค้ด", "เซลปีใหม่"]) { const kid = p.locator(".side-main").getByText(f === "โค้ด" ? "วิธีรันชุดทดสอบ" : "เช็กลิสต์ก่อนปล่อยเวอร์ชัน", { exact: true }); if (!(await kid.count())) { await p.locator(".side-main").getByText(f, { exact: true }).first().click(); await p.waitForTimeout(250); } } };

if (want("note") || want("note-links")) {
  const s = await open(noteTabs); await s.page.locator(".note-links").waitFor(); await openFolders(s.page); await settle(s.page); await calm(s.page);
  console.log("column", JSON.stringify(await s.page.locator(".note-links").boundingBox()));
  await s.page.screenshot({ path: join(OUT, "note.png"), animations: "disabled" });
  await s.page.locator(".note-links-toggle").first().click(); await s.page.locator(".note-links-list").waitFor(); await s.page.mouse.move(700, 6);
  await finish("note-links", s);
}
if (want("board") || want("list")) {
  const s = await open({}); await openFolders(s.page); await nav(s.page, "Tasks"); await calm(s.page); await settle(s.page);
  await s.page.screenshot({ path: join(OUT, "list.png"), animations: "disabled" });
  await s.page.getByRole("button", { name: "Board", exact: true }).click(); await s.page.locator(".task-col").first().waitFor(); await calm(s.page);
  console.log("cols", JSON.stringify(await s.page.locator(".task-col").evaluateAll((L) => L.map((e) => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }))));
  await finish("board", s);
}
for (const [name, query] of [["search", "ส่วนลด"], ["search-cart", "ตะกร้า"], ["search-coupon", "คูปอง"]]) {
  if (!want(name)) continue;
  const s = await open(noteTabs); await s.page.locator(".note-links").waitFor(); await openFolders(s.page);
  await s.page.keyboard.press("Meta+k"); await s.page.getByRole("combobox").fill(query); await s.page.locator(".search-row").first().waitFor(); await s.page.mouse.move(700, 6);
  await settle(s.page); console.log(name, JSON.stringify(await s.page.locator('[role=dialog]').first().boundingBox())); await finish(name, s);
}
if (want("graph")) {
  const s = await open({}); await openFolders(s.page); await nav(s.page, "Graph"); await s.page.locator(".graph-canvas canvas").waitFor(); await calm(s.page); await settle(s.page, 6000);
  await s.page.screenshot({ path: join(OUT, "graph.png"), animations: "disabled" });
  const t = s.page.locator(".graph-topics button"); console.log("topics", await t.allInnerTexts());
  if ((await t.count()) > 1) await t.nth(1).click(); const c = await s.page.locator(".graph-canvas canvas").boundingBox(); await s.page.mouse.move(c.x + c.width * .58, c.y + c.height * .52); for (let i = 0; i < +(process.env.ZOOM ?? 3); i++) { await s.page.mouse.wheel(0, -100); await s.page.waitForTimeout(120); }
  await calm(s.page); await settle(s.page, 1500); await finish("graph-topic", s);
}
if (want("connect")) { const s = await open({}); await settle(s.page, 900); await s.page.getByRole("button", { name: "Settings" }).click(); await s.page.getByText("Connect an agent", { exact: true }).waitFor(); await calm(s.page); await finish("connect", s); }
if (want("notes")) { const s = await open({}); await openFolders(s.page); await nav(s.page, "All notes"); await calm(s.page); await finish("notes", s); }
if (want("connect-small")) { // the app's smallest window, for phones
  const s = await open({}, { width: 880, height: 700 }); await settle(s.page, 900); await s.page.getByRole("button", { name: "Settings" }).click(); await s.page.getByText("Connect an agent", { exact: true }).waitFor(); await calm(s.page); await settle(s.page);
  const c = await s.page.locator(".set-column").boundingBox(), e = await s.page.getByText("Server", { exact: true }).boundingBox(); console.log(JSON.stringify([c, e]));
  await finish("connect-small", s, { x: c.x - 4, y: 40, width: c.width + 8, height: Math.round(e.y - 40 - 24) }); }
await browser.close();
