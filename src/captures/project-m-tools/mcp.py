"""Tiny MCP client for the throwaway app instance. Port and token are passed in."""
import json
import urllib.request


class Mcp:
    def __init__(self, port, token_file):
        self.url = f"http://127.0.0.1:{int(port)}/mcp"
        self.token = open(token_file).read().strip()
        self.session = None
        self.n = 0
        self.rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                "clientInfo": {"name": "landing-seed", "version": "1"}})
        self.rpc("notifications/initialized", {}, notify=True)

    def rpc(self, method, params, notify=False):
        self.n += 1
        msg = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notify:
            msg["id"] = self.n
        headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json",
                   "Accept": "application/json, text/event-stream"}
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        req = urllib.request.Request(self.url, data=json.dumps(msg).encode(), headers=headers)
        with urllib.request.urlopen(req, timeout=30) as resp:
            self.session = resp.headers.get("Mcp-Session-Id") or self.session
            if notify:
                return None
            # SSE framed: read until the reply with our id arrives
            for raw in resp:
                line = raw.decode().strip()
                if line.startswith("data:"):
                    line = line[5:].strip()
                if not line.startswith("{"):
                    continue
                reply = json.loads(line)
                if reply.get("id") == self.n:
                    return reply
        raise RuntimeError(f"no reply for {method}")

    def call(self, tool, args):
        reply = self.rpc("tools/call", {"name": tool, "arguments": args})
        if "error" in reply or reply["result"].get("isError"):
            raise RuntimeError(json.dumps(reply, ensure_ascii=False))
        return reply
