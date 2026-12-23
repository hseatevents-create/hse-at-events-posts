// Board game. 3,000 people arrive evenly over one hour; each lane takes 10 s per person. One token = 10 people. Waiting = arrived - checked.
const mins = (t) => clamp((t - 1) / (P.end - 1)) * 60, wait = (l, m) => Math.max(0, m * (P.arrive - l * P.rate)), COL = ["#FF6B6B", "#4D96FF", "#FFD93D", "#6BCB77", "#B983FF", "#FF9F45"];
function token(x, y, r, c) { dot(x, y + r * .22, r, "rgba(40,30,70,.22)"); dot(x, y, r, c); dot(x - r * .28, y - r * .3, r * .32, "#fff", .55); }
function panel(y0, lanes, t, bg) {
  const m = mins(t), w = wait(lanes, m), h = 440; rr(40, y0, 940, h, 34, bg); rr(40, y0, 940, h, 34, "rgba(255,255,255,.35)"); rr(52, y0 + 12, 916, h - 24, 26, bg);
  text(`${lanes} lanes`, 84, y0 + 72, 900, 52, FG); const n = Math.round(w / 10) * 10; text(n.toLocaleString("en"), 936, y0 + 72, 900, 58, w > 400 ? "#E0352B" : "#1B8A4B", "right"); text("still waiting", 936, y0 + 106, 700, 26, MUTED, "right");
  // gates on the right
  const gx = 800, top = y0 + 128, gh = 280 / lanes; for (let i = 0; i < lanes; i++) { const y = top + gh * (i + .5), ph = (t * 1.6 + i * .37) % 1; rr(gx, y - gh * .42, 26, gh * .84, 7, "#fff"); rr(gx + 60, y - gh * .42, 26, gh * .84, 7, "#fff"); if (m > 0 && m < 60 || w > 0) token(gx - 24 + 190 * ph, y, Math.min(15, gh * .36), COL[(i + Math.floor(t * 1.6 + i * .37)) % 6]); }
  // the queue: a snake that fills back from the gates
  const cols = 21, k = Math.min(168, Math.round(w / 10)), shift = (t * 2.2) % 1; for (let i = 0; i < k; i++) { const r = Math.floor(i / cols), c = i % cols, u = r % 2 ? c : cols - 1 - c, x = 92 + u * 33 + (r % 2 ? -1 : 1) * shift * 6, y = top + 18 + r * 35; token(x, y, 13.5, COL[Math.floor(hash(i + Math.floor(m) * 3) * 6)]); }
  if (t > P.end + .4) { const q = clamp((t - P.end - .4) * 4), min = Math.round(w / (lanes * P.rate)); ctx.save(); ctx.translate(430, y0 + 255); ctx.scale(.6 + .4 * q, .6 + .4 * q); ctx.globalAlpha = q; rr(-300, -62, 600, 118, 24, w > 400 ? "#E0352B" : "#1B8A4B"); text(w > 400 ? `${min} more minutes` : `${min} more minutes`, 0, 18, 900, 58, "#fff", "center"); ctx.restore(); ctx.globalAlpha = 1; }
}
function draw(t) { panel(545, 4, t, "#CFE6FF"); panel(1005, 8, t, "#D6F5D0"); }
const readout = (t) => { const m = Math.round(mins(t)); return `${17 + Math.floor((m + 0) / 60)}:${String(m % 60).padStart(2, "0")}`; };
