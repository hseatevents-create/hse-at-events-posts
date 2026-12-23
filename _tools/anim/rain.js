// Cut-paper collage. A 6 x 6 m flat roof that does not drain: every mm of rain adds 36 kg. The amount is computed; the moment of collapse is an illustration.
const EY = 850, XL = 150, XR = 830, GY = 1390, FALL = P.fall;
const paper = (fn, blur = 14, dy = 8) => { ctx.save(); ctx.shadowColor = "rgba(60,30,20,.35)"; ctx.shadowBlur = blur; ctx.shadowOffsetY = dy; fn(); ctx.restore(); };
const mm = (t) => curve(P.rain, t);
function draw(t) {
  const r = mm(t), f = clamp((t - FALL) / .55), sag = 14 + r * 11.5 + f * f * 360, storm = clamp(t / 2.5);
  ctx.save(); ctx.beginPath(); ctx.rect(0, 530, 1080, 920); ctx.clip(); ctx.fillStyle = "#BFDAD6"; ctx.fillRect(0, 530, 1080, 920);
  [["#A5C9C5", 1040, 70, 1], ["#7FB0AD", 1130, 54, 2], ["#5A9593", 1230, 40, 3]].forEach(([c, y, a, k]) => paper(() => { const pts = [[-20, 1500]]; for (let x = -20; x <= 1100; x += 20) pts.push([x, y + a * Math.sin(x / (150 + k * 30) + k * 2)]); pts.push([1100, 1500]); pg(pts, c); }));
  // clouds
  for (const [x, y, s, c] of [[250, 640, 1, "#E8EEF0"], [760, 625, 1.25, "#C9D6DB"], [500, 600, 1.4, "#93A9B4"]]) paper(() => { ctx.fillStyle = c; ctx.globalAlpha = s > 1.3 ? storm : 1; ctx.beginPath(); for (const [a, b, q] of [[-100, 10, 50], [-45, -22, 62], [25, -30, 70], [90, 0, 54], [0, 20, 60]]) { ctx.moveTo(x + a * s + 12 * Math.sin(t * .6 + s), y + b * s); ctx.arc(x + a * s + 12 * Math.sin(t * .6 + s), y + b * s, q * s, 0, 7); } ctx.fill(); });
  paper(() => pg([[-20, GY], [1100, GY - 14], [1100, 1500], [-20, 1500]], "#E2895A"));
  // crew walk out in time
  const out = clamp((t - P.leave) / 3); for (const [x0, c, q] of [[330, "#20475A", 0], [470, "#7A2E3A", .7], [610, "#20475A", 1.2]]) paper(() => human(x0 + (out > 0 ? Math.max(0, t - P.leave - q * .3) * 330 : 0), GY + 4, 250, c, { walk: out > 0 ? t * 10 + q : 0, lean: out > 0 ? 14 : 0, hat: "#F2B84B", skin: "#F1D3B8" }), 8, 4);
  // posts, roof, water
  const bend = Math.min(26, r * 1.1), y = (u) => Math.min(GY - 26, EY + sag * (1 - u * u)), X = (u) => (XL + XR) / 2 + u * (XR - XL) / 2 * (1 - .12 * f), roof = []; for (let u = -1; u <= 1.001; u += .05) roof.push([X(u), y(u)]);
  for (const s of [-1, 1]) paper(() => ln([[s < 0 ? XL : XR, GY], [(s < 0 ? XL : XR) - s * bend - s * 90 * f, (GY + EY) / 2], [X(s), EY + 60 * f * f]], 20, "#FFF7EC"), 8, 4);
  if (r > .2 && f < 1) { const ys = EY + sag * (.55 - .3 * r / 20), us = Math.sqrt(1 - (ys - EY) / sag), w = []; for (let u = -us; u <= us + .001; u += us / 16) w.push([X(u), y(u) - 2]); const top = []; for (let i = 16; i >= 0; i--) { const u = -us + 2 * us * i / 16; top.push([X(u), ys + 4 * Math.sin(u * 14 + t * 6)]); } paper(() => pg([...w, ...top], "#2F7FB5", 1 - f), 8, 3); pg([[X(-us * .7), ys + 14], [X(us * .5), ys + 14], [X(us * .4), ys + 21], [X(-us * .6), ys + 21]], "#7FC0E6", .8 * (1 - f)); }
  paper(() => { const lo = roof.map(([a, b]) => [a, b + 24]).reverse(); pg([...roof, ...lo], "#F6EAD7"); }, 10, 6);
  for (let i = 0; i < roof.length - 1; i += 4) pg([roof[i], roof[i + 1], roof[Math.min(i + 2, 40)], [roof[Math.min(i + 2, 40)][0], roof[Math.min(i + 2, 40)][1] + 24], [roof[i + 1][0], roof[i + 1][1] + 24], [roof[i][0], roof[i][1] + 24]], "#D9534A");
  if (t > FALL + .25) { const q = clamp((t - FALL - .25) / 1.1); for (let i = 0; i < 34; i++) { const a = -Math.PI * hash(i + 3), v = 260 + 420 * hash(i); dot(490 + Math.cos(a) * v * q, 1260 + Math.sin(a) * v * q + 620 * q * q, 7 + 12 * hash(i + 60), i % 3 ? "#2F7FB5" : "#7FC0E6", 1 - q * .85); } }
  for (let i = 0; i < 70 * storm; i++) { const x = hash(i) * 1100, yy = 700 + ((hash(i + 40) * 760 + t * 900) % 760), u = (x - 490) / 340, lim = Math.abs(u) < 1 ? y(u) - 6 : GY; if (yy < lim) ln([[x, yy], [x - 5, yy + 24]], 5, "#4C8FB8", .75); }
  // rain gauge
  paper(() => rr(905, 880, 66, 440, 16, "#FFF7EC")); rr(917, 1306 - 20 * 19.5 * r / 20, 42, 20 * 19.5 * r / 20 + 2, 6, "#2F7FB5"); for (const k of [0, 5, 10, 15, 20]) { ln([[905, 1306 - k * 19.5], [923, 1306 - k * 19.5]], 4, "#20475A"); } text(`${Math.round(r)} mm`, 938, 862, 900, 34, "#20475A", "center");
  paper(() => rr(60, 552, 390, 118, 14, "#FFF7EC"), 10, 5); text("WATER ON THE ROOF", 82, 592, 800, 25, "#5A6B70"); text(`${(Math.round(r * 36 / 10) * 10).toLocaleString("en")} kg`, 82, 650, 900, 58, r > 12 ? "#C8362B" : "#20475A");
  ctx.restore();
}
const readout = (t) => `${Math.round(mm(t))} mm`;
