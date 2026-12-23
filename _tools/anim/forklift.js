// 8-bit arcade: the scene is drawn on a small canvas and enlarged. Rear view in a turn. The truck tips when the line from the combined centre of gravity leaves the wheels.
const W = 216, H = 184, cv = document.createElement("canvas"); cv.width = W; cv.height = H; const g = cv.getContext("2d");
const px = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h)); };
const speed = (t) => curve(P.speed, t), G = 148, M = 30;  // 1 m = 30 px
const tipT = P.trucks.map((k) => { for (let t = 0; t < 40; t += 1 / 60) if (speed(t) >= k.tip) return t; return 99; });
function truck(cx, k, i, t) {
  const over = t - tipT[i], s = speed(Math.min(t, tipT[i])), lean = over > 0 ? Math.min(Math.PI / 2, .05 + .3 * over + 1.9 * over * over) : .05 * (s / k.tip) ** 2, side = cx + 15 - 34 * clamp((over - .2) / .6);
  g.save(); g.translate(side, G); g.rotate(lean); g.translate(-15, 0); const y = -k.load * M;
  px(-12, y - 26, 24, 22, "#B5651D"); for (const a of [-12, -1, 9]) px(a, y - 26, 3, 22, "#8A4513"); px(-12, y - 16, 24, 2, "#DDA15E"); px(-13, y - 4, 26, 3, "#C9C9C9");  // crate on forks
  px(-10, -Math.max(46, k.load * M + 14), 3, Math.max(46, k.load * M + 14) - 8, "#6C6C8A"); px(7, -Math.max(46, k.load * M + 14), 3, Math.max(46, k.load * M + 14) - 8, "#6C6C8A");
  px(-13, -26, 26, 20, "#FFC400"); px(-13, -26, 26, 3, "#FFE680"); px(-9, -21, 18, 9, "#D98E00"); px(-12, -50, 3, 26, "#3A3A55"); px(9, -50, 3, 26, "#3A3A55"); px(-13, -53, 26, 4, "#3A3A55");
  px(-4, -36, 9, 11, "#2D7DD2"); px(-3, -44, 7, 7, "#F1C27D"); px(-4, -47, 9, 4, "#FF5A36"); px(-15, -9, 7, 10, "#1A1A2A"); px(8, -9, 7, 10, "#1A1A2A"); px(-13, -6, 3, 4, "#8888AA"); px(10, -6, 3, 4, "#8888AA");
  const c = -k.cg * M; g.restore();
  if (over < .15) { const a = (s / 3.6) ** 2 / P.radius / 9.81, x0 = cx, y0 = G + c, x1 = x0 + a * k.cg * M, bad = s > k.tip * .97; for (let q = 0; q <= 1; q += .05) px(x0 + (x1 - x0) * q, y0 - c * q, 2, 2, bad ? "#FF3B30" : "#37F27B"); px(x0 - 2, y0 - 2, 5, 5, "#fff"); px(x0 - 1, y0 - 1, 3, 3, bad ? "#FF3B30" : "#37F27B"); }
}
function draw(t) {
  const s = speed(t), off = t * 14 + s * t * .9; px(0, 0, W, H, "#1B1240"); for (let i = 0; i < 40; i++) px((hash(i) * W * 1.4 - off * .15) % W + (hash(i) * W * 1.4 - off * .15 < 0 ? W : 0), hash(i + 60) * 80, 1, 1, "#8F83D8");
  for (let i = -1; i < 7; i++) { const x = i * 44 - (off * .5) % 44; px(x, 92, 36, 40, "#2E2168"); px(x + 3, 95, 30, 15, "#3C2C86"); px(x + 3, 114, 30, 15, "#3C2C86"); }
  px(0, G, W, 40, "#4B3AA8"); px(0, G, W, 2, "#8F83D8"); for (let i = -1; i < 14; i++) px(i * 18 - (off * 1.6) % 18, G + 14, 9, 3, "#FFE66D"); px(W / 2 - 1, 0, 2, H, "#0B0720");
  P.trucks.forEach((k, i) => truck(50 + i * 106, k, i, t));
  ctx.imageSmoothingEnabled = false; ctx.drawImage(cv, 0, 530, 1080, 920); ctx.imageSmoothingEnabled = true;
  text("LOAD LOW", 262, 590, 700, 44, "#37F27B", "center"); text("LOAD HIGH", 800, 590, 700, 44, "#FF9F1C", "center");
  // speed bar
  text("SAME SPEED, SAME TURN", 80, 1400, 700, 30, "#fff"); const n = 20, on = Math.round(s / 14 * n); for (let i = 0; i < n; i++) { ctx.fillStyle = i < on ? (i > 13 ? "#FF3B30" : i > 9 ? "#FFC400" : "#37F27B") : "#2E2168"; ctx.fillRect(500 + i * 22, 1374, 17, 32); }
  if (t > tipT[1] + .75 && Math.floor(t * 3) % 4) { ctx.fillStyle = "#0B0720"; ctx.fillRect(610, 700, 380, 100); ctx.fillStyle = "#FF3B30"; ctx.fillRect(618, 708, 364, 84); text("TIPPED", 800, 772, 700, 64, "#fff", "center"); }
}
const readout = (t) => `${speed(t).toFixed(0)} km/h`;
