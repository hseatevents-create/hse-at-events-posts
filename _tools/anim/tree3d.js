// Two rotating 3D trees made of light points. Only two numbers are measured (NIST TN 2131): ignition at 0 s and 7,362 kW at 31 s. How the fire spreads in between is drawn, not measured.
const GY = 1325, HT = 690, RAD = 215, XS = [272, 742], N = 5200, glowSprite = (stops) => { const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d"), r = g.createRadialGradient(32, 32, 0, 32, 32, 32); stops.forEach(([p, k]) => r.addColorStop(p, k)); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return c; };
const FL = [glowSprite([[0, "rgba(255,236,170,.75)"], [.35, "rgba(255,170,40,.45)"], [1, "rgba(255,60,0,0)"]]), glowSprite([[0, "rgba(255,150,40,.55)"], [.5, "rgba(255,70,10,.25)"], [1, "rgba(200,20,0,0)"]])];
const LC = ["255,70,80", "255,200,70", "90,190,255", "255,120,220"], LS = LC.map((c) => glowSprite([[0, "rgba(255,255,255,1)"], [.16, `rgba(${c},.95)`], [.4, `rgba(${c},.28)`], [1, `rgba(${c},0)`]]));
const prof = (u) => (1 - u) * (.7 + .3 * (1 - (u * 8) % 1)) * RAD + 4;
const IU = .2, IA = 1.4;  // match: lower third, near side
const PT = []; for (let i = 0; i < N; i++) { const u = 1 - Math.sqrt(hash(i + 1)), a = hash(i + 9001) * 6.2832, r = prof(u) * Math.sqrt(.12 + .88 * hash(i + 20001)); PT.push({ u, a, r, k: hash(i + 30001), d: 0 }); }
const BU = []; for (let i = 0; i < 84; i++) { const u = .03 + .9 * i / 84; BU.push({ u, a: i * .62, r: prof(u) * .98 + 3, c: i % 4, d: 0 }); }
const spin = (t) => t * .42, A0 = IA - spin(P.ign);
[...PT, ...BU].forEach((p) => { const dx = p.r * Math.cos(p.a) - RAD * .75 * Math.cos(A0), dz = p.r * Math.sin(p.a) - RAD * .75 * Math.sin(A0), dy = (p.u - IU) * HT; p.d = Math.min(1, Math.hypot(dx, dz, dy > 0 ? dy * .62 : dy * 1.5) / 560 + .05 * hash(p.a * 99)); });
const pos = (cx, p, t) => { const a = p.a + spin(t), z = Math.sin(a), s = 1 + .1 * z * p.r / RAD; return [cx + p.r * Math.cos(a) * s, GY - 40 - p.u * HT + p.r * z * .2, z]; };
const front = (t) => { const q = clamp((t - P.ign) / (P.peak - P.ign)); return q ** 2.1 * 1.02; }, dying = (t) => clamp((t - P.peak - .9) / 2.6);
const spr = (s, x, y, r, a) => { ctx.globalAlpha = a; ctx.drawImage(s, x - r, y - r, 2 * r, 2 * r); };
function tree(cx, t, dry) {
  const f = dry ? front(t) : 0, dead = dry ? dying(t) : 0;
  rr(cx - 11, GY - 62, 22, 56, 3, "#4A2F1D"); if (dead > 0) ln([[cx, GY - 40], [cx, GY - 40 - HT * .94]], 7, "#5A3420", dead); if (!dry) { rr(cx - 62, GY - 26, 124, 34, 8, "#1C4F86"); rr(cx - 54, GY - 24, 108, 8, 4, "#79C6FF"); } else rr(cx - 62, GY - 26, 124, 34, 8, "#3A2C28");
  ctx.globalCompositeOperation = "lighter";
  for (const p of PT) { const [x, y, z] = pos(cx, p, t), q = f - p.d, near = .32 + .34 * (z + 1); let c, a = near, dyy = 0, s = 3.4 + 1.6 * p.k;
    if (q <= 0 || !dry) c = dry ? (p.k > .5 ? "#5C8F3E" : "#7C8A3A") : (p.k > .5 ? "#1FA45B" : "#2FC07A");
    else if (q < .3 && dead <= 0) { c = q < .08 ? "#FFF0B0" : q < .18 ? "#FFB03A" : "#FF5A1A"; dyy = -q * 90 * p.k; a = 1; s += 2; }
    else { c = "#FF4A12"; a = (.25 + .3 * Math.sin(t * 9 + p.a * 20)) * (1 - dead * .8) * (p.k > .45 ? 1 : 0); }
    if (a > .02) { ctx.globalAlpha = Math.min(1, a); ctx.fillStyle = c; ctx.fillRect(x, y + dyy, s, s); } }
  for (const b of BU) { if (dry && f > b.d) continue; const [x, y, z] = pos(cx, b, t), tw = .45 + .55 * Math.max(0, Math.sin(t * 3.4 + b.c * 1.6)); spr(LS[b.c], x, y, 20 + 5 * z, (z > -.2 ? 1 : .3) * tw); }
  const sy = GY - 48 - HT; if (!(dry && f > .8)) { spr(LS[1], cx, sy, 62 + 8 * Math.sin(t * 4), 1); for (let i = 0; i < 4; i++) { const a = i * .7854 + t * .3; ln([[cx - 30 * Math.cos(a), sy - 30 * Math.sin(a)], [cx + 30 * Math.cos(a), sy + 30 * Math.sin(a)]], 2.5, "#FFE9A0", .8); } }
  // flames ride on the burning points
  if (dry && f > 0 && dead < 1) for (let i = 0; i < 620; i++) { const p = PT[i * 8 % N], q = f - p.d; if (q < 0) continue; const [x, y] = pos(cx, p, t), life = (t * (1.3 + p.k) + p.k * 7) % 1, up = (60 + 270 * f * f) * life, w = (1 - life) * (1 - dead), r = (20 + 48 * f) * (.6 + .6 * p.k) * (1 - .5 * life); spr(FL[i % 3 ? 1 : 0], x + 16 * Math.sin(t * 8 + i), y - up, r, w * (.35 + .4 * f)); }
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over";
}
function match(cx, t, out) { const k = t < P.ign ? 0 : Math.min(1, (t - P.ign) * 5) * (1 - clamp((t - out) / .7)); const x = cx + 28, y = GY - 40 - IU * HT + 36; if (k > 0) { ctx.globalCompositeOperation = "lighter"; for (let i = 0; i < 10; i++) { const l = (t * 1.9 + i / 10) % 1; spr(FL[i % 2], x + 10 * Math.sin(t * 9 + i * 2), y - 88 * l * k, 34 * (1 - l * .6) * k + 1, (1 - l) * k); } ctx.globalCompositeOperation = "source-over"; } ctx.globalAlpha = 1; if (t > out && t < out + 3.4) for (let i = 0; i < 9; i++) { const l = clamp((t - out - i * .14) / 2.2); if (l > 0 && l < 1) dot(x + 22 * Math.sin(l * 5 + i), y - 40 - 210 * l, 9 + 24 * l, "#A9B4C8", .2 * (1 - l)); } }
function draw(t) {
  const f = front(t), dead = dying(t), heat = f * (1 - dead), sh = t > P.peak - .5 && t < P.peak + .7 ? 6 : 0;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 525, 1080, 930); ctx.clip(); ctx.translate(sh * Math.sin(t * 83), sh * Math.cos(t * 71)); const g = ctx.createLinearGradient(0, 525, 0, GY); g.addColorStop(0, BG); g.addColorStop(1, "#12214A"); ctx.fillStyle = g; ctx.fillRect(-10, 520, 1100, 940);
  if (heat > 0) { const h = ctx.createRadialGradient(XS[1], 1000, 20, XS[1], 1000, 880); h.addColorStop(0, `rgba(255,120,20,${.62 * heat})`); h.addColorStop(1, "rgba(120,20,0,0)"); ctx.fillStyle = h; ctx.fillRect(-10, 520, 1100, 940); }
  for (let i = 0; i < 90; i++) { const z = .4 + hash(i + 5), y = 525 + (hash(i) * 820 + t * 70 * z) % 820; dot((hash(i + 300) * 1100 + 26 * Math.sin(t * .7 + i)) % 1080, y, 2.6 * z, "#DCE8FF", .5); }
  ctx.fillStyle = "#0A1330"; ctx.fillRect(-10, GY, 1100, 150);
  tree(XS[0], t, false); match(XS[0], t, P.out); match(XS[1], t, P.ign + 2.5); tree(XS[1], t, true);
  if (heat > .5) { ctx.globalCompositeOperation = "lighter"; for (let i = 0; i < 90; i++) { const l = (t * (.35 + .4 * hash(i)) + hash(i + 40)) % 1; dot(XS[1] + (hash(i + 80) - .5) * 420 + 80 * Math.sin(t * 2 + i), 1250 - 760 * l, 2.5 + 3 * hash(i + 7), "#FFC46B", (1 - l) * heat); } ctx.globalCompositeOperation = "source-over"; }
  // floor reflection
  ctx.save(); ctx.globalAlpha = .2; ctx.translate(0, 2 * GY + 8); ctx.scale(1, -1); ctx.drawImage(ctx.canvas, 0, GY - 130, 1080, 130, 0, GY - 126, 1080, 130); ctx.restore();
  const q = clamp((t - P.ign) * 3), lab = (x, s, c) => { ctx.globalAlpha = q; rr(x - 165, 1368, 330, 66, 33, c); text(s, x, 1414, 800, 38, "#071024", "center"); ctx.globalAlpha = 1; }; if (q > 0) { lab(XS[0], "WATERED", "#5CF0A0"); lab(XS[1], "NO WATER", "#FFB84D"); }
  if (t > P.peak) { const k = clamp((t - P.peak) * 5), e = .75 + .25 * k; ctx.save(); ctx.translate(716, 1246); ctx.scale(e, e); ctx.globalAlpha = k; rr(-216, -62, 432, 122, 18, "#FF5A1A"); text("7,362 kW", 0, 27, 900, 76, "#fff", "center"); ctx.restore(); ctx.globalAlpha = 1; }
  ctx.restore();
}
const readout = (t) => t < P.ign ? "" : `${Math.round(clamp((t - P.ign) / (P.peak - P.ign)) * 31)} s`;
