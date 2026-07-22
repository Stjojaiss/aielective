#!/usr/bin/env python3
"""Local web UI for the Query Agent (M3). Zero dependencies.

  python3 scripts/serve.py          # http://localhost:8765

The page renders the vault as a force-directed graph. Asking a question
lights up the notes the Query Agent actually walked.
"""

from __future__ import annotations

import json
from http.server import HTTPServer, BaseHTTPRequestHandler

from query import ask, body_of, build_graph, load_notes

PORT = 8765

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Second Brain</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { height: 100%; overflow: hidden; }
  body { font-family: "Avenir Next", Helvetica, sans-serif; background: #12151d;
         color: #eceef4; }
  canvas { position: fixed; inset: 0; display: block; cursor: grab; }
  canvas.dragging { cursor: grabbing; }

  /* the panel owns the left column, the graph breathes in what is left */
  .hud { position: fixed; top: 0; left: 0; bottom: 0; width: 420px;
         padding: 40px 30px; display: flex; flex-direction: column;
         background: linear-gradient(90deg, rgba(18,21,29,0.96) 62%, rgba(18,21,29,0)); }

  header { margin-bottom: 22px; }
  .tag { color: #8fa3ff; font-size: 10px; letter-spacing: 1.8px;
         text-transform: uppercase; margin-bottom: 7px; white-space: nowrap; }
  h1 { font-family: Georgia, serif; font-size: 26px; font-weight: normal; }

  form { display: flex; gap: 8px; }
  input { flex: 1; padding: 13px 18px; border-radius: 11px;
          border: 1px solid #333a4d; background: rgba(26,30,40,0.92);
          color: #eceef4; font-size: 15px; backdrop-filter: blur(8px); }
  input:focus { outline: 1px solid #5b7cfa; }
  button { padding: 13px 22px; border-radius: 11px; border: 0; background: #5b7cfa;
           color: #fff; font-weight: 700; font-size: 15px; cursor: pointer; }
  button:disabled { opacity: 0.5; cursor: default; }

  #answer { margin-top: 18px; overflow-y: auto; background: rgba(26,30,40,0.94);
            border: 1px solid #2b3245; border-radius: 13px; padding: 20px;
            line-height: 1.6; display: none; font-size: 15px; }
  .paths { margin-top: 14px; font-size: 13px; color: #8fa3ff; line-height: 1.8; }
  .badge { display: block; width: fit-content; margin-top: 14px; font-size: 11px; letter-spacing: 1px;
           text-transform: uppercase; padding: 3px 10px; border-radius: 99px;
           border: 1px solid #3a4154; color: #9aa1b5; }

  .legend { position: fixed; bottom: 20px; left: 30px; font-size: 11px;
            color: #4d5468; line-height: 1.7; letter-spacing: 0.3px; z-index: 2; }
  #reset { position: fixed; bottom: 18px; right: 22px; font-size: 11px;
           letter-spacing: 1px; text-transform: uppercase; padding: 6px 14px;
           border-radius: 99px; border: 1px solid #2b3245; background: transparent;
           color: #6b748c; font-weight: 400; display: none; }
</style>
</head>
<body>
<canvas id="c"></canvas>
<div class="hud">
  <header>
    <div class="tag">100% local · zero cost · answers with receipts</div>
    <h1>Second Brain</h1>
  </header>
  <form id="f">
    <input id="q" placeholder="Ask the vault..." autofocus autocomplete="off">
    <button id="b">Ask</button>
  </form>
  <div id="answer"></div>
</div>
<div class="legend">drag to move a note · scroll to zoom · hover to trace links</div>
<button id="reset">clear highlight</button>

<script>
const cv = document.getElementById("c"), ctx = cv.getContext("2d");
const f = document.getElementById("f"), q = document.getElementById("q"),
      b = document.getElementById("b"), out = document.getElementById("answer"),
      resetBtn = document.getElementById("reset");

let nodes = [], links = [], view = {x: 0, y: 0, k: 1};
let hover = null, drag = null, pan = null;
let lit = new Set(), litEdges = new Set(), entryLit = new Set();
let pulse = 0;

const PANEL = 420;
// the graph settles in the space the panel leaves over, not the window centre
const freeX = () => (innerWidth > 900 ? PANEL + (innerWidth - PANEL) / 2 : innerWidth / 2);

const DPR = () => window.devicePixelRatio || 1;
function resize() {
  cv.width = innerWidth * DPR(); cv.height = innerHeight * DPR();
  cv.style.width = innerWidth + "px"; cv.style.height = innerHeight + "px";
  ctx.setTransform(DPR(), 0, 0, DPR(), 0, 0);
}
addEventListener("resize", resize); resize();

// ---- data ----------------------------------------------------------------
fetch("/graph").then(r => r.json()).then(d => {
  const cx = freeX(), cy = innerHeight / 2;
  nodes = d.nodes.map((n, i) => {
    const a = (i / d.nodes.length) * Math.PI * 2;
    return {...n, x: cx + Math.cos(a) * 170, y: cy + Math.sin(a) * 170, vx: 0, vy: 0};
  });
  const byId = Object.fromEntries(nodes.map(n => [n.id, n]));
  links = d.links.map(l => ({s: byId[l.s], t: byId[l.t]}));
  for (const l of links) { l.s.deg = (l.s.deg || 0) + 1; l.t.deg = (l.t.deg || 0) + 1; }
});

const edgeKey = (a, b) => [a, b].sort().join("\\u0000");
const radius = n => 5 + Math.sqrt(n.deg || 0) * 3.4;

// ---- force simulation ----------------------------------------------------
function step() {
  const cx = freeX(), cy = innerHeight / 2;
  for (const n of nodes) {
    if (n === drag) continue;
    // every note pushes every other away, so clusters keep their breathing room
    for (const m of nodes) {
      if (n === m) continue;
      let dx = n.x - m.x, dy = n.y - m.y;
      let d2 = dx * dx + dy * dy || 0.01;
      if (d2 < 90000) {
        const force = 2600 / d2;
        n.vx += dx * force * 0.01; n.vy += dy * force * 0.01;
      }
    }
    n.vx += (cx - n.x) * 0.0016;
    n.vy += (cy - n.y) * 0.0016;
  }
  for (const l of links) {
    const dx = l.t.x - l.s.x, dy = l.t.y - l.s.y;
    const d = Math.hypot(dx, dy) || 0.01;
    const pull = (d - 132) * 0.0075;
    const ux = dx / d * pull, uy = dy / d * pull;
    if (l.s !== drag) { l.s.vx += ux; l.s.vy += uy; }
    if (l.t !== drag) { l.t.vx -= ux; l.t.vy -= uy; }
  }
  for (const n of nodes) {
    if (n === drag) continue;
    n.vx *= 0.86; n.vy *= 0.86;
    n.x += n.vx; n.y += n.vy;
  }
}

// ---- rendering -----------------------------------------------------------
const toScreen = n => ({x: n.x * view.k + view.x, y: n.y * view.k + view.y});

function neighborsOf(node) {
  const s = new Set();
  for (const l of links) {
    if (l.s === node) s.add(l.t);
    if (l.t === node) s.add(l.s);
  }
  return s;
}

function draw() {
  step();
  pulse += 0.045;
  ctx.clearRect(0, 0, innerWidth, innerHeight);

  const focused = hover ? neighborsOf(hover) : null;
  const highlighting = lit.size > 0;

  // links
  for (const l of links) {
    const a = toScreen(l.s), c = toScreen(l.t);
    const onPath = litEdges.has(edgeKey(l.s.id, l.t.id));
    const near = focused && (l.s === hover || l.t === hover);
    let alpha = 0.16, width = 1, color = "143,163,255";
    if (highlighting) alpha = onPath ? 0.95 : 0.05;
    if (near) { alpha = 0.75; width = 1.6; }
    if (onPath) { width = 2.2; color = "125,240,190"; }
    ctx.strokeStyle = `rgba(${color},${alpha})`;
    ctx.lineWidth = width;
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(c.x, c.y); ctx.stroke();
  }

  // nodes
  for (const n of nodes) {
    const p = toScreen(n), r = radius(n) * view.k;
    const onPath = lit.has(n.id), isEntry = entryLit.has(n.id);
    const near = focused && (focused.has(n) || n === hover);

    let dim = 1;
    if (highlighting && !onPath) dim = 0.22;
    else if (focused && !near) dim = 0.3;

    const hue = onPath ? "125,240,190" : "143,163,255";
    const glowR = r * (isEntry ? 4.6 + Math.sin(pulse) * 0.8 : onPath ? 3.6 : 2.6);
    const g = ctx.createRadialGradient(p.x, p.y, r * 0.4, p.x, p.y, glowR);
    g.addColorStop(0, `rgba(${hue},${0.42 * dim})`);
    g.addColorStop(1, `rgba(${hue},0)`);
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(p.x, p.y, glowR, 0, 7); ctx.fill();

    ctx.fillStyle = onPath ? `rgba(160,255,210,${dim})` : `rgba(196,208,255,${dim})`;
    ctx.beginPath(); ctx.arc(p.x, p.y, r, 0, 7); ctx.fill();

    const showLabel = view.k > 0.62 || near || onPath;
    if (showLabel) {
      ctx.font = `${Math.max(10, 11.5 * Math.min(view.k, 1.5))}px "Avenir Next", Helvetica, sans-serif`;
      ctx.textAlign = "center";
      ctx.fillStyle = `rgba(215,222,240,${(onPath ? 0.95 : near ? 0.9 : 0.5) * (highlighting && !onPath ? 0.3 : 1)})`;
      ctx.fillText(n.id, p.x, p.y + r + 14);
    }
  }
  requestAnimationFrame(draw);
}
draw();

// ---- interaction ---------------------------------------------------------
function pick(mx, my) {
  for (const n of nodes) {
    const p = toScreen(n);
    if (Math.hypot(p.x - mx, p.y - my) < radius(n) * view.k + 7) return n;
  }
  return null;
}
cv.addEventListener("mousedown", e => {
  const n = pick(e.clientX, e.clientY);
  if (n) { drag = n; } else { pan = {x: e.clientX - view.x, y: e.clientY - view.y}; }
  cv.classList.add("dragging");
});
addEventListener("mousemove", e => {
  if (drag) {
    drag.x = (e.clientX - view.x) / view.k;
    drag.y = (e.clientY - view.y) / view.k;
    drag.vx = drag.vy = 0;
  } else if (pan) {
    view.x = e.clientX - pan.x; view.y = e.clientY - pan.y;
  } else {
    hover = pick(e.clientX, e.clientY);
  }
});
addEventListener("mouseup", () => { drag = null; pan = null; cv.classList.remove("dragging"); });
cv.addEventListener("wheel", e => {
  e.preventDefault();
  const k = Math.min(3, Math.max(0.3, view.k * (e.deltaY < 0 ? 1.1 : 0.9)));
  // keep the point under the cursor pinned while zooming
  view.x = e.clientX - (e.clientX - view.x) * (k / view.k);
  view.y = e.clientY - (e.clientY - view.y) * (k / view.k);
  view.k = k;
}, {passive: false});

function clearHighlight() {
  lit = new Set(); litEdges = new Set(); entryLit = new Set();
  resetBtn.style.display = "none";
}
resetBtn.onclick = clearHighlight;

// ---- asking --------------------------------------------------------------
f.onsubmit = async (e) => {
  e.preventDefault();
  if (!q.value.trim()) return;
  clearHighlight();
  b.disabled = true; b.textContent = "...";
  out.style.display = "block"; out.textContent = "Walking the graph...";
  try {
    const r = await fetch("/ask", { method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({question: q.value}) });
    const d = await r.json();

    for (const path of d.walk || []) {
      path.forEach((title, i) => {
        lit.add(title);
        if (i > 0) litEdges.add(edgeKey(path[i - 1], title));
      });
    }
    for (const e of d.entries || []) if (lit.has(e)) entryLit.add(e);
    if (lit.size) resetBtn.style.display = "block";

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


def graph_payload() -> dict:
    """Nodes and undirected links of the current vault."""
    notes = load_notes()
    graph = build_graph(notes)
    seen, links = set(), []
    for title, targets in graph.items():
        for target in targets:
            key = tuple(sorted((title, target)))
            if key not in seen:
                seen.add(key)
                links.append({"s": key[0], "t": key[1]})
    nodes = [{"id": t, "deg": len(graph[t]), "excerpt": body_of(notes[t])[:160]}
             for t in sorted(notes)]
    return {"nodes": nodes, "links": links}


class Handler(BaseHTTPRequestHandler):
    def _json(self, payload: dict) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode())

    def do_GET(self):
        if self.path.startswith("/graph"):
            self._json(graph_payload())
            return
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
        self._json(result)

    def log_message(self, fmt, *args):
        print(f"  {args[0]}")


if __name__ == "__main__":
    print(f"Second Brain UI → http://localhost:{PORT}")
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
