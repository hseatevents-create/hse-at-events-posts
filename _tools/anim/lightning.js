// Neon night. Real time: the flash is instant, the sound front crosses the site at 343 m/s. 1 km = K px from the stage.
const K = 400, X0 = 175, GY = 1250, VIO = "#B9A6FF";
const glow = (c, b) => { ctx.shadowColor = c; ctx.shadowBlur = b; };
const last = (t) => P.strikes.filter((s) => t >= s.t).at(-1), arrive = (s) => s.t + s.km * 1000 / 343;
function bolt(x, seed, a, w) {
  const pts = [[x + 40, 690]]; for (let i = 1; i < 14; i++) pts.push([x + 40 * (1 - i / 14) + (hash(seed + i) - .5) * 74, 690 + (GY - 690) * i / 14]); pts.push([x, GY]);
  ctx.lineJoin = "round"; for (const [c, k, b] of [[VIO, 4, 50], ["#fff", 1, 18]]) { glow(VIO, b); ctx.globalAlpha = a; ctx.strokeStyle = c; ctx.lineWidth = w * k * (k > 1 ? .6 : 1); ctx.beginPath(); pts.forEach(([p, q], i) => i ? ctx.lineTo(p, q) : ctx.moveTo(p, q)); ctx.stroke();
    for (const j of [4, 7, 9]) { const [p, q] = pts[j], d = hash(seed + j * 9) > .5 ? 1 : -1; ctx.lineWidth = w * k * .4; ctx.beginPath(); ctx.moveTo(p, q); ctx.lineTo(p + d * 40, q + 44); ctx.lineTo(p + d * 58, q + 104); ctx.stroke(); } }
  ctx.globalAlpha = 1; ctx.shadowBlur = 0;
}
function draw(t) {
  const s = last(t), age = s ? t - s.t : 9, heard = s && t >= arrive(s), since = heard ? t - arrive(s) : 9, near = s ? 1 / (1 + s.km * 2) : 0, sh = since < .8 ? (1 - since / .8) * 26 * near : 0;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 530, 1080, 920); ctx.clip(); ctx.translate(Math.sin(t * 88) * sh, Math.cos(t * 71) * sh);
  const fl = Math.exp(-age * 2.2), g = ctx.createLinearGradient(0, 530, 0, GY); g.addColorStop(0, `rgb(${18 + 80 * fl},${10 + 70 * fl},${44 + 100 * fl})`); g.addColorStop(1, `rgb(${46 + 70 * fl},${22 + 60 * fl},${84 + 80 * fl})`); ctx.fillStyle = g; ctx.fillRect(-40, 500, 1160, 760);
  // storm cloud drifts closer
  const cx = X0 + curve(P.cloud, t) * K; for (let layer = 0; layer < 2; layer++) { ctx.beginPath(); for (let i = 0; i < 15; i++) { const x = cx + (i - 7) * 62, y = 628 + layer * 26 + 26 * Math.sin(i * 2.1 + t * .3), r = 74 + 26 * hash(i + layer * 20); ctx.moveTo(x, y); ctx.arc(x, y, r, 0, 6.2832); } ctx.fillStyle = layer ? `rgb(${42 + 90 * fl},${30 + 80 * fl},${74 + 100 * fl})` : `rgb(${28 + 60 * fl},${18 + 50 * fl},${54 + 80 * fl})`; ctx.fill(); }
  ctx.strokeStyle = "rgba(170,190,255,.22)"; ctx.lineWidth = 2; ctx.beginPath(); for (let i = 0; i < 90; i++) { const x = ((hash(i) * 1500 - t * 190) % 1200 + 1200) % 1200 - 60, y = 560 + ((hash(i + 99) * 700 + t * 1300) % 700); ctx.moveTo(x, y); ctx.lineTo(x - 7, y + 40); } ctx.stroke();
  // sound front
  if (s && !heard) { const r = age * .343 * K, x = X0 + s.km * K; for (let i = 0; i < 4; i++) { const q = r - i * 17; if (q > 0) { glow("#36E2FF", 22); ctx.strokeStyle = "#36E2FF"; ctx.globalAlpha = .95 - i * .24; ctx.lineWidth = 7 - i; ctx.beginPath(); ctx.arc(x, GY, q, Math.PI, 1.5 * Math.PI + .7); ctx.stroke(); } } ctx.globalAlpha = 1; ctx.shadowBlur = 0; if (r > 90) text("SOUND", x - r - 4, GY - 26, 800, 26, "#36E2FF", x - r > 330 ? "right" : "left"); }
  if (s && age < .9) bolt(X0 + s.km * K, s.t * 7, Math.max(0, 1 - age / .9), 9);
  // ground, scale, stage and crew member
  ctx.fillStyle = "#0A0618"; ctx.fillRect(-40, GY, 1160, 240); glow("#FF4FD8", 18); ctx.strokeStyle = "#FF4FD8"; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-40, GY); ctx.lineTo(1120, GY); ctx.stroke();
  ctx.lineWidth = 5; ctx.beginPath(); for (const [a, b] of [[24, 150], [132, 150]]) { ctx.moveTo(a, GY); ctx.lineTo(a, GY - b); } ctx.moveTo(10, GY - 146); ctx.lineTo(78, GY - 200); ctx.lineTo(146, GY - 146); ctx.closePath(); ctx.moveTo(24, GY - 34); ctx.lineTo(132, GY - 34); ctx.stroke();
  glow("#FFD60A", 16); ctx.fillStyle = "#FFD60A"; ctx.beginPath(); ctx.arc(X0 + 6, GY - 84, 12, 0, 7); ctx.fill(); ctx.beginPath(); ctx.roundRect(X0 - 6, GY - 70, 24, 40, 8); ctx.fill(); ctx.fillRect(X0 - 4, GY - 32, 8, 32); ctx.fillRect(X0 + 8, GY - 32, 8, 32); ctx.shadowBlur = 0;
  for (const k of [0, 1, 2]) { const x = X0 + k * K; ctx.fillStyle = MUTED; ctx.fillRect(x - 2, GY, 4, 22); text(k ? `${k} km` : "YOU", x, GY + 56, 800, 30, FG, "center"); }
  // the count
  if (s) {
    const n = Math.min(t, arrive(s)) - s.t, km = s.km, pulse = 1 + .16 * Math.exp(-(n % 1) * 9);
    if (!heard) { ctx.save(); ctx.translate(500, 930); ctx.scale(pulse, pulse); glow(AMBER, 34); text(String(Math.floor(n)), 0, 60, 900, 230, AMBER, "center"); ctx.restore(); ctx.shadowBlur = 0; }
    else { ctx.globalAlpha = Math.min(1, since * 6); glow("#FF3B6B", 30); text("BANG", 540, 900, 900, 170, "#FF3B6B", "center"); ctx.shadowBlur = 0; text(`${n.toFixed(1)} s ÷ 3 = ${km < 1 ? km.toFixed(1) : km.toFixed(0)} km away`, 540, 985, 800, 50, FG, "center"); ctx.globalAlpha = 1; }
  }
  text("Sound needs about 3 seconds for every kilometre", 80, GY + 130, 700, 32, MUTED);
  ctx.restore();
}
const readout = (t) => { const s = last(t); return s ? `${(Math.min(t, arrive(s)) - s.t).toFixed(1)} s` : ""; };
