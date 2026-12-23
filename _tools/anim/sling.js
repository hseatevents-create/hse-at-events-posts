// Chalkboard. Two slings on one hook lift the same load while the angle between them opens. Leg tension = load / (2 cos(angle / 2)).
const HX = 540, HY = 625, W = 500, CH = "#F5F2E8";
const ang = (t) => curve(P.angles, t), ten = (a) => P.load / (2 * Math.cos(a * Math.PI / 360));
const tone = (a) => a < 75 ? "#8FE3A0" : a < 121 ? "#FFE27A" : "#FF8A80";
function chalk(pts, w = 5, c = CH, seed = 1, a = 1) {  // drawn twice, slightly off, with gaps: chalk
  ctx.lineCap = ctx.lineJoin = "round"; for (const [o, k] of [[0, .85], [1.6, .4]]) { ctx.globalAlpha = k * a; ctx.strokeStyle = c; ctx.lineWidth = w * (o ? .6 : 1); ctx.beginPath(); pts.forEach(([x, y], i) => { const X = x + (hash(seed + i * 3 + o) - .5) * 3 + o, Y = y + (hash(seed + i * 5 + o) - .5) * 3 - o; i ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y); }); ctx.stroke(); } ctx.globalAlpha = 1;
}
function draw(t) {
  const a = ang(t), T = ten(a), h = (W / 2) / Math.tan(a * Math.PI / 360), c = tone(a), shake = a > 125 ? 4 * Math.sin(t * 60) : 0, y = HY + h, L = HX - W / 2, R = HX + W / 2;
  for (let i = 0; i < 26; i++) { ctx.fillStyle = `rgba(255,255,255,${.012 + .02 * hash(i)})`; ctx.beginPath(); ctx.ellipse(hash(i + 40) * 1080, 560 + hash(i + 80) * 880, 160, 26, hash(i) - .5, 0, 7); ctx.fill(); }
  chalk([[HX, 535], [HX, HY - 56]], 9, CH, 2); ctx.globalAlpha = .9; ctx.strokeStyle = CH; ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(HX, HY - 26, 26, -1.9, 2.6); ctx.stroke(); ctx.globalAlpha = 1;
  const w = 6 + 9 * T / 2000; for (const [x, s] of [[L, 3], [R, 9]]) { chalk([[HX, HY], [(HX + x) / 2 + shake, (HY + y) / 2 + shake], [x, y]], w, c, s + Math.floor(t * 8)); ctx.strokeStyle = CH; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(x, y + 6, 13, 0, 7); ctx.stroke(); }
  // angle arc
  ctx.strokeStyle = AMBER; ctx.lineWidth = 6; const r = 74; ctx.beginPath(); ctx.arc(HX, HY, r, Math.PI / 2 - a * Math.PI / 360, Math.PI / 2 + a * Math.PI / 360); ctx.stroke(); if (h > 140) text(`${Math.round(a)}°`, HX, HY + r + 58, 700, 54, AMBER, "center");
  // the load: a length of truss with two speakers
  const b = y + 22, B = b + 62; chalk([[L - 40, b], [R + 40, b]], 6, CH, 21); chalk([[L - 40, B], [R + 40, B]], 6, CH, 22); for (let i = 0; i < 10; i++) { const x = L - 40 + i * 58; chalk([[x, B], [x + 29, b], [x + 58, B]], 3, CH, 30 + i); }
  for (const x of [HX - 170, HX + 170]) { ctx.strokeStyle = CH; ctx.fillStyle = "rgba(245,242,232,.1)"; ctx.lineWidth = 5; ctx.beginPath(); ctx.roundRect(x - 52, B, 104, 84, 8); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.arc(x, B + 44, 26, 0, 7); ctx.stroke(); ctx.beginPath(); ctx.arc(x, B + 44, 9, 0, 7); ctx.stroke(); } text("1,000 kg", HX, B + 60, 700, 46, CH, "center");
  for (const [x, al] of [[110, "left"], [970, "right"]]) { text(`${(Math.round(T / 10) * 10).toLocaleString("en")} kg`, x, 640, 700, 50, c, al); text("in this leg", x, 682, 400, 28, MUTED, al); }
  // the curve, drawn live
  const gx = (q) => 130 + (q - 60) * 8.6, gy = (T) => 1436 - T * .092; chalk([[130, 1236], [130, 1436], [930, 1436]], 4, MUTED, 50); text("load in each leg", 146, 1254, 400, 26, MUTED); for (const q of [60, 90, 120, 150]) text(`${q}°`, gx(q), 1474, 400, 28, MUTED, "center");
  const top = Math.max(...P.angles.filter(([u]) => u <= t).map(([, q]) => q), a); let prev = null; for (let q = 60; q <= top; q += 1.5) { const p = [gx(q), gy(ten(q))]; if (prev) { ctx.strokeStyle = tone(q); ctx.lineWidth = 8; ctx.lineCap = "round"; ctx.beginPath(); ctx.moveTo(...prev); ctx.lineTo(...p); ctx.stroke(); } prev = p; } ctx.fillStyle = c; ctx.beginPath(); ctx.arc(gx(a), gy(T), 14, 0, 7); ctx.fill();
  if (a > 121) { const k = Math.min(1, (a - 121) / 6); ctx.globalAlpha = k; ctx.save(); ctx.translate(540, 1080); ctx.rotate(-.09); ctx.strokeStyle = "#FF8A80"; ctx.lineWidth = 8; ctx.strokeRect(-270, -62, 540, 108); text("DO NOT LIFT", 0, 20, 700, 70, "#FF8A80", "center"); ctx.restore(); ctx.globalAlpha = 1; }
}
const readout = (t) => `${Math.round(ang(t))}°`;
