// Full-screen film rendered in Blender (../film/<scene>.py): shows frame t * 30 and draws the hook, captions, numbers and effects on top.
// P: frames, n, hook [[text, colour], ...], hookEnd, hookY, look {size, cap, capY, w, box, boxFg, r, stroke, upper, hl}, caps [[t0, t1, text, colour?], ...], over [...]
let img = null;
const prep = async (t) => { const i = new Image(); i.src = `${P.frames}/${String(Math.min(P.n, Math.round(Math.min(t, END) * 30) + 1)).padStart(5, "0")}.jpg`; await i.decode(); img = i; };
const K = Object.assign({ size: 150, cap: 62, capY: 1400, stroke: 0 }, P.look), up = (s) => K.upper ? s.toUpperCase() : s;
const fit = (s, max, size, w = K.w ?? 800) => { ctx.font = FONT(w, size); return Math.min(size, size * max / ctx.measureText(s).width); };
const put = (s, x, y, size, col, align = "center", w = K.w ?? 800) => {
  ctx.save(); ctx.font = FONT(w, size); ctx.textAlign = align; ctx.lineJoin = "round"; ctx.shadowColor = "rgba(0,0,0,.65)"; ctx.shadowBlur = size * .22; ctx.shadowOffsetY = size * .04;
  if (K.stroke) { ctx.lineWidth = size * K.stroke; ctx.strokeStyle = "#000"; ctx.strokeText(s, x, y); ctx.shadowColor = "transparent"; }
  ctx.fillStyle = col; ctx.fillText(s, x, y); ctx.restore();
};
const wrap1 = (s, max, size) => { ctx.font = FONT(K.w ?? 800, size); const out = [""]; for (const w of s.split(" ")) { const q = (out.at(-1) + " " + w).trim(); if (out.at(-1) && ctx.measureText(q).width > max) out.push(w); else out[out.length - 1] = q; } return out; };
const wrap = (s, max, size) => { let b = wrap1(s, max, size), n = b.length; for (let m = max; m > max * .45; m -= 20) { const q = wrap1(s, m, size); if (q.length > n) break; b = q; } return b; };  // same number of lines, evenly filled
const show = (t, a, b, q = .12) => clamp((t - a) / q) * clamp((b - t) / q);
const scrim = (y0, y1, a) => { const g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, `rgba(0,0,0,${a})`); g.addColorStop(1, "rgba(0,0,0,0)"); ctx.fillStyle = g; ctx.fillRect(0, Math.min(y0, y1), 1080, Math.abs(y1 - y0)); };

const OVER = {
  // value v0 -> v1 over a..b, held until c
  count: (o, t) => { if (t < o.a || t > o.c) return; const v = lerp(o.v0, o.v1, clamp((t - o.a) / (o.b - o.a)) ** (o.pow ?? 1)); ctx.globalAlpha = show(t, o.a - .1, o.c, .1); put((o.pre ?? "") + v.toLocaleString("en-GB", { minimumFractionDigits: o.dec ?? 0, maximumFractionDigits: o.dec ?? 0 }) + (o.unit ?? ""), o.x, o.y, o.size ?? 120, o.col ?? FG, o.align); if (o.label) put(o.label, o.x, o.y + (o.size ?? 120) * .42, 40, FG, o.align); ctx.globalAlpha = 1; },
  tag: (o, t) => { const k = show(t, o.a, o.c, .15); if (k <= 0) return; ctx.globalAlpha = k; put(o.big, o.x, o.y, (o.size ?? 100) * (1 + .25 * (1 - clamp((t - o.a) / .15))), o.col ?? AMBER, o.align); if (o.label) put(o.label, o.x, o.y + 56, 42, FG, o.align); ctx.globalAlpha = 1; },
  flash: (o, t) => { const k = 1 - (t - o.a) / .22; if (k > 0 && k <= 1) { ctx.fillStyle = `rgba(255,255,255,${.75 * k})`; ctx.fillRect(0, 0, 1080, 1920); } },
  // sparkler sparks: straight fast streaks that fork, born at the burning point P.meta[frame][0]
  sparks: (o, t) => {
    const f = Math.min(P.meta.length - 1, Math.round(t * 30)), out = o.out;
    ctx.save(); ctx.globalCompositeOperation = "lighter"; ctx.lineCap = "round";
    const on = t < out ? 1 : Math.exp(-(t - out) * 9), [x, y] = P.meta[f][0];
    if (on > .02) { const r = (330 + 60 * hash(f)) * on, g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(255,248,225,${on})`); g.addColorStop(.08, `rgba(255,220,140,${.85 * on})`); g.addColorStop(.3, `rgba(255,150,40,${.26 * on})`); g.addColorStop(1, "rgba(255,90,0,0)"); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); }
    for (let b = f - 16; b <= f; b++) {
      if (b / 30 > out) break; const [bx, by] = P.meta[Math.max(0, b)][0];
      for (let i = 0; i < 46; i++) {
        const h = (k) => hash(b * 71.3 + i * 9.7 + k * 31.1), life = .1 + .4 * h(1) ** 2, a = (f - b) / 30 + h(2) / 30; if (a > life) continue;
        const ang = h(3) * 6.2832, v = 700 + 1500 * h(4), dr = 3.2, at = (q) => { const s = v * (1 - Math.exp(-dr * q)) / dr; return [bx + Math.cos(ang) * s, by + Math.sin(ang) * s + 900 * q * q]; };
        const p = a / life, [x1, y1] = at(a), [x0, y0] = at(Math.max(0, a - .034)); ctx.strokeStyle = `rgba(255,${Math.round(235 - 120 * p)},${Math.round(190 - 170 * p)},${1 - p * .7})`; ctx.lineWidth = 1.5 + 3 * h(5) * (1 - p); ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
        if (h(6) > .62 && p > .72) for (let j = 0; j < 6; j++) { const z = j * 1.047 + h(7) * 3, l = (p - .7) * 170 * (.5 + h(8 + j)); ctx.lineWidth = 2; ctx.strokeStyle = `rgba(255,225,150,${(1 - p) * 3})`; ctx.beginPath(); ctx.moveTo(x1 + Math.cos(z) * l * .4, y1 + Math.sin(z) * l * .4); ctx.lineTo(x1 + Math.cos(z) * l, y1 + Math.sin(z) * l); ctx.stroke(); }
      }
    }
    ctx.restore();
  },
  // drawn heat view of the burnt-out sparkler (an illustration, not a camera recording)
  heat: (o, t) => {
    const k = show(t, o.a, o.c, .25); if (k <= 0) return; const [, a, b] = P.meta[Math.min(P.meta.length - 1, Math.round(t * 30))];
    ctx.save(); ctx.globalAlpha = k; ctx.globalCompositeOperation = "color"; ctx.fillStyle = "#3a0ca8"; ctx.fillRect(0, 0, 1080, 1920); ctx.globalCompositeOperation = "screen"; ctx.fillStyle = "rgba(38,8,120,.55)"; ctx.fillRect(0, 0, 1080, 1920);
    ctx.globalCompositeOperation = "source-over"; ctx.lineCap = "round"; const fl = 1 + .03 * Math.sin(t * 9);
    for (const [w, c] of [[150, "rgba(120,10,160,.28)"], [104, "rgba(200,20,110,.38)"], [66, "rgba(250,70,30,.6)"], [38, "rgba(255,170,20,.9)"], [18, "#fff6c8"]]) { ctx.strokeStyle = c; ctx.lineWidth = w * fl; ctx.filter = `blur(${w / 7}px)`; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...b); ctx.stroke(); }
    ctx.restore();
  },
};
const readout = () => "";
function draw(t) {
  ctx.imageSmoothingQuality = "high"; const sh = (P.shake ?? []).reduce((s, [a, g]) => s + (t >= a ? g * Math.exp(-(t - a) * 9) : 0), 0), f = t * 30;
  ctx.drawImage(img, -sh * 2 + sh * Math.sin(f * 2.1), -sh * 2 + sh * Math.cos(f * 2.9), 1080 + sh * 4, 1920 + sh * 4);
  scrim(0, 760, t < P.hookEnd ? .62 : .4); scrim(1920, 1180, .6);
  for (const o of P.over ?? []) OVER[o.k](o, t);
  if (t < P.hookEnd) {
    ctx.globalAlpha = clamp((P.hookEnd - t) / .15); let y = P.hookY ?? 330;
    for (const [s, col] of P.hook) { const z = fit(up(s), 940, K.size * (col ? 1.3 : 1)); y += z * .93; if (col && K.hl) { ctx.font = FONT(K.w ?? 800, z); const w = ctx.measureText(up(s)).width + 60; y += 24; rr(540 - w / 2, y - z * .86, w, z * 1.14, 16, col); put(up(s), 540, y, z, FG); } else put(up(s), 540, y, z, col || FG); y += z * .1; }
    ctx.globalAlpha = 1;
  }
  for (const [a, b, s, col] of P.caps) {
    const k = show(t, a, b, .1); if (k <= 0) continue; const L = wrap(up(s), 860, K.cap), lh = K.cap * 1.2, y0 = K.capY - (L.length - 1) * lh;
    ctx.globalAlpha = k;
    if (K.box) { ctx.font = FONT(K.w ?? 800, K.cap); const w = Math.max(...L.map((q) => ctx.measureText(q).width)) + 64; ctx.fillStyle = K.box; ctx.beginPath(); ctx.roundRect(540 - w / 2, y0 - K.cap * 1.08, w, L.length * lh + K.cap * .3, K.r ?? 0); ctx.fill(); L.forEach((q, i) => { ctx.fillStyle = col ?? K.boxFg; ctx.textAlign = "center"; ctx.fillText(q, 540, y0 + i * lh); }); }
    else L.forEach((q, i) => put(q, 540, y0 + i * lh, K.cap, col ?? FG));
    ctx.globalAlpha = 1; ctx.textAlign = "left";
  }
}
