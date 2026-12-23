// Mid-century chart. Same 15 kg case, held further and further from the body. Limit = 23 kg x 25 / distance (NIOSH, every other factor at its best).
const HX = 250, S = 8.6, GY = 1200, dist = (t) => curve(P.dist, t), lim = (d) => 23 * Math.min(1, 25 / d);
function draw(t) {
  const d = dist(t), L = lim(d), bad = L < P.kg, x = HX + d * S, hy = 905, sag = bad ? 5 * Math.sin(t * 34) : 0;
  ctx.fillStyle = "#EFE3C8"; ctx.fillRect(0, 530, 1080, 940); ctx.fillStyle = "#E2A72E"; ctx.beginPath(); ctx.arc(HX + 20, 900, 260, 0, 7); ctx.fill(); pg([[640, 530], [1080, 530], [1080, 1010]], "#1F6F78"); pg([[0, GY], [1080, GY], [1080, GY + 24], [0, GY + 24]], "#2B2A33");
  for (let c = 0; c <= 60; c += 5) { const q = HX + c * S; ln([[q, GY + 24], [q, GY + (c % 25 ? 40 : 56)]], 4, "#2B2A33"); }
  ln([[HX, GY - 6], [HX, 640]], 3, "#2B2A33", .35);
  // figure: leans back a little as the case goes out
  const ink = "#2B2A33", back = -(d - 25) * .8, sh = [HX - 8 + back, 798]; ln([[HX - 40, GY - 12], [HX - 30, 1080], [HX - 18, 972]], 46, ink); ln([[HX + 34, GY - 12], [HX + 26, 1080], [HX - 6, 972]], 46, ink); ln([[HX - 46, GY - 10], [HX - 6, GY - 10]], 22, ink); ln([[HX + 28, GY - 10], [HX + 72, GY - 10]], 22, ink); pg([[HX - 46, 978], [HX + 28, 978], [sh[0] + 52, 780], [sh[0] - 48, 780]], "#C7402D"); dot(sh[0] + 8, 706, 44, ink); if (d > 34) { ctx.strokeStyle = "#C7402D"; ctx.lineWidth = 7; for (let i = 0; i < 3; i++) { ctx.globalAlpha = clamp((d - 34) / 14) * (.5 + .5 * Math.sin(t * 12 - i)); ctx.beginPath(); ctx.arc(HX - 66 + back * .3, 960, 16 + i * 17, 2, 4.3); ctx.stroke(); } ctx.globalAlpha = 1; }
  const elbow = [(sh[0] + x) / 2 - 6, lerp(930, 872, (d - 25) / 35)]; ln([sh, elbow, [x - 4, hy + sag]], 28, ink);
  // case
  rr(x - 26, hy - 62 + sag, 172, 136, 10, bad ? "#C7402D" : "#1F6F78"); ctx.strokeStyle = "#EFE3C8"; ctx.lineWidth = 5; ctx.strokeRect(x - 12, hy - 48 + sag, 144, 108); text("15 kg", x + 60, hy + 22 + sag, 800, 46, "#EFE3C8", "center");
  ln([[HX, 1130], [x, 1130]], 6, "#1F6F78"); ln([[HX, 1112], [HX, 1148]], 6, "#1F6F78"); ln([[x, 1112], [x, 1148]], 6, "#1F6F78"); rr((HX + x) / 2 - 78, 1096, 156, 62, 10, "#EFE3C8"); text(`${Math.round(d)} cm`, (HX + x) / 2, 1142, 800, 44, "#1F6F78", "center");
  // limit bar
  const bx = 90, bw = 820, by = 1366; text("RECOMMENDED LIMIT", bx, by - 22, 800, 30, ink); text(`${L.toFixed(L % 1 < .05 || L % 1 > .95 ? 0 : 1)} kg`, bx + bw, by - 18, 900, 60, bad ? "#C7402D" : "#1F6F78", "right"); rr(bx, by, bw, 40, 8, "#D6C6A2"); rr(bx, by, bw * L / 23, 40, 8, bad ? "#C7402D" : "#1F6F78"); ln([[bx + bw * P.kg / 23, by - 10], [bx + bw * P.kg / 23, by + 50]], 7, ink); text("this case", bx + bw * P.kg / 23, by + 82, 700, 28, ink, "center");
}
const readout = () => "";
