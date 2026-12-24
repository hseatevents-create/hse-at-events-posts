"""Animated physics Reels (a01 onwards): same header, captions and result card as the crowd simulations, with a drawn scene.

Each topic in topics.py gives its look (theme), captions, card, numbers and sound (sound.mjs); <js>.js draws the scene: draw(t) and readout(t),
and optionally prep(t), awaited first (film.js loads the Blender frame there).

Usage: python3 _tools/anim/anim.py a01-gazebo-wind            (writes <folder>/reel.mp4)
       python3 _tools/anim/anim.py --still 1,6.5 a01-gazebo-wind (comma-separated times, one contact sheet in $TMPDIR, no video)
"""
import html, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "crowd")]
import make2, reel, topics  # noqa: E402

B, ROOT, CARD = reel.BRAND, HERE.parent.parent, 6.5
CSS = make2.PAGE.split("</style>")[0] % dict(B, bg=B["background"])
FOLLOW = "Follow for a new safety video every day."
NIGHT = {"bg": B["background"], "fg": "#fff", "muted": B["muted"], "accent": B["accent"], "font": '"Helvetica Neue", Helvetica, Arial', "h1": 62}


def page(tp):
    end = tp["len"]
    c = tp["card"]
    th = NIGHT | tp.get("theme", {})
    rows = "".join(f'<div class="k">{k}</div><div class="big {cls}" style="animation-delay:{end + .2 + .9 * i:.2f}s">{v}</div>' for i, (k, v, cls) in enumerate(c["rows"]))
    caps = "".join(f'<div class="ab l2" style="color:{col};--d:{t1 - t0:.2f}s;animation-delay:{t0 - (.35 if t0 == 0 else 0):.2f}s">{txt}</div>' for t0, t1, txt, col in tp["captions"])
    return f"""{CSS}
.fol{{margin-top:14px;font-size:34px;font-weight:700}}
body,.card{{background:{th["bg"]};color:{th["fg"]};font-family:{th["font"]},sans-serif}}h1{{font-size:{th["h1"]}px}}
.tag,.card .k,.card .src{{color:{th["muted"]}}}.kick,.card .big,.card .h{{color:{th["accent"]}}}.card .big.ok{{color:{th.get("ok", "#3DDC84")}}}</style></head><body><canvas id="c" width="1080" height="1920"></canvas>
<div class="ab tag">{html.escape(B["handle"])}</div><div class="ab kick">{tp["kick"]}</div><h1 class="ab">{tp["title"]}</h1>{caps}
<div class="ab clk" id="clk"></div>
<div class="card" style="animation-delay:{end:.2f}s">{rows}<div class="t">{c["text"]}</div><div class="src">{c["small"]}</div>
<div class="h">{html.escape(B["handle"])}</div><div class="fol">{FOLLOW}</div></div>
<script>
const P = {json.dumps(tp["data"])}, END = {end}, BG = "{th["bg"]}", FG = "{th["fg"]}", MUTED = "{th["muted"]}", AMBER = "{th["accent"]}", RED = "#FF3B30", GREEN = "#3DDC84";
const ctx = document.getElementById("c").getContext("2d"), clk = document.getElementById("clk");
const FONT = (w, s) => `${{w}} ${{s}}px {th["font"]}, sans-serif`;
const text = (s, x, y, w, size, col, align = "left") => {{ ctx.font = FONT(w, size); ctx.fillStyle = col; ctx.textAlign = align; ctx.fillText(s, x, y); ctx.textAlign = "left"; }};
const curve = (pts, t) => {{  // smooth value through [time, value] points
  if (t <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (t <= pts[i][0]) {{ const [a, u] = pts[i - 1], [b, v] = pts[i], p = (t - a) / (b - a); return u + (v - u) * p * p * (3 - 2 * p); }}
  return pts.at(-1)[1];
}};
const hash = (n) => {{ const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); }};
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), lerp = (a, b, p) => a + (b - a) * p;
const ln = (pts, w, c, a = 1) => {{ ctx.globalAlpha = a; ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineCap = ctx.lineJoin = "round"; ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.stroke(); ctx.globalAlpha = 1; }};
const pg = (pts, c, a = 1) => {{ ctx.globalAlpha = a; ctx.fillStyle = c; ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1; }};
const dot = (x, y, r, c, a = 1) => {{ ctx.globalAlpha = a; ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.2832); ctx.fill(); ctx.globalAlpha = 1; }};
const rr = (x, y, w, h, r, c, a = 1) => {{ ctx.globalAlpha = a; ctx.fillStyle = c; ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fill(); ctx.globalAlpha = 1; }};
// standing or walking figure, feet at (x, y), total height h; lean in px at the head, hands = [[dx, dy], ...] from the shoulder in units of h
const human = (x, y, h, c, {{ lean = 0, walk = 0, hands = [[.1, .3], [-.1, .3]], hat = null, skin = c }} = {{}}) => {{
  const w = h * .085, hip = [x + lean * .45, y - h * .47], sh = [x + lean * .85, y - h * .78], st = Math.sin(walk) * h * .16;
  ln([[x + st, y], [(x + st + hip[0]) / 2 + h * .02, y - h * .24], hip], w, c); ln([[x - st, y], [(x - st + hip[0]) / 2 + h * .02, y - h * .24], hip], w, c); ln([hip, sh], h * .17, c);
  hands.forEach(([a, b]) => ln([sh, [sh[0] + a * h * .5 - .02 * h, sh[1] + b * h * .5 + .03 * h], [sh[0] + a * h, sh[1] + b * h]], w * .8, c));
  dot(x + lean, y - h * .925, h * .075, skin); if (hat) {{ ctx.fillStyle = hat; ctx.beginPath(); ctx.arc(x + lean, y - h * .94, h * .088, Math.PI, 0); ctx.fill(); ctx.fillRect(x + lean - h * .1, y - h * .95, h * .2, h * .024); }}
}};
{(HERE / (tp["js"] + ".js")).read_text()}
function seek(t) {{
  document.getAnimations().forEach((a) => {{ a.pause(); a.currentTime = t * 1000; }});
  const s = Math.min(t, END), go = () => {{ ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = BG; ctx.fillRect(0, 0, 1080, 1920); draw(s); clk.textContent = readout(s); }};
  return typeof prep === "function" ? prep(s).then(go) : go();
}}
seek(0);
</script></body></html>"""


def make(name, still=None):
    tp = topics.TOPICS[name]()
    total = tp["len"] + CARD
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        doc = page(tp)
        frames = tmp / "frames"
        frames.mkdir()
        if still:
            (tmp / "p.html").write_text(doc.replace("seek(0);", f"const _seek = seek; seek = (i) => _seek({still}[Math.round(i)]);"))
            subprocess.run(["node", str(HERE.parent / "capture.mjs"), str(tmp / "p.html"), str(frames), "1", str(len(still))], check=True)
            out = Path(tempfile.gettempdir()) / f"{name}.jpg"
            crop = "crop=1080:1300:0:230," if tp["js"] != "film" else ""
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(frames / "%05d.jpg"), "-vf", f"{crop}scale=486:-1,tile={len(still)}x1", "-frames:v", "1", str(out)], check=True)
            print(out)
            return
        (tmp / "p.html").write_text(doc)
        subprocess.run(["node", str(HERE.parent / "capture.mjs"), str(tmp / "p.html"), str(frames), str(reel.FPS), f"{total:.3f}"], check=True)
        snd = tp["sound"]
        fx = snd["fx"] + [[tp["len"], "whoosh"]] + [[tp["len"] + .2 + .9 * i, *snd.get("card", ["hit"])] for i in range(len(tp["card"]["rows"]))]
        (tmp / "snd.json").write_text(json.dumps(snd | {"fx": fx, "total": total, "end": tp["len"]}))
        subprocess.run(["node", str(HERE / "sound.mjs"), str(tmp / "snd.json"), str(tmp / "audio.wav")], check=True)
        out = ROOT / name / "reel.mp4"
        out.parent.mkdir(exist_ok=True)
        dur = reel.encode(tmp, out, total)
    print(f"{out}: {dur:.1f}s, {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    a = sys.argv[1:]
    still = [float(x) for x in a.pop(a.index("--still") + 1).split(",")] if "--still" in a else None
    for n in [x for x in a if x != "--still"]:
        make(n, still)
