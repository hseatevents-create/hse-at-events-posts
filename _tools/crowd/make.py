"""Crowd simulation Reel: two exits, most people use the door they came in by.

Runs sim.js (Node): "familiar" (shown: 80% head for the main exit) and "nearest" (everyone uses
their closest exit; only its total time is shown on the result card), each for the shown crowd and
5 other random crowds, so the card can state the range rather than one lucky run. Draws the run top-down
in headless Chrome with real-looking people and a density heat map, then reuses reel.py's
soundtrack + encoder.

Usage: python3 _tools/crowd/make.py [out.mp4]      (default: sim01-exit-choice/reel.mp4)
"""
import base64, html, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import reel  # noqa: E402  (BRAND, FPS, soundtrack, encode)

B = reel.BRAND
SPEED = 16          # sim seconds per video second
CARD = 6            # result card length, s
CHECK_SEEDS = [1, 2, 3, 4, 5]   # extra random crowds, for the range on the card
SCALE, X0, Y0 = 42, 110, 600   # px per metre, room's top-left corner in px
SCENE = {"n": 500, "W": 18, "H": 18, "top": 2.5, "seed": 7, "v0": 1.3, "v0spread": 0.15, "preMove": 4,
         "outside": 2.4, "maxT": 600, "shares": [0.8, 0.2],
         "exits": [{"side": "bottom", "a": 3.5, "b": 5.5}, {"side": "right", "a": 9, "b": 11}]}


def run(choice, tmp, data=False, seed=None):
    cfg = dict(SCENE, choice=choice, recordEvery=SPEED / reel.FPS if data else 30, seed=seed or SCENE["seed"])
    (tmp / f"{choice}.json").write_text(json.dumps(cfg))
    args = ["node", str(HERE / "sim.js"), str(tmp / f"{choice}.json")] + ([str(tmp / "frames.bin")] if data else [])
    meta = json.loads(subprocess.run(args, capture_output=True, text=True, check=True).stdout)
    assert meta["done"], f"{choice}: not everyone got out within maxT"
    return meta


def clock(s):
    return f"{int(s) // 60}:{int(s) % 60:02d}"


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;background:%(bg)s;color:#fff;
 font-family:-apple-system,"SF Pro Display","Helvetica Neue",Arial,sans-serif}
canvas{position:absolute;left:0;top:0}
.ab{position:absolute}
.tag{left:80px;top:268px;font-size:28px;font-weight:700;color:%(muted)s}
.kick{left:110px;top:330px;font-size:28px;font-weight:800;letter-spacing:5px;color:%(accent)s}
h1{left:110px;top:372px;font-size:66px;font-weight:900;letter-spacing:-1px;line-height:1}
.l2{left:110px;top:452px;font-size:38px;font-weight:700;opacity:0;animation:cap var(--d) both}
@keyframes cap{0%%{opacity:0;transform:translateY(18px)}10%%{opacity:1;transform:none}88%%{opacity:1}100%%{opacity:0}}
.cnt{top:516px;font-size:30px;font-weight:800;letter-spacing:1px}
.cnt b{font-size:44px;margin-left:10px;font-variant-numeric:tabular-nums}
.clk{right:214px;top:508px;font-size:52px;font-weight:900;font-variant-numeric:tabular-nums}
.pop{animation:pop .45s cubic-bezier(.2,1.5,.4,1) both}
@keyframes pop{from{opacity:0;transform:translateY(30px) scale(.9)}to{opacity:1;transform:none}}
.card{position:absolute;inset:0;background:rgba(14,27,44,.98);display:flex;flex-direction:column;justify-content:center;padding:0 110px 260px;
 animation:fade .4s both}
@keyframes fade{from{opacity:0}to{opacity:1}}
.card .k{font-size:30px;font-weight:800;letter-spacing:5px;color:%(muted)s;margin-bottom:18px}
.card .big{font-size:200px;font-weight:900;letter-spacing:-6px;line-height:.95;color:%(accent)s;font-variant-numeric:tabular-nums;
 animation:slam .5s cubic-bezier(.2,1.5,.4,1) both}
.card .big.ok{color:#3DDC84}
@keyframes slam{from{opacity:0;transform:scale(2.2)}to{opacity:1;transform:none}}
.card .t{font-size:44px;font-weight:700;line-height:1.3;margin:14px 0 70px}
.card .src{font-size:26px;color:%(muted)s;line-height:1.4}
.card .h{margin-top:40px;font-size:52px;font-weight:900;color:%(accent)s}
</style></head><body>
<canvas id="c" width="1080" height="1920"></canvas>
<div class="ab tag">%(handle)s</div>
<div class="ab kick">CROWD SIMULATION · %(speed)s× SPEED</div>
<h1 class="ab">%(n)s people. 2 exits.</h1>
%(caps)s
<div class="ab cnt" style="left:110px;color:%(accent)s">MAIN <b id="c0">0</b></div>
<div class="ab cnt" style="left:380px;color:#5AC8FA">SIDE <b id="c1">0</b></div>
<div class="ab clk" id="clk">0:00</div>
%(card)s
<script>
const M = %(meta)s;
const raw = Uint8Array.from(atob("%(data)s"), (c) => c.charCodeAt(0));
const Q = new Int16Array(raw.buffer), N = M.n, NF = Q.length / (N * 4);
const S = %(scale)s, X0 = %(x0)s, Y0 = %(y0)s, W = M.W, H = M.H, OUT = M.outside;
const px = (x) => X0 + x * S, py = (y) => Y0 + y * S;
const ctx = document.getElementById("c").getContext("2d");
// seeded looks: shirt and hair colours
let sd = 11; const rnd = () => ((sd = (Math.imul(sd, 1664525) + 1013904223) >>> 0) / 4294967296);
const SHIRT = ["#d9534f","#f0ad4e","#5bc0de","#e8e8e8","#2d2d2d","#3a6ea5","#6c9a3b","#8e44ad","#c0392b","#f5d76e","#1abc9c","#7f8c8d","#e67e22","#34495e","#ff7eb6","#ffffff"];
const HAIR = ["#1b1410","#2b1d14","#4a3020","#6b4a2b","#b8945a","#d8c08a","#888888","#111111","#5a2d1a"];
const SKIN = ["#f1c9a5","#e0ac84","#c68642","#8d5524","#5c3a21","#ffdbac"];
const LOOK = Array.from({length: N}, () => [SHIRT[Math.floor(rnd() * SHIRT.length)], HAIR[Math.floor(rnd() * HAIR.length)], 0.2 + rnd() * 0.04, SKIN[Math.floor(rnd() * SKIN.length)]]);
const FONT = (w, s) => `${w} ${s}px "Helvetica Neue", Helvetica, Arial, sans-serif`;
// density heat map: people within 1 m, per m², on a 0.5 m grid
const GC = 0.5, GX = Math.ceil((W + OUT) / GC), GY = Math.ceil((H + OUT) / GC);
const heat = document.createElement("canvas"); heat.width = GX; heat.height = GY;
const hctx = heat.getContext("2d"), img = hctx.createImageData(GX, GY), dens = new Float32Array(GX * GY);
const STOPS = [[1.2, [61,220,132], 0], [2, [61,220,132], .38], [4, [255,176,32], .6], [5, [255,59,48], .72], [9, [255,59,48], .8]];
function colour(d) {
  if (d <= STOPS[0][0]) return [0, 0, 0, 0];
  for (let k = 1; k < STOPS.length; k++) if (d <= STOPS[k][0]) {
    const [d0, c0, a0] = STOPS[k - 1], [d1, c1, a1] = STOPS[k], u = (d - d0) / (d1 - d0);
    return [...c0.map((v, j) => v + (c1[j] - v) * u), a0 + (a1 - a0) * u];
  }
  return [...STOPS.at(-1)[1], STOPS.at(-1)[2]];
}
function room() {
  ctx.fillStyle = "%(bg)s"; ctx.fillRect(0, 0, 1080, 1920);
  ctx.fillStyle = "#13263B"; ctx.fillRect(px(0), py(0), W * S, H * S);
  ctx.strokeStyle = "rgba(255,255,255,.05)"; ctx.lineWidth = 1;
  for (let i = 1; i < W; i++) { ctx.beginPath(); ctx.moveTo(px(i), py(0)); ctx.lineTo(px(i), py(H)); ctx.stroke(); }
  for (let j = 1; j < H; j++) { ctx.beginPath(); ctx.moveTo(px(0), py(j)); ctx.lineTo(px(W), py(j)); ctx.stroke(); }
  ctx.fillStyle = "#22384F"; ctx.fillRect(px(2), py(0), (W - 4) * S, M.top * S - 10);
  ctx.fillStyle = "%(muted)s"; ctx.font = FONT(800, 30); ctx.textAlign = "center"; ctx.fillText("STAGE", px(W / 2), py(M.top / 2) + 6);
  ctx.textAlign = "left";
}
let NOW = 0;  // video time, for the door pulses
function walls() {
  ctx.strokeStyle = "#E8EEF5"; ctx.lineWidth = 7; ctx.lineCap = "square";
  const [m, s] = M.exits;
  const L = (a, b, c, d) => { ctx.beginPath(); ctx.moveTo(px(a), py(b)); ctx.lineTo(px(c), py(d)); ctx.stroke(); };
  L(0, 0, W, 0); L(0, 0, 0, H); L(0, H, m.a, H); L(m.b, H, W, H); L(W, 0, W, s.a); L(W, s.b, W, H);
  ctx.lineWidth = 10; ctx.strokeStyle = "%(accent)s"; L(m.a, H, m.a, H + .35); L(m.b, H, m.b, H + .35);
  ctx.strokeStyle = "#5AC8FA"; L(W, s.a, W + .35, s.a); L(W, s.b, W + .35, s.b);
  ctx.font = FONT(800, 24); ctx.fillStyle = "%(accent)s"; ctx.fillText("MAIN EXIT", px(m.b) + 16, py(H) + 44);
  ctx.save(); ctx.translate(px(W) + 44, py(s.a) - 14); ctx.rotate(-Math.PI / 2); ctx.fillStyle = "#5AC8FA"; ctx.fillText("SIDE EXIT", 0, 0); ctx.restore();
  // legend
  ctx.font = FONT(700, 24); ctx.fillStyle = "%(muted)s"; ctx.fillText("people per m²", px(9.6), py(H) + 44);
  [["2", [61,220,132]], ["4", [255,176,32]], ["5+", [255,59,48]]].forEach(([t, c], k) => {
    const x = px(14.2) + k * 66; ctx.fillStyle = `rgb(${c})`; ctx.beginPath(); ctx.arc(x, py(H) + 36, 10, 0, 7); ctx.fill();
    ctx.fillStyle = "#fff"; ctx.fillText(t, x + 16, py(H) + 44);
  });
}
function draw(f) {
  room();
  const o = f * N * 4;
  dens.fill(0);
  for (let i = 0; i < N; i++) {
    if (Q[o + 4 * i] === -32768) continue;
    const x = Q[o + 4 * i] / 100, y = Q[o + 4 * i + 1] / 100, ci = Math.floor(x / GC), cj = Math.floor(y / GC);
    for (let a = ci - 2; a <= ci + 2; a++) for (let b = cj - 2; b <= cj + 2; b++) {
      if (a < 0 || b < 0 || a >= GX || b >= GY) continue;
      if (((a + .5) * GC - x) ** 2 + ((b + .5) * GC - y) ** 2 <= 1) dens[a + GX * b] += 1 / Math.PI;
    }
  }
  for (let k = 0; k < GX * GY; k++) { const c = colour(dens[k]); img.data.set([c[0], c[1], c[2], c[3] * 255], 4 * k); }
  hctx.putImageData(img, 0, 0);
  ctx.save(); ctx.beginPath(); ctx.rect(px(0), py(0), W * S, H * S); ctx.clip();
  ctx.imageSmoothingEnabled = true; ctx.drawImage(heat, px(0), py(0), GX * GC * S, GY * GC * S); ctx.restore();
  for (const [k, t0, t1] of M.pulses) if (NOW >= t0 && NOW < t1) {  // glow on the door the caption talks about
    const e = M.exits[k], a = .35 + .3 * Math.sin((NOW - t0) * 7);
    ctx.fillStyle = k ? `rgba(90,200,250,${a})` : `rgba(255,176,32,${a})`;
    ctx.beginPath(); e.side === "bottom" ? ctx.arc(px((e.a + e.b) / 2), py(H), 1.6 * S, 0, 7) : ctx.arc(px(W), py((e.a + e.b) / 2), 1.6 * S, 0, 7); ctx.fill();
    ctx.lineWidth = 4; ctx.strokeStyle = k ? "#5AC8FA" : "%(accent)s"; ctx.stroke();
  }
  for (let i = 0; i < N; i++) {
    if (Q[o + 4 * i] === -32768) continue;
    const x = px(Q[o + 4 * i] / 100), y = py(Q[o + 4 * i + 1] / 100), ang = Q[o + 4 * i + 2] / 1000 + Q[o + 4 * i + 3] / 1000;
    const [shirt, hair, half, skin] = LOOK[i], sway = Q[o + 4 * i + 3] / 1000 * 1.6;
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
    // seen from above: shadow, hands swinging opposite each other, rounded shoulders across the walking direction, head
    ctx.fillStyle = "rgba(0,0,0,.4)"; ctx.beginPath(); ctx.ellipse(2.5, 3.5, .16 * S, (half + .03) * S, 0, 0, 7); ctx.fill();
    ctx.fillStyle = skin;
    for (const sgn of [1, -1]) { ctx.beginPath(); ctx.arc(sgn * sway * S, sgn * (half + .02) * S, .045 * S, 0, 7); ctx.fill(); }
    ctx.fillStyle = shirt; ctx.beginPath(); ctx.ellipse(0, 0, .16 * S, half * S, 0, 0, 7); ctx.fill();
    ctx.strokeStyle = "rgba(0,0,0,.45)"; ctx.lineWidth = 1.2; ctx.stroke();
    ctx.fillStyle = skin; ctx.beginPath(); ctx.arc(.035 * S, 0, .105 * S, 0, 7); ctx.fill();
    ctx.fillStyle = hair; ctx.beginPath(); ctx.ellipse(.005 * S, 0, .1 * S, .105 * S, 0, 0, 7); ctx.fill();  // hair covers the back of the head
    ctx.restore();
  }
  walls();
}
const c0 = document.getElementById("c0"), c1 = document.getElementById("c1"), clk = document.getElementById("clk");
function seek(t) {
  document.getAnimations().forEach((a) => { a.pause(); a.currentTime = t * 1000; });
  const ts = Math.min(t * M.speed, M.total), f = Math.min(NF - 1, Math.round(ts / M.recordEvery));
  NOW = t; draw(f);
  c0.textContent = M.outT.filter((v, i) => v >= 0 && v <= ts && M.outDoor[i] === 0).length;
  c1.textContent = M.outT.filter((v, i) => v >= 0 && v <= ts && M.outDoor[i] === 1).length;
  clk.textContent = `${Math.floor(ts / 60)}:${String(Math.floor(ts %% 60)).padStart(2, "0")}`;
}
seek(0);
</script></body></html>"""


def make(out):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        fam, near = run("familiar", tmp, data=True), run("nearest", tmp)
        runs = {c: [m["total"] for m in [fam if c == "familiar" else near] + [run(c, tmp, seed=k) for k in CHECK_SEEDS]]
                for c in ("familiar", "nearest")}
        rng = {c: f"{clock(min(v))} to {clock(max(v))}" for c, v in runs.items()}
        assert min(runs["familiar"]) > max(runs["nearest"]), runs  # the card's message must hold in every run
        sim_len = fam["total"] / SPEED
        total = sim_len + CARD
        card = (f'<div class="card" style="animation-delay:{sim_len:.2f}s">'
                f'<div class="k">EVERYONE OUT</div><div class="big" style="animation-delay:{sim_len + .2:.2f}s">{clock(fam["total"])}</div>'
                f'<div class="t">{fam["counts"][0]} people used the main exit, {fam["counts"][1]} the side exit.</div>'
                f'<div class="k">SAME CROWD, NEAREST EXIT</div><div class="big ok" style="animation-delay:{sim_len + 1.3:.2f}s">{clock(near["total"])}</div>'
                f'<div class="src" style="margin-top:50px">Across {len(CHECK_SEEDS) + 1} random crowds: {rng["familiar"]} vs {rng["nearest"]}.<br>'
                f'Illustrative simulation, social force model (Helbing et al., Nature 2000). Door flow in the model: '
                f'{near["flowPerMetrePerMin"]:.0f} people per metre per minute (UK Green Guide maximum: 82). '
                f'Real people may switch exits when they see a queue; this model does not.</div>'
                f'<div class="h">{html.escape(B["handle"])}</div></div>')
        # captions under the headline, each with the door it points at pulsing (k: 0 main, 1 side, None)
        c1, c2 = 3.5, 7.5
        capl = [(0, c1, "Scenario: 80% head for the way they came in.", "#9FB0C3", None),
                (c1, c2, "The side exit stays almost empty.", "#5AC8FA", 1),
                (c2, sim_len, "The main exit becomes the bottleneck.", B["accent"], 0)]
        caps = "".join(f'<div class="ab l2" style="color:{col};--d:{t1 - t0:.2f}s;animation-delay:{t0 - (.35 if t0 == 0 else 0):.2f}s">{txt}</div>'
                       for t0, t1, txt, col, _ in capl)
        meta = {k: fam[k] for k in ("outT", "outDoor", "total")} | {"pulses": [[k, t0, t1] for t0, t1, _, _, k in capl if k is not None]} | {
            k: SCENE[k] for k in ("n", "W", "H", "top", "outside", "exits")} | {"speed": SPEED, "recordEvery": SPEED / reel.FPS}
        doc = PAGE % dict(B, speed=SPEED, n=SCENE["n"], card=card, caps=caps, meta=json.dumps(meta), scale=SCALE, x0=X0, y0=Y0,
                          bg=B["background"], data=base64.b64encode((tmp / "frames.bin").read_bytes()).decode())
        (tmp / "sim.html").write_text(doc)
        (tmp / "frames").mkdir()
        subprocess.run(["node", str(HERE.parent / "capture.mjs"), str(tmp / "sim.html"), str(tmp / "frames"), str(reel.FPS), f"{total:.3f}"],
                       check=True)
        reel.soundtrack(tmp / "audio.wav", total, [sim_len], [(sim_len + .2, "hit"), (sim_len + 1.3, "hit")], calm=False)
        out.parent.mkdir(exist_ok=True)
        dur = reel.encode(tmp, out, total)
    print(f"{out}: {dur:.1f}s, {out.stat().st_size // 1024} KB | familiar {clock(fam['total'])} {fam['counts']} "
          f"flow {fam['flowPerMetrePerMin']:.0f} | ranges {rng} | nearest {clock(near['total'])} flow {near['flowPerMetrePerMin']:.0f}")


if __name__ == "__main__":
    make(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent.parent / "sim01-exit-choice" / "reel.mp4")
