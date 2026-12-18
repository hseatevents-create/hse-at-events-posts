// Crowd evacuation with the social force model (Helbing, Farkas & Vicsek, Nature 2000).
// Deterministic (seeded). Run with Node: node sim.js scenario.json out.bin  -> prints meta JSON.
// Units: metres, seconds, kg. Room is W x H; exits are gaps {side: "bottom"|"right", a, b} in the bottom (y = H) or right (x = W) wall.
import { writeFileSync, readFileSync } from "node:fs";

const P = { m: 80, tau: 0.5, A: 2000, B: 0.08, k: 1.2e5, kappa: 2.4e5, lambda: 0.5, vmax: 2.0, dt: 0.005 };

function rng(seed) { return () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296); }

export function simulate(o) {
  const R = rng(o.seed), N = o.n, W = o.W, H = o.H, exits = o.exits;
  const x = new Float64Array(N), y = new Float64Array(N), vx = new Float64Array(N), vy = new Float64Array(N);
  const r = new Float64Array(N), v0 = new Float64Array(N), start = new Float64Array(N), goal = new Int8Array(N);
  const hx = new Float64Array(N), hy = new Float64Array(N), phase = new Float64Array(N);
  const outT = new Float64Array(N).fill(-1), outDoor = new Int8Array(N).fill(-1), gone = new Uint8Array(N);

  // place people without overlap in the audience area
  for (let i = 0, tries = 0; i < N; tries++) {
    if (tries > 2e6) throw new Error("room too full");
    const px = 0.4 + R() * (W - 0.8), py = o.top + 0.4 + R() * (H - o.top - 0.8);
    let ok = true;
    for (let j = 0; j < i && ok; j++) ok = (px - x[j]) ** 2 + (py - y[j]) ** 2 > 0.55 ** 2;
    if (!ok) continue;
    x[i] = px; y[i] = py; r[i] = 0.25 + R() * 0.05; v0[i] = o.v0 + (R() - 0.5) * 2 * o.v0spread;
    start[i] = R() * o.preMove;
    const dist = exits.map((e) => (e.side === "bottom" ? Math.hypot(px - (e.a + e.b) / 2, py - H) : Math.hypot(px - W, py - (e.a + e.b) / 2)));
    goal[i] = o.choice === "nearest" ? (dist[0] <= dist[1] ? 0 : 1) : R() < o.shares[0] ? 0 : 1; hx[i] = 0; hy[i] = -1; phase[i] = R() * 6.28;
    i++;
  }

  // walls as segments: top, sides, bottom with gaps for the exits (+ short door jambs outside)
  const segs = [[0, 0, W, 0], [0, 0, 0, H]];
  const wall = (side, len, mk) => {
    let c = 0;
    for (const e of exits.filter((e) => e.side === side).sort((p, q) => p.a - q.a)) { segs.push(mk(c, e.a)); c = e.b; }
    segs.push(mk(c, len));
  };
  wall("bottom", W, (p, q) => [p, H, q, H]);
  wall("right", H, (p, q) => [W, p, W, q]);
  for (const e of exits) for (const v of [e.a, e.b])  // short door jambs outside
    segs.push(e.side === "bottom" ? [v, H, v, H + 0.3] : [W, v, W + 0.3, v]);
  const gap = (side, v) => exits.findIndex((e) => e.side === side && v > e.a && v < e.b);

  const cell = 1.2, gx0 = -2, gy0 = -2, GW = Math.ceil((W + o.outside + 4) / cell), GH = Math.ceil((H + o.outside + 4) / cell);
  const head = new Int32Array(GW * GH), next = new Int32Array(N);
  const fx = new Float64Array(N), fy = new Float64Array(N);
  const g = (z) => (z > 0 ? z : 0);
  const frames = [], recEvery = o.recordEvery;
  let t = 0, nextRec = 0, left = N;

  const pairForce = (i, nx, ny, d, rij, dvx, dvy) => {
    const ov = rij - d, tx = -ny, ty = nx;
    // anisotropy: people react less to what is behind them
    const cos = -(nx * hx[i] + ny * hy[i]);
    const w = P.lambda + (1 - P.lambda) * (1 + cos) / 2;
    const fn = P.A * Math.exp(ov / P.B) * w + P.k * g(ov);
    const ft = P.kappa * g(ov) * (dvx * tx + dvy * ty);
    fx[i] += fn * nx + ft * tx; fy[i] += fn * ny + ft * ty;
  };

  while (left > 0 && t < o.maxT) {
    if (t >= nextRec - 1e-9) {
      const f = new Float32Array(N * 4);
      for (let i = 0; i < N; i++) {
        f[4 * i] = gone[i] ? NaN : x[i]; f[4 * i + 1] = y[i];
        f[4 * i + 2] = Math.atan2(hy[i], hx[i]); f[4 * i + 3] = 0.14 * Math.sin(phase[i]);
      }
      frames.push(f); nextRec += recEvery;
    }
    head.fill(-1);
    for (let i = 0; i < N; i++) {
      if (gone[i]) continue;
      const c = Math.floor((x[i] - gx0) / cell) + GW * Math.floor((y[i] - gy0) / cell);
      next[i] = head[c]; head[c] = i;
    }
    for (let i = 0; i < N; i++) {
      if (gone[i]) continue;
      // desired direction: to the nearest usable point of the chosen door, then straight away from the room
      let tx, ty;
      const e = exits[goal[i]];
      const c = Math.min(Math.max(e.side === "bottom" ? x[i] : y[i], e.a + 0.45), e.b - 0.45), mid = (e.a + e.b) / 2;
      // far from the door: head for the space just in front of it (a queue fans out around the door, as in real crowds);
      // close to it: walk straight through the nearest usable part of the opening
      const far = e.side === "bottom" ? Math.hypot(x[i] - mid, y[i] - H) > 1.5 : Math.hypot(x[i] - W, y[i] - mid) > 1.5;
      if (y[i] < H && x[i] < W) [tx, ty] = e.side === "bottom" ? (far ? [mid, H - 0.8] : [c, H + 1]) : (far ? [W - 0.8, mid] : [W + 1, c]);
      else if (y[i] >= H) [tx, ty] = [x[i] + (x[i] - mid) * 0.3, y[i] + 5];
      else [tx, ty] = [x[i] + 5, y[i] + (y[i] - mid) * 0.3];
      let dx = tx - x[i], dy = ty - y[i];
      const dl = Math.hypot(dx, dy) || 1; dx /= dl; dy /= dl;
      const want = t >= start[i] ? v0[i] : 0;
      fx[i] = P.m * (want * dx - vx[i]) / P.tau; fy[i] = P.m * (want * dy - vy[i]) / P.tau;
      const ci = Math.floor((x[i] - gx0) / cell), cj = Math.floor((y[i] - gy0) / cell);
      for (let a = ci - 1; a <= ci + 1; a++) for (let b = cj - 1; b <= cj + 1; b++) {
        if (a < 0 || b < 0 || a >= GW || b >= GH) continue;
        for (let j = head[a + GW * b]; j >= 0; j = next[j]) {
          if (j === i) continue;
          const ddx = x[i] - x[j], ddy = y[i] - y[j], d = Math.hypot(ddx, ddy);
          if (d > 1.2 || d < 1e-6) continue;
          pairForce(i, ddx / d, ddy / d, d, r[i] + r[j], vx[j] - vx[i], vy[j] - vy[i]);
        }
      }
      for (const [ax, ay, bx, by] of segs) {
        const sx = bx - ax, sy = by - ay, L2 = sx * sx + sy * sy;
        const u = Math.min(1, Math.max(0, ((x[i] - ax) * sx + (y[i] - ay) * sy) / L2));
        const ddx = x[i] - (ax + u * sx), ddy = y[i] - (ay + u * sy), d = Math.hypot(ddx, ddy);
        if (d > 1.0 || d < 1e-6) continue;
        pairForce(i, ddx / d, ddy / d, d, r[i], -vx[i], -vy[i]);
      }
    }
    for (let i = 0; i < N; i++) {
      if (gone[i]) continue;
      vx[i] += fx[i] / P.m * P.dt; vy[i] += fy[i] / P.m * P.dt;
      const s = Math.hypot(vx[i], vy[i]);
      if (s > P.vmax) { vx[i] *= P.vmax / s; vy[i] *= P.vmax / s; }
      const inside = y[i] < H && x[i] < W;
      x[i] += vx[i] * P.dt; y[i] += vy[i] * P.dt;
      if (inside) {
        // hard walls: crowd pressure must never squeeze anyone through a wall (forces alone allow it)
        x[i] = Math.max(x[i], 0.05); y[i] = Math.max(y[i], 0.05);
        if (y[i] >= H && gap("bottom", x[i]) < 0) { y[i] = H - 0.01; if (vy[i] > 0) vy[i] = 0; }
        if (x[i] >= W && gap("right", y[i]) < 0) { x[i] = W - 0.01; if (vx[i] > 0) vx[i] = 0; }
        if (outT[i] < 0 && (y[i] >= H || x[i] >= W)) { outT[i] = t; outDoor[i] = y[i] >= H ? gap("bottom", x[i]) : gap("right", y[i]); }
      }
      const sp = Math.min(s, P.vmax);
      if (sp > 0.1) { const k = Math.min(1, P.dt * 6); hx[i] += (vx[i] / s - hx[i]) * k; hy[i] += (vy[i] / s - hy[i]) * k; }
      const hl = Math.hypot(hx[i], hy[i]) || 1; hx[i] /= hl; hy[i] /= hl;
      phase[i] += sp * P.dt * Math.PI / 0.7;
      if (y[i] > H + o.outside || x[i] > W + o.outside) { gone[i] = 1; left--; }
    }
    t += P.dt;
  }
  const times = exits.map((_, d) => Math.max(0, ...[...outT].filter((v, i) => outDoor[i] === d)));
  const counts = exits.map((_, d) => [...outDoor].filter((v) => v === d).length);
  // saturated flow through the main door: middle 60% of its crossings
  const ts = [...outT].filter((v, i) => outDoor[i] === 0).sort((a, b) => a - b);
  const lo = ts[Math.floor(ts.length * .2)], hi = ts[Math.floor(ts.length * .8)];
  const flow = (ts.length * .6) / (hi - lo) / (exits[0].b - exits[0].a);
  return { frames, goal: [...goal], outT: [...outT], outDoor: [...outDoor], times, counts, total: t, flowPerMetrePerMin: flow * 60, done: left === 0 };
}

if (process.argv[1] && process.argv[1].endsWith("sim.js")) {
  const [cfgPath, outPath] = process.argv.slice(2);
  const o = JSON.parse(readFileSync(cfgPath, "utf8"));
  const res = simulate(o);
  if (outPath) {
    // positions in cm and angles in milli-radians as int16; NaN (left the view) -> -32768
    const q = new Int16Array(res.frames.length * o.n * 4);
    res.frames.forEach((f, k) => f.forEach((v, j) => {
      q[k * o.n * 4 + j] = Number.isNaN(v) ? -32768 : Math.round(v * (j % 4 < 2 ? 100 : 1000));
    }));
    writeFileSync(outPath, Buffer.from(q.buffer));
  }
  const { frames, ...meta } = res;
  console.log(JSON.stringify({ ...meta, nFrames: frames.length }));
}
