# Project M: verified facts

Source: `/Users/taawunmw/Desktop/Programming/Project_M/project-m` first read at commit `cc64095`, checked again after the redesign at `d9ca126` (2026-12-25, still version 0.1.11). Read only. The section "After the redesign" wins where it differs; line numbers in the older sections are from `cc64095`.
`SW:` means `/Users/taawunmw/Desktop/Programming/Project_M/project-m-sale-web/app`.
"Ran" means checked on a throwaway build with sample data, not only read in code.

## Read first
- **Thai search works since `d9ca126`.** Ran on a throwaway build with the sample notes: `คูปอง` 6 hits, `ส่วนลด` 5, `ตะกร้า` 7, `โค้ด` 4. The last three gave 0 at `cc64095`. So the page may say it. Seen: in a few result rows for `ส่วนลด` the excerpt is cut before the word, so that row shows no highlight; `คูปอง` (the picture used) shows it in every row.
- **Notes are not plain files.** They are rows in a SQLite database (`src-tauri/migrations/001_initial.sql:9-14`).
- **The installer is not public.** The download host sits behind Cloudflare Access (`RELEASE.md:137-138`).

## Where notes live
- One database per vault: `<vault>/.project-m/project-m.db` (`src-tauri/src/vault.rs:13`, `src-tauri/src/vault.rs:14`).
- Notes and tasks are rows of one `objects` table (`src-tauri/migrations/001_initial.sql:9`, `:11`). The body is BlockNote JSON (`:13`) plus a plain-text copy for search (`:14`).
- Images are files under `<vault>/.project-m/assets/` (`src-tauri/src/commands/asset_io.rs:30`).
- Default vault: `Local vault` inside the app's local data folder (`src-tauri/src/vault.rs:12`, `:215`; folder chosen at `src-tauri/src/lib.rs:99`). Vault list: `registry.db` (`src-tauri/src/vault.rs:52`).
- No database encryption: plain bundled SQLite (`src-tauri/Cargo.toml:45`).

## What leaves the computer
- **Update check, on by default, every launch** (`src/App.tsx:276`) to `https://install.twan-journey.com/latest.json` (`src-tauri/tauri.conf.json:56`). If a newer signed version exists it downloads and installs it without asking, then offers a restart (`src/lib/updater.tsx:5`).
- **Embeddings** (vectors for "related by meaning" links and graph search): default is Ollama on this computer, `http://localhost:11434/v1`, model `nomic-embed-text` (`src-tauri/src/graph/embed.rs:60`, `:62`). Without Ollama running it is skipped. Opening the graph uses cached vectors only (`src-tauri/src/graph/runtime.rs:641`). Settings has Gemini / OpenAI / custom presets (`src/components/Settings/sections/EmbeddingSection.tsx:18`); with one of those, note text and search queries go to that provider.
- **LLM summaries** (short text for graph clusters): **off by default** (`src-tauri/src/graph/llm_config.rs:4`, `:19`). If turned on with a remote provider, note content goes there.
- **Usage log:** off unless `PM_MCP_USAGE_LOG` is set; written to a local file (`src-tauri/src/mcp/log.rs:15`).
- The window's own web content may only connect to the app itself and the dev server (`src-tauri/tauri.conf.json:25`). No telemetry or analytics library found in `src`, `src-tauri/src`, `package.json`, `Cargo.toml` (search, no matches).
- An AI tool connected over MCP receives whatever it reads, and may send it to its model provider. The app cannot prevent that.

## Agent tools (12)
From `src-tauri/src/mcp/server.rs`; ran `tools/list`, same 12 (`mcp-tools_list.json`).

| Tool | Line | Reads or writes |
|---|---|---|
| `search_notes` | `:107` | read |
| `get_note` | `:130` | read |
| `list_tasks` | `:159` | read |
| `get_note_assets` | `:199` | read |
| `get_backlinks` | `:240` | read |
| `get_related` | `:280` | read |
| `graph_search` | `:353` | read |
| `create_note` | `:418` | write |
| `create_task` | `:466` | write |
| `update_task` | `:513` | write |
| `get_community_summary` | `:569` | read |
| `list_vaults` | `:626` | read |

No tool edits a note body, deletes anything, or manages folders (the 12 above are the whole list).
The settings page listed only 8 of them at `cc64095`; at `d9ca126` it lists all 12.

## How access is protected
- Listens on `127.0.0.1` only (`src-tauri/src/mcp/server.rs:732`), port 7465, then 7466, 7467 (`:30`).
- Every request needs `Authorization: Bearer <token>` (`src-tauri/src/mcp/server.rs:743`, `src-tauri/src/mcp/auth.rs:58`).
- Token: 32 random bytes (`src-tauri/src/mcp/auth.rs:70`), stored in `mcp_token`, owner-only `0600` on macOS/Linux (`:44`). No such permission step for Windows (`:41` is unix only).
- A regenerated token works only after restarting the app; the old one stays valid until then (`src-tauri/src/mcp/auth.rs:31`). `docs/mcp.md:27` says otherwise and is wrong.
- Plain HTTP on loopback. Any program that can read the token file can use the server.

## Platforms
- macOS 10.15 or later (`src-tauri/tauri.conf.json:44`), one universal build for Intel and Apple Silicon (`.github/workflows/release.yml:43-44`).
- Windows: NSIS `.exe` and `.msi` built in CI (`.github/workflows/release.yml:47`, `RELEASE.md:3-4`). Not run by me.
- No Linux build in CI, and no mobile release step although `src-tauri/gen/android` and `gen/apple` exist (build matrix, `.github/workflows/release.yml:40-49`).

## Version
- `0.1.11` (`src-tauri/tauri.conf.json:4`, `package.json:4`, `src-tauri/Cargo.toml:3`). Git tag `v0.1.11` exists; whether that build is uploaded was not checked.

## Licence
- **No licence file** in the repo and no `license` field in `src-tauri/Cargo.toml` (package block, `:1-6`). So there is no open-source grant. `project-m-sale-web/PRODUCT.md:42` says "Free and open source (MIT)": not backed by the repo.

## Getting the installer today
- CI builds, uploads to a **private** Cloudflare R2 bucket served at `install.twan-journey.com` behind Cloudflare Access (`RELEASE.md:4-8`). A draft GitHub release is only a backup (`RELEASE.md:7-8`).
- A person needs their email added for browser download (`RELEASE.md:29-30`), or their own service token for the macOS `curl` install script (`RELEASE.md:123-138`; macOS only, `scripts/install.sh:90`).
- **Not signed by Apple or Microsoft**: Gatekeeper and SmartScreen warnings (`RELEASE.md:11-12`, `src-tauri/tauri.conf.json:45`). Only the updater files are signed, with the project's own key (`RELEASE.md:13`).

## After the redesign (`d9ca126`)
- **Trash:** deleted notes and tasks stay 30 days and can be restored (`src-tauri/src/repo/trash.rs:19`). Expired ones are removed when a vault opens (`src-tauri/src/vault.rs:269`). Search and agents do not see them, and no agent tool deletes.
- **Thai search:** a second, substring pass for scripts written without spaces (`src-tauri/src/repo/substring.rs:1`, used in `src-tauri/src/repo.rs:707`).
- **Linked from:** "N notes and N tasks link here" opens a list with the sentence that holds the link. A link in a list of links has no sentence.
- **Task board and list:** the note a task belongs to is shown under its title and opens on click (`src/components/TaskListView/TaskBoard.tsx:80`).
- **Graph:** choosing a topic turns its notes and tasks yellow and fades the rest.
- **Agents page in Settings:** "Copy command" for Claude Code, "Copy config" for Claude Desktop, Cursor and others.
- Still true: SQLite, not plain files; update check at launch; `127.0.0.1` only, with a token (`src-tauri/src/mcp/server.rs:732`); invite-only, unsigned installer.

## Colours, fonts and logo (`d9ca126`)
From `DESIGN.md` and `src/styles/tokens.css`. The ochre is gone. Ink does the work; yellow is only a highlighter pen, never a button or decoration.

| Token | Light | Dark |
|---|---|---|
| background / sidebar / surface | `#ffffff` / `#f6f7f7` / `#f1f3f3` | `#222627` / `#1b1e1f` / `#2e3435` |
| border | `#e4e7e8` | `#363c3e` |
| text / muted | `#17191a` / `#60686b` | `#eceeef` / `#a0a9ac` |
| highlighter | `#ffe45c` with `#17191a` on it | |

- IBM Plex Sans Thai (interface), IBM Plex Sans Thai Looped (note text), IBM Plex Mono (code): `src/styles/tokens.css:64-66`.
- Logo: `logo/mark.svg`, `mark-dark.svg`, `icon-small.svg`, copied unchanged to `src/art/pm-*.svg`. The 3D version on the page is `art-source/s_mark.py`.
- On our page the search section has a full yellow background. That is louder than the app's own rule and is a choice for the sales page only.

## Sales site claims the code does not support
`page.tsx` renders Nav, Hero (with Showcase), ConnectStrip, McpSection, Features, LocalFirst, DownloadSection, Footer.

| Where | Claim | What the code shows |
|---|---|---|
| `SW:/layout.tsx:28`, `SW:/components/Hero.tsx:26` | notes, tasks, images are "plain files on your disk" | notes and tasks are SQLite rows; only images are files |
| `SW:/components/LocalFirst.tsx:33-42` | "Plain files", open in any editor, git/Dropbox it, open format to leave | SQLite database; no export command (`src-tauri/src/lib.rs:127-179`) |
| `SW:/components/LocalFirst.tsx:50-59`, `Showcase.tsx:187` | tree of `.md` files in `~/Documents/project-m` | no `.md` files; database in `.project-m/` |
| `SW:/components/Features.tsx:13-17` | global `⌘⇧Space` quick capture | not built: no global-shortcut plugin; the page is a static mock "deferred" (`src/components/Settings/sections/CaptureSection.tsx:4`) and is not in Settings |
| `SW:/components/Features.tsx:57-58`, `Footer.tsx:28` | import an Obsidian vault | shows "Coming soon" (`src/components/EmptyState/EmptyState.tsx:35-36`) |
| `SW:/components/Features.tsx:75-76` | capture, and "every surface also reachable over MCP" | no capture; no edit, delete, folder or image-upload tool |
| `SW:/components/Features.tsx:48` | checklists beside prose are queryable by status and due date | only separate task objects are queryable, not checklist lines in a note |
| `SW:/components/Features.tsx:28` | "Every mention becomes a link" | backlinks come from `[[links]]` only |
| `SW:/components/Features.tsx:37` | agents fetch the picture and its description | `get_note_assets` returns file path and alt text, not the image (`src-tauri/src/mcp/types.rs:175-181`) |
| `SW:/components/McpSection.tsx:2-5`, `:59-60`, `Showcase.tsx:212` | four tools | 12 |
| `SW:/components/McpSection.tsx:13` | token looks like `pm_live_…` | 64 hex characters, no prefix |
| `SW:/components/McpSection.tsx:60`, `:69` | "without touching the cloud", "Nothing leaves your machine" | update check by default; optional remote providers; the AI client may send what it reads |
| `SW:/components/Hero.tsx:36`, `DownloadSection.tsx:23-30`, `page.tsx:14-36` | anyone can download; latest version fetched | host is behind Cloudflare Access; fallback version is stale `0.1.5` |
| `SW:/components/DownloadSection.tsx:32` | "universal build · free" | universal is macOS only; no price or licence in the repo |
| `SW:/components/Footer.tsx:35` | "Changelog" link | points to the top of the page |
| `SW:/components/Hero.tsx:46` (`Showcase`) | drawing of the app | a mock, not the app; replace with these pictures |

### In `/app` but not rendered today (`page.tsx` does not import them)
| Where | Claim | What the code shows |
|---|---|---|
| `SW:/components/Architecture.tsx:15` | signed 12MB package, signed `.dmg` and `.msi`, under 50MB at idle | installers are unsigned (`RELEASE.md:11`); sizes not measured |
| `SW:/components/Architecture.tsx:20` | vault import with image copying, incremental rescans | "Coming soon" (`src/components/EmptyState/EmptyState.tsx:35-36`) |
| `SW:/components/SetupSection.tsx:30` | click the MCP indicator to reveal your token | it opens the Connection page, which shows the token masked (`src/components/Settings/sections/ConnectionSection.tsx:24`) |
| `SW:/components/SetupSection.tsx:14`, `:35` | pick your AI tool, including Windsurf, in the app's panel | no picker and no Windsurf in the app: only "Copy config" and "Copy command" (`ConnectionSection.tsx:189`, `:207`) |
| `SW:/components/SetupSection.tsx:21` | Cursor: "Choose type command" | the server is HTTP; `docs/mcp.md:108-109` uses a URL block in `~/.cursor/mcp.json` |

### Holds up
- MCP server built in and started with the app (`src-tauri/src/lib.rs:122-123`).
- Loopback plus bearer token (`src-tauri/src/mcp/server.rs:732`, `:743`).
- Agents can search and create notes and tasks (`src-tauri/src/mcp/server.rs:107`, `:418`, `:466`).
- Core notes and tasks need no network: local database (`src-tauri/src/vault.rs:14`), bundled fonts (`src/main.tsx:14-35`).
- macOS and Windows builds are set up in CI (`.github/workflows/release.yml:40-49`).
- Backlinks (`src-tauri/src/commands/mod.rs:653`); image alt text is searchable (`src-tauri/migrations/001_initial.sql:73`).

Not tested: the one-paste setup in Claude Desktop, Cursor, Kiro (`docs/mcp.md:89-90` says some Claude Desktop versions need the `mcp-remote` bridge).

## About the pictures
- They are the app's real frontend (`d9ca126`, production build) rendered in Playwright WebKit, **not** screenshots of the native window. Scripts: `project-m-tools/` (they expect a throwaway clone and build, and never the installed app).
- Note, task, search, backlink and graph data came from the real Rust backend on a throwaway vault of sample notes.
- Set by hand: the date (25 Dec 2026, 10:24), vault path, MCP endpoint and port, token (dots), server status and "last call", no similar notes, no imported code.
- `graph-topic.png` is zoomed in two or three steps. The `m-*.webp` files on the page are crops; `m-connect.webp` is cut above "What agents can do".
- `project-m-before-redesign/` keeps the pictures of the old look. Do not use them.
