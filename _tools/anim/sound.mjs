// Soundtrack generator for the animated Reels: every video names its own music bed and its own timed effects. All synthesised, nothing to license.
// Usage: node sound.mjs cfg.json out.wav      cfg: {total, end, bed, fx: [[time, name, ...args]], wind: [[t, m/s], ...]}
import { readFileSync, writeFileSync } from "node:fs";
const cfg = JSON.parse(readFileSync(process.argv[2])), SR = 44100, N = Math.ceil(cfg.total * SR), L = new Float32Array(N), R = new Float32Array(N), T = cfg.total, END = cfg.end;
let sd = 7; const rnd = () => ((sd = (Math.imul(sd, 1664525) + 1013904223) >>> 0) / 2147483648 - 1);
const TAU = 2 * Math.PI, hz = (n) => 440 * 2 ** ((n - 69) / 12), sin = Math.sin, exp = Math.exp;
function add(t0, len, fn, g = 1, pan = 0) {
  const s0 = Math.round(t0 * SR), a = Math.max(0, -s0), b = Math.min(Math.round(len * SR), N - s0), l = g * Math.min(1, 1 - pan), r = g * Math.min(1, 1 + pan);
  for (let k = a; k < b; k++) { const v = fn(k / SR); L[s0 + k] += v * l; R[s0 + k] += v * r; }
}
const lp = (c) => { let y = 0; return (x, k = c) => (y += k * (x - y)); };  // one-pole low-pass, c = 0..1
const V = {
  kick: (t, g = 1) => add(t, .35, (x) => sin(TAU * (46 * x + .12 * (1 - exp(-x * 32)))) * exp(-x * 9), .6 * g),
  snare: (t, g = 1) => add(t, .2, (x) => (rnd() * .7 + sin(TAU * 190 * x) * .5) * exp(-x * 20), .28 * g, .1),
  clap: (t, g = 1) => add(t, .22, (x) => rnd() * (x < .03 ? Math.abs(sin(x * 300)) : exp(-(x - .03) * 24)), .25 * g, -.1),
  hat: (t, g = 1, d = 60) => { let p = 0; add(t, .12, (x) => { const n = rnd(), v = n - p; p = n; return v * exp(-x * d); }, .08 * g, .3); },
  tom: (t, n, g = 1) => add(t, .5, (x) => sin(TAU * hz(n) * (x + .012 * (1 - exp(-x * 25)))) * exp(-x * 7), .5 * g, (n % 5) / 8 - .25),
  pluck: (t, n, g = 1, d = 7) => add(t, .8, (x) => { let v = 0; for (let h = 1; h < 7; h++) v += sin(TAU * hz(n) * h * x) / h * exp(-x * d * (.6 + h * .5)); return v; }, .16 * g, (n % 7) / 10 - .3),
  marimba: (t, n, g = 1) => add(t, .7, (x) => sin(TAU * hz(n) * x) * exp(-x * 7) + .35 * sin(TAU * hz(n) * 3.93 * x) * exp(-x * 26), .26 * g, (n % 7) / 9 - .3),
  bass: (t, n, d, g = 1) => { const f = lp(.09); add(t, d, (x) => f(2 * ((x * hz(n)) % 1) - 1) * Math.min(1, x * 200) * Math.min(1, (d - x) * 60), .34 * g); },
  pad: (t, notes, d, g = 1, c = .03) => notes.forEach((n, i) => { const f = lp(c); add(t, d, (x) => f(((x * hz(n)) % 1) + ((x * hz(n) * 1.006) % 1) - 1) * Math.min(1, x / .8) * Math.min(1, (d - x) / .8), .2 * g, (i % 2 ? .35 : -.35)); }),
  bell: (t, n, g = 1) => add(t, 2, (x) => sin(TAU * hz(n) * x + 2.2 * exp(-x * 5) * sin(TAU * hz(n) * 2.76 * x)) * exp(-x * 2.6), .14 * g),
  sq: (t, n, d = .12, g = 1, duty = .5) => add(t, d, (x) => ((x * hz(n)) % 1 < duty ? 1 : -1) * Math.min(1, (d - x) * 90), .09 * g, (n % 7) / 12 - .25),
  organ: (t, n, d = .3, g = 1) => add(t, d, (x) => (sin(TAU * hz(n) * x) + .5 * sin(TAU * hz(n) * 2 * x) + .3 * sin(TAU * hz(n) * 3 * x)) * Math.min(1, x * 80) * Math.min(1, (d - x) * 30), .1 * g, (n % 7) / 10 - .3),
  brass: (t, n, d = .25, g = 1) => { const f = lp(.2); add(t, d, (x) => f(2 * ((x * hz(n)) % 1) - 1, .05 + .3 * Math.min(1, x * 14) * (1 - x / d)) * Math.min(1, x * 90) * Math.min(1, (d - x) * 40), .3 * g, (n % 5) / 8 - .25); },
  taiko: (t, g = 1, h = 62) => add(t, .9, (x) => sin(TAU * (h * x + .5 * (1 - exp(-x * 18)))) * exp(-x * 5) + rnd() * exp(-x * 90) * .4, .6 * g),
  shaker: (t, g = 1) => add(t, .07, (x) => rnd() * sin(Math.PI * x / .07) ** 2, .1 * g, .35),
  ride: (t, g = 1) => { let p = 0; add(t, .5, (x) => { const n = rnd(), v = n - p; p = n; return (v * .5 + sin(TAU * 5230 * x) * .12 + sin(TAU * 7411 * x) * .1) * exp(-x * 9); }, .07 * g, .3); },
  felt: (t, n, g = 1) => { const f0 = hz(n), dk = .55 * 2 ** ((n - 45) / 20), H = Math.min(12, Math.floor(6000 / f0)), br = .55 - .12 * Math.min(1.5, g), k = lp(.06);  // soft piano note, rings out by itself
    for (const [q, pan] of [[1, -.25], [1.0007, .25]]) add(t, 5, (x) => { let v = 0; for (let h = 1; h <= H; h++) v += sin(TAU * f0 * q * h * Math.sqrt(1 + .00035 * h * h) * x) * exp(-br * (h - 1)) * (.7 * exp(-x * dk * (1 + .5 * h) * 1.8) + .3 * exp(-x * dk * .6 * (1 + .3 * h))); return (v + .25 * k(rnd()) * exp(-x * 45)) * Math.min(1, x * 220) * Math.min(1, (5 - x) * 2); }, .058 * g, pan + (n - 57) / 90); },
  soft: (t, notes, d, g = 1) => notes.forEach((n, i) => [-.04, .04].forEach((q) => add(t, d, (x) => { const w = TAU * hz(n + q) * x; return (sin(w) + .3 * sin(2 * w) + .12 * sin(3 * w)) * (.88 + .12 * sin(x * 1.7 + i)) * Math.min(1, x / .7) * Math.min(1, (d - x) / .6); }, .036 * g, q * 12))),  // round, warm held chord
  crackle: (rate, g = 1) => { for (let t = 0; t < T; t += -Math.log(Math.abs(rnd()) + 1e-4) / rate) add(t, .02, (x) => rnd() * exp(-x * 320), g * (.08 + .2 * Math.abs(rnd()) ** 3), rnd() * .6); },
};
let ROOM = 0;  // a bed sets this to put its music (not the effects) in a hall
function hall(wet) {
  const inp = Float32Array.from(L, (v, i) => (v + R[i]) * .02);
  for (const [buf, sp] of [[L, 0], [R, 23]]) {
    const out = new Float32Array(N);
    for (const d of [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617]) { const c = new Float32Array(d + sp); let j = 0, y = 0; for (let i = 900; i < N; i++) { const o = c[j]; y += .62 * (o - y); c[j] = inp[i - 900] + y * .87; if (++j === c.length) j = 0; out[i] += o; } }
    for (const d of [556, 441, 341, 225]) { const c = new Float32Array(d + sp); let j = 0; for (let i = 0; i < N; i++) { const o = c[j], x = out[i]; c[j] = x + o * .5; out[i] = o - x; if (++j === c.length) j = 0; } }
    for (let i = 0; i < N; i++) buf[i] = buf[i] * (1 - wet * .4) + out[i] * wet * 2;
  }
}
const every = (step, fn, from = 0, to = T) => { for (let i = 0; from + i * step < to - .05; i++) fn(from + i * step, i); };
const BEDS = {
  tension() { V.pad(0, [38, 45], T, 1.3); every(4, (t, i) => V.pad(t, [[62, 65], [60, 64], [58, 62], [57, 61]][i % 4], 4.2, .45));
    every(.75, (t, i) => V.tom(t, i % 4 === 3 ? 41 : 38, .5 + .4 * Math.min(1, t / END))); every(.375, (t) => V.hat(t, .8), 5); },
  clockwork() { const b = 60 / 104; every(b / 2, (t, i) => add(t, .03, (x) => sin(TAU * (i % 2 ? 1900 : 2500) * x) * exp(-x * 190), .16, i % 2 ? .4 : -.4));
    const m = [45, 52, 57, 60, 57, 52, 48, 55, 60, 64, 60, 55, 41, 48, 53, 57, 53, 48, 43, 50, 55, 59, 55, 50]; every(b / 2, (t, i) => V.pluck(t, m[i % m.length], .9)); every(b * 3, (t, i) => V.bass(t, [33, 36, 29, 31][i % 4], b * 2.6, .7)); },
  storm() { let a = lp(.25), c = lp(.012); add(0, T, (x) => (a(rnd()) * .1 + c(rnd()) * .7) * (.75 + .25 * sin(x * .8)));  // rain and rumble
    V.pad(0, [33, 40, 45], T, .8, .015); every(4.5, (t, i) => V.bell(t + .4, [69, 72, 67, 64][i % 4], .35)); every(1.15, (t) => { V.kick(t, .4); V.kick(t + .24, .25); }); },
  funk() { const b = 60 / 118; every(b, (t, i) => { V.kick(t, .85); if (i % 2) V.clap(t); V.hat(t + b / 2, 1.5, 30); });
    const r = [40, 40, 43, 45, 40, 40, 47, 45]; every(b / 2, (t, i) => { if ([1, 0, 1, 1, 0, 1, 1, 0][i % 8]) V.bass(t, r[i % 8], b * .38, 1.1); });
    every(b * 4, (t) => [0, .75, 1.5].forEach((q) => [64, 67, 71].forEach((n) => V.pluck(t + b * q, n, .5, 14)))); },
  schoolroom() { const b = 60 / 96, m = [60, 64, 67, 69, 67, 64, 57, 60, 64, 65, 64, 60, 53, 57, 60, 62, 60, 57, 55, 59, 62, 65, 62, 59];
    every(b / 2, (t, i) => { if (i % 6 !== 5) V.marimba(t + (i % 2 ? b * .08 : 0), m[i % m.length] + 5, .8); }); every(b, (t, i) => { V.pluck(t, [41, 48, 38, 45, 34, 41, 36, 43][Math.floor(i / 1.5) % 8], .9, 5); if (i % 2) add(t, .05, (x) => rnd() * exp(-x * 90), .14, .3); }); },
  drumline() { const b = 60 / 126; every(b, (t, i) => { const k = Math.min(5, Math.floor(t / (cfg.step || 3)));  // one more layer at every step
      V.kick(t, .7); if (k > 0 && i % 2) V.snare(t, .9); if (k > 1) { V.hat(t); V.hat(t + b / 2); } if (k > 2) [0, .5, .75].forEach((q) => V.tom(t + q * b, [43, 48, 50][Math.floor(q * 4) % 3], .45)); if (k > 3) V.bass(t, [36, 36, 39, 34][i % 4], b * .8, .8); if (k > 4) [.25, .5, .75].forEach((q) => V.snare(t + q * b, .35)); }); },
  synthwave() { const b = 60 / 108, ch = [33, 33, 29, 31]; every(b / 2, (t, i) => V.bass(t, ch[Math.floor(i / 8) % 4] + (i % 2 ? 12 : 0), b * .42, .9)); every(b, (t, i) => { V.kick(t, .8); if (i % 2) V.snare(t, .9); });
    every(b * 4, (t, i) => V.pad(t, [[57, 60, 64], [57, 60, 64], [53, 57, 60], [55, 59, 62]][i % 4], b * 4 + .3, .5, .08)); every(b / 4, (t, i) => V.pluck(t, [69, 72, 76, 81, 76, 72][i % 6] + [0, 0, -4, -2][Math.floor(i / 16) % 4], .3, 12)); },
  puddles() { const b = 60 / 88, m = [72, 79, 76, 84, 81, 74, 79, 72, 69, 76, 81, 74]; let a = lp(.3); add(0, T, (x) => a(rnd()) * (.04 + .06 * Math.min(1, x / END)));
    V.pad(0, [45, 52, 57], T, .7, .02); every(b / 2, (t, i) => { if (hashy(i) > .3) add(t + .06 * hashy(i + 9), .25, (x) => sin(TAU * hz(m[(i * 5) % 12]) * (x + x * x * .9)) * exp(-x * 17), .2, hashy(i + 3) - .5); }); every(b * 2, (t, i) => V.bass(t, [33, 33, 29, 31][i % 4], b * 1.6, .6)); },
  hum() { const b = 60 / 124; add(0, T, (x) => (sin(TAU * 50 * x) + .6 * sin(TAU * 100 * x) + .3 * sin(TAU * 150 * x)) * (.1 + .12 * Math.min(1, x / END)));
    every(b, (t, i) => { V.kick(t, .8); V.hat(t + b / 2, .9, 45); if (t > END * .4 && i % 2) V.clap(t, .7); }); every(b / 4, (t, i) => { if ([1, 0, 0, 1, 0, 0, 1, 0][i % 8]) V.sq(t, [43, 43, 46, 41][Math.floor(i / 16) % 4], .07, .9, .25); }); },
  chiptune() { const b = 60 / 146, ch = [[57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67], [52, 56, 59, 64]], pat = [0, 2, 1, 3, 2, 3, 1, 2];
    every(b / 2, (t, i) => { const c = ch[Math.floor(i / 8) % 4]; V.sq(t, c[pat[i % 8]] + 12, b * .38, .75, .25); V.sq(t, c[0] - 24 + (i % 2 ? 12 : 0), b * .35, .8); }); every(b, (t, i) => add(t, i % 2 ? .08 : .04, (x) => (Math.floor(rnd() * 2) + .5) * exp(-x * 40), .12)); },
  campfire() { const b = 60 / 72, ch = [[45, 52, 57, 60, 64, 60], [41, 48, 53, 57, 60, 57], [48, 55, 60, 64, 67, 64], [43, 50, 55, 59, 62, 59]]; V.crackle(16, .8);
    every(b / 2, (t, i) => V.pluck(t, ch[Math.floor(i / 6) % 4][i % 6], 1.1, 3.5)); every(b * 3, (t, i) => V.pad(t, ch[i % 4].slice(1, 3), b * 3.3, .4 + .8 * Math.min(1, t / END), .02)); },
  oompah() { const b = 60 / 116; every(b, (t, i) => { if (i % 2) [60, 64, 67].forEach((n) => V.organ(t, n + [0, 0, 5, 7][Math.floor(i / 4) % 4] * (n > 0), .16, .8)); else V.brass(t, [36, 31, 36, 31, 41, 36, 43, 38][Math.floor(i / 2) % 8], .22, 1.3); });
    const m = [72, 76, 79, 76, 77, 76, 74, 71, 72, 76, 79, 84, 83, 79, 77, 74]; every(b / 2, (t, i) => { if (i % 8 !== 7) V.marimba(t, m[i % 16], .55); }); },
  minimal() { const b = 60 / 132, m = [60, 67, 72, 63, 70, 75, 67, 74]; every(b / 4, (t, i) => { const lv = Math.min(4, Math.floor(t / END * 5)), k = [16, 8, 4, 2, 1][lv]; if (i % k === 0) V.organ(t, m[(i / k * 3) % 8] + 12 * (i / k % 3 === 2), .11, .85); }); V.pad(0, [36, 48, 55], T, .8, .02); every(b * 2, (t) => { if (t > END * .4) V.kick(t, .55); }); },
  pizzicato() { const b = 60 / 108, m = [55, 59, 62, 59, 64, 62, 59, 57, 54, 57, 62, 57, 60, 59, 57, 54]; every(b, (t, i) => { V.pluck(t, [43, 38, 43, 38, 45, 40, 38, 42][i % 8], 1, 11); V.pluck(t, m[(2 * i) % 16] + 12, .8, 15); if (i % 4 !== 3) V.pluck(t + b * .66, m[(2 * i + 1) % 16] + 12, .65, 17); if (i % 2) V.shaker(t, 1.2); }); },
  taiko() { const b = 60 / 92; V.crackle(24, 1); let a = lp(.03); add(0, T, (x) => a(rnd()) * (.12 + .5 * Math.min(1, (x / END) ** 2))); every(b, (t, i) => { const g = .5 + .5 * Math.min(1, t / END); V.taiko(t, i % 4 ? .5 * g : g); if (t > END * .3 && i % 2) V.taiko(t + b / 2, .5 * g, 88); if (t > END * .6) [.25, .75].forEach((q) => V.taiko(t + q * b, .35 * g, 120)); }); every(b * 8, (t, i) => V.pad(t, [[36, 43], [34, 41]][i % 2], b * 8.4, 1, .03)); },
  industrial() { const b = 60 / 100; every(b, (t, i) => { V.taiko(t, i % 2 ? .5 : 1, 48); if (i % 4 === 2) FX.clang(t, .35); if (i % 2) V.snare(t, 1); V.hat(t + b / 2, 1, 80); }); every(b / 2, (t, i) => { if ([1, 1, 0, 1, 0, 1, 1, 0][i % 8]) V.bass(t, [28, 28, 28, 31, 28, 28, 27, 27][Math.floor(i / 4) % 8], b * .4, 1); }); },
  bossa() { const b = 60 / 128, ch = [[62, 65, 69, 72], [59, 65, 67, 71], [60, 64, 67, 71], [57, 61, 64, 67]], r = [38, 43, 36, 33]; every(b / 2, (t, i) => { V.shaker(t, i % 2 ? .7 : 1.2); const c = Math.floor(i / 8) % 4; if ([1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0][i % 16]) ch[c].forEach((n) => V.pluck(t, n, .42, 6)); if (i % 4 === 0) V.bass(t, r[c], b * 1.3, .7); if (i % 4 === 3) V.bass(t, r[c] + 7, b * .4, .6); }); every(b * 3, (t, i) => V.marimba(t + b / 2, [81, 77, 76, 74, 79, 72][i % 6], .55)); },
  sonar() { V.pad(0, [31, 38], T, 1, .015); every(2.4, (t) => { add(t, 2.2, (x) => sin(TAU * 1180 * x) * exp(-x * 2.4), .16); add(t + .35, 1.6, (x) => sin(TAU * 1180 * x) * exp(-x * 3), .05, .6); }); every(.6, (t, i) => { V.kick(t, i % 4 ? .3 : .65); if (i % 2) V.hat(t, .8, 30); }); every(.3, (t, i) => V.sq(t, [43, 43, 46, 43, 50, 43, 46, 41][i % 8], .06, .4, .12)); },
  walkjazz() { const b = 60 / 134, w = [41, 45, 48, 50, 51, 50, 48, 45, 46, 50, 53, 55, 41, 45, 43, 40]; every(b, (t, i) => { V.pluck(t, w[i % 16] - 5, 1.9, 4); V.ride(t); if (i % 2) { V.ride(t + b * .66, .7); add(t, .1, (x) => rnd() * exp(-x * 30), .07, -.3); } }); every(b * 4, (t, i) => [[64, 67, 72], [63, 69, 72], [62, 68, 72], [64, 70, 74]][i % 4].forEach((n) => { V.pluck(t + b * .66, n - 5, .7, 8); V.pluck(t + b * 2.66, n - 5, .5, 10); })); },
  bigband() { const b = 60 / 152; every(b, (t, i) => { V.kick(t, .6); if (i % 2) V.snare(t, 1); V.ride(t, .8); if (i % 2) V.ride(t + b * .66, .6); V.pluck(t, [40, 43, 45, 46, 47, 46, 45, 43][i % 8], 1.5, 5); }); every(b * 8, (t, i) => [[0, .18], [1.66, .15], [3, .3], [5.66, .15], [6, .35]].forEach(([q, d]) => [64, 67, 70, 74].forEach((n) => V.brass(t + q * b, n + [0, 5][i % 2], d, .55)))); },
  musicbox() {  // own tune: bright until the match, uneasy while the fire climbs, a slow broken echo after the peak
    const b = 60 / 100, m = [79, 83, 86, 83, 84, 81, 78, 81, 79, 76, 74, 76, 78, 81, 74, 71], I = cfg.ign, K = cfg.peak, box = (t, n, g = 1) => add(t, 1.6, (x) => (sin(TAU * hz(n) * x) + .35 * sin(TAU * hz(n) * 4.02 * x) * exp(-x * 12) + .2 * sin(TAU * hz(n) * 2 * x)) * exp(-x * 3.4), .2 * g, (n % 5) / 6 - .35);
    every(b / 2, (t, i) => { if (t < I) { box(t, m[i % 16]); if (i % 4 === 0) box(t, m[i % 16] - 24, .9); V.shaker(t, i % 2 ? .8 : 1.5); } else if (t < K) { box(t, m[i % 16] - (Math.floor(i / 4) % 2 ? 1 : 0), .7); V.bass(t, i % 8 < 4 ? 31 : 32, b * .4, .5 + .6 * (t - I) / (K - I)); if (i % 2 === 0) V.taiko(t, .3 + .7 * (t - I) / (K - I)); if (t > (I + K) / 2) V.taiko(t + b / 4, .4, 90); } });
    every(b * 1.5, (t, i) => box(t, m[(i * 2) % 16] - 12, .95), K + 1.6); every(b * 6, (t) => V.pad(t, [31, 43, 50], b * 6.4, .8, .02), K);
    let a = lp(.05); add(I, T - I, (x) => { const q = x / (K - I); return a(rnd()) * (q < 1 ? .06 + 1.5 * q ** 3 : 1.5 * exp(-(q - 1) * 7)); }); V.crackle(14, .7); },
  ragtime() {  // stride piano: bass note, chord, and a skipping tune on top
    const b = 60 / 104, pn = (t, n, g = 1, d = 4) => add(t, 1.1, (x) => { let v = 0; for (let h = 1; h < 6; h++) v += sin(TAU * hz(n) * h * (1 + .0004 * h * h) * x) / h ** 1.3 * exp(-x * d * (.7 + .45 * h)); return v * Math.min(1, x * 900) + rnd() * .12 * exp(-x * 240); }, .2 * g, (n - 62) / 45);
    const ch = [[36, 60, 64, 67], [33, 61, 64, 67], [38, 60, 66, 69], [43, 59, 65, 67]], m = [76, 0, 79, 76, 0, 72, 74, 76, 73, 0, 76, 79, 0, 81, 79, 76, 78, 0, 81, 78, 0, 74, 76, 78, 77, 74, 71, 0, 74, 71, 67, 0];
    every(b, (t, i) => { const c = ch[Math.floor(i / 4) % 4]; if (i % 2) c.slice(1).forEach((n) => pn(t, n, .5, 7)); else { pn(t, c[0] + (i % 4 ? 7 : 0) - (i % 4 && c[0] > 40 ? 12 : 0), 1); pn(t, c[0] + 12, .5); } });
    every(b / 2, (t, i) => { const n = m[i % 32]; if (n) { pn(t + (i % 2 ? b * .07 : 0), n, .85); if (i % 8 === 0) pn(t, n + 12, .4); } }); },
  surf() {  // twangy guitar with fast picking over a surf beat
    const b = 60 / 162, tw = (t, n, d, g = 1) => { const f = lp(.35); add(t, d + .25, (x) => { let v = 0; for (let h = 1; h < 9; h++) v += sin(TAU * hz(n) * h * x) / h * (h % 3 ? 1 : .3); return Math.tanh(f(v) * 1.6) * exp(-x * 5) * (.7 + .3 * sin(TAU * 8.5 * (t + x))); }, .15 * g, -.25); add(t + .11, d + .2, (x) => sin(TAU * hz(n) * x) * exp(-x * 7), .05 * g, .5); };
    const r = [40, 40, 43, 45, 40, 40, 47, 46], m = [64, 65, 68, 69, 71, 69, 68, 65, 64, 68, 71, 74, 72, 71, 69, 68];
    every(b, (t, i) => { V.bass(t, r[Math.floor(i / 4) % 8], b * .8, .8); if (i % 4 === 0 || i % 4 === 2) V.kick(t, .8); if (i % 4 === 1) { V.snare(t, 1); V.snare(t + b / 2, .8); } if (i % 4 === 3) V.snare(t, 1.1); V.ride(t, .8); });
    every(b / 2, (t, i) => tw(t, m[Math.floor(i / 4) % 16] - (Math.floor(i / 32) % 2 ? 12 : 0), .16, i % 4 ? .75 : 1.1)); },
  heartbeat() {  // a heart that speeds up, a bowed low string, then relief when the box holds
    const bow = (t, n, d, g = 1) => { const f = lp(.07); add(t, d, (x) => { const v = hz(n) * x + .012 * sin(TAU * 5.2 * x) * Math.min(1, x); return f(2 * (v % 1) - 1) * Math.min(1, x / .35) * Math.min(1, (d - x) / .4); }, .5 * g, n % 2 ? .3 : -.3); }, safe = 11.3;
    for (let t = 0, i = 0; t < T; i++) { const p = t < safe ? .95 - .4 * Math.min(1, t / 8.4) : 1.05; V.taiko(t, 1, 46); V.taiko(t + p * .3, .65, 52); t += p; }
    [38, 39, 38, 41, 37].forEach((n, i) => { const t = i * safe / 5; bow(t, n, safe / 5 + .4, .9); bow(t, n + 7 - (i % 2), safe / 5 + .4, .5); });
    every(safe / 20, (t, i) => add(t, .1, (x) => sin(TAU * 3100 * x) * exp(-x * 60), .05, i % 2 ? .5 : -.5), 0, safe);
    every(2.6, (t, i) => [[38, 50, 57, 62, 66], [43, 50, 59, 62, 67]][i % 2].forEach((n) => bow(t, n, 2.9, .42)), safe); every(.65, (t, i) => V.pluck(t, [74, 78, 81, 78, 74, 79, 83, 79][i % 8], .5, 4), safe); },
  trap() {  // half-time 808, rolling hats, glassy arpeggio; it stops dead when the sparkler goes out
    const b = 60 / 70, a = 6.8, z = 11.5, on = (t) => t < a || t > z, s808 = (t, n, g = 1) => add(t, b * 1.3, (x) => Math.tanh(2.2 * sin(TAU * (hz(n) * x + .25 * (1 - exp(-x * 30))))) * exp(-x * 2.6) * Math.min(1, (b * 1.3 - x) * 20), .5 * g);
    const gl = (t, n, g = 1) => add(t, .9, (x) => (sin(TAU * hz(n) * x) + .4 * sin(TAU * hz(n) * 3.01 * x) * exp(-x * 9)) * exp(-x * 5), .13 * g, (n % 5) / 6 - .35);
    every(b * 4, (t, i) => [[0, 29], [.75, 29], [2.5, i % 2 ? 32 : 27]].forEach(([q, n]) => on(t + q * b) && s808(t + q * b, n))); every(b, (t, i) => { if (on(t) && i % 2) { V.clap(t, 1.3); V.snare(t, .6); } });
    every(b / 4, (t, i) => { if (!on(t)) return; V.hat(t, 1.3, 90); if (i % 16 === 7 || i % 16 === 14) [1, 2, 3].forEach((q) => V.hat(t + q * b / 16, 1.1, 110)); });
    every(b / 4, (t, i) => { if (on(t)) gl(t, [77, 80, 84, 87, 84, 80, 75, 80][i % 8] - (Math.floor(i / 16) % 2 ? 2 : 0)); }); V.pad(a, [29, 36], z - a + .5, 1.5, .012); every(1.15, (t) => gl(t, 72, 1.6), a + .4, z); },
  piano() {  // dark felt piano that tightens, holds its breath before the fireball, then turns warm when the lid is on (cut to v06)
    ROOM = .3; const p = (t, ns, g = 1) => [ns].flat().forEach((n) => V.felt(t, n, g)), arp = (t, ns, st, g0, g1) => ns.forEach((n, i) => p(t + i * st, n, g0 + (g1 - g0) * i / ns.length));
    p(0, [26, 38, 45], 1.3); p(2.85, 38, .8); arp(2.85, [62, 69, 65, 69], .39, .5, .6); p(4.42, 34, .8); arp(4.42, [58, 65, 62, 65], .39, .55, .65);
    p(6, [31, 43], .8); arp(6, [55, 62, 58, 62, 67, 62], .215, .5, .75); p(7.3, [33, 45], .95); arp(7.3, [57, 64, 61, 64, 69, 73], .215, .75, 1.05);
    p(8.97, [26, 38, 50, 53, 57], 1.5); p(10.1, 69, .6); p(10.7, 65, .55); p(11.25, 64, .5);
    [[11.85, [34, 46], [53, 58, 62]], [12.9, [36, 48], [55, 60, 64]], [13.85, [29, 41], [57, 60, 65, 72]], [16, [34, 46], [58, 62, 65, 69]], [17.7, [36, 48], [55, 60, 64, 67]], [19.4, [29, 41], [57, 60, 65, 69, 77]]].forEach(([t, lo, hi]) => { p(t, lo, .65); arp(t + .02, hi, .3, .6, .5); });
    p(15.1, 69, .45); V.soft(2.8, [38, 45], 5.6, .5); V.soft(11.7, [46, 53], 2.3, .6); V.soft(13.7, [41, 53, 60], 2.5, .6); V.soft(16, [46, 58, 65], 1.9, .5); V.soft(17.6, [48, 60, 64], 2, .5); V.soft(19.3, [41, 53, 60, 65], 3.2, .6); },
  deep() {  // slow film drums and a low hum, silence before the fireball, a soft warm chord at the end (cut to v06)
    ROOM = .34; const boom = (t, g = 1) => add(t, 2.4, (x) => { const w = TAU * (47 * x + 1.1 * (1 - exp(-x * 22))); return Math.tanh(1.8 * (sin(w) + .35 * sin(2 * w) * exp(-x * 5))) * exp(-x * 2.4) * Math.min(1, x * 400); }, .5 * g);
    boom(0, 1); boom(8.97, 1.2); boom(8.97 + .55, .5); [2.85, 4.42, 6, 7, 7.75].forEach((t, i) => { boom(t, .4 + .07 * i); boom(t + .3, .25 + .04 * i); });
    V.soft(2.7, [38, 45, 50], 3.5, .7); V.soft(5.9, [38, 46, 50], 1.6, .9); V.soft(7.2, [37, 45, 52], 1.45, 1.1); V.soft(9.2, [38, 45], 2.7, .7);
    const f = lp(.02); add(6.4, 2.22, (x) => { const q = x / 2.22; return f(rnd(), .02 + .2 * q * q) * q * q * Math.min(1, (2.22 - x) * 30); }, .7);
    [[11.7, [46, 53, 62], 1.5], [12.8, [48, 55, 64], 1.3], [13.75, [41, 53, 60, 69], 2.7], [16, [46, 58, 65, 74], 2.1], [17.7, [48, 60, 67, 76], 2.1], [19.3, [41, 53, 65, 72, 77], 3.2]].forEach(([t, c, d]) => { V.soft(t, c, d, .8); boom(t, .22); }); },
  room() { ROOM = .12; const f = lp(.02), h = lp(.004); add(0, T, (x) => { const n = rnd(); return f(n) * .5 + h(n); }, .12); },  // no music: only the quiet of the kitchen
  crowd() {  // crowd simulations sim12 onwards: a tune of its own per video (cfg.tune). No noise-based sounds: many together hiss like an untuned TV
    ROOM = .22;
    const thump = (t, g) => add(t, 1.1, (x) => Math.tanh(1.6 * sin(TAU * (50 * x + .8 * (1 - exp(-x * 24))))) * exp(-x * 4.5) * Math.min(1, x * 500), .42 * g);
    const tick = (t, g = 1) => add(t, .09, (x) => sin(TAU * 1175 * x) * exp(-x * 70) * Math.min(1, x * 900), .05 * g, .25);  // soft wood click
    const b = 60 / [104, 88, 96, 76][cfg.tune], up = (t) => .55 + .45 * Math.min(1, t / END), E = END - .15;
    const ch = [[[45, 57, 60, 64], [41, 57, 60, 65], [48, 55, 60, 64], [43, 55, 59, 62]], [[38, 50, 53, 57], [38, 50, 55, 58], [34, 50, 53, 58], [33, 49, 52, 57]],
      [[41, 57, 60, 64], [48, 55, 60, 64], [45, 57, 60, 64], [43, 55, 59, 62]], [[40, 55, 59, 64], [36, 55, 60, 64], [43, 55, 59, 62], [38, 54, 57, 62]]][cfg.tune];
    const last = [[41, 53, 57, 60, 65], [38, 50, 54, 57, 62], [41, 53, 57, 60, 64], [43, 55, 59, 62, 67]][cfg.tune], c = (t) => ch[Math.floor(t / (4 * b) + 1e-6) % 4];
    if (cfg.tune === 0) {  // curious: marimba over a light beat
      every(b / 2, (t, i) => { if ([1, 0, 1, 1, 0, 1, 1, 0][i % 8]) V.marimba(t, c(t)[1 + (i * 2) % 3] + 12, .62 * up(t)); tick(t, i % 2 ? .5 : .9); }, 0, E); every(b, (t, i) => { thump(t, i % 4 ? .35 : .8); if (i % 4 === 0) V.felt(t, c(t)[0], .8); }, 0, E); }
    if (cfg.tune === 1) {  // tense: low drums and a ticking clock
      every(b, (t, i) => { thump(t, i % 4 === 0 ? 1 : .3); if (i % 4 === 3) thump(t + b * .5, .55); tick(t, 1.1); tick(t + b / 2, .7); }, 0, E); every(b * 4, (t) => { V.soft(t, c(t).slice(0, 3), Math.min(b * 4.2, E - t + .2), .9 * up(t)); V.felt(t + b * 2, c(t)[2], .6 * up(t)); V.felt(t + b * 2.5, c(t)[3], .55 * up(t)); }, 0, E - .5); }
    if (cfg.tune === 2) {  // warm: rolling plucked chords, end of the show
      every(b / 2, (t, i) => V.pluck(t, c(t)[[1, 2, 3, 2, 1, 3, 2, 3][i % 8]] + (i % 8 === 5 ? 12 : 0), .62 * up(t), 5), 0, E); every(b * 4, (t) => V.soft(t, c(t).slice(1), Math.min(b * 4.3, E - t + .3), .75), 0, E - .5); every(b * 2, (t) => { thump(t, .6); V.felt(t, c(t)[0], .7); tick(t + b, 1.3); }, 0, E); }
    if (cfg.tune === 3) {  // slow walk: piano steps
      every(b, (t, i) => { V.felt(t, c(t)[1 + i % 3] + (i % 8 === 6 ? 12 : 0), .72 * up(t)); if (i % 2) V.felt(t + b / 2, c(t)[3 - i % 3], .42 * up(t)); if (i % 4 === 0) { V.felt(t, c(t)[0], .9); V.soft(t, c(t).slice(0, 2), Math.min(b * 4.3, E - t + .3), .7); } thump(t, i % 2 ? .22 : .5); }, 0, E); }
    thump(END + .15, 1.3); thump(END + .75, 1.3);  // the two results
    last.forEach((n, j) => { V.felt(END + .15 + j * .05, n, j ? .75 : 1.2); V.felt(cfg.out + .1 + j * .14, n + (j > 2 ? 12 : 0), .6); }); V.soft(END + .1, last.slice(0, 4), cfg.out - END + .3, .8); V.soft(cfg.out, last.slice(1), T - cfg.out, .8);
  },
  scene() {  // 3D crowd scenes sim16 onwards: cfg.tune picks one of seven tunes, cfg.marks = when each try ends. No noise-based sounds (see crowd)
    ROOM = .16;
    const thump = (t, g) => add(t, .9, (x) => Math.tanh(1.6 * sin(TAU * (50 * x + .8 * (1 - exp(-x * 24))))) * exp(-x * 5) * Math.min(1, x * 500), .4 * g);
    const tick = (t, g = 1) => add(t, .09, (x) => sin(TAU * 1175 * x) * exp(-x * 70) * Math.min(1, x * 900), .05 * g, .25);
    const S = [
      { bpm: 108, ch: [[38, 57, 62, 65], [34, 58, 62, 65], [41, 57, 60, 65], [36, 55, 60, 64]] },  // walking groove
      { bpm: 72, ch: [[33, 57, 60, 64], [29, 57, 60, 65], [38, 57, 62, 65], [28, 56, 59, 64]] },  // heartbeat
      { bpm: 126, ch: [[36, 60, 64, 67], [41, 60, 65, 69], [43, 59, 62, 67], [36, 60, 64, 67]] },  // playful
      { bpm: 132, ch: [[45, 60, 64, 67], [38, 60, 65, 69], [43, 59, 65, 69], [36, 59, 64, 67]] },  // bossa
      { bpm: 88, ch: [[40, 55, 59, 64], [36, 55, 60, 64], [43, 55, 59, 62], [38, 54, 57, 62]] },  // music of bells
      { bpm: 100, ch: [[36, 55, 60, 63], [44, 56, 60, 63], [41, 56, 60, 65], [43, 55, 59, 62]] },  // march
      { bpm: 138, ch: [[43, 59, 62, 67], [40, 59, 64, 67], [36, 60, 64, 67], [38, 57, 62, 66]] },  // offbeat organ
    ][cfg.tune], b = 60 / S.bpm, E = cfg.out - .1, c = (t) => S.ch[Math.floor(t / (4 * b) + 1e-6) % 4], up = (t) => .6 + .4 * Math.min(1, t / E);
    [
      () => { every(b / 2, (t, i) => { if ([1, 0, 1, 1, 0, 1, 0, 1][i % 8]) V.bass(t, c(t)[0] + [0, 0, 0, 12, 0, 7, 0, 10][i % 8], b * .42, .55); if (i % 4 === 3 || i % 8 === 6) V.marimba(t, c(t)[1 + i % 3] + 12, .7 * up(t)); }, 0, E); every(b, (t, i) => { thump(t, i % 2 ? .35 : .9); tick(t + b / 2, .9); }, 0, E); },
      () => { every(b, (t, i) => { thump(t, 1); thump(t + b * .28, .5); if (i % 2) V.felt(t, c(t)[1 + (i >> 1) % 3], .75 * up(t)); }, 0, E); every(4 * b, (t) => V.soft(t, c(t).slice(1), Math.min(4.3 * b, E - t + .3), 1.1 * up(t)), 0, E - .5); },
      () => { every(b / 3, (t, i) => { if ([1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 0][i % 12]) V.marimba(t, c(t)[1 + (i * 5) % 3] + (i % 12 > 6 ? 24 : 12), .6 * up(t)); }, 0, E); every(b, (t, i) => { V.pluck(t, c(t)[0] + (i % 2 ? 7 : 0), 1, 6); thump(t, i % 2 ? .2 : .55); }, 0, E); },
      () => { every(b / 2, (t, i) => { const k = i % 16; if ([0, 3, 6, 10, 12].includes(k)) c(t).slice(1).forEach((n) => V.pluck(t, n, .48 * up(t), 8)); if (k % 4 === 0) V.bass(t, c(t)[0] + (k % 8 ? 7 : 0), b * .9, .6); tick(t, [0, 3, 6, 10, 13].includes(k) ? 1.3 : .35); }, 0, E); every(2 * b, (t) => thump(t, .5), 0, E); },
      () => { every(b / 2, (t, i) => V.bell(t, c(t)[[1, 2, 3, 2, 1, 3, 2, 3][i % 8]] + 12, .42 * up(t)), 0, E); every(2 * b, (t) => { V.felt(t, c(t)[0], 1); thump(t, .6); tick(t + b, 1); }, 0, E); },
      () => { every(b, (t, i) => { V.tom(t, 38, i % 4 ? .5 : 1); if (i % 4 === 3) { V.tom(t + b / 2, 41, .6); V.tom(t + b * .75, 43, .6); } if (i % 2) c(t).slice(1).forEach((n) => V.brass(t, n, .22, .3 * up(t))); V.bass(t, c(t)[0], b * .5, .6); }, 0, E); every(b / 2, (t, i) => i % 2 && V.pluck(t, c(t)[3] + 12, .4, 12), 0, E); },
      () => { every(b, (t, i) => { c(t).slice(1).forEach((n) => V.organ(t + b / 2, n, b * .3, .85 * up(t))); V.bass(t, c(t)[0] + [0, 4, 7, 4][i % 4], b * .8, .6); thump(t, i % 2 ? .6 : .3); }, 0, E); every(2 * b, (t, i) => V.marimba(t + b * [0, 1.5][i % 2], c(t)[3] + 12, .5), 0, E); },
    ][cfg.tune]();
    (cfg.marks ?? []).forEach((t, k) => { thump(t, 1.2); [0, 7, 12].forEach((n, j) => V.felt(t + j * .06, S.ch[0][0] + 24 + n, .75)); });
    [0, 1, 2, 3].forEach((j) => V.felt(cfg.out + j * .09, S.ch[0][j] + (j ? 12 : 0), .85)); V.soft(cfg.out, S.ch[0].slice(1), T - cfg.out, 1);
  },
  light() {  // 3D crowd scenes sim23 onwards: ten light, bright tunes without drums; cfg.tune and cfg.marks as in scene
    ROOM = .2;
    const flute = (t, n, d, g = 1) => add(t, d, (x) => { const w = TAU * hz(n) * x + .035 * Math.min(1, x * 3) * sin(TAU * 5.2 * x) * hz(n) / 60; return (sin(w) + .16 * sin(2 * w) + .05 * sin(3 * w)) * Math.min(1, x * 14) * Math.min(1, (d - x) * 9); }, .13 * g, .1);
    const glock = (t, n, g = 1) => add(t, 1.4, (x) => (sin(TAU * hz(n) * x) * exp(-x * 4) + .3 * sin(TAU * hz(n) * 2.76 * x) * exp(-x * 11)) * Math.min(1, x * 900), .13 * g, (n % 5) / 8 - .25);
    const pan = (t, n, g = 1) => add(t, .9, (x) => (sin(TAU * hz(n) * x) + .45 * sin(TAU * hz(n) * 2.003 * x) * exp(-x * 5) + .18 * sin(TAU * hz(n) * 3.01 * x) * exp(-x * 9)) * exp(-x * 5) * Math.min(1, x * 250), .2 * g, (n % 7) / 9 - .3);
    const S = [
      { bpm: 104, ch: [[48, 60, 64, 67], [45, 60, 64, 69], [41, 60, 65, 69], [43, 59, 62, 67]] },  // strummed ukulele
      { bpm: 88, ch: [[50, 62, 66, 69], [47, 62, 66, 71], [43, 62, 67, 71], [45, 61, 64, 69]] },  // plucked thumb piano
      { bpm: 132, ch: [[41, 60, 65, 69], [46, 62, 65, 70], [43, 58, 62, 67], [48, 60, 64, 67]] },  // piano in three
      { bpm: 116, ch: [[43, 59, 62, 67], [48, 60, 64, 67], [40, 59, 64, 67], [50, 57, 62, 66]] },  // marimba and flute
      { bpm: 80, ch: [[52, 64, 68, 71], [49, 64, 68, 73], [45, 64, 69, 73], [47, 63, 66, 71]] },  // glockenspiel
      { bpm: 120, ch: [[51, 62, 65, 67], [48, 58, 63, 67], [53, 60, 63, 68], [46, 58, 62, 68]] },  // light swing
      { bpm: 112, ch: [[45, 61, 64, 69], [50, 62, 66, 69], [52, 62, 64, 68], [45, 61, 64, 69]] },  // steel pans
      { bpm: 98, ch: [[46, 62, 65, 70], [51, 63, 67, 70], [48, 60, 63, 67], [53, 60, 65, 69]] },  // whistled tune
      { bpm: 70, ch: [[44, 60, 63, 68], [41, 60, 65, 68], [49, 61, 65, 68], [51, 61, 63, 67]] },  // slow warm piano
      { bpm: 94, ch: [[47, 63, 66, 71], [40, 64, 68, 71], [44, 63, 68, 71], [42, 61, 66, 70]] },  // harp
    ][cfg.tune], b = 60 / S.bpm, E = cfg.out - .1, bar = cfg.tune === 2 ? 3 * b : 4 * b, c = (t) => S.ch[Math.floor(t / bar + 1e-6) % 4], hum = (g, o = 0) => every(bar, (t) => V.soft(t, c(t).slice(1).map((n) => n + o), Math.min(bar * 1.08, E - t + .3), g), 0, E - .5);
    [
      () => { every(b / 2, (t, i) => { const k = i % 8; if ([0, 2, 3, 5, 6, 7].includes(k)) c(t).slice(1).forEach((n, j) => V.pluck(t + (k % 2 ? 2 - j : j) * .014, n + 12, k % 4 ? .3 : .48, 9)); if (k % 4 === 0) V.pluck(t, c(t)[0], .8, 5); }, 0, E); every(b, (t, i) => { if ([1, 0, 1, 1, 0, 1, 1, 0][i % 8]) glock(t, c(t)[1 + (i * 2) % 3] + 24, .6); }, 4 * b, E); },
      () => { every(b / 2, (t, i) => pan(t, c(t)[[1, 3, 2, 3, 1, 2, 3, 2][i % 8]] + (i % 8 === 4 ? 12 : 0), i % 2 ? .55 : .85), 0, E); every(2 * b, (t) => V.pluck(t, c(t)[0], .8, 3.5), 0, E); hum(.5); },
      () => { every(b, (t, i) => { if (i % 3 === 0) V.felt(t, c(t)[0], .75); else c(t).slice(1).forEach((n) => V.felt(t, n, .26)); }, 0, E); every(3 * b, (t, i) => [[3, 0], [2, 1.5], [3, 2]].forEach(([k, q]) => i % 4 === 3 && q ? 0 : V.felt(t + q * b, c(t)[k] + 12, .6)), 3 * b, E - b * 2); },
      () => { every(b / 2, (t, i) => { if ([1, 0, 1, 1, 0, 1, 1, 0][i % 8]) V.marimba(t, c(t)[1 + (i * 2) % 3] + (i % 8 > 4 ? 12 : 0), .7); }, 0, E); every(2 * b, (t, i) => V.pluck(t, c(t)[0] + (i % 2 ? 7 : 0), .8, 5), 0, E); every(2 * b, (t, i) => flute(t, c(t)[[3, 2, 3, 1][i % 4]] + 12, Math.min(E - t, b * (i % 2 ? .9 : 1.8)), .7), 4 * b, E - .4); },
      () => { every(b / 2, (t, i) => { if (i % 8 !== 7) glock(t, c(t)[[3, 1, 2, 3, 2, 1, 2][i % 8]] + 12, i % 4 ? .55 : .85); }, 0, E); every(2 * b, (t) => V.felt(t, c(t)[0], .55), 0, E); hum(.7); },
      () => { every(b, (t, i) => { V.pluck(t, c(t)[0] + [0, 4, 7, 9][i % 4], .9, 6); if (i % 2) c(t).slice(1).forEach((n) => V.organ(t, n, b * .22, .35)); V.pluck(t + b * .66, c(t)[3] + 12, i % 2 ? .3 : .12, 14); }, 0, E); every(b, (t, i) => { if ([1, 1, 0, 1, 0, 1, 1, 0][i % 8]) V.felt(t + (i % 2 ? b * .66 : 0), c(t)[1 + (i * 2 + 1) % 3] + 12, .5); }, 4 * b, E - b); },
      () => { every(b / 2, (t, i) => { const k = i % 8; if ([0, 1, 3, 4, 6].includes(k)) pan(t, c(t)[1 + (i * 2 + k) % 3] + 12, .85); if ([0, 3, 6].includes(k)) V.pluck(t, c(t)[0] + (k === 3 ? 7 : 0), .85, 6); if (k % 2) c(t).slice(1).forEach((n) => V.pluck(t, n, .16, 16)); }, 0, E); },
      () => { every(b, (t, i) => { if (i % 2) c(t).slice(1).forEach((n, j) => V.pluck(t + j * .012, n, .42, 10)); else V.pluck(t, c(t)[0] + (i % 4 ? 7 : 0), .85, 5); }, 0, E); [[0, 3, 1], [1, 2, .5], [1.5, 3, .5], [2, 1, 1.5], [4, 2, 1], [5, 3, .5], [5.5, 2, .5], [6, 3, 1.6]].forEach(([q, k, d]) => every(8 * b, (t) => { const a = t + q * b; if (a + d * b < E) flute(a, c(a)[k] + 24, d * b * .95, .5); }, 0, E)); },
      () => { every(b, (t, i) => { if (i % 4 === 0) V.felt(t, c(t)[0], .7); V.felt(t + (i % 2 ? b / 2 : 0), c(t)[[2, 3, 1, 3][i % 4]] + (i % 4 === 3 ? 12 : 0), .5); }, 0, E); hum(1.1); },
      () => { every(b / 4, (t, i) => { const k = [0, 1, 2, 3, 4, 5, 6, 7, 6, 5, 4, 3, 2, 1, 2, 1][i % 16], q = c(t); V.pluck(t, k ? q[1 + (k - 1) % 3] + 12 * Math.floor((k - 1) / 3) : q[0], k ? .42 : .75, 5); }, 0, E); hum(.6); },
    ][cfg.tune]();
    (cfg.marks ?? []).forEach((t) => [1, 2, 3].forEach((j) => glock(t + j * .07 - .07, S.ch[0][j] + 24, .9)));
    [0, 1, 2, 3].forEach((j) => V.felt(cfg.out + j * .09, S.ch[0][j] + (j ? 12 : 0), .7)); V.soft(cfg.out, S.ch[0].slice(1), T - cfg.out, .9);
  },
  waltz() {  // small string orchestra in three
    const b = 60 / 176, st = (t, n, d, g = 1) => { const f = lp(.16); add(t, d, (x) => f(((x * hz(n)) % 1) + ((x * hz(n) * 1.004 + .004 * sin(TAU * 5.5 * x)) % 1) - 1) * Math.min(1, x * 22) * Math.min(1, (d - x) * 9), .17 * g, (n % 7) / 9 - .3); };
    const ch = [[43, 59, 62], [43, 59, 62], [38, 60, 66], [38, 60, 66], [45, 60, 64], [38, 60, 66], [43, 59, 67], [43, 62, 67]], m = [[74, 2], [79, 1], [83, 2], [81, 1], [78, 2], [76, 1], [74, 3], [76, 2], [81, 1], [84, 1], [83, 1], [81, 1], [79, 2], [74, 1], [71, 3]];
    every(b, (t, i) => { const c = ch[Math.floor(i / 3) % 8]; if (i % 3 === 0) { V.pluck(t, c[0], 1.6, 4); V.kick(t, .3); } else c.slice(1).forEach((n) => V.pluck(t, n, .75, 11)); });
    for (let t = 0, i = 0; t < T; i++) { const [n, d] = m[i % 15]; st(t, n, d * b * .96, 1); st(t, n - 12, d * b * .96, .6); if (i % 15 === 0) V.bell(t, n + 12, .5); t += d * b; } },
};
const hashy = (i) => { const v = Math.sin(i * 127.1 + 3) * 43758.5453; return v - Math.floor(v); };
const FX = {
  hit: (t) => { add(t, .7, (x) => .7 * sin(TAU * 58 * x) * exp(-x * 6) + .2 * rnd() * exp(-x * 30), .9); },
  whoosh: (t, g = 1) => { const f = lp(.1); add(t - .4, .6, (x) => { const p = x / .6; return f(rnd(), .04 + .4 * sin(Math.PI * p)) * sin(Math.PI * p) ** 2; }, .8 * g); },
  bell: (t, n = 72) => V.bell(t, n, 1.6),
  beep: (t, n = 76, g = 1) => add(t, .14, (x) => sin(TAU * hz(n) * x) * Math.min(1, x * 300) * Math.min(1, (.14 - x) * 60), .3 * g),
  pop: (t, n = 70, g = 1) => add(t, .09, (x) => sin(TAU * hz(n) * (x + x * x * 6)) * exp(-x * 45), .3 * g),
  crash: (t) => { const f = lp(.3); add(t, 1.1, (x) => f(rnd()) * (exp(-x * 6) + .5 * exp(-Math.abs(x - .25) * 22)) + .5 * sin(TAU * 52 * x) * exp(-x * 7), .8); [340, 517, 823].forEach((h, i) => add(t + i * .06, .7, (x) => sin(TAU * h * x) * exp(-x * 9), .1)); },
  clang: (t, g = 1) => [623, 1217, 1931, 2743, 3890].forEach((h, i) => add(t, 1.6, (x) => sin(TAU * h * x) * exp(-x * (3 + i * 1.6)), .2 * g / (1 + i * .5), i / 6 - .3)),
  fall: (t, d) => add(t, d, (x) => { const p = x / d; return sin(TAU * (1500 * x - 1050 * x * x / (2 * d))) * (.25 + .75 * p) * Math.min(1, (d - x) * 30); }, .16),
  skid: (t, d, g = 1) => { const f = lp(.4); add(t, d, (x) => (sin(TAU * 880 * x + 3 * sin(TAU * 97 * x)) * .4 + f(rnd()) * .6) * Math.min(1, x * 20) * (1 - x / d), .22 * g); },
  engine: (t, d, g = 1) => { const f = lp(.06); add(t, d, (x) => f(((x * 62) % 1) + ((x * 93) % 1) - 1) * Math.min(1, x * 2) * Math.min(1, (d - x) * 4), .5 * g); },
  thunder: (t, near = 0) => { const f = lp(.03 + .25 * near), g = lp(.01); add(t, 5, (x) => { const n = rnd(); return (f(n) * exp(-x * 3) * (.6 + 1.6 * near) + g(n) * 3 * exp(-x * .8) * (.6 + .4 * sin(x * 9 + 2 * sin(x * 3)))) * Math.min(1, x * (8 + 200 * near)); }, .9); },
  creak: (t, g = 1) => add(t, .7, (x) => { const p = x / .7; return (((x * (90 + 60 * p + 12 * sin(x * 40))) % 1) - .5) * sin(Math.PI * p) * (.5 + .5 * sin(TAU * 31 * x)); }, .3 * g),
  drip: (t, n = 80) => add(t, .22, (x) => sin(TAU * hz(n) * (x + x * x * 2)) * exp(-x * 22), .3),
  splash: (t) => { const f = lp(.35); add(t, 1.6, (x) => f(rnd(), .1 + .4 * exp(-x * 3)) * exp(-x * 2.6) * Math.min(1, x * 40), 1); add(t, .6, (x) => sin(TAU * 48 * x) * exp(-x * 7), .6); },
  click: (t, g = 1) => { add(t, .05, (x) => rnd() * exp(-x * 160) + sin(TAU * 2100 * x) * exp(-x * 120), .5 * g); add(t + .012, .12, (x) => sin(TAU * 180 * x) * exp(-x * 40), .5 * g); },
  zap: (t, d = .5, g = 1) => add(t, d, (x) => Math.sign(sin(TAU * 100 * x)) * rnd() * (.4 + .6 * Math.abs(sin(x * 71))), .2 * g),
  coin: (t) => { V.sq(t, 83, .08, 1.6); V.sq(t + .08, 88, .28, 1.6); },
  lose: (t) => [67, 63, 58, 51].forEach((n, i) => V.sq(t + i * .13, n, .13, 1.8)),
  reverse: (t, d) => { for (let q = 0; q < d; q += .7) add(t + q, .34, (x) => Math.sign(sin(TAU * 1020 * x)) * Math.min(1, x * 200) * Math.min(1, (.34 - x) * 200), .07); },
  slide: (t, d = .7) => { const f = lp(.25); add(t, d, (x) => f(rnd()) * (.5 + .5 * sin(TAU * 34 * x)) * Math.min(1, x * 12), .6); },
  alarm: (t, d) => add(t, d, (x) => sin(TAU * (x % .5 < .25 ? 880 : 660) * x), .11),
  step: (t, g = 1) => add(t, .09, (x) => sin(TAU * 85 * x) * exp(-x * 40) + rnd() * .2 * exp(-x * 80), .4 * g),
  knock: (t, n = 60, g = 1) => { add(t, .3, (x) => (sin(TAU * hz(n) * x) + .5 * sin(TAU * hz(n) * 2.71 * x) * exp(-x * 30)) * exp(-x * 24), .75 * g); add(t, .03, (x) => rnd() * exp(-x * 220), .5 * g); },
  jet: (t, d) => { const f = lp(.5), h = lp(.06); add(t, d, (x) => { const n = rnd(); return ((n - f(n)) * .7 + h(n) * 1.8) * Math.min(1, x * 60) * Math.min(1, (d - x) * 5) * (.75 + .25 * exp(-x * 4)); }, .75); },
  chain: (t) => { for (let i = 0; i < 9; i++) add(t + i * .035 + .02 * Math.abs(rnd()), .18, (x) => (sin(TAU * (2300 + 370 * (i % 4)) * x) + sin(TAU * (3900 + 510 * (i % 3)) * x)) * exp(-x * 38), .13, (i % 3 - 1) * .4); },
  crumble: (t, d) => { const f = lp(.05); add(t, d, (x) => f(rnd()) * 2.4 * Math.min(1, x * 3) * Math.min(1, (d - x) * 1.6), .8); for (let q = 0; q < d; q += .035 + .06 * Math.abs(rnd())) { const h = 60 + 130 * Math.abs(rnd()); add(t + q, .16, (x) => sin(TAU * h * x) * exp(-x * 30) + rnd() * .35 * exp(-x * 60), .35 * Math.min(1, (d - q) / d + .2), rnd() * .7); } },
  sizzle: (t, d) => { const f = lp(.6); add(t, d, (x) => { const n = rnd(); return (n - f(n)) * (.5 + .5 * Math.abs(sin(x * 23 + 3 * sin(x * 7)))) * Math.min(1, (d - x) * 12); }, .32); for (let q = 0; q < d; q += .02 + .05 * Math.abs(rnd())) add(t + q, .025, (x) => rnd() * exp(-x * 260), .3 * Math.abs(rnd()), rnd() * .8); },
  quench: (t) => { const f = lp(.4); add(t, 2.6, (x) => { const n = rnd(); return (n - .6 * f(n)) * exp(-x * 1.7) * Math.min(1, x * 50) * (.7 + .3 * sin(x * 60 + 5 * sin(x * 11))); }, .55); for (let q = 0; q < 1.6; q += .07) add(t + q, .09, (x) => sin(TAU * (500 + 300 * rnd()) * (x + 5 * x * x)) * exp(-x * 40), .12, rnd() * .5); },
  cork: (t) => { add(t, .22, (x) => sin(TAU * (330 * x + 900 * x * x)) * exp(-x * 26), 1); const f = lp(.4); add(t + .01, 1.5, (x) => { const n = rnd(); return (n - f(n)) * exp(-x * 2.6); }, .4); },
  glass: (t) => { add(t, .25, (x) => rnd() * exp(-x * 26), .8); for (let i = 0; i < 46; i++) { const h = 2100 + 5200 * Math.abs(rnd()), q = i < 14 ? .01 * i : Math.abs(rnd()) * 1.5; add(t + q, .35, (x) => sin(TAU * h * x) * exp(-x * 22), .12 * (1 - q / 2), rnd() * .8); } },
  glassting: (t) => { add(t, 1.6, (x) => (sin(TAU * 2093 * x) + .5 * sin(TAU * 5300 * x) * exp(-x * 5)) * exp(-x * 3.2), .3); add(t, .3, (x) => sin(TAU * 150 * x) * exp(-x * 14), .4); },
  roar: (t, d, g = 1) => { for (const p of [-.6, .6]) { const f = lp(.05), h = lp(.012), q = lp(.35); add(t, d, (x) => { const n = rnd(); return (f(n) * 2.2 + h(n) * 7 + (q(n) - f(n, .05)) * .12) * (.75 + .25 * sin(x * 41 + p * 9 + 4 * sin(x * 13))) * Math.min(1, x * 16) * exp(-x * 1.1) * Math.min(1, (d - x) * 3); }, .8 * g, p); } add(t, 1.2, (x) => sin(TAU * (44 * x + .5 * (1 - exp(-x * 14)))) * exp(-x * 3.4), 1.1 * g); },
  burn: (t, d, g = 1) => { const f = lp(.045), h = lp(.3); add(t, d, (x) => { const n = rnd(); return (f(n) * 1.5 + h(n) * .12) * (.7 + .3 * sin(x * 27 + 5 * sin(x * 7.3))) * Math.min(1, x * 8) * Math.min(1, (d - x) * 5); }, .42 * g); for (let q = 0; q < d; q += .03 + .12 * Math.abs(rnd())) add(t + q, .02, (x) => rnd() * exp(-x * 320), .22 * g * Math.abs(rnd()), rnd() * .6); },
  pour: (t, d) => { const f = lp(.3); add(t, d, (x) => { const n = rnd(); return (f(n) - .3 * n) * (.6 + .4 * sin(x * 90 + 6 * sin(x * 31))) * sin(Math.PI * x / d); }, .35); },
  stab: (t, n = 57) => [0, 4, 7, 10].forEach((q) => V.brass(t, n + q, .45, .9)),
};
BEDS[cfg.bed]();
if (ROOM) hall(ROOM);
if (cfg.wind) {  // wind noise that follows the wind speed on screen
  const at = (t) => { const w = cfg.wind; for (let i = 1; i < w.length; i++) if (t <= w[i][0]) return w[i - 1][1] + (w[i][1] - w[i - 1][1]) * (t - w[i - 1][0]) / (w[i][0] - w[i - 1][0]); return w.at(-1)[1]; };
  for (const p of [-.5, .5]) { let lo = 0, bp = 0; add(0, T, (x) => { const v = at(Math.min(x, END)) / 20 * (.85 + .15 * sin(x * 2.3 + p * 4)), c = .02 + .1 * v; lo += c * bp; bp += c * (rnd() - lo - .35 * bp); return bp * v * v * (x > END ? Math.max(.15, 1 - (x - END)) : 1); }, 1.1, p); }
}
for (const [t, name, ...a] of cfg.fx) { if (!FX[name]) throw new Error(`unknown sound ${name}`); FX[name](t, ...a); }
let pk = 1e-9; for (let i = 0; i < N; i++) { const f = Math.min(1, (N - i) / (SR * .9)); L[i] = Math.tanh(L[i] * f * 1.3); R[i] = Math.tanh(R[i] * f * 1.3); pk = Math.max(pk, Math.abs(L[i]), Math.abs(R[i])); }
const out = Buffer.alloc(44 + N * 4); out.write("RIFF", 0); out.writeUInt32LE(36 + N * 4, 4); out.write("WAVEfmt ", 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(2, 22);
out.writeUInt32LE(SR, 24); out.writeUInt32LE(SR * 4, 28); out.writeUInt16LE(4, 32); out.writeUInt16LE(16, 34); out.write("data", 36); out.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) { out.writeInt16LE(Math.round(L[i] / pk * 27000), 44 + i * 4); out.writeInt16LE(Math.round(R[i] / pk * 27000), 46 + i * 4); }
writeFileSync(process.argv[3], out);
