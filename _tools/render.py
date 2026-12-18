#!/usr/bin/env python3
"""Render every post folder's post.json into 1080x1350 Instagram slides + a readable post.md.

Usage:
  python3 render.py            # check + render all posts
  python3 render.py --check    # only validate post.json files (no Chrome needed)
  python3 render.py 03-warning-signs   # render one post
"""
import html, json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAND = json.loads((Path(__file__).parent / "brand.json").read_text())
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, H = 1080, 1350


def check(post, name, carousel=True):
    """Instagram limits + our own rules. Returns list of problems. carousel=False: a Reel with no slides."""
    errs = []
    slides = post.get("slides", [])
    if carousel and not 2 <= len(slides) <= 10:  # API docs say 20, but 10 is the safe limit many clients still enforce
        errs.append(f"{name}: carousel needs 2-10 slides, has {len(slides)}")
    if len(post.get("caption", "")) + len(" ".join(post.get("hashtags", []))) > 2200:
        errs.append(f"{name}: caption + hashtags over 2200 chars")
    if len(post.get("hashtags", [])) > 5:
        errs.append(f"{name}: Instagram allows max 5 hashtags")
    for i, s in enumerate(slides, 1):
        if s["type"] in ("point", "stat") and not s.get("source"):
            errs.append(f"{name}: slide {i} states a fact but has no source line")
    if "—" in json.dumps(post, ensure_ascii=False):
        errs.append(f"{name}: contains an em dash (reads as AI-written)")
    if not (ROOT / name / "sources.md").exists():
        errs.append(f"{name}: missing sources.md")
    return errs


def fmt(text):
    t = html.escape(text)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = t.replace(" m²", "&nbsp;m²")  # keep units on the number's line
    return t.replace("\n", "<br>")


CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:%(W)dpx;height:%(H)dpx;background:%(background)s;color:%(text)s;
 font-family:-apple-system,"SF Pro Display","Helvetica Neue",Arial,sans-serif;overflow:hidden}
.s{position:relative;width:100%%;height:100%%;padding:110px 90px 170px;display:flex;flex-direction:column;justify-content:center}
.bar{position:absolute;left:0;top:0;width:100%%;height:14px;background:%(accent)s}
.kicker{color:%(accent)s;font-size:30px;font-weight:800;letter-spacing:4px;text-transform:uppercase;margin-bottom:36px}
.cover h1{font-size:92px;line-height:1.05;font-weight:850;letter-spacing:-1.5px}
.cover .sub{margin-top:48px;font-size:40px;line-height:1.35;color:%(muted)s}
.cover{justify-content:center}
.num{font-size:150px;font-weight:900;color:%(accent)s;line-height:1;margin-bottom:24px}
h2{font-size:62px;line-height:1.12;font-weight:800;margin-bottom:40px;letter-spacing:-0.5px}
.body{font-size:42px;line-height:1.42}
.body b{color:%(accent)s}
.big{font-size:230px;font-weight:900;color:%(accent)s;line-height:0.95;letter-spacing:-4px}
.unit{font-size:44px;font-weight:700;margin:20px 0 48px}
.src{position:absolute;left:90px;right:90px;bottom:78px;font-size:24px;color:%(muted)s;line-height:1.3}
.foot{position:absolute;right:90px;top:52px;font-size:26px;color:%(muted)s;font-weight:600}
.cta{justify-content:center}
.cta h2{font-size:76px}
.handle{margin-top:56px;font-size:44px;font-weight:800;color:%(accent)s}
.swipe{position:absolute;right:90px;bottom:78px;font-size:30px;font-weight:700;color:%(accent)s}
"""


def slide_html(s, i, n):
    foot = f'<div class="foot">{i}/{n}</div>'
    src = f'<div class="src">Source: {fmt(s["source"])}</div>' if s.get("source") else ""
    t = s["type"]
    if t == "cover":
        inner = (f'<div class="kicker">{fmt(s.get("kicker",""))}</div><h1>{fmt(s["title"])}</h1>'
                 f'<div class="sub">{fmt(s.get("sub",""))}</div><div class="swipe">Swipe &rarr;</div>')
    elif t == "point":
        num = f'<div class="num">{fmt(s["num"])}</div>' if s.get("num") else ""
        inner = f'{num}<h2>{fmt(s["title"])}</h2><div class="body">{fmt(s.get("body",""))}</div>{src}'
    elif t == "stat":
        inner = (f'<div class="kicker">{fmt(s.get("kicker",""))}</div><div class="big">{fmt(s["big"])}</div>'
                 f'<div class="unit">{fmt(s.get("unit",""))}</div><div class="body">{fmt(s.get("body",""))}</div>{src}')
    elif t == "cta":
        inner = (f'<h2>{fmt(s["title"])}</h2><div class="body">{fmt(s.get("body",""))}</div>'
                 f'<div class="handle">{html.escape(BRAND["handle"])}</div>')
    else:
        raise ValueError(f"unknown slide type {t}")
    cls = {"cover": "cover", "cta": "cta"}.get(t, "")
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS % {**BRAND, "W": W, "H": H}}</style>'
            f'</head><body><div class="s {cls}"><div class="bar"></div>{foot}{inner}</div></body></html>')


def write_md(post, folder):
    lines = [f"# {post['title']}", "", f"**Pillar:** {post.get('pillar','')}", "", "## Slides", ""]
    for i, s in enumerate(post["slides"], 1):
        head = s.get("title") or f"{s.get('big','')} {s.get('unit','')}".strip()
        lines.append(f"**{i}. {head}**  ")
        for k in ("sub", "body"):
            if s.get(k):
                lines.append(s[k].replace("\n", "  \n") + "  ")
        if s.get("source"):
            lines.append(f"_Source: {s['source']}_")
        lines.append("")
    lines += ["## Caption", "", post["caption"], "", " ".join(post["hashtags"]), "",
              "## Alt text", "", post.get("alt_text", ""), ""]
    (folder / "post.md").write_text("\n".join(lines))


def render(folder):
    post = json.loads((folder / "post.json").read_text())
    out = folder / "slides"
    out.mkdir(exist_ok=True)
    for old in [*out.glob("*.png"), *out.glob("*.jpg")]:
        old.unlink()
    n = len(post["slides"])
    with tempfile.TemporaryDirectory() as tmp:
        for i, s in enumerate(post["slides"], 1):
            page = Path(tmp) / f"{i}.html"
            page.write_text(slide_html(s, i, n))
            png = out / f"{i:02d}.png"
            # own throwaway profile: sharing the user's Chrome profile made each shot ~25s
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                            f"--user-data-dir={tmp}/profile",
                            f"--window-size={W},{H}", f"--screenshot={png}", page.as_uri()],
                           check=True, capture_output=True)
            assert png.exists() and png.stat().st_size > 10_000, f"render failed: {png}"
            # Instagram's API only accepts JPEG; sips ships with macOS
            jpg = png.with_suffix(".jpg")
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "92",
                            str(png), "--out", str(jpg)], check=True, capture_output=True)
    write_md(post, folder)
    print(f"rendered {folder.name}: {n} slides")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    folders = [ROOT / a for a in args] or sorted(p for p in ROOT.iterdir() if (p / "post.json").exists())
    errs = []
    for f in folders:
        errs += check(json.loads((f / "post.json").read_text()), f.name)
    if errs:
        sys.exit("\n".join(errs))
    print(f"check ok: {len(folders)} posts")
    if "--check" not in sys.argv:
        for f in folders:
            render(f)


if __name__ == "__main__":
    main()
