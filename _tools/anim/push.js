// Swiss poster: white, black, one red. Force on a rail measured with 3 and 5 people (Fruin); the last step is what bent real railings.
const GY = 1310, RX = 800, kg = (t) => P.steps.filter((s) => t >= s.t).at(-1);
function draw(t) {
  ctx.fillStyle = "#fff"; ctx.fillRect(0, 530, 1080, 930); const s = kg(t), n = P.join.filter((j) => t >= j).length, big = s?.crowd, F = curve(P.force, t), bend = F / 460 * 74, sh = P.steps.some((q) => t >= q.t && t < q.t + .25) ? 7 * Math.sin(t * 90) : 0;
  ctx.save(); ctx.translate(sh, 0); if (big) { const q = clamp((t - s.t) * 4); ctx.fillStyle = "#E30613"; ctx.fillRect(0, 530, 1080 * q, 930); }
  const ink = big ? "#fff" : "#111", red = big ? "#fff" : "#E30613"; ctx.fillStyle = ink; ctx.fillRect(0, GY, 1080, 14);
  // people: circles and bars, leaning harder as they stack up
  const row = (x, i, k, c) => { const lean = k * (34 + 10 * Math.min(i, 5)), y = GY; ln([[x - 24 - 14 * k, y - 14], [x + lean * .3, y - 122]], 27, c); ln([[x + 4, y - 14], [x + lean * .3, y - 122]], 27, c); ln([[x + lean * .3, y - 122], [x + lean * .85, y - 226]], 56, c); ln([[x + lean * .8, y - 220], [x + lean + 72, y - 206]], 21, c); dot(x + lean * 1.12, y - 296, 34, c); };
  if (big) for (let i = 13; i >= 0; i--) row(RX - 96 - i * 62 + 3 * Math.sin(t * 5 + i), 3, clamp((t - s.t) * 3), i % 2 ? "#111" : "#fff"); else for (let i = 0; i < n; i++) { const a = clamp((t - P.join[i]) * 3), x = lerp(-120, RX - 128 - i * 132, a * a * (3 - 2 * a)); row(x, n - i, a, i % 2 ? "#777" : "#111"); }
  // rail
  const top = [RX + bend, GY - 215 + bend * .12]; ln([[RX, GY], [RX + bend * .3, GY - 110], top], 24, red); ln([[RX + 92, GY], [RX + bend * .3 + 20, GY - 90]], 14, red); dot(top[0], top[1], 20, red);
  // number
  text("PUSH ON THE RAIL", 80, 600, 700, 34, ink); if (s) { const q = clamp((t - s.t) * 6); ctx.save(); ctx.translate(74, 790); ctx.scale(.7 + .3 * q, .7 + .3 * q); text(s.txt, 0, 0, 800, 210, red); ctx.restore(); text(s.sub, 80, 868, 700, 44, ink); } else text("0 kg", 74, 790, 800, 210, "#ddd");
  ctx.restore();
}
const readout = (t) => { const s = kg(t); return s?.crowd ? "" : `${P.join.filter((j) => t >= j).length}`; };
