"""Render the profile logo (option A) to 1080x1080 SVG, PNG and JPG."""
import subprocess, tempfile, pathlib
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
NAVY, AMBER, WHITE = "#0E1B2C", "#FFB020", "#FFFFFF"
FONT = '-apple-system,"SF Pro Display","Helvetica Neue",Arial,sans-serif'
here = pathlib.Path(__file__).parent


LOGOS = {
 "logo-a-wordmark": f'''<rect width="1080" height="1080" fill="{NAVY}"/>
  <circle cx="540" cy="540" r="470" fill="none" stroke="{AMBER}" stroke-width="22"/>
  <text x="540" y="590" text-anchor="middle" font-size="330" font-weight="800" fill="{WHITE}" letter-spacing="-6">HSE</text>
  <text x="540" y="705" text-anchor="middle" font-size="70" font-weight="700" fill="{AMBER}" letter-spacing="14">AT EVENTS</text>''',

}

def shot(html, out, w, h):
    with tempfile.TemporaryDirectory() as tmp:
        page = pathlib.Path(tmp) / "p.html"; page.write_text(html)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                        "--no-default-browser-check", "--disable-extensions", f"--user-data-dir={tmp}/profile",
                        f"--window-size={w},{h}", f"--screenshot={out}", page.as_uri()],
                       check=True, capture_output=True)

css = f'<style>html,body{{margin:0;background:{NAVY}}}text{{font-family:{FONT}}}</style>'
for name, body in LOGOS.items():
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080">{body}</svg>'
    (here / f"{name}.svg").write_text(svg.replace("<svg ", f'<svg style="font-family:{FONT}" ', 1))
    png = here / f"{name}.png"
    shot(f"<!doctype html>{css}{svg}", png, 1080, 1080)
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "92", str(png), "--out", str(png.with_suffix(".jpg"))], check=True, capture_output=True)
    print("made", png.name)

