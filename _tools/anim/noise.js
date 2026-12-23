// Synthwave. The ring is a clock face for one 8-hour shift; every +3 dB halves the time that is left. The speaker moves on the beat.
const CX = 540, CY = 935, R = 300, BEAT = 60 / 108;
const step = (t) => Math.min(P.levels.length - 1, Math.floor(t / P.step)), hrs = (t) => curve(P.hours, t);
const pump = (t) => Math.exp(-(t % BEAT) * 8);
const nice = (h) => h >= 1 ? `${h % 1 ? h.toFixed(1) : h} h` : `${Math.round(h * 60)} min`;
function draw(t) {
  const i = step(t), db = P.levels[i], k = i / (P.levels.length - 1), b = pump(t) * (.35 + .65 * k), hue = 190 + 150 * k, c = `hsl(${hue},100%,68%)`;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 530, 1080, 930); ctx.clip();
  // horizon grid
  const hy = 1235; ctx.strokeStyle = "rgba(255,60,200,.38)"; ctx.lineWidth = 2.5; ctx.beginPath(); for (let q = -16; q <= 16; q++) { ctx.moveTo(540 + q * 40, hy); ctx.lineTo(540 + q * 190, 1470); } for (let q = 0; q < 9; q++) { const z = ((q + t * .9) % 9) / 9, y = hy + 235 * z * z; ctx.moveTo(0, y); ctx.lineTo(1080, y); } ctx.stroke();
  // equaliser bars
  const nb = 27, bw = 1080 / nb; for (let q = 0; q < nb; q++) { const v = (.2 + .8 * Math.abs(Math.sin(t * (3 + 4 * hash(q)) + q * 1.7))) * (.25 + .75 * k) * (.75 + .5 * b), h = 330 * v, seg = Math.ceil(h / 22); for (let s = 0; s < seg; s++) { ctx.fillStyle = `hsla(${190 + 150 * (s / 15)},100%,${55 + 10 * b}%,.34)`; ctx.fillRect(q * bw + 4, hy - 20 - s * 22, bw - 8, 16); } }
  // sound rings leaving the speaker
  for (let q = 0; q < 4; q++) { const z = ((t / BEAT + q) % 4) / 4; ctx.strokeStyle = c; ctx.globalAlpha = (1 - z) * (.12 + .4 * k); ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(CX, CY, R + 30 + 170 * z, 0, 7); ctx.stroke(); } ctx.globalAlpha = 1;
  // speaker
  const g = ctx.createRadialGradient(CX, CY, 20, CX, CY, R); g.addColorStop(0, "#2A1550"); g.addColorStop(.75, "#150A2E"); g.addColorStop(1, "#0B0518"); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(CX, CY, R, 0, 7); ctx.fill();
  for (let q = 0; q < 5; q++) { ctx.strokeStyle = `rgba(255,255,255,${.07 + .05 * b})`; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(CX, CY, (R - 62 - q * 34) * (1 + .05 * b), 0, 7); ctx.stroke(); }
  // time ring, 8 h = full circle
  const h = hrs(t); ctx.lineCap = "butt"; ctx.strokeStyle = "rgba(255,255,255,.12)"; ctx.lineWidth = 40; ctx.beginPath(); ctx.arc(CX, CY, R - 22, 0, 7); ctx.stroke(); ctx.shadowColor = c; ctx.shadowBlur = 34; ctx.strokeStyle = c; ctx.beginPath(); ctx.arc(CX, CY, R - 22, -Math.PI / 2, -Math.PI / 2 + Math.max(.02, h / 8 * 6.2832)); ctx.stroke(); ctx.shadowBlur = 0;
  for (let q = 0; q < 8; q++) { const a = -Math.PI / 2 + q * Math.PI / 4; ctx.strokeStyle = "rgba(11,5,24,.9)"; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(CX + (R - 44) * Math.cos(a), CY + (R - 44) * Math.sin(a)); ctx.lineTo(CX + R * Math.cos(a), CY + R * Math.sin(a)); ctx.stroke(); }
  const s = 1 + .07 * b; ctx.save(); ctx.translate(CX, CY); ctx.scale(s, s); ctx.shadowColor = c; ctx.shadowBlur = 26; text(String(db), 0, 24, 900, 170, "#fff", "center"); ctx.shadowBlur = 0; text("dB(A)", 0, 76, 800, 40, MUTED, "center"); ctx.restore();
  text(nice(P.allowed[i]), CX, 595, 900, 84, c, "center");
  // history
  P.levels.forEach((d, q) => { const x = 130 + q * 152, on = q <= i; text(`${d} dB`, x, 1360, 800, 30, on ? "#fff" : "rgba(255,255,255,.25)", "center"); text(on ? nice(P.allowed[q]) : "?", x, 1408, 900, 34, on ? `hsl(${190 + 30 * q},100%,72%)` : "rgba(255,255,255,.25)", "center"); });
  ctx.restore();
}
const readout = () => "";
