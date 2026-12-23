// Embers. Standard "fast" test fire: heat = 1,055 kW x (seconds / 150)^2. Flame height from Heskestad's formula with a 1.2 m wide fire; 1 m = M px.
const secs = (t) => clamp((t - .8) / (P.end - .8)) * 150, Q = (s) => 1055 * (s / 150) ** 2, flame = (s) => { const d = .25 + .95 * s / 150; return Math.max(.12, .235 * Q(s) ** .4 - 1.02 * d); }, M = 175, GY = 1370, FX = 560;
function draw(t) {
  const s = secs(t), h = flame(s) * M, wd = (.25 + .95 * s / 150) * M * .75, glow = clamp(s / 150), roof = GY - 3 * M;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 530, 1080, 920); ctx.clip();
  const g = ctx.createRadialGradient(FX, GY - h * .4, 10, FX, GY - h * .4, 260 + 700 * glow); const fl = .85 + .15 * Math.sin(t * 23) * Math.sin(t * 9.1); g.addColorStop(0, `rgba(255,120,20,${(.25 + .5 * glow) * fl})`); g.addColorStop(1, "rgba(60,10,0,0)"); ctx.fillStyle = g; ctx.fillRect(0, 530, 1080, 920);
  // smoke layer under the roof
  for (let i = 0; i < 60 * glow; i++) { const q = (t * .12 + hash(i)) % 1; dot(FX + (hash(i + 9) - .5) * 1000 * (.3 + q), roof + 26 + 120 * glow * hash(i + 40), 50 + 50 * hash(i + 5), "#2A2220", .32 * glow); }
  // marquee outline and bar with boxes
  ln([[70, GY], [70, roof], [520, roof - 150], [1010, roof], [1010, GY]], 9, `rgba(255,${190 - 60 * glow},${130 - 90 * glow},.75)`); ln([[70, roof], [1010, roof]], 3, "rgba(255,200,150,.35)"); ln([[0, GY + 4], [1080, GY + 4]], 6, "#5A3A2A");
  for (const [x, y, a, b] of [[FX - 105, 74, 96, 74], [FX + 2, 66, 100, 66], [FX - 62, 138, 104, 66]]) { ctx.fillStyle = `rgb(${90 + 60 * glow},${50 + 10 * glow},30)`; ctx.fillRect(x, GY - y, a, b); ctx.strokeStyle = "#1a0d08"; ctx.lineWidth = 4; ctx.strokeRect(x, GY - y, a, b); }
  // flames: many soft tongues, brighter in the core
  ctx.globalCompositeOperation = "lighter"; const n = 90 + Math.round(120 * glow); for (let i = 0; i < n; i++) { const life = .5 + .5 * hash(i + 3), q = (t / life * (1.1) + hash(i)) % 1, x0 = (hash(i + 17) - .5) * 2, y = GY - 40 * glow - q * h * (.65 + .5 * hash(i + 8)), sp = (1 - q) ** .7, x = FX + x0 * wd * sp + 16 * Math.sin(t * 7 + i + q * 5) * q, r = (8 + 46 * glow) * (1 - q * .8) * (.6 + .6 * hash(i + 2)); const c = ctx.createRadialGradient(x, y, 0, x, y, r); const hot = 1 - q; c.addColorStop(0, `rgba(255,${Math.round(90 + 140 * hot)},${Math.round(20 + 70 * hot * hot)},${.4 * (1 - q * .6)})`); c.addColorStop(1, "rgba(255,40,0,0)"); ctx.fillStyle = c; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); }
  for (let i = 0; i < 70 * glow + 6; i++) { const q = (t * (.25 + .3 * hash(i)) + hash(i + 5)) % 1; dot(FX + (hash(i + 11) - .5) * 260 + 90 * Math.sin(t * 2 + i) * q, GY - 60 - q * (h + 260), 2.5 + 3 * hash(i), "#FFB347", 1 - q); } ctx.globalCompositeOperation = "source-over";
  // person for scale: stands, then leaves
  const go = clamp((t - P.leave) / 2.6); if (go < 1) human(230 - 320 * go, GY, 1.75 * M, "#B0714A", { walk: go ? t * 11 : 0, lean: go ? -16 : 0, hands: go ? [[-.15, .25], [.15, .25]] : [[.32, .02], [.1, .3]], skin: "#D9A07A" });
  for (let m = 1; m <= 3; m++) { ln([[940, GY - m * M], [972, GY - m * M]], 4, "#E9B98C", .8); text(`${m} m`, 930, GY - m * M + 10, 700, 28, "#E9B98C", "right"); }
  text("HEAT FROM THE FIRE", 80, 578, 700, 28, MUTED); text(`${(Math.round(Q(s) / 5) * 5).toLocaleString("en")} kW`, 80, 650, 800, 74, s > 118 ? "#FF5A36" : "#FFD08A");
  ctx.restore();
}
const readout = (t) => { const s = Math.round(secs(t)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
