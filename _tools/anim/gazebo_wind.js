// Side view, wind from the left. 1 m = S px. The gazebo is a rigid body that tips over its downwind legs, then rolls.
const S = 132, GY = 1190, X0 = 410;
const wind = (t) => curve(P.wind, t), pushKg = (v) => .613 * v * v * P.wall / 9.81;
const HULL = [[0, 0], [3, 0], [3, 2.1], [1.5, 3.05], [0, 2.1]], COM = [1.5, 1.6];
const rot = ([x, y], a) => [x * Math.cos(a) + y * Math.sin(a), -x * Math.sin(a) + y * Math.cos(a)];  // clockwise, y up
const DT = 1 / 240, PATH = [], LAND = [];
{
  let a = 0, w = 0, piv = 1, px = 3, tips = false;
  for (let k = 0; k <= END / DT; k++) {
    const t = k * DT, [cx, cy] = rot([COM[0] - HULL[piv][0], COM[1] - HULL[piv][1]], a), rel = Math.max(0, wind(t) - w * cy);
    const torque = pushKg(rel) * 9.81 * (tips ? cy / 1.6 : 1) - P.mass * 9.81 * -cx;  // wind over, weight back (cx < 0 while upright)
    if (torque > 0 || tips) {
      tips = true; w += torque / (P.mass * (1.7 + cx * cx + cy * cy)) * DT; w = Math.max(0, w); a += w * DT;
      const n = (piv + 1) % HULL.length, q = rot([HULL[n][0] - HULL[piv][0], HULL[n][1] - HULL[piv][1]], a);
      if (q[1] <= 0 && a > .05) { px += q[0]; piv = n; w *= .8; LAND.push([t, px]); }  // next corner hits the ground
    }
    if (k % 4 === 0) PATH.push([a, piv, px]);
  }
}
const pose = (t) => PATH[Math.min(PATH.length - 1, Math.round(t * 60))];
const blown = (() => { const c = [0]; for (let k = 1; k <= END * 60 + 60; k++) c.push(c[k - 1] + wind(k / 60) / 60); return (t) => c[Math.min(c.length - 1, Math.round(t * 60))]; })();  // metres of air passed

function draw(t) {
  const v = wind(t), f = v / 20, kg = pushKg(v), d = blown(t);
  const near = LAND.filter(([u]) => t >= u && t < u + .35).at(-1), sh = near ? (1 - (t - near[0]) / .35) * 9 : 0;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 530, 1080, 750); ctx.clip(); ctx.translate(Math.sin(t * 90) * sh, Math.cos(t * 77) * sh);
  // sky, clouds, far tents
  const g = ctx.createLinearGradient(0, 530, 0, GY); g.addColorStop(0, `rgb(${30 - 12 * f},${62 - 28 * f},${96 - 42 * f})`); g.addColorStop(1, `rgb(${92 - 40 * f},${128 - 58 * f},${156 - 68 * f})`);
  ctx.fillStyle = g; ctx.fillRect(-20, 520, 1120, 700);
  for (let i = 0; i < 7; i++) {
    const x = ((hash(i) * 1600 + d * (9 + 5 * hash(i + 9))) % 1600) - 260, y = 575 + 170 * hash(i + 3), r = 34 + 30 * hash(i + 5);
    ctx.fillStyle = `rgba(${215 - 90 * f},${225 - 90 * f},${235 - 85 * f},.3)`;
    ctx.beginPath(); for (const [a, b, c] of [[0, 0, 1], [r * 1.1, 8, .8], [-r * 1.1, 10, .75], [r * 2, 14, .5], [-r * 2, 16, .5]]) { ctx.moveTo(x + a, y + b); ctx.arc(x + a, y + b, r * c, 0, 6.2832); } ctx.fill();
  }
  ctx.fillStyle = "rgba(14,27,44,.55)"; ctx.beginPath(); ctx.moveTo(-20, GY);
  for (let x = -20; x <= 1100; x += 20) ctx.lineTo(x, GY - 46 - 22 * Math.sin(x / 130) - 12 * Math.sin(x / 47)); ctx.lineTo(1100, GY); ctx.fill();
  for (const [x, w] of [[800, 120], [935, 90]]) { ctx.fillStyle = "rgba(232,238,245,.35)"; ctx.fillRect(x, GY - 48, w, 48); ctx.beginPath(); ctx.moveTo(x - 8, GY - 48); ctx.lineTo(x + w / 2, GY - 92); ctx.lineTo(x + w + 8, GY - 48); ctx.fill(); }
  ctx.fillStyle = "#1F4A35"; ctx.fillRect(-20, GY, 1120, 120);
  ctx.strokeStyle = "#3C8A5C"; ctx.lineWidth = 3;
  for (let i = 0; i < 150; i++) {
    const x = i * 7.4 + 4 * hash(i), y = GY + 2 + 78 * hash(i + 50), h = 12 + 12 * hash(i + 90), b = h * (f * 1.25 + .18 * f * Math.sin(t * 14 + x / 40));
    ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + b * .3, y - h * .8, x + b, y - h * (1 - .45 * f)); ctx.stroke();
  }
  pole(70, t, v); person(168, t, f);
  streaks(d, v, 0);
  gazebo(t, v);
  streaks(d, v, 1);
  for (const [u, x] of LAND) if (t >= u && t < u + .8) for (let i = 0; i < 16; i++) {  // dust where it lands
    const q = (t - u) / .8, r = 60 * hash(i + u) + 130 * q; ctx.fillStyle = `rgba(190,170,130,${.45 * (1 - q)})`;
    ctx.beginPath(); ctx.arc(X0 + x * S + (hash(i * 3) * 2 - .7) * r + 120 * q, GY - hash(i * 7) * 80 * q, 10 + 26 * q, 0, 7); ctx.fill();
  }
  ctx.restore();
  gauge(kg);
}
function streaks(d, v, layer) {
  const n = Math.round(6 + v * 1.7);
  for (let i = layer; i < n; i += 2) {
    const L = 18 + v * 9 * (.6 + hash(i + 7)), x = ((hash(i + 20) * 1500 + d * S * (.85 + .3 * hash(i + 60))) % (1300 + L)) - L, y = 590 + 560 * hash(i + 40) + 9 * Math.sin(x / 90 + i);
    const g = ctx.createLinearGradient(x, 0, x + L, 0); g.addColorStop(0, "rgba(255,255,255,0)"); g.addColorStop(1, `rgba(255,255,255,${.12 + .02 * v})`);
    ctx.strokeStyle = g; ctx.lineWidth = 3; ctx.lineCap = "round"; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + L, y); ctx.stroke();
  }
  if (layer) for (let i = 0; i < Math.max(0, v - 5) * 1.6; i++) {  // leaves and paper
    const x = ((hash(i + 200) * 1500 + d * S * (.5 + .25 * hash(i + 210))) % 1300) - 60, y = GY - 20 - Math.abs(Math.sin(x / 150 + i * 2)) * (60 + 360 * hash(i + 220));
    ctx.save(); ctx.translate(x, y); ctx.rotate(x / 40 + i); ctx.fillStyle = i % 3 ? "#C98B3A" : "#F4F7FA"; const s = i % 3 ? 9 : 15; ctx.fillRect(-s, -s * .6 * Math.cos(x / 30), s * 2, s * 1.2 * Math.cos(x / 30)); ctx.restore();
  }
}
function pole(x, t, v) {  // flag and a cup anemometer
  const top = GY - 4.35 * S, f = v / 20;
  ctx.strokeStyle = "#D5DEE8"; ctx.lineWidth = 8; ctx.lineCap = "round"; ctx.beginPath(); ctx.moveTo(x, GY); ctx.lineTo(x, top); ctx.stroke();
  const spin = blown(t) * 3.2; ctx.lineWidth = 4;
  for (let i = 0; i < 3; i++) { const c = Math.cos(spin + i * 2.094), s = Math.sin(spin + i * 2.094); ctx.beginPath(); ctx.moveTo(x, top - 6); ctx.lineTo(x + c * 34, top - 6 + s * 5); ctx.stroke(); ctx.fillStyle = s > 0 ? AMBER : "#B87C12"; ctx.beginPath(); ctx.arc(x + c * 34, top - 6 + s * 5, 10, 0, 7); ctx.fill(); }
  const n = 14, L = 150, droop = 1.25 * Math.exp(-v / 4.5), up = [], dn = [];
  for (let i = 0; i <= n; i++) {
    const u = i / n, wv = Math.sin(u * 7 - blown(t) * 2.6) * 13 * u * Math.min(1, .25 + f * 1.5), fx = x + L * u * Math.cos(droop), fy = top + 30 + L * u * Math.sin(droop) + wv;
    up.push([fx, fy]); dn.push([fx - 6 * Math.sin(droop) * u, fy + 82 - 14 * u]);
  }
  ctx.fillStyle = AMBER; ctx.beginPath(); up.concat(dn.reverse()).forEach(([a, b], i) => i ? ctx.lineTo(a, b) : ctx.moveTo(a, b)); ctx.fill();
}
function person(x, t, f) {  // 1.75 m steward, leaning into the wind
  ctx.save(); ctx.translate(x, GY); ctx.rotate(-.24 * f * f - .03 * f * Math.sin(t * 9)); const s = S * 1.75 / 100;
  ctx.lineCap = "round"; ctx.strokeStyle = "#22303F"; ctx.lineWidth = 13 * s; ctx.beginPath(); ctx.moveTo(-7 * s, -4 * s); ctx.lineTo(-4 * s, -46 * s); ctx.moveTo(9 * s, -4 * s); ctx.lineTo(4 * s, -46 * s); ctx.stroke();
  ctx.fillStyle = "#D7F205"; ctx.beginPath(); ctx.roundRect(-12 * s, -84 * s, 24 * s, 42 * s, 8 * s); ctx.fill();
  ctx.fillStyle = "#E8EEF5"; ctx.fillRect(-12 * s, -64 * s, 24 * s, 5 * s);
  ctx.strokeStyle = "#A9BF05"; ctx.lineJoin = "round"; ctx.lineWidth = 7 * s; ctx.beginPath(); ctx.moveTo(1 * s, -77 * s); ctx.lineTo(9 * s, -62 * s); ctx.lineTo(17 * s, (-64 - 24 * f) * s); ctx.stroke();
  ctx.fillStyle = "#C68642"; ctx.beginPath(); ctx.arc(1 * s, -92 * s, 8.5 * s, 0, 7); ctx.fill();
  ctx.fillStyle = AMBER; ctx.beginPath(); ctx.arc(1 * s, -94 * s, 9.5 * s, Math.PI, 0); ctx.fill(); ctx.fillRect(-9 * s, -95 * s, 23 * s, 3 * s);
  ctx.restore();
}
function gazebo(t, v) {
  const [a, piv, px] = pose(t), f = v / 20, q = Math.min(1, pushKg(v) / P.hold), rattle = a ? 0 : .012 * q * q * Math.sin(t * 34) * (v > 4 ? 1 : 0);
  ctx.save(); ctx.translate(X0 + px * S, GY); ctx.rotate(a + (a ? 0 : Math.max(0, rattle))); ctx.translate(-HULL[piv][0] * S, HULL[piv][1] * S);
  const p = (x, y) => [x * S, -y * S], line = (pts, w, c) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineCap = "round"; ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(...p(x, y)) : ctx.moveTo(...p(x, y))); ctx.stroke(); };
  for (const x of [.45, 2.55]) line([[x, .12], [x, 2.05]], 7, "#7C8B9B");  // back legs
  line([[.02, 1.95], [1.5, 1.55], [2.98, 1.95]], 5, "#7C8B9B"); line([[.02, 1.55], [1.5, 1.95], [2.98, 1.55]], 5, "#7C8B9B");
  // windward wall, blown inwards
  const belly = Math.min(.75, .06 + f * f * 2) + .03 * Math.sin(t * 17) * Math.min(1, f * 2);
  ctx.fillStyle = "rgba(244,247,250,.93)"; ctx.beginPath(); ctx.moveTo(...p(0, 2.05)); ctx.quadraticCurveTo(...p(belly * 2, 1.05), ...p(0, .05)); ctx.lineTo(...p(.42, .16)); ctx.quadraticCurveTo(...p(.42 + belly * 2, 1.1), ...p(.42, 2.05)); ctx.fill();
  ctx.strokeStyle = "rgba(14,27,44,.25)"; ctx.lineWidth = 3; ctx.stroke();
  for (const x of [0, 3]) { line([[x, 0], [x, 2.1]], 11, "#D5DEE8"); line([[x - .1, 0], [x + .1, 0]], 10, "#D5DEE8"); }
  // striped roof with a fluttering valance
  const lift = a ? 0 : .07 * f * Math.sin(t * 21), peak = [1.5, 3.05 + lift];
  for (let i = 0; i < 6; i++) { ctx.fillStyle = i % 2 ? "#F4F7FA" : AMBER; ctx.beginPath(); ctx.moveTo(...p(...peak)); ctx.lineTo(...p(-.08 + i * .5267, 2.1)); ctx.lineTo(...p(-.08 + (i + 1) * .5267, 2.1)); ctx.fill();
    const x = -.08 + i * .5267, w = .16 * f * Math.sin(t * 24 + i * 1.7) + .3 * Math.min(1, f * 1.3) * .5; ctx.beginPath(); ctx.moveTo(...p(x, 2.11)); ctx.lineTo(...p(x + .5267, 2.11)); ctx.quadraticCurveTo(...p(x + .5267 + w, 1.95), ...p(x + .26 + w, 1.84 + .5 * w)); ctx.quadraticCurveTo(...p(x + w * .6, 1.93), ...p(x, 2.11)); ctx.fill(); }
  ctx.restore();
  if (a < .5) for (let i = 0; i < 4; i++) {  // push arrows on the wall
    const L = 16 + 95 * q, y = GY - (.4 + i * .45) * S, x = X0 - 16 + 7 * Math.sin(t * 9 + i); ctx.strokeStyle = ctx.fillStyle = q >= 1 ? RED : AMBER; ctx.lineWidth = 9; ctx.lineCap = "butt";
    ctx.beginPath(); ctx.moveTo(x - L, y); ctx.lineTo(x - 14, y); ctx.stroke(); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 20, y - 14); ctx.lineTo(x - 20, y + 14); ctx.fill();
  }
}
function gauge(kg) {
  const x = 80, w = 850, y = 1352, h = 44, k = w / 160, over = kg > P.hold;
  text("WIND PUSH ON THE WALL", x, 1330, 900, 28, over ? RED : AMBER); text(`${Math.round(kg)} kg`, x + w, 1334, 900, 46, "#fff", "right");
  ctx.fillStyle = "rgba(255,255,255,.1)"; ctx.fillRect(x, y, w, h); ctx.fillStyle = over ? RED : AMBER; ctx.fillRect(x, y, kg * k, h);
  const m = x + P.hold * k; ctx.fillStyle = "#fff"; ctx.fillRect(m - 3, y - 10, 6, h + 20); text("tips over here", m + 14, y + h + 34, 700, 26, "#fff");
}
const readout = (t) => `${wind(t).toFixed(0)} m/s`;
