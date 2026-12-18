#!/usr/bin/env python3
"""Render a Reel-only post (folder r*/ with reel.json + sources.md) as an animated, faceless 9:16 video: reel.mp4.

Reels carry their own topics, not repeats of the carousels. Scenes (reel.json "slides"):
  cover {kicker,title,sub}  quiz {kicker,question}  myth {kicker,text}
  stat {kicker,big,unit,body,source}  point {kicker,title,body,source}  cta {title,body}
Words pop in, numbers slam and count up, "per m²" stats get a 1 m² square filling with people,
quizzes count down 3-2-1, myths get stamped FALSE, and a generated soundtrack is mixed in
(beat + whooshes; no beat on case studies). reel.json goes through the same checks as carousels.

Needs ffmpeg, Node 22+ and Google Chrome. Run on your Mac after editing reel.json, then commit.

Usage:
  python3 reel.py r01-lightning-quiz    # one Reel
  python3 reel.py                       # every r*/ Reel
"""
import html, json, math, random, re, struct, subprocess, sys, tempfile, wave
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
BRAND = json.loads((TOOLS / "brand.json").read_text())
FPS = 30
BPM = 112

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;background:%(background)s;color:#fff;overflow:hidden;
 font-family:-apple-system,"SF Pro Display","Helvetica Neue",Arial,sans-serif}
.grid{position:absolute;inset:-200px 0 0 0;background-image:linear-gradient(rgba(255,255,255,.035) 2px,transparent 2px),
 linear-gradient(90deg,rgba(255,255,255,.035) 2px,transparent 2px);background-size:90px 90px;animation:pan var(--D) linear both}
@keyframes pan{to{transform:translateY(180px)}}
.glow{position:absolute;width:1100px;height:1100px;border-radius:50%%;
 background:radial-gradient(circle,rgba(255,176,32,.16),transparent 62%%);animation:drift var(--D) ease-in-out both}
@keyframes drift{0%%{transform:translate(-500px,0)}50%%{transform:translate(300px,700px)}100%%{transform:translate(-200px,1200px)}}
.prog{position:absolute;left:80px;right:80px;top:236px;height:8px;border-radius:4px;background:rgba(255,255,255,.12);overflow:hidden}
.prog i{display:block;height:100%%;background:%(accent)s;transform-origin:left;animation:grow var(--D) linear both}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.tag{position:absolute;left:80px;top:268px;font-size:28px;font-weight:700;color:%(muted)s;letter-spacing:.5px}
.wipe{position:absolute;top:-100px;bottom:-100px;width:520px;left:0;background:%(accent)s;transform:translateX(-1400px) skewX(-14deg);
 animation:wipe .5s cubic-bezier(.6,0,.4,1) both}
@keyframes wipe{from{transform:translateX(-1400px) skewX(-14deg)}to{transform:translateX(1700px) skewX(-14deg)}}
.scene{position:absolute;left:80px;right:140px;top:340px;bottom:470px;display:flex;flex-direction:column;justify-content:center}
@keyframes sin{from{opacity:0;transform:translateX(140px)}to{opacity:1;transform:none}}
@keyframes sout{to{opacity:0;transform:translateX(-160px)}}
.kick{font-size:34px;font-weight:800;letter-spacing:6px;text-transform:uppercase;color:%(accent)s;margin-bottom:28px;animation:slide .45s cubic-bezier(.2,.9,.3,1) both}
@keyframes slide{from{opacity:0;transform:translateX(-80px)}to{opacity:1;transform:none}}
.w{display:inline-block;animation:wordin .38s cubic-bezier(.2,.9,.3,1.35) both}
@keyframes wordin{from{opacity:0;transform:translateY(30px) scale(.9)}to{opacity:1;transform:none}}
.b{color:%(accent)s;font-weight:800}
h1{font-size:96px;line-height:1.06;font-weight:900;letter-spacing:-1.5px}
h1 .w{animation-name:pop}
@keyframes pop{0%%{opacity:0;transform:scale(1.8)}60%%{opacity:1;transform:scale(.94)}100%%{transform:none}}
h2{font-size:70px;line-height:1.1;font-weight:900;letter-spacing:-1px;margin-bottom:36px}
.sub{font-size:44px;line-height:1.3;color:%(muted)s;margin-top:40px}
.body{font-size:46px;line-height:1.36;font-weight:500}
.row{display:flex;align-items:center;gap:60px;margin-bottom:60px}
.big{font-size:280px;line-height:.9;font-weight:900;color:%(accent)s;letter-spacing:-8px;white-space:nowrap;animation:slam .55s cubic-bezier(.2,1.5,.4,1) both}
@keyframes slam{from{opacity:0;transform:scale(2.4) rotate(-6deg)}to{opacity:1;transform:none}}
.unit{font-size:50px;font-weight:800;margin:26px 0 40px;animation:slide .4s ease-out both}
.sq{position:relative;width:250px;height:250px;border:5px dashed %(accent)s;border-radius:6px;flex:none;animation:slide .4s ease-out both}
.sq em{position:absolute;bottom:-50px;left:0;right:0;text-align:center;font-size:32px;font-weight:700;font-style:normal;color:%(muted)s}
.dot{position:absolute;width:46px;height:46px;border-radius:50%%;background:#fff;box-shadow:0 0 0 5px rgba(255,255,255,.12);
 animation:dot .3s cubic-bezier(.2,1.6,.4,1) both}
@keyframes dot{from{opacity:0;transform:scale(0)}to{opacity:1;transform:none}}
.src{font-size:26px;line-height:1.3;color:%(muted)s;margin-top:44px;animation:fade .6s ease both}
@keyframes fade{from{opacity:0}to{opacity:1}}
.handle{margin-top:60px;font-size:58px;font-weight:900;color:%(accent)s;animation:pulse 1s ease-in-out both}
@keyframes pulse{0%%{opacity:0;transform:scale(.6)}50%%{opacity:1;transform:scale(1.12)}100%%{transform:none}}
.kick.bad{color:#FF5A5F}.kick.good{color:#3DDC84}
.strike{text-decoration:line-through;text-decoration-thickness:12px;text-decoration-color:transparent;animation:strike .35s ease-out both}
@keyframes strike{to{text-decoration-color:#FF5A5F;opacity:.55}}
.stamp{align-self:flex-start;margin-top:56px;border:8px solid #FF5A5F;color:#FF5A5F;font-size:80px;font-weight:900;letter-spacing:6px;
 padding:4px 30px;border-radius:14px;transform:rotate(-8deg);animation:stamp .4s cubic-bezier(.2,1.6,.4,1) both}
@keyframes stamp{from{opacity:0;transform:rotate(-8deg) scale(3)}to{opacity:1;transform:rotate(-8deg)}}
.ring{position:relative;width:250px;height:250px;margin-top:70px;border:10px solid %(accent)s;border-radius:50%%;animation:fade .3s both}
.ring b{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:150px;font-weight:900;color:%(accent)s;
 animation:tick .75s ease-out both}
@keyframes tick{0%%{opacity:0;transform:scale(2)}15%%{opacity:1;transform:none}85%%{opacity:1}100%%{opacity:0;transform:scale(.7)}}
.save{width:120px;height:150px;margin-bottom:50px;animation:bounce .7s cubic-bezier(.2,1.6,.4,1) both}
@keyframes bounce{from{opacity:0;transform:translateY(-200px)}to{opacity:1;transform:none}}
"""

JS = """
const COUNT = %s;
function seek(t){
  for (const a of document.getAnimations()){ a.pause(); a.currentTime = t*1000; }
  for (const c of COUNT){
    const p = Math.min(1, Math.max(0, (t - c.t0) / c.dur)), e = 1 - Math.pow(1 - p, 3);
    document.getElementById(c.id).textContent = Math.round(c.to * e);
  }
}
"""


def words(text, t0, step, cls="w"):
    """Wrap each word in a span that pops in at t0 + k*step. **bold** turns accent. Returns (html, count)."""
    out, k = [], 0
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        for j, line in enumerate(part.split("\n")):
            if j:
                out.append("<br>")
            for w in line.split():
                out.append(f'<span class="{cls}{" b" if i % 2 else ""}" style="animation-delay:{t0 + k * step:.3f}s">'
                           f'{html.escape(w)}</span>')
                k += 1
    return " ".join(out).replace("<br> ", "<br>"), k


def nwords(*texts):
    return sum(len(re.sub(r"\*\*", "", t or "").split()) for t in texts)


def duration(s):
    if s["type"] in ("cover", "cta"):
        return 3.2
    if s["type"] == "myth":
        return 4.0
    if s["type"] == "quiz":  # question, then a 3-2-1 countdown
        return 3.5 + .06 * nwords(s["question"])
    # reading time for the body, kept within what a Reel viewer will sit through
    return min(6.5, max(3.4, 1.6 + 0.12 * nwords(s.get("title"), s.get("unit"), s.get("body"))))


def dots(n, t0):
    """1 m² square with n people popping in, on a jittered grid (seeded: same every render)."""
    rng, side = random.Random(n), math.ceil(math.sqrt(n))
    cw, ch = 240 / side, 240 / math.ceil(n / side)
    out = []
    for k in range(n):
        x = (k % side) * cw + cw / 2 - 23 + rng.uniform(-cw / 6, cw / 6)
        y = (k // side) * ch + ch / 2 - 23 + rng.uniform(-ch / 6, ch / 6)
        out.append(f'<i class="dot" style="left:{x:.0f}px;top:{y:.0f}px;animation-delay:{t0 + k * .09:.2f}s"></i>')
    return f'<div class="sq" style="animation-delay:{t0 - .2:.2f}s">{"".join(out)}<em>1 m²</em></div>'


def scene(s, i, t0, t1, counters, hits):
    a = (f'animation:sout .3s ease-in {t1 - .3:.3f}s forwards' if i == 0 else  # cover is up from frame 1: hook + thumbnail
         f'animation:sin .35s cubic-bezier(.2,.9,.3,1) {t0:.3f}s both,sout .3s ease-in {t1 - .3:.3f}s forwards')
    tone = {"myth": " bad", "fact": " good"}.get(s.get("kicker", "").lower(), "")
    kick = (f'<div class="kick{tone}" style="animation-delay:{t0 + .1:.2f}s">{html.escape(s["kicker"])}</div>'
            if s.get("kicker") else "")
    src = (f'<div class="src" style="animation-delay:{t0 + 1:.2f}s">Source: {html.escape(s["source"])}</div>'
           if s.get("source") else "")
    t = s["type"]
    if t == "cover":
        title, n = words(s["title"], t0 + .05, .07)
        sub, _ = words(s.get("sub", ""), t0 + .2 + n * .07, .025)
        inner = f'{kick}<h1>{title}</h1><div class="sub">{sub}</div>'
    elif t == "stat":
        big = s["big"]
        hits.append((t0 + .25, "hit"))
        if big.isdigit():
            counters.append({"id": f"n{i}", "t0": t0 + .25, "dur": .7, "to": int(big)})
        nums = [int(x) for x in re.findall(r"\d+", big)]
        sq = dots(max(nums), t0 + .9) if "per m²" in s.get("unit", "") and nums and max(nums) <= 9 else ""
        body, _ = words(s.get("body", ""), t0 + 1.0, .035)
        size = "" if len(big) <= 2 else "font-size:190px;letter-spacing:0;"
        inner = (f'{kick}<div class="row"><div class="big" id="n{i}" style="{size}animation-delay:{t0 + .25:.2f}s">'
                 f'{html.escape(big)}</div>{sq}</div>'
                 f'<div class="unit" style="animation-delay:{t0 + .6:.2f}s">{html.escape(s.get("unit", ""))}</div>'
                 f'<div class="body">{body}</div>{src}')
    elif t == "point":
        title, n = words(s["title"], t0 + .25, .07)
        body, _ = words(s.get("body", ""), t0 + .45 + n * .07, .035)
        inner = f'{kick}<h2>{title}</h2><div class="body">{body}</div>{src}'
    elif t == "quiz":
        q, n = words(s["question"], t0 + .25, .06)
        c0 = t0 + .6 + n * .06
        nums = "".join(f'<b style="animation-delay:{c0 + k * .75:.2f}s">{3 - k}</b>' for k in range(3))
        hits.extend((c0 + k * .75, "tick") for k in range(3))
        inner = f'{kick}<h2>{q}</h2><div class="ring" style="animation-delay:{c0 - .2:.2f}s">{nums}</div>'
    elif t == "myth":
        # plain text, not word spans: a line-through does not cross inline-block children
        hits.append((t0 + 1.7, "hit"))
        inner = (f'{kick}<h2 class="strike" style="animation-delay:{t0 + 1.6:.2f}s">{html.escape(s["text"])}</h2>'
                 f'<div class="stamp" style="animation-delay:{t0 + 1.7:.2f}s">FALSE</div>')
    elif t == "cta":
        title, n = words(s["title"], t0 + .45, .08)
        body, _ = words(s.get("body", ""), t0 + .6 + n * .08, .04)
        save = (f'<svg class="save" viewBox="0 0 24 30" style="animation-delay:{t0 + .1:.2f}s">'
                f'<path d="M2 2h20v26l-10-7-10 7z" fill="{BRAND["accent"]}"/></svg>')
        inner = (f'{save}<h2>{title}</h2><div class="body">{body}</div>'
                 f'<div class="handle" style="animation-delay:{t1 - 1.4:.2f}s">{html.escape(BRAND["handle"])}</div>')
    else:
        raise ValueError(f"unknown slide type {t}")
    return f'<div class="scene" style="{a}">{inner}</div>'


def page(post):
    counters, hits, scenes, cuts, t = [], [], [], [], 0.0
    for i, s in enumerate(post["slides"]):
        d = duration(s)
        scenes.append(scene(s, i, t, t + d, counters, hits))
        t += d
        cuts.append(t)
    wipes = "".join(f'<div class="wipe" style="animation-delay:{c - .25:.2f}s"></div>' for c in cuts[:-1])
    doc = (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS % BRAND}</style></head>'
           f'<body style="--D:{t:.2f}s"><div class="grid"></div><div class="glow"></div>'
           f'<div class="prog"><i></i></div><div class="tag">{html.escape(BRAND["handle"])}</div>'
           f'{"".join(scenes)}{wipes}<script>{JS % json.dumps(counters)}</script></body></html>')
    return doc, t, cuts[:-1], hits


def soundtrack(path, total, cuts, hits, calm):
    """Generated audio, so there is nothing to license. calm=True (case studies): no beat, low drone."""
    sr = 44100
    n = int(total * sr)
    buf = [0.0] * n
    rng = random.Random(1)

    def add(t0, length, fn):
        s0 = int(t0 * sr)
        for k in range(max(0, -s0), min(int(length * sr), n - s0)):
            buf[s0 + k] += fn(k / sr)

    if calm:
        add(0, total, lambda x: (.05 * math.sin(2 * math.pi * 55 * x) + .03 * math.sin(2 * math.pi * 82.5 * x)
                                 * (.5 + .5 * math.sin(x * .7))) * min(1, x / 2, (total - x) / 2))
    else:
        beat = 60 / BPM
        for b in range(int(total / beat)):
            add(b * beat, .35, lambda x: .55 * math.sin(2 * math.pi * (45 * x + .11 * (1 - math.exp(-x * 30)))) * math.exp(-x * 9))
            add(b * beat + beat / 2, .06, lambda x: .07 * rng.uniform(-1, 1) * math.exp(-x * 70))
    for c in cuts:  # whoosh: noise through a low-pass that opens and closes, swelling into the cut
        state = [0.0]

        def whoosh(x, st=state):
            p = x / .55
            st[0] += (.04 + .5 * math.sin(math.pi * p)) * (rng.uniform(-1, 1) - st[0])
            return (.25 if calm else .45) * st[0] * math.sin(math.pi * p) ** 2
        add(c - .4, .55, whoosh)
    for h, kind in hits:
        if kind == "tick":  # countdown click
            add(h, .12, lambda x: .35 * math.sin(2 * math.pi * 1400 * x) * math.exp(-x * 45))
        else:  # impact when a number or stamp slams in
            add(h, .6, lambda x: .5 * math.sin(2 * math.pi * 62 * x) * math.exp(-x * 6) + .15 * rng.uniform(-1, 1) * math.exp(-x * 30))
    peak = max(1e-9, max(abs(v) for v in buf))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(v / peak * .8 * 32767)) for v in buf))


def make(name):
    post = json.loads((ROOT / name / "reel.json").read_text())
    sys.path.insert(0, str(TOOLS))
    from render import check  # same rules as carousels: sources on facts, max 5 hashtags, no em dash
    errs = check(post, name)
    assert not errs, "\n".join(errs)
    doc, total, cuts, hits = page(post)
    calm = any("case study" in s.get("kicker", "").lower() for s in post["slides"])
    out = ROOT / name / "reel.mp4"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "reel.html").write_text(doc)
        (tmp / "frames").mkdir()
        subprocess.run(["node", str(TOOLS / "capture.mjs"), str(tmp / "reel.html"), str(tmp / "frames"), str(FPS), f"{total:.3f}"],
                       check=True)
        soundtrack(tmp / "audio.wav", total, cuts, hits, calm)
        dur = encode(tmp, out, total)
    print(f"{name}: reel.mp4 {dur:.1f}s, {out.stat().st_size // 1024} KB" + (" (calm audio)" if calm else ""))


def encode(tmp, out, total):
    """tmp/frames/%05d.jpg + tmp/audio.wav -> out (H.264 + AAC), checked against Instagram's Reels specs."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "frames" / "%05d.jpg"),
                        "-i", str(tmp / "audio.wav"), "-c:v", "libx264", "-profile:v", "high", "-crf", "20",
                        "-maxrate", "8M", "-bufsize", "16M", "-g", "60", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out)],
                       check=True)
    # self-check against Instagram's Reels specs: 9:16, H.264 + AAC, 3 s to 15 min
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height:format=duration",
                                   "-of", "json", str(out)], capture_output=True, text=True, check=True).stdout)
    v, a = p["streams"][0], p["streams"][1]
    dur = float(p["format"]["duration"])
    assert (v["codec_name"], v["width"], v["height"], a["codec_name"]) == ("h264", 1080, 1920, "aac"), p
    assert 3 <= dur <= 900 and abs(dur - total) < .5, dur
    return dur


if __name__ == "__main__":
    for name in sys.argv[1:] or sorted(p.parent.name for p in ROOT.glob("r[0-9]*/reel.json")):
        make(name)
