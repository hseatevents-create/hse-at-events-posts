// Light 3D blocks. A 4 x 4 m pen fills from 1 to 6 people per m². People wander and push apart, so the lost room to move is computed, not posed.
const K = 112, CX = 520, CY = 830, INK = "#25324A", SIDE = 4;
const iso = (x, y, z = 0) => [CX + (x - y) * K * .866, CY + (x + y) * K * .5 - z * K];
const level = (t) => Math.max(1, Math.min(6, Math.floor(t / P.step) + 1));
const COL = ["#FF6B5E", "#3D8BFD", "#FFC145", "#2DBE8B", "#9B6DFF", "#FF8FB8", "#4A5A78", "#F2F5FA"], HAIR = ["#3b2a20", "#17120f", "#8a5a33", "#c79a5b", "#6b6b6b"], SKIN = ["#F2C9A2", "#D79B6C", "#A56A3E", "#6E4427"];
const REC = [];
{
  const N = 16 * 6, q = []; for (let i = 0; i < N; i++) q.push({ x: .3 + hash(i) * 3.4, y: .3 + hash(i + 300) * 3.4, vx: 0, vy: 0, h: hash(i + 60) * 6.28, in: 0 });
  for (let f = 0; f <= END * 30; f++) {
    const t = f / 30, n = Math.round(16 * Math.min(6, level(t) - 1 + Math.min(1, (t % P.step) / .7) + (t >= 6 * P.step ? 1 : 0))), wave = t > 5 * P.step + .8 ? 1 : 0;
    for (let i = 0; i < n; i++) { const a = q[i]; a.in = Math.min(1, a.in + 1 / 9); let ax = .55 * Math.cos(a.h) - a.vx, ay = .55 * Math.sin(a.h) - a.vy; if (hash(i * 7 + f) > .985) a.h += (hash(f + i) - .5) * 4;
      for (let j = 0; j < n; j++) if (j !== i) { const b = q[j], dx = a.x - b.x, dy = a.y - b.y, d = Math.hypot(dx, dy) + 1e-6; if (d < .62) { const p = (.62 - d) * 26; ax += dx / d * p; ay += dy / d * p; } }
      ax += wave * 5 * Math.sin(t * 3.4 - (a.x + a.y) * 1.1); ay += wave * 3 * Math.sin(t * 2.9 - a.x * 1.4);
      a.vx = (a.vx + ax / 30 * 3) * .86; a.vy = (a.vy + ay / 30 * 3) * .86; }
    for (let i = 0; i < n; i++) { const a = q[i]; a.x += a.vx / 30; a.y += a.vy / 30; for (const k of ["x", "y"]) if (a[k] < .22 || a[k] > SIDE - .22) { a[k] = Math.max(.22, Math.min(SIDE - .22, a[k])); a.h += 1.6; } }
    REC.push(q.slice(0, n).map((a) => [a.x, a.y, a.in]));
  }
}
const shade = (c, k) => { const n = parseInt(c.slice(1), 16), f = (v) => Math.round(Math.max(0, Math.min(255, v * k))); return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`; };
const poly = (pts, c) => { ctx.fillStyle = c; ctx.beginPath(); pts.forEach((p, i) => i ? ctx.lineTo(...p) : ctx.moveTo(...p)); ctx.closePath(); ctx.fill(); };
function box(x, y, z, w, d, h, c) { const p = (a, b, e) => iso(x + a * w / 2, y + b * d / 2, z + e * h); poly([p(-1, 1, 0), p(1, 1, 0), p(1, 1, 1), p(-1, 1, 1)], shade(c, .86)); poly([p(1, -1, 0), p(1, 1, 0), p(1, 1, 1), p(1, -1, 1)], shade(c, .68)); poly([p(-1, -1, 1), p(1, -1, 1), p(1, 1, 1), p(-1, 1, 1)], shade(c, 1.06)); }
const FLOOR = ["#CDEFD9", "#BFEBCF", "#E4EFB4", "#FBE3A0", "#FFC58F", "#FF9E8E"];
function draw(t) {
  const n = level(t), ppl = REC[Math.min(REC.length - 1, Math.round(t * 30))], e = Math.min(1, (t % P.step) / .4);
  ctx.fillStyle = "rgba(37,50,74,.08)"; ctx.beginPath(); ctx.ellipse(CX, CY + 2 * K + 50, 480, 200, 0, 0, 7); ctx.fill();
  box(2, 2, -.35, 4.3, 4.3, .35, "#B9C6DA"); poly([iso(0, 0), iso(4, 0), iso(4, 4), iso(0, 4)], FLOOR[n - 1]);
  ctx.strokeStyle = "rgba(37,50,74,.3)"; ctx.lineWidth = 2.5; for (let i = 0; i <= 4; i++) for (const [a, b] of [[iso(i, 0), iso(i, 4)], [iso(0, i), iso(4, i)]]) { ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...b); ctx.stroke(); }
  fence([[0, 0], [4, 0]]); fence([[0, 0], [0, 4]]);
  ppl.map((p, i) => [...p, i]).sort((a, b) => a[0] + a[1] - b[0] - b[1]).forEach(([x, y, k, i]) => {
    const z = 2.2 * (1 - k) ** 2, s = .92 + .14 * hash(i + 5), c = COL[Math.floor(hash(i + 11) * COL.length)], sk = SKIN[Math.floor(hash(i + 21) * 4)], bob = .02 * Math.sin(t * 7 + i);
    ctx.fillStyle = "rgba(20,30,50,.18)"; ctx.beginPath(); ctx.ellipse(...iso(x, y), 30, 16, 0, 0, 7); ctx.fill();
    box(x, y, z, .24, .3, .75 * s, "#3A4763"); box(x, y, z + .75 * s, .28, .42, .62 * s + bob, c); box(x, y, z + 1.4 * s + bob, .2, .2, .22, sk); box(x, y, z + 1.6 * s + bob, .23, .23, .08, HAIR[Math.floor(hash(i + 31) * 5)]);
  });
  fence([[4, 0], [4, 4]]); fence([[0, 4], [4, 4]]);
  // the number
  ctx.save(); ctx.translate(80, 690); const p = 1 + .35 * (1 - e); ctx.scale(p, p); text(String(n), 0, 0, 900, 190, n > 4 ? "#E23D28" : n > 3 ? "#D98200" : "#15925A"); ctx.restore(); text("people", 200, 640, 800, 40, INK); text("per m²", 200, 686, 800, 40, INK);
  text(P.words[n - 1], 80, 1430, 800, 40, INK);
}
function fence([[a, b], [c, d]]) { ctx.strokeStyle = "#8796AF"; ctx.lineWidth = 5; ctx.lineCap = "round"; for (const z of [.5, .95]) { ctx.beginPath(); ctx.moveTo(...iso(a, b, z)); ctx.lineTo(...iso(c, d, z)); ctx.stroke(); } for (let i = 0; i <= 4; i++) { const x = a + (c - a) * i / 4, y = b + (d - b) * i / 4; ctx.beginPath(); ctx.moveTo(...iso(x, y)); ctx.lineTo(...iso(x, y, .95)); ctx.stroke(); } }
const readout = (t) => `${level(t)}/m²`;
