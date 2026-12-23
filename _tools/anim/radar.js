// Radar screen, seen from above. The truck backs down the screen; whether the driver can see the crew member is tested against the mirror zones each frame.
const G1 = "#39FF88", TX = 500, HW = 62, LEN = 300, tail = (t) => curve(P.tail, t), me = (t) => [curve(P.walkX, t), curve(P.walkY, t)];
const zones = (t) => { const y = tail(t) - LEN + 40; return [-1, 1].map((s) => [[TX + s * (HW + 6), y], [TX + s * (HW + 14), 1450], [TX + s * 400, 1450]]); };
const inTri = (p, [a, b, c]) => { const d = (p, q, r) => (p[0] - r[0]) * (q[1] - r[1]) - (q[0] - r[0]) * (p[1] - r[1]), x = d(p, a, b), y = d(p, b, c), z = d(p, c, a); return !((x < 0 || y < 0 || z < 0) && (x > 0 || y > 0 || z > 0)); };
const seen = (t) => zones(t).some((z) => inTri(me(t), z));
function draw(t) {
  const y = tail(t), [mx, my] = me(t), sig = t >= P.signal, vis = seen(t), stop = t >= P.stop;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 530, 1080, 920); ctx.clip(); ctx.fillStyle = "#04140C"; ctx.fillRect(0, 530, 1080, 920); for (let r = 110; r < 900; r += 110) { ctx.strokeStyle = "rgba(57,255,136,.14)"; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(TX, 990, r, 0, 7); ctx.stroke(); } ln([[TX, 530], [TX, 1450]], 2, G1, .12); ln([[0, 990], [1080, 990]], 2, G1, .12);
  for (let i = 0; i < 40; i++) { const a = t * 2.2 - i * .022; ctx.strokeStyle = `rgba(57,255,136,${.16 * (1 - i / 40)})`; ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(TX, 990); ctx.lineTo(TX + 900 * Math.cos(a), 990 + 900 * Math.sin(a)); ctx.stroke(); }
  zones(t).forEach((z) => pg(z, G1, .17)); text("mirror", TX - 300, 1425, 600, 28, G1, "center"); text("mirror", TX + 300, 1425, 600, 28, G1, "center");
  const bl = [[TX - HW - 8, y + 4], [TX + HW + 8, y + 4], [TX + HW + 14, 1450], [TX - HW - 14, 1450]]; pg(bl, "#FF3B4E", .2 + .08 * Math.sin(t * 6)); if (y < 1180) text("BLIND", TX, Math.max(y + 60, 1150), 800, 34, "#FF6B7A", "center");
  // truck, cab at the top, tail lights at the bottom
  rr(TX - HW, y - LEN, HW * 2, LEN, 8, "#0B3B24"); ctx.strokeStyle = G1; ctx.lineWidth = 5; ctx.beginPath(); ctx.roundRect(TX - HW, y - LEN + 74, HW * 2, LEN - 74, 6); ctx.stroke(); ctx.beginPath(); ctx.roundRect(TX - HW + 4, y - LEN, HW * 2 - 8, 66, 14); ctx.stroke(); for (const s of [-1, 1]) { ln([[TX + s * HW, y - LEN + 34], [TX + s * (HW + 20), y - LEN + 42]], 8, G1); rr(TX + s * 44 - 13, y - 12, 26, 12, 3, stop ? "#FF3B4E" : "#fff"); } for (let i = 0; i < 3; i++) ln([[TX - 44, y - LEN + 118 + i * 58], [TX + 44, y - LEN + 118 + i * 58]], 2, G1, .5); if (!stop && Math.floor(t / .35) % 2) for (let i = 1; i < 4; i++) { ctx.strokeStyle = "#fff"; ctx.globalAlpha = .5 - i * .1; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(TX, y, 40 + i * 24, .5, 2.64); ctx.stroke(); ctx.globalAlpha = 1; }
  // crew member
  const c = vis ? G1 : "#FF3B4E", p = (t * 1.6) % 1; ctx.strokeStyle = c; ctx.lineWidth = 4; ctx.globalAlpha = 1 - p; ctx.beginPath(); ctx.arc(mx, my, 20 + 46 * p, 0, 7); ctx.stroke(); ctx.globalAlpha = 1; dot(mx, my, 19, c); dot(mx, my, 9, "#04140C"); const lab = vis ? "SEEN" : "NOT SEEN", side = mx < TX - 90 ? 1 : 1; if (t > .8) { const lx = clamp(mx + 40, 60, 730); rr(lx, my - 27, vis ? 128 : 218, 54, 10, c); text(lab, lx + 16, my + 13, 800, 36, "#04140C"); }
  // signaller, in the mirror the whole time
  if (sig) { const sx = P.sig[0], sy = P.sig[1], q = clamp((t - P.signal) * 4); dot(sx, sy, 22 * q, "#FFD60A"); if (stop || t > P.signal + .5) { ln([[sx - 48, sy - 32], [sx, sy], [sx + 48, sy - 32]], 11, "#FFD60A"); } text("SIGNALLER", sx, sy + 62, 800, 28, "#FFD60A", "center"); }
  if (stop) { const q = clamp((t - P.stop) * 5); ctx.save(); ctx.translate(500, 680); ctx.scale(.6 + .4 * q, .6 + .4 * q); ctx.globalAlpha = q; rr(-170, -68, 340, 130, 22, "#FF3B4E"); text("STOP", 0, 34, 900, 104, "#fff", "center"); ctx.restore(); ctx.globalAlpha = 1; }
  ctx.restore();
}
const readout = (t) => t >= P.stop ? "" : `${Math.max(0, (me(t)[1] - 19 - tail(t)) / 50).toFixed(1)} m`;
