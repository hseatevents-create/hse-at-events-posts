// Screen-printed park poster. A barbecue is brought into a tent. The gas is drawn so you can see it; the effect at each level comes from the published table.
const lv = (t) => clamp(Math.floor((t - P.t0) / P.step), -1, P.ppm.length - 1), C = ["#1F3B34", "#2F5D4C", "#5C8A5E", "#A9B665", "#E9C46A", "#F4E3B2", "#D1495B", "#7A1F2B"];
const TX = 500, TOP = 760, GY = 1290, HALF = 400;
const inside = (x, y) => y > TOP + 30 && y < GY - 8 && Math.abs(x - TX) < (y - TOP) / (GY - TOP) * HALF * .94;
const PTS = []; for (let i = 0; PTS.length < 520; i++) { const x = TX + (hash(i) - .5) * 2 * HALF, y = TOP + hash(i + 7000) * (GY - TOP); if (inside(x, y)) PTS.push([x, y, hash(i + 3000)]); }
function draw(t) {
  const L = lv(t), fill = curve(P.fill, t);
  ctx.save(); ctx.beginPath(); ctx.rect(0, 530, 1080, 920); ctx.clip(); ctx.fillStyle = "#E9C46A"; ctx.fillRect(0, 530, 1080, 920); ctx.fillStyle = "#F4E3B2"; ctx.fillRect(0, 530, 1080, 150);
  dot(820, 760, 105, "#F4E3B2"); for (const [c, y, a, k] of [["#A9B665", 900, 90, 1], ["#5C8A5E", 1010, 70, 2.2], ["#2F5D4C", 1130, 46, 3.7]]) { const p = [[0, 1460]]; for (let x = 0; x <= 1080; x += 12) p.push([x, y + a * Math.sin(x / 170 + k * 2) + a * .4 * Math.sin(x / 61 + k)]); p.push([1080, 1460]); pg(p, c); }
  for (const [x, h] of [[40, 300], [975, 360], [1050, 270], [905, 220]]) for (let k = 0; k < 4; k++) pg([[x, GY - h + k * h * .17], [x - h * (.09 + .055 * k), GY - h * .62 + k * h * .19], [x + h * (.09 + .055 * k), GY - h * .62 + k * h * .19]], "#1F3B34");
  ctx.fillStyle = "#1F3B34"; ctx.fillRect(0, GY, 1080, 200);
  // tent, cut open
  pg([[TX, TOP], [TX - HALF, GY], [TX + HALF, GY]], "#F4E3B2"); pg([[TX, TOP + 34], [TX - HALF + 44, GY - 10], [TX + HALF - 44, GY - 10]], "#FFF6DA"); ln([[TX, TOP - 26], [TX, TOP]], 9, "#7A1F2B"); ln([[TX - HALF, GY], [TX, TOP], [TX + HALF, GY]], 16, "#D1495B");
  // barbecue
  const bx = 640, by = GY - 12; ln([[bx - 40, by], [bx - 24, by - 50]], 8, "#1F3B34"); ln([[bx + 40, by], [bx + 24, by - 50]], 8, "#1F3B34"); pg([[bx - 62, by - 84], [bx + 62, by - 84], [bx + 40, by - 42], [bx - 40, by - 42]], "#1F3B34"); for (let i = 0; i < 7; i++) dot(bx - 48 + i * 16, by - 88, 9, Math.sin(t * 5 + i * 2) > 0 ? "#D1495B" : "#E9C46A");
  // gas
  const n = Math.floor(fill * PTS.length); for (let i = 0; i < n; i++) { const [x, y, q] = PTS[i], a = x + 9 * Math.sin(t * 1.3 + i), b = y + 9 * Math.cos(t * 1.1 + i * 2); if (inside(a, b)) dot(a, b, 6.5 + 3 * q, "#D1495B", .55); }
  // camper: gets tired, then gets out
  const go = t > P.out, k = clamp((t - P.out) / 1.6), drow = clamp((fill - .25) / .5) * (go ? 0 : 1);
  if (go) human(330 - 330 * k, GY - 8, 260, "#1F3B34", { walk: t * 11, lean: -22, skin: "#1F3B34" }); else { const x = 330, y = GY - 14, hx = x + 10 + 34 * drow, hy = y - 186 + 34 * drow; ln([[x + 118, y], [x + 62, y - 62], [x - 12, y - 16]], 25, "#1F3B34"); ln([[x - 8, y - 22], [x + 6 + 14 * drow, y - 136 + 12 * drow]], 46, "#1F3B34"); ln([[x + 8 + 12 * drow, y - 126 + 12 * drow], [x + 44, y - 80], [x + 72, y - 66]], 17, "#1F3B34"); dot(hx, hy, 26, "#1F3B34"); if (drow > .3) for (let i = 0; i < 3; i++) { const a = t * 3 + i * 2.1; dot(hx + 46 * Math.cos(a), hy - 34 + 12 * Math.sin(a), 6, "#7A1F2B"); } }
  // meter and message
  rr(60, 556, 390, 128, 12, "#1F3B34"); text("CARBON MONOXIDE", 80, 596, 700, 27, "#E9C46A"); text(L < 0 ? "0 ppm" : `${P.ppm[L].toLocaleString("en")} ppm`, 80, 660, 800, 58, L > 1 ? "#FF8A7A" : "#F4E3B2");
  rr(60, 1330, 900, 92, 12, "#F4E3B2"); text(go ? "Get out into fresh air and call for help." : L < 0 ? "Rain starts. The barbecue comes inside." : P.effect[L], 510, 1390, 700, 38, L > 1 && !go ? "#7A1F2B" : "#1F3B34", "center");
  ctx.restore();
}
const readout = () => "";
