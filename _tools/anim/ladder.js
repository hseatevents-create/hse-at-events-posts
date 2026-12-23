// Pencil on graph paper. Smooth wall, worker 3/4 of the way up: sideways push at the foot = weight x 0.75 / tan(angle). The slip point uses an example floor grip.
const WX = 790, GY = 1345, LEN = 660, INK = "#3B4252", ang = (t) => curve(P.angles, t), push = (a) => P.kg * .75 / Math.tan(a * Math.PI / 180);
const sk = (pts, w = 4, c = INK, sd = 1, n = 2) => { for (let k = 0; k < n; k++) ln(pts.map(([x, y], i) => [x + (hash(sd + i * 3 + k * 7) - .5) * 5, y + (hash(sd + i * 5 + k * 11) - .5) * 5]), k ? w * .5 : w, c, k ? .5 : .9); };
function draw(t) {
  ctx.fillStyle = "#FBFBF6"; ctx.fillRect(0, 530, 1080, 940); for (let x = 0; x <= 1080; x += 36) { ctx.fillStyle = x % 180 ? "rgba(90,150,200,.16)" : "rgba(90,150,200,.36)"; ctx.fillRect(x, 530, 2, 940); } for (let y = 530; y < 1470; y += 36) { ctx.fillStyle = (y - 530) % 180 ? "rgba(90,150,200,.16)" : "rgba(90,150,200,.36)"; ctx.fillRect(0, y, 1080, 2); }
  const j = Math.floor(t * 6), slip = t > P.slip, f = clamp((t - P.slip) / .75), a0 = slip ? lerp(P.slipA, 9, f * f) : ang(t), a = a0 * Math.PI / 180, fx = WX - LEN * Math.cos(a), ty = GY - LEN * Math.sin(a), at = (q) => [lerp(fx, WX, q), lerp(GY - 4, ty, q)], nx = Math.sin(a), ny = Math.cos(a);
  sk([[40, GY], [1040, GY]], 6, INK, 2 + j % 3); for (let x = 50; x < 1040; x += 38) sk([[x + 22, GY + 6], [x, GY + 34]], 2.5, "#8A93A5", x, 1);
  sk([[WX, GY], [WX, 560]], 6, INK, 5 + j % 3); for (let r = 0; r < 16; r++) for (let c = 0; c < 3; c++) if (hash(r * 3 + c) > .35) { const x = WX + 8 + c * 62 + (r % 2) * 30, y = 575 + r * 48; sk([[x, y], [x + 54, y], [x + 54, y + 38], [x, y + 38], [x, y]], 2, "#B9A08E", r * 7 + c, 1); }
  // ladder
  for (const o of [-9, 9]) sk([[at(0)[0] + nx * o, at(0)[1] + ny * o], [at(1)[0] + nx * o, at(1)[1] + ny * o]], 7, "#C27B2B", 9 + o + j % 2); for (let q = .06; q < .98; q += .075) { const [x, y] = at(q); sk([[x - nx * 10, y - ny * 10], [x + nx * 10, y + ny * 10]], 5, "#C27B2B", q * 100, 1); }
  // worker holds on at 3/4 height
  const [wx, wy] = at(.66), h = 210, lx = -nx * 26, ly = -ny * 26, bx = wx + lx - 16, by = wy + ly; if (f < 1) { sk([[wx - 8, wy], [bx + 2, by - 46], [bx - 4, by - 96]], 13, "#2F5D8C", 3 + j % 2); sk([[at(.71)[0] - 8, at(.71)[1]], [bx + 12, by - 62], [bx - 2, by - 96]], 13, "#2F5D8C", 4); sk([[bx - 4, by - 96], [bx + 2, by - 158]], 26, "#2F5D8C", 6); sk([[bx + 2, by - 150], [bx + 26, by - 128], at(.9)], 9, "#2F5D8C", 7); dot(bx + 10, by - 188, 19, "#F0C9A4"); ctx.fillStyle = "#E4572E"; ctx.beginPath(); ctx.arc(bx + 10, by - 192, 23, Math.PI, 0); ctx.fill(); ctx.fillRect(bx - 14, by - 194, 50, 6); }
  else { sk([[180, GY - 20], [250, GY - 22], [330, GY - 16]], 20, "#2F5D8C", 3); dot(150, GY - 26, 19, "#F0C9A4"); for (let i = 0; i < 3; i++) { const q = t * 4 + i * 2.1; text("*", 150 + 44 * Math.cos(q), GY - 66 + 12 * Math.sin(q), 700, 44, "#E4572E", "center"); } }
  // angle and push
  if (!slip) {
    ctx.strokeStyle = "#D7263D"; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(fx, GY, 92, -a, 0); ctx.stroke(); text(`${Math.round(a0)}°`, fx + 104, GY - 28, 700, 50, "#D7263D");
    const N = push(a0), L = N * 4.2; ln([[fx - 14, GY - 12], [fx - 14 - L, GY - 12]], 13, "#D7263D"); pg([[fx - 40 - L, GY - 12], [fx - 8 - L, GY - 36], [fx - 8 - L, GY + 12]], "#D7263D");
  }
  rr(60, 552, 440, 158, 8, "#FFF3B0"); sk([[60, 552], [500, 552], [500, 710], [60, 710], [60, 552]], 2.5, "#B99B2E", 77, 1); text(slip ? "too far out:" : "foot is pushed out by", 84, 602, 700, 34, INK); text(slip ? "it slides!" : `${Math.round(push(a0))} kg`, 84, 680, 800, 74, "#D7263D");
  if (t < P.rule[1] && t > P.rule[0]) { const q = clamp((t - P.rule[0]) * 3), H = LEN * Math.sin(a), w = LEN * Math.cos(a); for (let i = 0; i < 4 * q; i++) { sk([[WX + 30, GY - H * i / 4], [WX + 30, GY - H * (i + 1) / 4]], 5, "#1E8E5A", 40 + i, 1); sk([[WX + 16, GY - H * (i + 1) / 4], [WX + 44, GY - H * (i + 1) / 4]], 5, "#1E8E5A", 50 + i, 1); dot(WX + 82, GY - H * (i + .5) / 4, 30, "#FBFBF6"); text(String(i + 1), WX + 82, GY - H * (i + .5) / 4 + 16, 700, 46, "#1E8E5A", "center"); } sk([[fx, GY + 52], [WX, GY + 52]], 5, "#1E8E5A", 60, 1); text("1", (fx + WX) / 2, GY + 96, 700, 42, "#1E8E5A", "center"); }
}
const readout = (t) => t > P.slip ? "" : `${Math.round(ang(t))}°`;
