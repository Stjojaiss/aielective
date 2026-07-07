#!/usr/bin/env python3
"""Local web UI for the Query Agent (M3). Zero dependencies.

  python3 scripts/serve.py          # http://localhost:8765
"""

from __future__ import annotations

import json
from http.server import HTTPServer, BaseHTTPRequestHandler

from query import ask

PORT = 8765

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Second Brain</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: "Avenir Next", Helvetica, sans-serif; background: #191d27;
         color: #eceef4; min-height: 100vh; display: flex; justify-content: center; }
  main { width: min(680px, 92vw); padding: 48px 0; }
  h1 { font-family: Georgia, serif; font-size: 28px; }
  .tag { color: #8fa3ff; font-size: 12px; letter-spacing: 2px;
         text-transform: uppercase; margin-bottom: 8px; }
  form { display: flex; gap: 8px; margin: 24px 0; }
  input { flex: 1; padding: 12px 16px; border-radius: 10px;
          border: 1px solid #3a4154; background: #232837; color: #eceef4; font-size: 15px; }
  input:focus { outline: 1px solid #5b7cfa; }
  button { padding: 12px 20px; border-radius: 10px; border: 0; background: #5b7cfa;
           color: #fff; font-weight: 700; font-size: 15px; cursor: pointer; }
  button:disabled { opacity: 0.5; }
  #answer { background: #232837; border-radius: 12px; padding: 20px; line-height: 1.6;
            display: none; white-space: pre-wrap; }
  .paths { margin-top: 14px; font-size: 13px; color: #8fa3ff; line-height: 1.8; }
  .badge { display: inline-block; margin-top: 12px; font-size: 11px; letter-spacing: 1px;
           text-transform: uppercase; padding: 3px 10px; border-radius: 99px;
           border: 1px solid #3a4154; color: #9aa1b5; }
</style>
</head>
<body>
<main>
  <div class="tag">100% local · zero cost · answers with receipts</div>
  <h1>Second Brain</h1>
  <form id="f">
    <input id="q" placeholder="Ask the vault..." autofocus autocomplete="off">
    <button id="b">Ask</button>
  </form>
  <div id="answer"></div>
</main>
<script>
const f = document.getElementById("f"), q = document.getElementById("q"),
      b = document.getElementById("b"), out = document.getElementById("answer");
f.onsubmit = async (e) => {
  e.preventDefault();
  if (!q.value.trim()) return;
  b.disabled = true; b.textContent = "...";
  out.style.display = "block"; out.textContent = "Walking the graph...";
  try {
    const r = await fetch("/ask", { method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({question: q.value}) });
    const d = await r.json();
    out.innerHTML = "";
    out.append(d.answer);
    if (d.paths.length) {
      const p = document.createElement("div"); p.className = "paths";
      p.innerHTML = "Path:<br>" + d.paths.map(x => "&nbsp;&nbsp;" + x).join("<br>");
      out.append(p);
    }
    const badge = document.createElement("span"); badge.className = "badge";
    badge.textContent = d.covered ? "answered from vault" : "not covered by vault";
    out.append(badge);
  } catch (err) { out.textContent = "Error: " + err; }
  b.disabled = false; b.textContent = "Ask";
};
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(PAGE.encode())

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        question = json.loads(self.rfile.read(length)).get("question", "")
        try:
            result = ask(question)
        except Exception as e:
            result = {"answer": f"Error: {e}", "paths": [], "covered": False}
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())

    def log_message(self, fmt, *args):
        print(f"  {args[0]}")


if __name__ == "__main__":
    print(f"Second Brain UI → http://localhost:{PORT}")
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
