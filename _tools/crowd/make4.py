"""Crowd simulation Reels, fourth version (sim16 onwards): one big 3D scene that fills the screen. The same crowd tries one thing after
another, a scoreboard keeps the results, and the last seconds ask a question. Physics: sim2.js (queue_bar.py for the bar).

Usage: python3 -B _tools/crowd/make4.py [--check] [--still 0,3,8] sim16-both-exits-open [...]   (--still: one contact sheet in $TMPDIR, no video)
"""
import base64, html, json, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import make2, queue_bar, queue_lines, reel, scenes4, scenes5  # noqa: E402

B, ROOT = reel.BRAND, HERE.parent.parent
SCENES = {**scenes4.SCENES, **scenes5.SCENES}
HOLD, END, SEEDS = .7, 6.0, [1, 2, 3, 4, 5]

PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;background:@BG@;color:#fff;font-family:"Helvetica Neue",Helvetica,Arial,sans-serif}
canvas{position:absolute;left:0;top:0}
#end{position:absolute;inset:0;background:rgba(14,27,44,.985);padding:0 80px 230px;opacity:0;display:flex;flex-direction:column;justify-content:center}
.r{margin-bottom:34px}.r .n{font-size:42px;font-weight:700;display:flex;justify-content:space-between;align-items:baseline}.r .n b{font-size:92px;font-weight:900;letter-spacing:-2px}
.r .b{height:26px;border-radius:13px;background:rgba(255,255,255,.1);margin-top:8px;overflow:hidden}.r .b i{display:block;height:100%;border-radius:13px}
.les{font-size:54px;font-weight:800;line-height:1.22;margin:48px 0 40px}.les b{color:@ACC@}
.ask{font-size:46px;line-height:1.25;color:#D7E2EF;border-left:10px solid @ACC@;padding-left:28px}
.fol{margin-top:50px;font-size:54px;font-weight:900}.fol b{color:@ACC@}
.sm{margin-top:34px;font-size:25px;line-height:1.35;color:@MUT@}
</style></head><body><canvas id="c" width="1080" height="1920"></canvas>
<div id="end">@ROWS@<div class="les">@LESSON@</div><div class="ask">@ASK@</div><div class="fol">Follow <b>@HANDLE@</b></div><div class="sm">@SMALL@</div></div>
<script>
const SC = @SCENE@;
const RUNS = SC.runs.map((r, k) => { const raw = Uint8Array.from(atob(DATA[k]), (c) => c.charCodeAt(0)), Q = new Int16Array(raw.buffer), N = r.grp.length; return { ...r, Q, N, NF: Q.length / (N * 4) }; });
const ctx = document.getElementById("c").getContext("2d"), INK = "#1C2B40";
const FONT = (w, s) => `${w} ${s}px "Helvetica Neue", Helvetica, Arial, sans-serif`;
const hash = (i) => { const v = Math.sin(i * 127.1 + 3.7) * 43758.5453; return v - Math.floor(v); }, clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ease = (u) => u * u * (3 - 2 * u);
const HAIR = ["#1b1410", "#2b1d14", "#4a3020", "#6b4a2b", "#b8945a", "#8a8a8a", "#111", "#5a2d1a"], SKIN = ["#f1c9a5", "#e0ac84", "#c68642", "#8d5524", "#ffdbac"];
const rgb = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16)), css = (c, k = 1) => `rgb(${c.map((v) => Math.round(clamp(v * k, 0, 255)))})`;
const STOPS = [[0, rgb("#2F86EB")], [.4, rgb("#3FA0F0")], [.5, rgb("#F9BE3C")], [.72, rgb("#F58A25")], [1, rgb("#E2331F")]];
const heat = (u) => { u = clamp(u); let k = 1; while (u > STOPS[k][0]) k++; const [a, p] = STOPS[k - 1], [b, q] = STOPS[k], w = (u - a) / (b - a); return p.map((v, j) => v + (q[j] - v) * w); };
// camera: looks at C.x, C.y on the floor from distance C.d, tilted down by C.p
let C, cp, sp; const F = 1500, MID = 965;
const cam = (x, y, d, p) => { C = { x, y, d }; cp = Math.cos(p); sp = Math.sin(p); };
const P3 = (x, y, z = 0) => { const dy = y - C.y, e = C.d - dy * cp - z * sp, u = -dy * sp + z * cp; return [540 + F * (x - C.x) / e, MID - F * u / e, F / e]; };
const poly = (pts, fill) => { ctx.fillStyle = fill; ctx.beginPath(); pts.forEach((p, i) => { const [a, b] = P3(...p); i ? ctx.lineTo(a, b) : ctx.moveTo(a, b); }); ctx.closePath(); ctx.fill(); };
const line3 = (a, b, col, w) => { const p = P3(...a), q = P3(...b); ctx.strokeStyle = col; ctx.lineWidth = w * (p[2] + q[2]) / 2; ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]); ctx.stroke(); };
const H = .8, T = .16;
function wallH(x0, x1, y, h = H, c = [214, 224, 236]) { if (x0 > x1) [x0, x1] = [x1, x0]; poly([[x0, y + T, 0], [x1, y + T, 0], [x1, y + T, h], [x0, y + T, h]], css(c, .74)); poly([[x0, y - T, h], [x1, y - T, h], [x1, y + T, h], [x0, y + T, h]], css(c, 1.05)); }
function wallV(x, y0, y1, h = H, c = [214, 224, 236]) { const s = x < C.x ? 1 : -1; poly([[x + s * T, y0, 0], [x + s * T, y1, 0], [x + s * T, y1, h], [x + s * T, y0, h]], css(c, .62)); poly([[x - T, y0, h], [x + T, y0, h], [x + T, y1, h], [x - T, y1, h]], css(c, 1)); }
function column(x, y, r, h, c) { const [a, b, s] = P3(x, y), [, t] = P3(x, y, h), R = r * s, k = R * sp; ctx.fillStyle = "rgba(20,32,52,.22)"; ctx.beginPath(); ctx.ellipse(a + R * .3, b + k * .3, R * 1.35, k * 1.35, 0, 0, 7); ctx.fill();
  const g = ctx.createLinearGradient(a - R, 0, a + R, 0); g.addColorStop(0, css(c, .95)); g.addColorStop(1, css(c, .55)); ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(a, b, R, k, 0, 0, Math.PI); ctx.lineTo(a - R, t); ctx.ellipse(a, t, R, k, 0, Math.PI, 0, true); ctx.closePath(); ctx.fill(); ctx.fillStyle = css(c, 1.1); ctx.beginPath(); ctx.ellipse(a, t, R, k, 0, 0, 7); ctx.fill(); }
function person(x, y, col, i, walk, ang, o = {}) {
  const [a, b, s0] = P3(x, y), s = s0 * (.93 + .14 * hash(i + 5)), v = cp * 1.06; if (b < 380 || b > 2050 || a < -60 || a > 1140) return;
  const up = (z) => b - z * s * v, sw = walk ? Math.sin(NOW * 15 + i * 2.4) : 0, w = .23 * s, side = Math.abs(Math.sin(ang)), bw = w * (.74 + .26 * side);
  ctx.fillStyle = "rgba(20,32,52,.26)"; ctx.beginPath(); ctx.ellipse(a + .1 * s, b + .03 * s, .3 * s, .2 * s, 0, 0, 7); ctx.fill();
  ctx.lineCap = "round"; ctx.strokeStyle = "#26344B"; ctx.lineWidth = .155 * s;
  for (const k of [-1, 1]) { ctx.beginPath(); ctx.moveTo(a + k * .08 * s, up(.78)); ctx.lineTo(a + k * .09 * s + sw * k * .1 * s * (1 - side), up(.07 + Math.max(0, sw * k) * .13)); ctx.stroke(); }
  const c2 = css(col, .72), y0 = up(1.42), y1 = up(.72);  // body: rounded, lit from the left
  ctx.strokeStyle = c2; ctx.lineWidth = .115 * s; for (const k of [-1, 1]) { ctx.beginPath(); ctx.moveTo(a + k * bw * .98, y0 + .1 * s); ctx.lineTo(a + k * bw * 1.08 - sw * k * .05 * s, up(.82)); ctx.stroke(); }
  const g = ctx.createLinearGradient(a - bw, 0, a + bw, 0); g.addColorStop(0, css(col, 1.14)); g.addColorStop(.55, css(col)); g.addColorStop(1, c2); ctx.fillStyle = g; ctx.beginPath(); ctx.roundRect(a - bw, y0, 2 * bw, y1 - y0, [bw * .8, bw * .8, bw * .4, bw * .4]); ctx.fill();
  if (o.vest) { ctx.fillStyle = "#F4F7FA"; ctx.fillRect(a - bw, up(1.12), 2 * bw, .07 * s); }
  if (o.bag) { ctx.fillStyle = "#7A3E12"; ctx.beginPath(); ctx.roundRect(a + bw * .7, up(.86), .27 * s, .27 * s, .05 * s); ctx.fill(); }
  const hy = up(1.6), r = .145 * s; ctx.fillStyle = SKIN[Math.floor(hash(i + 21) * 5)]; ctx.beginPath(); ctx.arc(a, hy, r, 0, 7); ctx.fill();
  const away = Math.sin(ang) < .2; ctx.fillStyle = HAIR[Math.floor(hash(i + 31) * 8)]; ctx.beginPath(); away ? ctx.arc(a, hy - .02 * s, r * 1.04, 0, 7) : ctx.arc(a, hy - .03 * s, r * 1.06, Math.PI * .97, Math.PI * 2.03); ctx.fill();
}
function density(r, f) {  // people within 1 m, per m², averaged over the last few records so colours do not flicker
  const { Q, N } = r, d = new Float32Array(N); let m = 0;
  for (let g = Math.max(0, f - 6); g <= f; g += 2, m++) { const o = g * N * 4;
    for (let i = 0; i < N; i++) { const x = Q[o + 4 * i], y = Q[o + 4 * i + 1]; if (x === -32768) continue; d[i] += 1 / Math.PI;
      for (let j = i + 1; j < N; j++) { const a = Q[o + 4 * j]; if (a === -32768) continue; const dx = a - x, dy = Q[o + 4 * j + 1] - y; if (dx * dx + dy * dy < 1e4) { d[i] += 1 / Math.PI; d[j] += 1 / Math.PI; } } } }
  return d.map((v) => v / m);
}
const pill = (txt, x, y, size, bg, fg, al = "center") => { ctx.font = FONT(800, size); const w = ctx.measureText(txt).width + size * 1.1, h = size * 1.7, x0 = al === "center" ? x - w / 2 : x; ctx.fillStyle = bg; ctx.beginPath(); ctx.roundRect(x0, y - h / 2, w, h, h / 2); ctx.fill(); ctx.fillStyle = fg; ctx.textAlign = "center"; ctx.fillText(txt, x0 + w / 2, y + size * .36); ctx.textAlign = "left"; };
let NOW = 0;
function scene(r, ts, u) {
  const { Q, N } = r, f = Math.min(r.NF - 1, Math.max(0, Math.round(ts / r.rec))), o = f * N * 4, prev = Math.max(0, f - 1) * N * 4;
  const bg = ctx.createLinearGradient(0, 380, 0, 1920); bg.addColorStop(0, "#15273E"); bg.addColorStop(1, "#22395A"); ctx.fillStyle = bg; ctx.fillRect(0, 0, 1080, 1920);
  ctx.lineCap = "butt"; for (let i = -14; i <= 30; i += 2) line3([i, C.y - 14], [i, C.y + 13], "rgba(150,180,220,.09)", .04); for (let j = Math.floor(C.y / 2) * 2 - 14; j < C.y + 13; j += 2) line3([-14, j], [30, j], "rgba(150,180,220,.09)", .04);
  for (const [a, b, c, d] of r.floor ?? SC.floor) { poly([[a, b], [c, b], [c, d], [a, d]], "#EDF2F8"); ctx.lineCap = "butt"; for (let i = Math.ceil(a); i <= c; i++) line3([i, b], [i, d], "rgba(60,84,120,.13)", .025); for (let j = Math.ceil(b); j <= d; j++) line3([a, j], [c, j], "rgba(60,84,120,.13)", .025); }
  for (const [x, y, w, n] of r.doors) { const [a, b, s] = P3(x, y + n * .4), R = w * 1.25 * s, g = ctx.createRadialGradient(a, b / sp, 0, a, b / sp, R); g.addColorStop(0, "rgba(30,205,110,.62)"); g.addColorStop(1, "rgba(30,205,110,0)"); ctx.save(); ctx.scale(1, sp); ctx.fillStyle = g; ctx.fillRect(a - R, b / sp - R, 2 * R, 2 * R); ctx.restore(); }
  for (const z of r.zones) { const k = .5 + .5 * Math.sin(NOW * 6); poly([[z.r[0], z.r[1]], [z.r[2], z.r[1]], [z.r[2], z.r[3]], [z.r[0], z.r[3]]], `rgba(${z.c},${.2 + .14 * k})`); }
  const items = [];
  for (const [a, b, c, d] of r.walls) a === c ? wallV(a, Math.min(b, d), Math.max(b, d)) : items.push([b, () => wallH(a, c, b)]);
  for (const [x, y, rad, h] of r.pillars) items.push([y, () => column(x, y, rad, h, [255, 176, 32])]);
  for (const [a, b, c, d, h] of r.boxes) items.push([d, () => { poly([[a, d], [c, d], [c, d, h], [a, d, h]], "#7A4B24"); poly([[a, b, h], [c, b, h], [c, d, h], [a, d, h]], "#C98B4C"); }]);
  r.still.forEach(([x, y, kind], k) => items.push([y, () => person(x, y, rgb(kind === "vest" ? "#C9E300" : kind === "bar" ? "#5B6C8C" : "#A63FE0"), 900 + k, false, kind === "vest" || kind === "bar" ? 1.57 : hash(k) * 6, { vest: kind === "vest" })]));
  const dens = SC.tint === "wait" ? null : density(r, f);
  for (let i = 0; i < N; i++) { const x = Q[o + 4 * i], y = Q[o + 4 * i + 1]; if (x === -32768) continue; const px = Q[prev + 4 * i], mv = px !== -32768 && Math.hypot(x - px, y - Q[prev + 4 * i + 1]) > 5 * r.rec / .33;
    const col = r.grp[i] ? rgb("#A63FE0") : dens ? heat((dens[i] - .6) / 2.3) : r.start[i] !== null && ts > r.start[i] ? [31, 178, 104] : heat((ts - r.inT[i]) / (SC.wait ?? 300));
    items.push([y / 100, () => person(x / 100, y / 100, col, i, mv, Q[o + 4 * i + 2] / 1000, { bag: r.kind && r.kind[i] === SC.bag })]); }
  items.sort((a, b) => a[0] - b[0]).forEach((e) => e[1]());
  for (const [x, y, z, t] of r.signs) { const [a, b, s] = P3(x, y, z); if (b > 560) pill(t, a, b, clamp(s * .46, 20, 40), "#0E9F55", "#fff"); }
  for (const m of r.notes) if (ts >= m.t0 && ts < m.t1) { const [a, b] = P3(m.x, m.y, m.z ?? 2.6), k = 1 + .05 * Math.sin(NOW * 8); pill(m.text, clamp(a, 200, 880), b, 32 * k, m.bg ?? "#FFB020", m.fg ?? INK); }
}
const crowd = (r, ts) => { let n = 0, top = 0; for (const [, d] of r.inT.map((t) => [t, 1]).concat(r.outT.map((t) => [t, -1])).filter(([t]) => t <= ts).sort((a, b) => a[0] - b[0])) top = Math.max(top, n += d); return `${top}`; };
const waited = (r, ts) => { const w = r.inT.map((a, i) => (a < ts ? Math.min(ts, r.start[i]) - a : -1)).filter((v) => v >= 0); return !w.length ? 0 : SC.live === "avg" ? w.reduce((a, b) => a + b) / w.length : Math.max(...w); };
const clock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
function hud(k, ts, u, done) {
  const g = ctx.createLinearGradient(0, 0, 0, 606); g.addColorStop(0, "rgba(14,27,44,1)"); g.addColorStop(.93, "rgba(14,27,44,.96)"); g.addColorStop(1, "rgba(14,27,44,0)"); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 606);
  ctx.textAlign = "left"; SC.title.forEach((t, j) => { let z = SC.size; ctx.font = FONT(900, z); while (ctx.measureText(t).width > 940) ctx.font = FONT(900, --z); ctx.fillStyle = j ? "@ACC@" : "#fff"; ctx.fillText(t, 70, 292 + j * (SC.size * 1.08)); });
  const n = RUNS.length, w = (940 - 16 * (n - 1)) / n; RUNS.forEach((r, j) => { const x = 70 + j * (w + 16), on = j === k, past = j < k || (on && done); ctx.fillStyle = on ? "#fff" : "rgba(255,255,255,.1)"; ctx.beginPath(); ctx.roundRect(x, 436, w, 124, 18); ctx.fill();
    ctx.fillStyle = on ? INK : past ? "#fff" : "#7F93AD"; let z = 27; ctx.font = FONT(700, z); while (ctx.measureText(r.name).width > w - 40) ctx.font = FONT(700, --z); ctx.fillText(r.name, x + 20, 474); ctx.font = FONT(900, 58); ctx.fillStyle = past ? (on ? r.dark : r.colour) : on ? INK : "#7F93AD"; ctx.fillText(past ? r.value : on ? (SC.live === "count" ? crowd(r, ts) : clock(SC.tint === "wait" ? waited(r, ts) : ts)) : "?", x + 20, 540); });
  const cap = RUNS[k].caps.filter((c) => ts >= c[0]).at(-1)?.[1]; if (cap) { const L = cap.split("|"); L.forEach((t, j) => pill(t, 540, 1470 + j * 66 - (L.length - 1) * 33, 37, "rgba(14,27,44,.92)", "#fff")); }
  ctx.font = FONT(700, 23); let x = 80; const lg = SC.tint === "wait" ? [["#2F86EB", "just arrived"], ["#E2331F", `${(SC.wait ?? 300) / 60} min wait`], ["#1FB268", SC.served ?? "being served"]] : [["#2F86EB", "room to move"], ["#F7B32B", "2 people per m²"], ["#E2331F", "3 or more"]]; const tw = lg.reduce((s, [, t]) => s + ctx.measureText(t).width + 62, 0); ctx.fillStyle = "rgba(14,27,44,.8)"; ctx.beginPath(); ctx.roundRect(540 - tw / 2 - 14, 1536, tw + 14, 44, 22); ctx.fill(); x = 540 - tw / 2 + 12;
  for (const [c, t] of lg) { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x + 6, 1558, 9, 0, 7); ctx.fill(); ctx.fillStyle = "#fff"; ctx.fillText(t, x + 24, 1566); x += ctx.measureText(t).width + 62; }
}
function seek(t) {
  NOW = t; let k = 0; while (k < RUNS.length - 1 && t >= RUNS[k + 1].at) k++;
  const r = RUNS[k], u = t - r.at, ts = Math.min(r.total + 2, r.t0 + u * r.speed), done = ts >= r.total, K = SC.cam, z = k ? 1 - .07 * (1 - ease(clamp(u / .8))) : 1 - (1 - K.zoom) * (1 - ease(clamp((t - .5) / 2.4)));
  const near = k ? 0 : 1 - ease(clamp((t - .5) / 2.4)); cam(K.x + (K.nx - K.x) * near, K.y + (K.ny - K.y) * near, K.d * z, K.p);
  scene(r, ts, u); hud(k, Math.min(ts, r.total), u, done);
  if (k && u < .25) { ctx.fillStyle = `rgba(255,255,255,${.75 * (1 - u / .25)})`; ctx.fillRect(0, 600, 1080, 1320); }
  if (done && t < SC.out) { const q = clamp((u - (r.total - r.t0) / r.speed) / .22), s = 1.7 - .7 * ease(q); ctx.globalAlpha = q; ctx.save(); ctx.translate(540, 1000); ctx.scale(s, s); pill(r.stamp, 0, 0, 62, r.dark, "#fff"); ctx.restore(); ctx.globalAlpha = 1; }
  const e = document.getElementById("end"), q = clamp((t - SC.out) / .35); e.style.opacity = q; document.querySelectorAll(".r .b i").forEach((b, j) => { b.style.width = `${b.dataset.w * ease(clamp((t - SC.out - .2 - j * .25) / .6))}%`; });
}
seek(0);
</script></body></html>"""


def results(sc, tmp, record, seeds):
    """Every try on the shown crowd (seed 7) and on five more random crowds; two at a time."""
    def one(job):
        k, seed = job
        r = sc["runs"][k]
        rec = r["speed"] / reel.FPS if record and seed == 7 else None
        if "bar" in r or "lines" in r:
            m = queue_bar.simulate(r["bar"], seed, rec) if "bar" in r else queue_lines.simulate(r["lines"], seed, rec)
            if rec:
                (tmp / f"p{k}.bin").write_bytes(m["bin"])
            m["total"] = max(m["start"])  # the last customer is served
            return m
        m = make2.run(r["cfg"], tmp, f"p{k}" if seed == 7 else f"p{k}s{seed}", seed=seed, rec=rec)
        if r.get("all"):  # the groups only differ in where they start or go: count everyone, no purple
            m["grp"] = [0] * len(m["grp"])
        main = sorted(t for t, g in zip(m["outT"], m["grp"]) if g == 0)  # people walking back in do not count
        m["total"] = main[int(len(main) * sc.get("share", 1)) - 1]
        return m
    jobs = [(k, s) for k in range(len(sc["runs"])) for s in [7] + seeds]
    with ThreadPoolExecutor(3) as ex:
        out = list(ex.map(one, jobs))
    n = 1 + len(seeds)
    return [out[i * n:(i + 1) * n] for i in range(len(sc["runs"]))]


def make(name, check_only=False, still=None):
    sc = SCENES[name]()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        res = results(sc, tmp, not check_only, [] if still else SEEDS)
        val = sc.get("score", lambda m: m["total"])
        nums = [[val(m) for m in r] for r in res]
        fmt = sc.get("fmt", scenes4.clock)
        for r, v in zip(sc["runs"], nums):
            print(f'{name} | {r["name"]}: shown {fmt(v[0])}, six crowds {fmt(min(v))} to {fmt(max(v))}')
        for line in sc.get("extra", lambda res: [])(res):
            print("   ", line)
        assert sc["check"](nums, res), f"{name}: the message does not hold in every crowd"
        if check_only:
            return
        t, runs = 0, []
        for r, rr, v in zip(sc["runs"], res, nums):
            m, cfg = rr[0], r.get("cfg", {})
            colour, dark = {"bad": ("#FF6B5E", "#C9281A"), "mid": ("#FFC04D", "#A86400"), "good": ("#4BE08F", "#0E8A4B")}[r["tone"]]
            runs.append({"name": r["name"], "at": t, "t0": r["t0"], "speed": r["speed"], "rec": r["speed"] / reel.FPS, "total": m["total"], "value": fmt(v[0]), "stamp": r.get("stamp", "ALL OUT IN {}").format(fmt(v[0])),
                         "colour": colour, "dark": dark, "caps": r["caps"], "grp": m["grp"], "start": m["start"], "inT": m["inT"], "outT": m.get("outT"), "walls": r.get("walls", cfg.get("walls", [])), "doors": r.get("doors", []),
                         "zones": r.get("zones", []), "pillars": r.get("pillars", []), "boxes": r.get("boxes", []), "still": r.get("still", []), "signs": r.get("signs", []), "notes": r.get("notes", []), "kind": m.get("kind"), "floor": r.get("floor")})
            t += (m["total"] - r["t0"]) / r["speed"] + HOLD
        out_at, total = t, t + END
        marks = [r["at"] + (r["total"] - r["t0"]) / r["speed"] for r in runs]
        print(name, f"video {total:.1f} s")
        big = max(v[0] for v in nums)
        rows = "".join(f'<div class="r"><div class="n"><span>{html.escape(r["name"])}</span><b style="color:{r["colour"]}">{r["value"]}</b></div><div class="b"><i data-w="{100 * v[0] / big:.1f}" style="background:{r["colour"]}"></i></div></div>' for r, v in zip(runs, nums))
        scene = {"runs": runs, "title": sc["title"], "size": sc.get("size", 74), "floor": sc["floor"], "cam": sc["cam"], "tint": sc.get("tint", "density"), "out": out_at, **{k: sc[k] for k in ("wait", "live", "bag", "served") if k in sc}}
        doc = PAGE
        for a, b in (("@BG@", B["background"]), ("@ACC@", B["accent"]), ("@MUT@", B["muted"]), ("@HANDLE@", B["handle"]), ("@ROWS@", rows), ("@LESSON@", sc["lesson"]), ("@ASK@", sc["ask"]), ("@SMALL@", sc["small"]), ("@SCENE@", json.dumps(scene))):
            doc = doc.replace(a, b)
        data = "const DATA = [" + ",".join('"' + base64.b64encode((tmp / f"p{k}.bin").read_bytes()).decode() + '"' for k in range(len(runs))) + "];"
        doc = doc.replace("<script>\nconst SC", f"<script>\n{data}\nconst SC", 1)
        (tmp / "frames").mkdir()
        if still:
            ts = [out_at + float(x[1:] or 0) if x[0] == "e" else float(x) for x in still]
            (tmp / "p.html").write_text(doc.replace("seek(0);\n</script>", f"const _seek = seek; seek = (i) => _seek({ts}[Math.round(i)]);\nseek(0);\n</script>"))
            subprocess.run(["node", str(HERE.parent / "capture.mjs"), str(tmp / "p.html"), str(tmp / "frames"), "1", str(len(ts))], check=True)
            out = Path(tempfile.gettempdir()) / f"{name}.jpg"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp / "frames" / "%05d.jpg"), "-vf", f"scale=540:-1,tile={len(ts)}x1", "-frames:v", "1", str(out)], check=True)
            return print(out)
        (tmp / "sim.html").write_text(doc)
        subprocess.run(["node", str(HERE.parent / "capture.mjs"), str(tmp / "sim.html"), str(tmp / "frames"), str(reel.FPS), f"{total:.3f}"], check=True)
        (tmp / "snd.json").write_text(json.dumps({"bed": sc.get("bed", "scene"), "tune": sc["tune"], "total": total, "end": out_at, "out": out_at, "marks": marks, "fx": []}))
        subprocess.run(["node", str(HERE.parent / "anim" / "sound.mjs"), str(tmp / "snd.json"), str(tmp / "audio.wav")], check=True)
        out = ROOT / name / "reel.mp4"
        out.parent.mkdir(exist_ok=True)
        print(out, f"{reel.encode(tmp, out, total):.1f}s")


if __name__ == "__main__":
    a = sys.argv[1:]
    still = a.pop(a.index("--still") + 1).split(",") if "--still" in a else None
    for n in [x for x in a if not x.startswith("--")] or SCENES:
        make(n, "--check" in a, still)
