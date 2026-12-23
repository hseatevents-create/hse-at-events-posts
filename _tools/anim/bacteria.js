// Microscope. One cell, doubling every 20 minutes. Every cell on screen is counted: 1, 2, 4 ... 4,096 after four hours.
const CX = 510, CY = 962, R = 372, mins = (t) => clamp((t - 1.2) / (P.end - 1.2)) * 240, GA = 2.39996;
const POS = (i, n) => { const r = Math.sqrt((i + .5) / n) * Math.min(1, .3 + .058 * Math.log2(n)) * (R - 26), a = i * GA + .5; return [CX + r * Math.cos(a), CY + r * Math.sin(a)]; };
function draw(t) {
  const m = mins(t), g = Math.min(12, Math.floor(m / 20 + 1e-6)), n = 2 ** g, p = clamp(((m % 20) / 20 - .55) / .45), sm = p * p * (3 - 2 * p), next = g < 12 && p > 0, cell = (n) => .64 * Math.min(1, .3 + .058 * Math.log2(n)) * (R - 26) / Math.sqrt(n), size = Math.min(62, cell(n));
  dot(CX, CY + 14, R + 30, "rgba(70,30,80,.18)"); dot(CX, CY, R + 26, "#fff"); dot(CX, CY, R + 8, "#D9C7E3"); const gr = ctx.createRadialGradient(CX - 90, CY - 120, 40, CX, CY, R); gr.addColorStop(0, "#FFF6FB"); gr.addColorStop(1, "#F6DCEB"); ctx.fillStyle = gr; ctx.beginPath(); ctx.arc(CX, CY, R, 0, 7); ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.arc(CX, CY, R, 0, 7); ctx.clip(); for (let i = 0; i < 26; i++) dot(CX + (hash(i) - .5) * 800, CY + (hash(i + 30) - .5) * 800, 20 + 46 * hash(i + 70), "#EFC9DE", .35);
  const tot = next ? 2 * n : n, s1 = Math.min(62, cell(2 * n)), s = next ? lerp(size, s1, sm) : size; ctx.lineCap = "round";
  for (let i = 0; i < tot; i++) {
    const par = i % n, a = POS(par, n), b = next ? POS(i, 2 * n) : a, x = lerp(a[0], b[0], sm) + s * .16 * Math.sin(t * 2.4 + i * 1.7), y = lerp(a[1], b[1], sm) + s * .16 * Math.cos(t * 2 + i * 2.3), an = hash(par + 3) * 3.14 + .25 * Math.sin(t * 1.5 + i), dx = Math.cos(an) * s * .62, dy = Math.sin(an) * s * .62;
    ctx.strokeStyle = i % 5 ? "#8E3A9D" : "#C2408F"; ctx.lineWidth = s * .95; ctx.beginPath(); ctx.moveTo(x - dx, y - dy); ctx.lineTo(x + dx, y + dy); ctx.stroke(); if (s > 9) { ctx.strokeStyle = "rgba(255,255,255,.35)"; ctx.lineWidth = s * .2; ctx.beginPath(); ctx.moveTo(x - dx * .7, y - dy * .7 - s * .2); ctx.lineTo(x + dx * .7, y + dy * .7 - s * .2); ctx.stroke(); }
  }
  ctx.restore(); ctx.strokeStyle = "rgba(255,255,255,.75)"; ctx.lineWidth = 12; ctx.beginPath(); ctx.arc(CX, CY, R - 24, 3.6, 4.5); ctx.stroke();
  const over = m >= 120; rr(60, 545, 300, 122, 20, "#fff"); text("BACTERIA", 82, 584, 700, 26, MUTED); text(n.toLocaleString("en"), 82, 648, 800, 62, over ? "#C8102E" : "#5B2A86");
  // two-hour marker
  const bx = 90, bw = 830, by = 1424; rr(bx, by, bw, 16, 8, "#E4D3EA"); rr(bx, by, Math.max(16, bw * m / 240), 16, 8, over ? "#C8102E" : "#8E3A9D"); ln([[bx + bw / 2, by - 12], [bx + bw / 2, by + 28]], 6, "#C8102E"); text("2 h", bx + bw / 2, by - 20, 800, 28, "#C8102E", "center"); text("4 h", bx + bw, by - 14, 700, 26, MUTED, "center");
}
const readout = (t) => { const m = Math.round(mins(t)); return `${Math.floor(m / 60)}h ${String(m % 60).padStart(2, "0")}`; };
