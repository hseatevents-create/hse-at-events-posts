// Retro sunset print. Outside stays at 25 °C; the inside follows the average rise measured in parked cars (19 °F in 10 min, 29 in 20, 34 in 30, 43 in 60).
const mins = (t) => curve(P.clock, t), temp = (m) => { const r = P.rise; for (let i = 1; i < r.length; i++) if (m <= r[i][0]) return 25 + lerp(r[i - 1][1], r[i][1], (m - r[i - 1][0]) / (r[i][0] - r[i - 1][0])); return 25 + r.at(-1)[1]; };
const mix = (a, b, p) => `rgb(${[0, 1, 2].map((i) => Math.round(lerp(a[i], b[i], clamp(p))))})`;
function draw(t) {
  const m = mins(t), T = temp(m), k = clamp((T - 25) / 24), GY = 1290;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 530, 1080, 920); ctx.clip(); ["#F9C784", "#F7A76C", "#F28A5B", "#E4695B", "#C44E63"].forEach((c, i) => { ctx.fillStyle = c; ctx.fillRect(0, 530 + i * 110, 1080, 900); });
  ctx.save(); ctx.beginPath(); ctx.arc(720, 860, 215, 0, 7); ctx.clip(); ctx.fillStyle = "#FFE9A8"; ctx.fillRect(480, 640, 500, 450); ["#E4695B", "#E4695B", "#C44E63", "#C44E63", "#C44E63"].forEach((c, i) => { ctx.fillStyle = c; ctx.fillRect(480, 860 + i * 42 + Math.sin(t) * 2, 500, 8 + i * 5); }); ctx.restore();
  pg([[-10, 1130], [160, 1040], [330, 1110], [520, 1020], [760, 1120], [960, 1050], [1100, 1110], [1100, 1300], [-10, 1300]], "#7D3A5E"); for (const [x, h] of [[70, 300], [1000, 340]]) { ln([[x, GY], [x + 14, GY - h]], 14, "#3B1F3F"); for (let i = 0; i < 7; i++) { const a = Math.PI + i * .52 + .05 * Math.sin(t + i); ctx.strokeStyle = "#3B1F3F"; ctx.lineWidth = 13; ctx.lineCap = "round"; ctx.beginPath(); ctx.moveTo(x + 14, GY - h); ctx.quadraticCurveTo(x + 14 + 70 * Math.cos(a), GY - h + 70 * Math.sin(a) - 26, x + 14 + 108 * Math.cos(a), GY - h + 90 * Math.sin(a) + 26); ctx.stroke(); } }
  ctx.fillStyle = "#3B1F3F"; ctx.fillRect(0, GY, 1080, 200); for (let i = 0; i < 6; i++) pg([[70 + i * 200, GY + 26], [82 + i * 200, GY + 26], [40 + i * 200, GY + 160], [20 + i * 200, GY + 160]], "#F9C784", .7);
  // heat shimmer above the roof
  for (let i = 0; i < 5; i++) { const p = []; for (let y = 0; y < 150; y += 10) p.push([370 + i * 80 + 11 * Math.sin(y / 17 + t * 5 + i), 905 - y]); ln(p, 6, "#FFE9A8", .55 * k); }
  // car, windows show the heat
  const glass = mix([126, 200, 200], [255, 74, 38], k); ctx.fillStyle = "rgba(20,5,25,.4)"; ctx.beginPath(); ctx.ellipse(530, GY + 22, 400, 24, 0, 0, 7); ctx.fill();
  ctx.fillStyle = "#1F9E98"; ctx.beginPath(); ctx.moveTo(150, 1240); ctx.lineTo(158, 1120); ctx.quadraticCurveTo(210, 1080, 300, 1076); ctx.lineTo(392, 948); ctx.quadraticCurveTo(410, 926, 450, 926); ctx.lineTo(672, 926); ctx.quadraticCurveTo(710, 928, 736, 962); ctx.lineTo(812, 1074); ctx.quadraticCurveTo(900, 1090, 908, 1140); ctx.lineTo(912, 1240); ctx.closePath(); ctx.fill();
  pg([[338, 1074], [420, 958], [524, 954], [524, 1074]], glass); pg([[548, 954], [668, 954], [702, 972], [770, 1074], [548, 1074]], glass); ctx.fillStyle = "#FFF3D6"; ctx.fillRect(160, 1148, 748, 12); ctx.fillStyle = "#FFE9A8"; ctx.beginPath(); ctx.arc(884, 1130, 17, 0, 7); ctx.fill(); ctx.fillStyle = "#E4695B"; ctx.fillRect(154, 1118, 18, 30);
  // dog in the back window, panting faster as it warms up
  const pant = 5 * Math.abs(Math.sin(t * (4 + 9 * k))), dx = 436, dy = 1024 + 10 * k; ctx.save(); ctx.beginPath(); ctx.moveTo(338, 1074); ctx.lineTo(420, 958); ctx.lineTo(524, 954); ctx.lineTo(524, 1074); ctx.clip(); dot(dx, dy + 64, 46, "#6B3F2A"); dot(dx, dy, 32, "#8A5436"); ctx.fillStyle = "#4A2A1C"; for (const q of [-1, 1]) { ctx.beginPath(); ctx.ellipse(dx + q * 30, dy + 2 + 4 * k, 11, 25, q * .25, 0, 7); ctx.fill(); } dot(dx, dy + 14, 17, "#C99A74"); dot(dx, dy + 5, 7, "#2A1510"); dot(dx - 12, dy - 7, 4.5, "#2A1510"); dot(dx + 12, dy - 7, 4.5, "#2A1510"); rr(dx - 6, dy + 21, 12, 9 + pant + 8 * k, 6, "#FF7A8A"); ctx.restore();
  for (const x of [290, 760]) { dot(x, 1240, 60, "#241027"); dot(x, 1240, 31, "#FFF3D6"); dot(x, 1240, 12, "#241027"); }
  // figures
  rr(60, 552, 420, 172, 20, "#3B1F3F"); text("INSIDE THE CAR", 86, 598, 700, 30, "#F9C784"); text(`${Math.round(T)} °C`, 86, 692, 800, 96, mix([255, 233, 168], [255, 110, 80], k)); rr(500, 552, 300, 78, 20, "rgba(59,31,63,.75)"); text("outside 25 °C", 650, 603, 700, 36, "#FFE9A8", "center");
  ctx.restore();
}
const readout = (t) => `${Math.round(mins(t))} min`;
