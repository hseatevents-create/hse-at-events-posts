// Blueprint. A spanner falls 20 m past a tower (P.slow times slower than life), then the same slip with a lanyard. 1 m = S px, camera follows.
const S = 92, INK = "#EAF4FF", FALL = P.fallT * P.slow, IMPACT = P.slip + FALL, BACK = IMPACT + 1.7;
const line = (pts, w = 3, c = INK, a = 1) => { ctx.globalAlpha = a; ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineJoin = ctx.lineCap = "round"; ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.stroke(); ctx.globalAlpha = 1; };
const height = (t) => { const u = Math.max(0, t - P.slip) / P.slow; return Math.max(0, P.h - 4.905 * u * u); };
const second = (t) => t >= BACK, speed = (t) => t < P.slip || second(t) ? 0 : Math.min(P.v, 9.81 * (t - P.slip) / P.slow) * (t > IMPACT + .05 ? 0 : 1);
function spanner(x, y, a, k = 1, alpha = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.scale(k, k); ctx.globalAlpha = alpha; ctx.fillStyle = "#0E3A78"; ctx.strokeStyle = AMBER; ctx.lineWidth = 6; ctx.lineJoin = "round";
  ctx.beginPath(); ctx.moveTo(-12, -52); ctx.lineTo(-11, 46); ctx.arc(0, 58, 20, -2.1, -1.05, true); ctx.lineTo(12, -52); ctx.lineTo(26, -68); ctx.lineTo(24, -92); ctx.lineTo(10, -98); ctx.lineTo(10, -76); ctx.lineTo(-10, -76); ctx.lineTo(-10, -98); ctx.lineTo(-24, -92); ctx.lineTo(-26, -68); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.arc(0, 60, 8, 0, 7); ctx.stroke(); ctx.restore(); ctx.globalAlpha = 1;
}
function draw(t) {
  const h = second(t) ? P.h : height(t), cam = Math.max(4.4, Math.min(P.h - .6, h - (second(t) || t < P.slip ? .6 : 1.2))), Y = (m) => 1000 - (m - cam) * S;
  const sh = t > IMPACT && t < IMPACT + .5 ? (1 - (t - IMPACT) / .5) * 16 : 0;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 530, 1080, 920); ctx.clip(); ctx.translate(Math.sin(t * 97) * sh, Math.cos(t * 83) * sh);
  const off = (cam * S) % 46; ctx.strokeStyle = "rgba(255,255,255,.07)"; ctx.lineWidth = 1.5; ctx.beginPath(); for (let x = 0; x < 1081; x += 46) { ctx.moveTo(x, 510); ctx.lineTo(x, 1480); } for (let y = 480 + off; y < 1480; y += 46) { ctx.moveTo(-20, y); ctx.lineTo(1100, y); } ctx.stroke();
  // truss tower and working platform
  for (let m = Math.floor(cam - 6); m < Math.min(P.h, cam + 7); m++) if (m >= 0) { line([[150, Y(m)], [290, Y(m + 1)]], 2.5, INK, .55); line([[290, Y(m)], [150, Y(m + 1)]], 2.5, INK, .55); line([[150, Y(m)], [290, Y(m)]], 2.5, INK, .7); }
  for (const x of [150, 290]) line([[x, Y(Math.max(0, cam - 6))], [x, Y(Math.min(P.h, cam + 7))]], 6);
  line([[110, Y(P.h)], [560, Y(P.h)]], 10); line([[290, Y(P.h - 1.4)], [540, Y(P.h)]], 4); for (const x of [120, 330]) line([[x, Y(P.h)], [x, Y(P.h + 1.1)]], 5); line([[120, Y(P.h + 1.1)], [330, Y(P.h + 1.1)]], 5); line([[120, Y(P.h + .55)], [330, Y(P.h + .55)]], 3);
  rigger(400, Y(P.h), t);
  // height ruler
  for (let m = Math.max(0, Math.floor(cam - 6)); m <= P.h; m++) { const y = Y(m), big = m % 5 === 0; line([[960 - (big ? 40 : 18), y], [960, y]], big ? 5 : 2.5); if (big) text(`${m} m`, 905, y + (m ? 12 : -14), 800, 34, INK, "right"); } line([[960, Y(0)], [960, Y(P.h)]], 3);
  // ground, exclusion line and chair
  if (cam < 11) {
    line([[-20, Y(0)], [1100, Y(0)]], 7); for (let x = -20; x < 1100; x += 34) line([[x, Y(0) + 30], [x + 26, Y(0)]], 2, INK, .5);
    const c = 560, g = Y(0), hit = t > IMPACT, k = hit ? Math.min(1, (t - IMPACT) * 7) : 0;
    ctx.save(); ctx.translate(c, g); line([[-48, 0], [30, -100 + 62 * k]], 8); line([[48, 0], [-30, -100 + 62 * k]], 8); line([[-56, -96 + 64 * k], [50, -96 + 42 * k]], 13); line([[-50 - 26 * k, -98 + 56 * k], [-66 - 60 * k, -200 + 130 * k]], 9); ctx.restore();
    if (hit) { const q = Math.min(1, (t - IMPACT) / .9); for (let i = 0; i < 18; i++) { const a = -Math.PI * (i + .5) / 18, r0 = 40 + 190 * q ** .5, r = r0 + 60 * (1 - q); line([[c + r0 * Math.cos(a), g - 50 + r0 * Math.sin(a)], [c + r * Math.cos(a), g - 50 + r * Math.sin(a)]], 6, AMBER, 1 - q); } text("IMPACT", c, g - 300, 900, 64, AMBER, "center"); text(`${Math.round(P.v * 3.6)} km/h`, c, g - 236, 900, 54, INK, "center"); }
  }
  const x0 = 545;
  if (second(t)) {  // tethered: drops 0.9 m, the lanyard stops it, it swings
    const u = Math.max(0, t - BACK - 1), d = Math.min(1.15, 4.905 * (u / 1.6) ** 2 + .12), caught = d >= 1.15, a = caught ? .5 * Math.exp(-(u - .7) * .7) * Math.cos((u - .7) * 5) : 0, ax = 452, ay = Y(P.h + .75), L = d * S + 40, sx = u ? ax + 60 * (1 - Math.min(1, u)) + L * Math.sin(a) + 30 : x0, sy = u ? ay + 40 + L * Math.cos(a) : Y(P.h) - 26;
    ctx.strokeStyle = "#3DDC84"; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(ax, ay); ctx.quadraticCurveTo((ax + sx) / 2 - (caught ? 0 : 30), (ay + sy) / 2 + (caught ? 0 : 60), sx, sy); ctx.stroke(); spanner(sx, sy + (u ? 60 : 0), u ? a + Math.PI : 1.5, .9);
    if (caught) text("CAUGHT", 700, Y(P.h) + 130, 900, 60, "#3DDC84");
  } else if (t < IMPACT) {
    const fall = t > P.slip; for (let i = 5; i > 0 && fall; i--) { const q = t - i * .13; if (q > P.slip) spanner(x0 + 15 * Math.min(1, (q - P.slip) / 1.5), Y(height(q)) - 60, 1.5 + (q - P.slip) * 2.4, .9, .1); }
    spanner(x0 + (fall ? 15 * Math.min(1, (t - P.slip) / 1.5) : 0), Y(h) - 26 - (fall ? 34 * Math.min(1, (t - P.slip) * 2) : 0), 1.5 + (fall ? (t - P.slip) * 2.4 : .1 * Math.sin(t * 9) * (t > P.slip - 1 ? 1 : 0)), .9);
    if (fall) { const y = Math.min(1380, Math.max(640, Y(h))); text(`${Math.round(speed(t) * 3.6)} km/h`, 668, y - 60, 900, 52, AMBER); text(`${(P.h - h).toFixed(0)} m fallen`, 668, y - 22, 700, 30, INK); }
  } else spanner(650, Y(0) - 26, 1.6, .9);
  ctx.restore();
}
function rigger(x, y, t) {
  const p = (a, b) => [x + a, y - b]; line([p(-14, 0), p(-8, 74), p(0, 82)], 13); line([p(20, 0), p(12, 74), p(0, 82)], 13); line([p(0, 82), p(2, 140)], 26); const r = second(t) ? 0 : Math.min(1, Math.max(0, (t - P.slip) * 2)); line([p(4, 134), p(34, 112 - 20 * r), p(66 + 10 * r, 96 - 40 * r)], 9); line([p(-2, 134), p(-24, 100), p(-10, 76)], 9);
  ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(x + 6, y - 166, 15, 0, 7); ctx.fill(); ctx.fillStyle = AMBER; ctx.beginPath(); ctx.arc(x + 6, y - 170, 18, Math.PI, 0); ctx.fill(); ctx.fillRect(x - 14, y - 172, 46, 6);
}
const readout = (t) => second(t) ? "" : `${Math.min(P.fallT, Math.max(0, t - P.slip) / P.slow).toFixed(1)} s`;
