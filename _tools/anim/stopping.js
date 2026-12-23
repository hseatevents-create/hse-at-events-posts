// Daylight, seen from above. Three vans, one ball. Time runs P.slow times slower than life; think P.think s at full speed, then brake at P.brake m/s².
const M = 60, X0 = 330, LANE = 296, TOP = 545, INK = "#1B2A38";
const real = (t) => (t - P.t0) / P.slow;
const pos = (v, u) => { if (u < 0) return v * u; const a = Math.min(u, P.think), b = Math.min(Math.max(0, u - P.think), v / P.brake); return v * a + v * b - P.brake * b * b / 2; };
const stopT = (v) => P.think + v / P.brake;
function draw(t) {
  const u = real(t);
  P.vans.forEach((c, i) => {
    const y = TOP + i * LANE, mid = y + 168, v = c.mph * .44704, d = pos(v, u), x = X0 + d * M, full = pos(v, 99), done = u >= stopT(v), hitU = P.ball / v, hit = full > P.ball && u >= hitU;
    // grass edge, asphalt, lane marks
    ctx.fillStyle = "#7CC576"; ctx.fillRect(0, y, 1080, LANE - 14); for (let k = 0; k < 40; k++) { ctx.fillStyle = k % 2 ? "#6AB565" : "#8FD389"; ctx.beginPath(); ctx.arc(hash(k + i * 50) * 1080, y + 10 + hash(k + 7 + i * 50) * 44, 5, 0, 7); ctx.fill(); }
    ctx.fillStyle = "#59636E"; ctx.fillRect(0, y + 64, 1080, 204); ctx.fillStyle = "#fff"; ctx.fillRect(0, y + 70, 1080, 5); ctx.fillRect(0, y + 257, 1080, 5);
    // distance used: thinking, then braking
    const think = Math.min(d, v * P.think); if (d > 0) { ctx.fillStyle = "rgba(255,196,0,.9)"; ctx.fillRect(X0, mid + 68, think * M, 24); if (d > think) { ctx.fillStyle = "rgba(255,92,57,.92)"; ctx.fillRect(X0 + think * M, mid + 68, (d - think) * M, 24); } }
    if (d > v * P.think) { ctx.strokeStyle = "rgba(20,24,28,.55)"; ctx.lineWidth = 9; for (const q of [-34, 34]) { ctx.beginPath(); ctx.moveTo(X0 + think * M - 40, mid + q); ctx.lineTo(x - 40, mid + q); ctx.stroke(); } }
    ctx.setLineDash([12, 10]); ctx.strokeStyle = "#fff"; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(X0, y + 70); ctx.lineTo(X0, y + 262); ctx.stroke(); ctx.setLineDash([]);
    van(x, mid, c.col, u > P.think && !done);
    // ball rolls out at u = 0
    const bx = X0 + P.ball * M + 26, roll = Math.min(1, Math.max(0, (u + .25) / .45)); let px = bx, py = y + 40 + (mid - y - 40) * roll, r = 25;
    if (hit) { const w = u - hitU; px = bx + 420 * w; py = mid - 330 * w + 260 * w * w; r = 25 + 22 * Math.sin(Math.min(Math.PI, w * 3)); }
    if (px < 1130) ball(px, py, r, u * 6);
    if (hit && u - hitU < .35) { const q = (u - hitU) / .35; ctx.strokeStyle = "#FF3B30"; ctx.lineWidth = 9 * (1 - q); for (let k = 0; k < 10; k++) { const a = k * .628; ctx.beginPath(); ctx.moveTo(bx + (34 + 60 * q) * Math.cos(a), mid + (34 + 60 * q) * Math.sin(a)); ctx.lineTo(bx + (60 + 90 * q) * Math.cos(a), mid + (60 + 90 * q) * Math.sin(a)); ctx.stroke(); } }
    // labels
    ctx.fillStyle = INK; ctx.beginPath(); ctx.roundRect(66, y + 10, 330, 48, 12); ctx.fill(); text(`${c.mph} mph · ${Math.round(c.mph * 1.609)} km/h`, 84, y + 44, 900, 32, "#fff");
    const lab = hit ? `HIT at ${c.mph} mph` : done ? `Stops in ${full.toFixed(1)} m` : ""; if (lab) { const w = 330; ctx.fillStyle = hit ? "#E5261F" : "#148A4B"; ctx.beginPath(); ctx.roundRect(610, y + 10, w, 48, 12); ctx.fill(); text(lab, 610 + w / 2, y + 44, 900, 32, "#fff", "center"); }
  });
  ctx.fillStyle = "rgba(255,196,0,1)"; ctx.fillRect(80, 1452, 30, 30); text("thinking", 122, 1477, 700, 28, INK); ctx.fillStyle = "#FF5C39"; ctx.fillRect(270, 1452, 30, 30); text("braking", 312, 1477, 700, 28, INK);
}
function van(x, y, col, brake) {
  const L = 5 * M, W = 122; ctx.fillStyle = "rgba(0,0,0,.25)"; ctx.beginPath(); ctx.roundRect(x - L + 8, y - W / 2 + 10, L, W, 22); ctx.fill();
  ctx.fillStyle = "#1a1f24"; for (const a of [-L + 46, -84]) for (const b of [-W / 2 - 6, W / 2 - 10]) ctx.fillRect(x + a, y + b, 46, 16);
  ctx.fillStyle = col; ctx.beginPath(); ctx.roundRect(x - L, y - W / 2, L, W, [12, 34, 34, 12]); ctx.fill();
  ctx.fillStyle = "rgba(255,255,255,.22)"; ctx.fillRect(x - L + 16, y - W / 2 + 14, L - 130, W - 28); ctx.strokeStyle = "rgba(0,0,0,.12)"; ctx.lineWidth = 3; for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.moveTo(x - L + 40 + k * 42, y - W / 2 + 14); ctx.lineTo(x - L + 40 + k * 42, y + W / 2 - 14); ctx.stroke(); }
  ctx.fillStyle = "#22384C"; ctx.beginPath(); ctx.moveTo(x - 92, y - 48); ctx.lineTo(x - 56, y - 52); ctx.quadraticCurveTo(x - 42, y, x - 56, y + 52); ctx.lineTo(x - 92, y + 48); ctx.fill(); ctx.fillStyle = "rgba(255,255,255,.35)"; ctx.beginPath(); ctx.moveTo(x - 86, y - 42); ctx.lineTo(x - 66, y - 45); ctx.lineTo(x - 74, y + 6); ctx.fill();
  ctx.fillStyle = "#FFF3B0"; for (const b of [-46, 28]) { ctx.beginPath(); ctx.roundRect(x - 14, y + b, 12, 20, 5); ctx.fill(); }
  ctx.fillStyle = brake ? "#FF1E1E" : "#8E1B1B"; for (const b of [-54, 28]) ctx.fillRect(x - L - 2, y + b, 10, 26); if (brake) { ctx.fillStyle = "rgba(255,30,30,.25)"; ctx.beginPath(); ctx.arc(x - L, y, 74, Math.PI / 2, 1.5 * Math.PI); ctx.fill(); }
}
function ball(x, y, r, a) { ctx.fillStyle = "rgba(0,0,0,.25)"; ctx.beginPath(); ctx.arc(x + 6, y + 8, r, 0, 7); ctx.fill(); ["#FF3B30", "#fff", "#1E88E5", "#fff", "#FFC400", "#fff"].forEach((c, i) => { ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(x, y); ctx.arc(x, y, r, a + i * 1.0472, a + (i + 1) * 1.0472); ctx.fill(); }); ctx.strokeStyle = INK; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.stroke(); }
const readout = (t) => `${Math.max(0, Math.min(real(t), 2.1)).toFixed(1)} s`;
