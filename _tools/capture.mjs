// Render an animated HTML page to numbered JPEG frames with headless Chrome.
// Uses the DevTools protocol over Node's built-in WebSocket: no npm packages.
// Usage: node capture.mjs page.html outDir fps seconds   (page must define seek(t); it may return a promise)
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const [htmlPath, outDir, fps, seconds] = process.argv.slice(2);
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const profile = mkdtempSync(join(tmpdir(), "reelcap-"));
const chrome = spawn(CHROME, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`,
  "--hide-scrollbars", "--no-first-run", "--no-default-browser-check", "--disable-extensions",
  "--window-size=1080,1920", "about:blank"]);

try {
  const wsUrl = await new Promise((res, rej) => {
    let buf = "";
    chrome.stderr.on("data", (d) => { buf += d; const m = buf.match(/ws:\/\/\S+/); if (m) res(m[0]); });
    chrome.on("exit", (c) => rej(new Error(`chrome exited ${c}`)));
    setTimeout(() => rej(new Error("chrome did not start")), 20000);
  });
  const pages = await (await fetch(`http://127.0.0.1:${new URL(wsUrl).port}/json/list`)).json();
  const ws = new WebSocket(pages.find((p) => p.type === "page").webSocketDebuggerUrl);
  await new Promise((r) => (ws.onopen = r));
  let id = 0, onLoad;
  const pending = new Map();
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.method === "Page.loadEventFired" && onLoad) onLoad();
    if (!pending.has(m.id)) return;
    const { res, rej } = pending.get(m.id);
    pending.delete(m.id);
    m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result);
  };
  const send = (method, params = {}) => new Promise((res, rej) => {
    pending.set(++id, { res, rej });
    ws.send(JSON.stringify({ id, method, params }));
  });
  const check = (r) => { if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails)); return r; };

  await send("Emulation.setDeviceMetricsOverride", { width: 1080, height: 1920, deviceScaleFactor: 1, mobile: false });
  await send("Page.enable");
  const loaded = new Promise((r) => (onLoad = r));
  await send("Page.navigate", { url: pathToFileURL(htmlPath).href });
  await loaded;
  check(await send("Runtime.evaluate", { expression: "document.fonts.ready.then(() => 1)", awaitPromise: true }));

  const n = Math.round(Number(seconds) * Number(fps));
  for (let f = 0; f < n; f++) {
    check(await send("Runtime.evaluate", { expression: `seek(${f / Number(fps)})`, awaitPromise: true }));
    const { data } = await send("Page.captureScreenshot", { format: "jpeg", quality: 92 });
    writeFileSync(join(outDir, `${String(f).padStart(5, "0")}.jpg`), Buffer.from(data, "base64"));
  }
  ws.close();
} finally {
  if (chrome.exitCode === null) { const gone = new Promise((r) => chrome.once("exit", r)); chrome.kill(); await gone; }
  rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
}
