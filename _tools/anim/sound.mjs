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
};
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
};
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
};
BEDS[cfg.bed]();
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
