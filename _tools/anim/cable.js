// Thermal camera. The same lead and the same 3 kW load, once wound on the reel and once laid out. Heat shown is relative, not a measured temperature.
const STOPS = [[0, 6, 4, 24], [.18, 40, 8, 96], [.38, 140, 16, 130], [.58, 230, 60, 60], [.76, 255, 150, 20], [.9, 255, 225, 70], [1, 255, 255, 235]];
const heat = (v, a = 1) => { v = clamp(v); let i = 1; while (i < STOPS.length - 1 && v > STOPS[i][0]) i++; const [p, q] = [STOPS[i - 1], STOPS[i]], k = (v - p[0]) / (q[0] - p[0]); return `rgba(${[1, 2, 3].map((j) => Math.round(lerp(p[j], q[j], k)))},${a})`; };
const warm = (t) => clamp((t - 1.2) / (P.melt - 1.2)) ** 1.15;
function lamp(x, y, v, t) { rr(x, y, 170, 150, 16, heat(.3 + .25 * v)); for (let i = 0; i < 4; i++) ln([[x + 22, y + 32 + i * 29], [x + 148, y + 32 + i * 29]], 13, heat(t > 1 ? .82 + .1 * Math.sin(t * 9 + i) : .2)); }
function draw(t) {
  const w = warm(t), hot = .16 + .84 * w, cool = .16 + .16 * w, dead = t > P.melt + .6;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 530, 1080, 920); ctx.clip(); ctx.fillStyle = heat(.05); ctx.fillRect(0, 530, 1080, 920);
  ctx.filter = "blur(5px)";
  for (let i = 0; i < 30; i++) dot(hash(i) * 1080, 530 + hash(i + 50) * 920, 60 + 80 * hash(i + 90), heat(.09), .5);
  // coiled reel
  const cx = 330, cy = 770; dot(cx, cy, 250, heat(.12 + .3 * w), .55); ln([[cx - 130, cy + 215], [cx + 130, cy + 215]], 22, heat(.12)); ln([[cx - 100, cy + 210], [cx, cy], [cx + 100, cy + 210]], 18, heat(.12));
  dot(cx, cy, 198, heat(.1)); for (let k = 8; k >= 0; k--) { const r = 62 + k * 15; ctx.strokeStyle = heat(hot * (1 - .42 * (k / 8) ** 1.6) + .03 * Math.sin(t * 6 + k)); ctx.lineWidth = 13; ctx.beginPath(); ctx.arc(cx, cy, r, 0, 7); ctx.stroke(); } dot(cx, cy, 52, heat(.1 + .5 * w));
  ln([[cx + 180, cy + 20], [640, cy + 60], [720, cy + 20]], 13, heat(.2 + .16 * w)); lamp(720, 700, w * (dead ? 0 : 1), dead ? 0 : t);
  if (w > .75) for (let i = 0; i < 14; i++) { const q = (t * .55 + hash(i)) % 1; dot(cx - 40 + 90 * hash(i + 9) + 40 * Math.sin(t * 2 + i), cy - 60 - 230 * q, 22 + 40 * q, heat(.55), (1 - q) * .5 * (w - .75) * 4); }
  // laid out
  const pts = []; for (let i = 0; i <= 90; i++) { const u = i / 90; pts.push([90 + 620 * u, 1210 + 95 * Math.sin(u * 19) * Math.min(1, u * 6, (1 - u) * 6)]); } ln(pts, 26, heat(cool * .6), .5); ln(pts, 13, heat(cool)); ln([[710, 1210], [740, 1210]], 13, heat(cool)); lamp(720, 1135, w, t);
  ctx.filter = "none";
  // camera overlay
  for (let y = 530; y < 1450; y += 6) { ctx.fillStyle = "rgba(0,0,0,.13)"; ctx.fillRect(0, y, 1080, 2); }
  ln([[0, 1035], [1080, 1035]], 5, "#fff", .8); for (const [x, y, v] of [[330, 770, hot], [400, 1210, cool]]) { ctx.strokeStyle = "#fff"; ctx.lineWidth = 3; ctx.strokeRect(x - 34, y - 34, 68, 68); ln([[x - 14, y], [x + 14, y]], 3, "#fff"); ln([[x, y - 14], [x, y + 14]], 3, "#fff"); }
  rr(60, 548, 400, 50, 8, "rgba(0,0,0,.6)"); text("WOUND ON THE REEL", 78, 584, 700, 30, "#fff"); rr(60, 1055, 290, 50, 8, "rgba(0,0,0,.6)"); text("FULLY LAID OUT", 78, 1091, 700, 30, "#fff");
  if (t > P.melt) { const k = clamp((t - P.melt) * 5); ctx.globalAlpha = k; rr(545, 905, 390, 82, 10, "#FF3B30"); text("OVERHEATED", 740, 962, 700, 50, "#fff", "center"); rr(545, 1330, 390, 82, 10, "#1E9E5A"); text("COPING", 740, 1387, 700, 50, "#fff", "center"); ctx.globalAlpha = 1; }
  for (let i = 0; i < 40; i++) { ctx.fillStyle = heat(1 - i / 39); ctx.fillRect(990, 640 + i * 8, 28, 9); } text("HOT", 1004, 628, 700, 24, "#fff", "center"); text("COOL", 1004, 988, 700, 24, "#fff", "center");
  ctx.restore();
}
const readout = () => "3 kW";
