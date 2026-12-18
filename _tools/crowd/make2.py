"""Crowd simulation Reels, general version (sim02 onwards). Same look as make.py (sim01), any layout from sim2.js,
one panel or two stacked panels ("same crowd, two designs").

Each scene in scenes.py gives the layout(s), captions and a card builder. Every panel is also run on extra random
crowds so the card can state a range, and the scene's check() must hold in every run before anything is rendered.

Usage: python3 _tools/crowd/make2.py sim02-gate-panels [sim03-...]    (writes <folder>/reel.mp4)
       python3 _tools/crowd/make2.py --check sim02-gate-panels       (runs + prints results, no video)
"""
import base64, html, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import reel  # noqa: E402
import scenes  # noqa: E402

B = reel.BRAND
ROOT = HERE.parent.parent
CARD = 6.5
AREA = (70, 540, 1010, 1440)   # where panels go: x0, y0, x1, y1 (inside the Reels safe zone)


def clock(s):
    return f"{int(s) // 60}:{int(s) % 60:02d}"


def run(cfg, tmp, name, seed=None, rec=None):
    c = dict(cfg, seed=seed if seed is not None else cfg["seed"], recordEvery=rec or 60)
    p = tmp / f"{name}.json"
    p.write_text(json.dumps(c))
    args = ["node", str(HERE / "sim2.js"), str(p)] + ([str(tmp / f"{name}.bin")] if rec else [])
    meta = json.loads(subprocess.run(args, capture_output=True, text=True, check=True).stdout)
    assert meta["done"], f"{name} seed {c['seed']}: not everyone got through within maxT"
    return meta


def results(sc, tmp, record=False):
    """Run every panel on its shown crowd and on the extra seeds."""
    out = []
    for k, p in enumerate(sc["panels"] + [{"cfg": c} for c in sc.get("refs", [])]):  # refs: extra runs for the card only
        shown = run(p["cfg"], tmp, f"p{k}", rec=sc["speed"] / reel.FPS if record and k < len(sc["panels"]) else None)
        extra = [run(p["cfg"], tmp, f"p{k}s{s}", seed=s) for s in sc.get("seeds", [1, 2, 3, 4, 5])]
        out.append({"shown": shown, "all": [shown] + extra})
    return out


def layout(panels):
    """Scale and offset per panel, fitted into AREA, stacked and centred vertically."""
    x0, y0, x1, y1 = AREA
    n, gap, lab = len(panels), 40, 50
    h = (y1 - y0 - gap * (n - 1)) / n
    sc = [min((x1 - x0) / (p["view"][2] - p["view"][0]), (h - lab) / (p["view"][3] - p["view"][1])) for p in panels]
    hs = [lab + (p["view"][3] - p["view"][1]) * s for p, s in zip(panels, sc)]
    top = y0 + max(0, (y1 - y0 - sum(hs) - gap * (n - 1)) / 2)
    res = []
    for p, s, hh in zip(panels, sc, hs):
        bx0, by0, bx1, by1 = p["view"]
        res.append({"s": s, "ox": x0 + ((x1 - x0) - (bx1 - bx0) * s) / 2 - bx0 * s, "oy": top + lab - by0 * s, "ly": top + 34})
        top += hh + gap
    return res, top - gap + 50


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;background:%(bg)s;color:#fff;font-family:"Helvetica Neue",Helvetica,Arial,sans-serif}
canvas{position:absolute;left:0;top:0}
.ab{position:absolute}
.tag{left:80px;top:268px;font-size:28px;font-weight:700;color:%(muted)s}
.kick{left:80px;top:330px;font-size:28px;font-weight:800;letter-spacing:5px;color:%(accent)s}
h1{left:80px;top:372px;font-size:62px;font-weight:900;letter-spacing:-1px;line-height:1;width:780px}
.l2{left:80px;top:452px;font-size:36px;font-weight:700;opacity:0;animation:cap var(--d) both;width:920px}
@keyframes cap{0%%{opacity:0;transform:translateY(18px)}10%%{opacity:1;transform:none}88%%{opacity:1}100%%{opacity:0}}
.clk{right:80px;top:372px;font-size:56px;font-weight:900;font-variant-numeric:tabular-nums}
.card{position:absolute;inset:0;background:rgba(14,27,44,.98);display:flex;flex-direction:column;justify-content:center;padding:0 100px 240px;animation:fade .4s both}
@keyframes fade{from{opacity:0}to{opacity:1}}
.card .k{font-size:30px;font-weight:800;letter-spacing:5px;color:%(muted)s;margin-bottom:14px}
.card .big{font-size:170px;font-weight:900;letter-spacing:-5px;line-height:.95;color:%(accent)s;font-variant-numeric:tabular-nums;margin-bottom:40px;
 animation:slam .5s cubic-bezier(.2,1.5,.4,1) both}
.card .big.ok{color:#3DDC84}
.card .big.sm{font-size:110px;letter-spacing:-3px}
@keyframes slam{from{opacity:0;transform:scale(2.2)}to{opacity:1;transform:none}}
.card .t{font-size:42px;font-weight:700;line-height:1.3;margin:0 0 40px}
.card .src{font-size:25px;color:%(muted)s;line-height:1.4}
.card .h{margin-top:36px;font-size:50px;font-weight:900;color:%(accent)s}
</style></head><body>
<canvas id="c" width="1080" height="1920"></canvas>
<div class="ab tag">%(handle)s</div>
<div class="ab kick">CROWD SIMULATION · %(speed)s× SPEED</div>
<h1 class="ab">%(title)s</h1>
%(caps)s
<div class="ab clk" id="clk">0:00</div>
%(card)s
<script>
const SC = %(scene)s;
const PANELS = SC.panels.map((p, k) => {
  const raw = Uint8Array.from(atob(DATA[k]), (c) => c.charCodeAt(0)), Q = new Int16Array(raw.buffer), N = p.grp.length;
  return {...p, Q, N, NF: Q.length / (N * 4)};
});
const ctx = document.getElementById("c").getContext("2d");
const FONT = (w, s) => `${w} ${s}px "Helvetica Neue", Helvetica, Arial, sans-serif`;
let sd = 11; const rnd = () => ((sd = (Math.imul(sd, 1664525) + 1013904223) >>> 0) / 4294967296);
const SHIRT = ["#d9534f","#f0ad4e","#5bc0de","#e8e8e8","#2d2d2d","#3a6ea5","#6c9a3b","#8e44ad","#c0392b","#f5d76e","#1abc9c","#7f8c8d","#e67e22","#34495e","#ff7eb6","#ffffff"];
const TEAM = [["#FFB020","#F59E0B","#FFC857","#E8901A"], ["#4FC3F7","#2E9BE0","#7FD6FF","#3B82C4"]];  // two groups walking different ways
const HAIR = ["#1b1410","#2b1d14","#4a3020","#6b4a2b","#b8945a","#d8c08a","#888888","#111111","#5a2d1a"];
const SKIN = ["#f1c9a5","#e0ac84","#c68642","#8d5524","#5c3a21","#ffdbac"];
const pick = (a) => a[Math.floor(rnd() * a.length)];
for (const p of PANELS) p.look = p.grp.map((g) => [SC.teams ? pick(TEAM[g %% 2]) : pick(SHIRT), pick(HAIR), 0.2 + rnd() * 0.04, pick(SKIN)]);
const STOPS = [[1.2, [61,220,132], 0], [2, [61,220,132], .38], [4, [255,176,32], .6], [5, [255,59,48], .72], [9, [255,59,48], .8]];
function colour(d) {
  if (d <= STOPS[0][0]) return [0, 0, 0, 0];
  for (let k = 1; k < STOPS.length; k++) if (d <= STOPS[k][0]) {
    const [d0, c0, a0] = STOPS[k - 1], [d1, c1, a1] = STOPS[k], u = (d - d0) / (d1 - d0);
    return [...c0.map((v, j) => v + (c1[j] - v) * u), a0 + (a1 - a0) * u];
  }
  return [...STOPS.at(-1)[1], STOPS.at(-1)[2]];
}
const GC = 0.5;
for (const p of PANELS) {  // density heat map: people within 1 m, per m², on a 0.5 m grid
  const [vx0, vy0, vx1, vy1] = p.view;
  p.GX = Math.ceil((vx1 - vx0) / GC); p.GY = Math.ceil((vy1 - vy0) / GC);
  p.heat = document.createElement("canvas"); p.heat.width = p.GX; p.heat.height = p.GY;
  p.hctx = p.heat.getContext("2d"); p.img = p.hctx.createImageData(p.GX, p.GY); p.dens = new Float32Array(p.GX * p.GY);
}
let NOW = 0, TS = 0;
function drawPanel(p) {
  const S = p.s, px = (x) => p.ox + x * S, py = (y) => p.oy + y * S, [vx0, vy0, vx1, vy1] = p.view;
  const L = (a, b, c, d) => { ctx.beginPath(); ctx.moveTo(px(a), py(b)); ctx.lineTo(px(c), py(d)); ctx.stroke(); };
  // floor
  ctx.fillStyle = "#13263B";
  for (const [a, b, c, d] of p.floor) ctx.fillRect(px(a), py(b), (c - a) * S, (d - b) * S);
  ctx.save(); ctx.beginPath(); for (const [a, b, c, d] of p.floor) ctx.rect(px(a), py(b), (c - a) * S, (d - b) * S); ctx.clip();
  ctx.strokeStyle = "rgba(255,255,255,.05)"; ctx.lineWidth = 1;
  for (let i = Math.ceil(vx0); i < vx1; i++) L(i, vy0, i, vy1);
  for (let j = Math.ceil(vy0); j < vy1; j++) L(vx0, j, vx1, j);
  for (const z of p.zones || []) { ctx.fillStyle = z.fill; ctx.fillRect(px(z.r[0]), py(z.r[1]), (z.r[2] - z.r[0]) * S, (z.r[3] - z.r[1]) * S); }
  const f = Math.min(p.NF - 1, Math.round(Math.min(TS, p.total + 3) / SC.rec)), o = f * p.N * 4, Q = p.Q;
  if (p.heatmap) {
    p.dens.fill(0);
    for (let i = 0; i < p.N; i++) {
      if (Q[o + 4 * i] === -32768) continue;
      const x = Q[o + 4 * i] / 100 - vx0, y = Q[o + 4 * i + 1] / 100 - vy0, ci = Math.floor(x / GC), cj = Math.floor(y / GC);
      for (let a = ci - 2; a <= ci + 2; a++) for (let b = cj - 2; b <= cj + 2; b++) {
        if (a < 0 || b < 0 || a >= p.GX || b >= p.GY) continue;
        if (((a + .5) * GC - x) ** 2 + ((b + .5) * GC - y) ** 2 <= 1) p.dens[a + p.GX * b] += 1 / Math.PI;
      }
    }
    for (let k = 0; k < p.GX * p.GY; k++) { const c = colour(p.dens[k]); p.img.data.set([c[0], c[1], c[2], c[3] * 255], 4 * k); }
    p.hctx.putImageData(p.img, 0, 0);
    ctx.imageSmoothingEnabled = true; ctx.drawImage(p.heat, px(vx0), py(vy0), p.GX * GC * S, p.GY * GC * S);
  }
  ctx.restore();
  for (const [k, x, y, r, t0, t1, col] of SC.pulses) if (k === p.k && NOW >= t0 && NOW < t1 && TS < p.total) {  // glow on what the caption talks about
    ctx.globalAlpha = .35 + .3 * Math.sin((NOW - t0) * 7); ctx.fillStyle = col;
    ctx.beginPath(); ctx.arc(px(x), py(y), r * S, 0, 7); ctx.fill(); ctx.globalAlpha = 1;
    ctx.lineWidth = 4; ctx.strokeStyle = col; ctx.stroke();
  }
  if (SC.teams) for (let i = 0; i < p.N; i++) {  // short trails, so lanes and streams show
    ctx.strokeStyle = TEAM[p.grp[i] %% 2][0]; ctx.globalAlpha = .28; ctx.lineWidth = .22 * S; ctx.lineCap = "round"; ctx.beginPath(); let on = false;
    for (let g = Math.max(0, f - 14); g <= f; g++) {
      const q = g * p.N * 4 + 4 * i;
      if (Q[q] === -32768) { on = false; continue; }
      on ? ctx.lineTo(px(Q[q] / 100), py(Q[q + 1] / 100)) : ctx.moveTo(px(Q[q] / 100), py(Q[q + 1] / 100)); on = true;
    }
    ctx.stroke(); ctx.globalAlpha = 1;
  }
  for (let i = 0; i < p.N; i++) {
    if (Q[o + 4 * i] === -32768) continue;
    const x = px(Q[o + 4 * i] / 100), y = py(Q[o + 4 * i + 1] / 100), ang = Q[o + 4 * i + 2] / 1000 + Q[o + 4 * i + 3] / 1000;
    if (x < px(vx0) - 20 || x > px(vx1) + 20 || y < py(vy0) - 20 || y > py(vy1) + 20) continue;
    const [shirt, hair, half, skin] = p.look[i], sway = Q[o + 4 * i + 3] / 1000 * 1.6;
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
    ctx.fillStyle = "rgba(0,0,0,.4)"; ctx.beginPath(); ctx.ellipse(.06 * S, .08 * S, .16 * S, (half + .03) * S, 0, 0, 7); ctx.fill();
    ctx.fillStyle = skin;
    for (const sgn of [1, -1]) { ctx.beginPath(); ctx.arc(sgn * sway * S, sgn * (half + .02) * S, .045 * S, 0, 7); ctx.fill(); }
    ctx.fillStyle = shirt; ctx.beginPath(); ctx.ellipse(0, 0, .16 * S, half * S, 0, 0, 7); ctx.fill();
    ctx.strokeStyle = "rgba(0,0,0,.45)"; ctx.lineWidth = 1.2; ctx.stroke();
    ctx.fillStyle = skin; ctx.beginPath(); ctx.arc(.035 * S, 0, .105 * S, 0, 7); ctx.fill();
    ctx.fillStyle = hair; ctx.beginPath(); ctx.ellipse(.005 * S, 0, .1 * S, .105 * S, 0, 0, 7); ctx.fill();
    ctx.restore();
  }
  for (const b of p.blocks || []) {  // obstacles (vehicle, stall, blocked door)
    const [a, c, d, e] = b.r;
    ctx.fillStyle = b.fill || "#3A4A5E"; ctx.fillRect(px(a), py(c), (d - a) * S, (e - c) * S);
    ctx.lineWidth = 3; ctx.strokeStyle = b.stroke || "#FF3B30"; ctx.strokeRect(px(a), py(c), (d - a) * S, (e - c) * S);
    if (b.cross) { ctx.beginPath(); ctx.moveTo(px(a), py(c)); ctx.lineTo(px(d), py(e)); ctx.moveTo(px(d), py(c)); ctx.lineTo(px(a), py(e)); ctx.stroke(); }
    if (b.text) { ctx.fillStyle = "#fff"; ctx.font = FONT(800, b.size || 22); ctx.textAlign = "center"; ctx.fillText(b.text, px((a + d) / 2), py((c + e) / 2) + 8); ctx.textAlign = "left"; }
  }
  ctx.strokeStyle = "#E8EEF5"; ctx.lineWidth = Math.max(5, .14 * S); ctx.lineCap = "square";
  for (const [a, b, c, d] of p.walls) L(a, b, c, d);
  for (const m of p.marks || []) {
    ctx.save(); ctx.translate(px(m.x), py(m.y)); ctx.rotate(m.rot || 0); ctx.font = FONT(800, m.size || 24); ctx.fillStyle = m.colour || SC.muted;
    ctx.textAlign = m.align || "left"; ctx.fillText(m.text, 0, 0); ctx.restore();
  }
  // panel heading and its own counter / finish time
  ctx.font = FONT(900, 34); ctx.fillStyle = p.colour; ctx.textAlign = "left"; ctx.fillText(p.label, 80, p.ly);
  const out = p.outT.filter((v, i) => v >= 0 && v <= TS && (p.cg < 0 || p.grp[i] === p.cg)).length;
  ctx.textAlign = "right";
  if (TS >= p.total) { ctx.fillStyle = p.colour; ctx.fillText(`${p.doneText} ${Math.floor(p.total / 60)}:${String(Math.floor(p.total %% 60)).padStart(2, "0")}`, 1000, p.ly); }
  else { ctx.fillStyle = "#fff"; ctx.fillText(`${p.countText} ${out}`, 1000, p.ly); }
  ctx.textAlign = "left";
}
function legend() {
  if (!SC.legend) return;
  const y = SC.legendY; ctx.font = FONT(700, 24); ctx.fillStyle = SC.muted; ctx.fillText("people per m²", 80, y);
  [["2", [61,220,132]], ["4", [255,176,32]], ["5+", [255,59,48]]].forEach(([t, c], k) => {
    const x = 270 + k * 70; ctx.fillStyle = `rgb(${c})`; ctx.beginPath(); ctx.arc(x, y - 8, 10, 0, 7); ctx.fill();
    ctx.fillStyle = "#fff"; ctx.fillText(t, x + 16, y);
  });
}
const clk = document.getElementById("clk");
function seek(t) {
  document.getAnimations().forEach((a) => { a.pause(); a.currentTime = t * 1000; });
  NOW = t; TS = Math.min(t * SC.speed, SC.end);
  ctx.fillStyle = SC.bg; ctx.fillRect(0, 0, 1080, 1920);
  PANELS.forEach(drawPanel); legend();
  clk.textContent = `${Math.floor(TS / 60)}:${String(Math.floor(TS %% 60)).padStart(2, "0")}`;
}
seek(0);
</script></body></html>"""


def make(name, check_only=False):
    sc = scenes.SCENES[name]()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        res = results(sc, tmp, record=not check_only)
        totals = [[m["total"] for m in r["all"]] for r in res[:len(sc["panels"])]]
        sc["check"](res)  # the card's message must hold in every random crowd
        summary = {p["label"]: f"{clock(min(t))}-{clock(max(t))} shown {clock(r['shown']['total'])}" for p, t, r in zip(sc["panels"], totals, res)}
        extra = sc.get("report", lambda r: "")(res)
        if check_only:
            print(name, summary, extra)
            return
        end = max(r["shown"]["total"] for r in res)
        sim_len = end / sc["speed"] + 0.6
        total = sim_len + CARD
        c = sc["card"](res, totals)
        rows = "".join(f'<div class="k">{k}</div><div class="big{" " + cls if cls else ""}" style="animation-delay:{sim_len + .2 + .9 * i:.2f}s">{v}</div>'
                       for i, (k, v, cls) in enumerate(c["rows"]))
        card = (f'<div class="card" style="animation-delay:{sim_len:.2f}s">{rows}'
                + (f'<div class="t">{c["text"]}</div>' if c.get("text") else "")
                + f'<div class="src">{c["small"]}</div><div class="h">{html.escape(B["handle"])}</div></div>')
        caps = "".join(f'<div class="ab l2" style="color:{col};--d:{min(t1, sim_len) - t0:.2f}s;animation-delay:{t0 - (.35 if t0 == 0 else 0):.2f}s">{txt}</div>'
                       for t0, t1, txt, col in sc["captions"](sim_len))
        lay, legend_y = layout(sc["panels"])
        panels = []
        for k, (p, r, L) in enumerate(zip(sc["panels"], res, lay)):
            m = r["shown"]
            panels.append({"k": k, "label": p["label"], "colour": p.get("colour", B["accent"]), "view": p["view"], "floor": p["floor"],
                           "walls": p["cfg"]["walls"] + p.get("extraWalls", []), "marks": p.get("marks", []), "blocks": p.get("blocks", []),
                           "zones": p.get("zones", []), "heatmap": p.get("heatmap", True), "grp": m["grp"], "outT": m["outT"], "total": m["total"],
                           "cg": p.get("countGroup", -1), "countText": p.get("countText", "OUT"), "doneText": p.get("doneText", "ALL OUT"), **L})
        scene = {"panels": panels, "pulses": sc.get("pulses", lambda s: [])(sim_len), "speed": sc["speed"], "rec": sc["speed"] / reel.FPS,
                 "end": end, "bg": B["background"], "muted": B["muted"], "legend": sc.get("legend", True), "legendY": legend_y, "teams": sc.get("teams", False)}
        data = "const DATA = [" + ",".join('"' + base64.b64encode((tmp / f"p{k}.bin").read_bytes()).decode() + '"' for k in range(len(panels))) + "];"
        doc = PAGE % dict(B, speed=sc["speed"], title=sc["title"], caps=caps, card=card, scene=json.dumps(scene), bg=B["background"])
        doc = doc.replace("<script>\nconst SC", f"<script>\n{data}\nconst SC", 1)
        (tmp / "sim.html").write_text(doc)
        if "--keep" in sys.argv:
            (ROOT / sc["folder"]).mkdir(exist_ok=True); (ROOT / sc["folder"] / "_sim.html").write_text(doc)
        (tmp / "frames").mkdir()
        subprocess.run(["node", str(HERE.parent / "capture.mjs"), str(tmp / "sim.html"), str(tmp / "frames"), str(reel.FPS), f"{total:.3f}"], check=True)
        hits = [(sim_len + .2 + .9 * i, "hit") for i in range(len(c["rows"]))]
        reel.soundtrack(tmp / "audio.wav", total, [sim_len], hits, calm=False)
        out = ROOT / sc["folder"] / "reel.mp4"
        out.parent.mkdir(exist_ok=True)
        dur = reel.encode(tmp, out, total)
    print(f"{out}: {dur:.1f}s, {out.stat().st_size // 1024} KB | {summary} {extra}")


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    for n in names or scenes.SCENES:
        make(n, check_only="--check" in sys.argv)
