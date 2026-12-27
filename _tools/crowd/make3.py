"""Crowd simulation Reels, third version (sim12 onwards): the simulation of make2.py with a question on screen from the first frame,
a camera that starts close to the action and pulls back, a race bar per panel, lit exits, trails, its own music, and an ending that
asks the viewer something and announces the next simulation. sim02 to sim11 keep make2.py's look.

Usage: python3 -B _tools/crowd/make3.py [--check] [--still 0,3,8] sim12-far-exit [...]   (--still: one contact sheet in $TMPDIR, no video)
"""
import base64, html, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import make2, reel, scenes3  # noqa: E402

B, ROOT, CARD, OUTRO = reel.BRAND, HERE.parent.parent, 4.6, 3.6
make2.AREA = (70, 600, 1010, 1490)
LAB = 78  # label + race bar above each panel


def patch(s, *pairs):
    for a, b in pairs:
        assert s.count(a) == 1, (s.count(a), a)
        s = s.replace(a, b)
    return s


CSS = """
.tag{top:236px}.kick{top:482px;font-size:26px}h1{top:284px;font-size:88px;width:940px;line-height:1.02}h1 b{color:%(accent)s}
.l2{top:524px;font-size:40px;font-weight:800}.clk{top:384px;font-size:52px}
.card{padding:0 90px 200px}.card .big{font-size:180px}
.out{position:absolute;inset:0;background:%(bg)s;display:flex;flex-direction:column;justify-content:center;padding:0 90px 220px;animation:fade .35s both}
.out .q{font-size:96px;font-weight:900;letter-spacing:-2px;line-height:1.05;margin-bottom:28px}.out .c{font-size:42px;font-weight:700;color:%(muted)s;margin-bottom:90px}
.out .n{border-left:12px solid %(accent)s;padding:10px 0 10px 34px}.out .n i{font-style:normal;display:block;font-size:30px;font-weight:800;letter-spacing:5px;color:%(accent)s;margin-bottom:12px}
.out .n b{font-size:58px;font-weight:900;line-height:1.12;display:block}.out .h{margin-top:80px;font-size:42px;font-weight:800}.out .h em{font-style:normal;color:%(accent)s}
</style></head>"""

PAGE = patch(
    make2.PAGE,
    ("</style></head>", CSS),
    ("%(card)s\n<script>", "%(card)s%(outro)s\n<script>"),
    # colour the groups by the scene's own list; grey for "everyone else"
    ('["#4FC3F7","#2E9BE0","#7FD6FF","#3B82C4"]];', '["#4FC3F7","#2E9BE0","#7FD6FF","#3B82C4"], ["#C792EA","#A66BD6","#DDB6F5","#9155C4"], ["#8FA0B5","#7487A0","#A9B7C8","#66788F"]];'),
    ("pick(TEAM[g %% 2])", "pick(TEAM[SC.teams[g]])"), ("ctx.strokeStyle = TEAM[p.grp[i] %% 2][0]; ctx.globalAlpha = .28;", "ctx.strokeStyle = SC.teams ? TEAM[SC.teams[p.grp[i]]][0] : '#BFD4EA'; ctx.globalAlpha = SC.teams ? .3 : .14;"),
    ("  if (SC.teams) for (let i = 0; i < p.N; i++) {", "  if (TS < p.total + 2) for (let i = 0; i < p.N; i++) {"),
    # camera: each panel opens close to its action and pulls back in the first 1.6 s
    ("  // floor\n", """  ctx.save(); ctx.beginPath(); ctx.rect(0, py(vy0), 1080, (vy1 - vy0) * S); ctx.clip();
  const q = Math.min(1, NOW / 1.6), z = 1 + .9 * (1 - q * q * (3 - 2 * q)), cx = px(p.cam[0]), cy = py(p.cam[1]);
  const tx = Math.min(70, Math.max(1010 - 940 * z, 540 - (cx - 70) * z)), ty = Math.min(py(vy0), Math.max(py(vy1) - (vy1 - vy0) * S * z, (py(vy0) + py(vy1)) / 2 - (cy - py(vy0)) * z));
  if (z > 1.001) { ctx.translate(tx, ty); ctx.scale(z, z); ctx.translate(-70, -py(vy0)); }
  // floor
"""),
    ("  for (const z of p.zones || [])", """  for (const [gx, gy, r] of p.glow) { const g = ctx.createRadialGradient(px(gx), py(gy), 0, px(gx), py(gy), r * S); g.addColorStop(0, "rgba(61,220,132,.42)"); g.addColorStop(1, "rgba(61,220,132,0)"); ctx.fillStyle = g; ctx.fillRect(px(vx0), py(vy0), (vx1 - vx0) * S, (vy1 - vy0) * S); }
  for (const z of p.zones || [])"""),
    ('  ctx.fillStyle = "#13263B";', '  ctx.fillStyle = "#1A3350";'),
    ("  for (let i = 0; i < p.N; i++) {\n    if (Q[o + 4 * i] === -32768) continue;\n    const x = px(Q[o + 4 * i] / 100), y", """  if (TS < p.total + 1.5) for (let i = 0; i < p.N; i++) {
    if (Q[o + 4 * i] === -32768) continue;
    if (SC.ring === p.grp[i]) { ctx.strokeStyle = "#FFB020"; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(px(Q[o + 4 * i] / 100), py(Q[o + 4 * i + 1] / 100), .55 * S, 0, 7); ctx.stroke(); }
    const x = px(Q[o + 4 * i] / 100), y"""),
    ("  // panel heading and its own counter / finish time\n", """  for (const [a, b, c, d] of p.barriers) { ctx.lineWidth = .3 * S; ctx.strokeStyle = "#FFB020"; ctx.setLineDash([.9 * S, .45 * S]); ctx.lineCap = "butt"; L(a, b, c, d); ctx.setLineDash([]); }
  ctx.restore();
  if (TS >= p.total) {  // the room is empty: say so in it
    ctx.font = FONT(900, 74); ctx.textAlign = "center"; ctx.fillStyle = p.colour; ctx.fillText(`OUT IN ${Math.floor(p.total / 60)}:${String(Math.floor(p.total %% 60)).padStart(2, "0")}`, px((p.floor[0][0] + p.floor[0][2]) / 2), py((vy0 + vy1) / 2) + 26); ctx.textAlign = "left";
  }
  // race bar: the share of people still inside
  const left = 1 - p.outT.filter((v) => v >= 0 && v <= TS).length / p.N;
  ctx.fillStyle = "rgba(255,255,255,.13)"; ctx.beginPath(); ctx.roundRect(80, p.ly + 14, 920, 14, 7); ctx.fill();
  if (left > .004) { ctx.fillStyle = p.colour; ctx.beginPath(); ctx.roundRect(80, p.ly + 14, Math.max(14, 920 * left), 14, 7); ctx.fill(); }
"""),
    ("ctx.fillText(`${p.countText} ${out}`, 1000, p.ly);", "ctx.fillText(`${p.N - out} LEFT`, 1000, p.ly);"),
    ("ctx.font = FONT(900, 34); ctx.fillStyle = p.colour;", "ctx.font = FONT(900, 32); ctx.fillStyle = p.colour;"),
)


def layout(panels):
    x0, y0, x1, y1 = make2.AREA
    gap = 44
    h = (y1 - y0 - gap * (len(panels) - 1)) / len(panels)
    sc = [min((x1 - x0) / (p["view"][2] - p["view"][0]), (h - LAB) / (p["view"][3] - p["view"][1])) for p in panels]
    hs = [LAB + (p["view"][3] - p["view"][1]) * s for p, s in zip(panels, sc)]
    top, res = y0 + max(0, (y1 - y0 - sum(hs) - gap * (len(panels) - 1)) / 2), []
    for p, s, hh in zip(panels, sc, hs):
        bx0, by0, bx1, _ = p["view"]
        res.append({"s": s, "ox": x0 + ((x1 - x0) - (bx1 - bx0) * s) / 2 - bx0 * s, "oy": top + LAB - by0 * s, "ly": top + 34})
        top += hh + gap
    return res, top - gap + 46


def glow(cfg):
    """Light at each exit people really use (the last gate of every route)."""
    last = {rt[-1] for g in cfg["groups"] for rt in (g.get("routes") or [g["route"]])}
    return [[(g["a"][0] + g["b"][0]) / 2, (g["a"][1] + g["b"][1]) / 2, 1.2 * max(2.6, min(4.5, abs(g["a"][0] - g["b"][0]) + abs(g["a"][1] - g["b"][1])))] for i, g in enumerate(cfg["gates"]) if i in last]


def make(name, check_only=False, still=None):
    sc = scenes3.SCENES[name]()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        res = make2.results(sc, tmp, record=not check_only)
        totals = [[m["total"] for m in r["all"]] for r in res]
        sc["check"](res)  # the card's message must hold in every random crowd
        c = sc["card"](res, totals)
        end = max(r["shown"]["total"] for r in res)
        sim_len = end / sc["speed"] + .5
        out_at, total = sim_len + CARD, sim_len + CARD + OUTRO
        print(name, f"video {total:.1f}s, card at {sim_len:.1f}s", json.dumps(c, ensure_ascii=False))
        if check_only:
            return
        rows = "".join(f'<div class="k">{k}</div><div class="big {cls}" style="animation-delay:{sim_len + .15 + .6 * i:.2f}s">{v}</div>' for i, (k, v, cls) in enumerate(c["rows"]))
        card = f'<div class="card" style="animation-delay:{sim_len:.2f}s">{rows}<div class="t">{c["text"]}</div><div class="src">{c["small"]}</div></div>'
        outro = (f'<div class="out" style="animation-delay:{out_at:.2f}s"><div class="q">{sc["ask"]}</div><div class="c">Tell us in the comments.</div>'
                 f'<div class="n"><i>NEXT SIMULATION</i><b>{sc["next"]}</b></div><div class="h">Follow <em>{html.escape(B["handle"])}</em> to see it.</div></div>')
        caps = "".join(f'<div class="ab l2" style="color:{col};--d:{min(t1, sim_len) - t0:.2f}s;animation-delay:{t0 - (.4 if t0 == 0 else 0):.2f}s">{txt}</div>' for t0, t1, txt, col in sc["captions"](sim_len))
        lay, legend_y = layout(sc["panels"])
        panels = [{"k": k, "label": p["label"], "colour": p["colour"], "view": p["view"], "floor": p["floor"], "walls": p["cfg"]["walls"], "marks": p.get("marks", []), "blocks": p.get("blocks", []),
                   "zones": [], "heatmap": not sc.get("teams"), "grp": r["shown"]["grp"], "outT": r["shown"]["outT"], "total": r["shown"]["total"], "cg": -1, "countText": "", "doneText": "ALL OUT",
                   "cam": p["cam"], "barriers": p.get("barriers", []), "glow": glow(p["cfg"]), **L} for k, (p, r, L) in enumerate(zip(sc["panels"], res, lay))]
        scene = {"panels": panels, "pulses": sc["pulses"](sim_len), "speed": sc["speed"], "rec": sc["speed"] / reel.FPS, "end": end, "bg": B["background"], "muted": B["muted"],
                 "legend": not sc.get("teams"), "legendY": legend_y, "teams": sc.get("teams", False), "ring": sc.get("ring", -1)}
        data = "const DATA = [" + ",".join('"' + base64.b64encode((tmp / f"p{k}.bin").read_bytes()).decode() + '"' for k in range(len(panels))) + "];"
        doc = PAGE % dict(B, speed=f'{sc["speed"]:g}', title=f'{sc["hook"][0]}<br><b>{sc["hook"][1]}</b>', caps=caps, card=card, outro=outro, scene=json.dumps(scene), bg=B["background"])
        doc = doc.replace("<script>\nconst SC", f"<script>\n{data}\nconst SC", 1)
        (tmp / "frames").mkdir()
        if still:
            ts = [sim_len + float(x[1:] or 0) if x[0] == "c" else float(x) for x in still]
            (tmp / "p.html").write_text(doc.replace("seek(0);\n</script>", f"const _seek = seek; seek = (i) => _seek({ts}[Math.round(i)]);\nseek(0);\n</script>"))
            subprocess.run(["node", str(HERE.parent / "capture.mjs"), str(tmp / "p.html"), str(tmp / "frames"), "1", str(len(ts))], check=True)
            out = Path(tempfile.gettempdir()) / f"{name}.jpg"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp / "frames" / "%05d.jpg"), "-vf", f"scale=540:-1,tile={len(ts)}x1", "-frames:v", "1", str(out)], check=True)
            return print(out)
        (tmp / "sim.html").write_text(doc)
        subprocess.run(["node", str(HERE.parent / "capture.mjs"), str(tmp / "sim.html"), str(tmp / "frames"), str(reel.FPS), f"{total:.3f}"], check=True)
        (tmp / "snd.json").write_text(json.dumps({"bed": "crowd", "tune": sc["tune"], "total": total, "end": sim_len, "out": out_at, "fx": []}))
        subprocess.run(["node", str(HERE.parent / "anim" / "sound.mjs"), str(tmp / "snd.json"), str(tmp / "audio.wav")], check=True)
        out = ROOT / sc["folder"] / "reel.mp4"
        out.parent.mkdir(exist_ok=True)
        print(out, f"{reel.encode(tmp, out, total):.1f}s")


if __name__ == "__main__":
    a = sys.argv[1:]
    still = a.pop(a.index("--still") + 1).split(",") if "--still" in a else None
    for n in [x for x in a if not x.startswith("--")] or scenes3.SCENES:
        make(n, "--check" in a, still)
