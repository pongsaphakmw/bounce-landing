"""Records the real bounce TUI in a throwaway repository. The model's words come from a script
(bounce's own `fake` provider); the tools, sandbox, files, diff and tests are real."""
import json, os, pty, select, shutil, signal, struct, subprocess, sys, tempfile, termios, time, fcntl
import pyte

S = os.environ["SCRATCH"]
ROOT = "/Users/taawunmw/Desktop/Programming/local-llm/harness-engineering/bounce"
BOUNCE = f"{S}/bounce-target/release/bounce"
COLS, ROWS = int(os.environ.get("COLS", 110)), int(os.environ.get("ROWS", 34))
work = tempfile.mkdtemp(prefix="bnc-land.", dir="/tmp")
repo = f"{work}/shop"
os.makedirs(repo); os.makedirs(f"{work}/bin"); os.makedirs(f"{work}/claude")
os.symlink(f"{ROOT}/scripts/fake-docker.sh", f"{work}/bin/docker")
env = {k: v for k, v in os.environ.items() if not k.startswith(("BOUNCE_", "ANTHROPIC", "OPENAI", "CLAUDE"))}
env.update(BOUNCE_HOME=f"{work}/h", BOUNCE_MANAGED_SETTINGS=f"{work}/managed.json", BOUNCE_CLAUDE_HOME=f"{work}/claude",
           BOUNCE_SERVER_SPEC=f"{ROOT}/server", TERM="xterm-256color", COLORTERM="truecolor", LANG="en_US.UTF-8",
           PATH=f"{work}/bin:{ROOT}/server/tests/fake_tools:" + os.environ["PATH"], COLUMNS=str(COLS), LINES=str(ROWS))

open(f"{repo}/README.md", "w").write("# shop\n\nPrices are typed by staff, with or without commas: `950`, `1,234`.\n")
open(f"{repo}/prices.py", "w").write('''"""Prices typed by the shop's staff, kept as whole baht."""


def parse_price(text):
    digits = ""
    for char in text.strip():
        if not char.isdigit():
            break
        digits += char
    return int(digits) if digits else None


def total(prices):
    return sum(parse_price(price) or 0 for price in prices)
''')
open(f"{repo}/test_prices.py", "w").write('''import unittest

from prices import parse_price, total


class Prices(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(parse_price("950"), 950)

    def test_commas(self):
        self.assertEqual(parse_price("1,234"), 1234)

    def test_baht_sign(self):
        self.assertEqual(parse_price("฿950"), 950)

    def test_total(self):
        self.assertEqual(total(["1,234", "950"]), 2184)


if __name__ == "__main__":
    unittest.main()
''')
run = lambda *a, **k: subprocess.run(a, cwd=repo, env=env, capture_output=True, text=True, **k)
r = run(BOUNCE, "init", "--git", "--no-trust"); print(r.stdout[-400:], r.stderr[-400:])
run("git", "add", "-A")
run("git", "-c", "user.name=demo", "-c", "user.email=demo@example.test", "commit", "-qm", "shop")
script = json.load(open(sys.argv[1]))
settings = {"provider": "fake", "providers": {"fake": {"tiers": {"main": "scripted-model"}, "delay_ms": script.get("delay_ms", 45), "script": script["steps"]}}, **script.get("settings", {})}
json.dump(settings, open(f"{repo}/.bounce/settings.local.json", "w"), ensure_ascii=False)

pid, fd = pty.fork()
if pid == 0:
    os.chdir(repo)
    os.execve(BOUNCE, [BOUNCE, *script.get("args", [])], env)
fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))
screen = pyte.HistoryScreen(COLS, ROWS, history=2000)
stream = pyte.ByteStream(screen)
frames, start = [], time.time()

def snap(label=None):
    rows = []
    for y in range(ROWS):
        line, runs = screen.buffer[y], []
        for x in range(COLS):
            c = line[x]
            style = (c.fg, c.bg, c.bold, c.italics, c.reverse, c.underscore)
            if runs and runs[-1][1] == style: runs[-1][0] += c.data
            else: runs.append([c.data, style])
        rows.append(runs)
    frame = {"t": round(time.time() - start, 2), "cursor": [screen.cursor.x, screen.cursor.y, screen.cursor.hidden], "rows": rows}
    if label: frame["label"] = label
    if label or not frames or frames[-1]["rows"] != rows or frames[-1]["cursor"] != frame["cursor"]: frames.append(frame)

def pump(seconds):
    end = time.time() + seconds
    while time.time() < end:
        ready, _, _ = select.select([fd], [], [], 0.04)
        if ready:
            try: data = os.read(fd, 65536)
            except OSError: return False
            if not data: return False
            # the app asks the terminal where the cursor is
            if b"\x1b[6n" in data: os.write(fd, f"\x1b[{screen.cursor.y+1};{screen.cursor.x+1}R".encode())
            stream.feed(data)
        snap()
    return True

text = lambda: "\n".join(screen.display)
def wait_for(needle, limit=60):
    end = time.time() + limit
    while time.time() < end:
        if needle in text(): return True
        if not pump(0.1): break
    print("TIMEOUT waiting for", needle); print(text()); return False

KEYS = {"enter": b"\r", "esc": b"\x1b", "ctrl-c": b"\x03", "up": b"\x1b[A", "down": b"\x1b[B", "tab": b"\t"}
try:
    for step in script["play"]:
        if "wait" in step and not wait_for(step["wait"], step.get("limit", 60)): break
        if "pause" in step: pump(step["pause"])
        if "type" in step:
            for ch in step["type"]: os.write(fd, ch.encode()); pump(step.get("speed", 0.035))
        if "key" in step: os.write(fd, KEYS.get(step["key"], step["key"].encode())); pump(0.15)
        if "label" in step:
            pump(0.3); snap(step["label"]); print("=" * 20, step["label"]); print("\n".join(l.rstrip() for l in screen.display))
finally:
    try: os.write(fd, b"\x03"); pump(0.5); os.write(fd, b"\x03"); pump(0.8)
    except OSError: pass
    r = run(BOUNCE, "trace", *script.get("trace", [])); open(f"{S}/tui/trace.txt", "w").write(r.stdout + r.stderr)
    r = run("git", "diff"); open(f"{S}/tui/diff.txt", "w").write(r.stdout)
    r = run("python3", "-m", "unittest"); print("tests after:", r.stderr[-120:])
    print(run(BOUNCE, "daemon", "stop").stdout)
    try: os.kill(pid, signal.SIGTERM)
    except ProcessLookupError: pass
    json.dump({"cols": COLS, "rows": ROWS, "frames": frames}, open(sys.argv[2], "w"), ensure_ascii=False)
    print(len(frames), "frames", work)
    if os.environ.get("KEEP") != "1": shutil.rmtree(work, ignore_errors=True)
