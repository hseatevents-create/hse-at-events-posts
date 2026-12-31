// General social force crowd model (Helbing, Farkas & Vicsek, Nature 2000), same physics as sim.js,
// for any layout: wall segments, routes through gates, people placed in areas or arriving over time.
// Run: node sim2.js cfg.json [out.bin]  -> prints meta JSON.
//
// cfg: { seed, maxT, recordEvery, sinkAfter (m past the last gate, default 2),
//   walls: [[x1,y1,x2,y2], ...],
//   gates: [{ a:[x,y], b:[x,y], n:[nx,ny] (forward), door:true (narrow door: queue fans out in front of it) }],
//   groups: [{ n, rect:[x0,y0,x1,y1] | line:[x1,y1,x2,y2] + rate (people/s) + from (s), v0, v0spread,
//              pre:[min,max] s (uniform) | preMean: s (exponential), route:[gate,...] | routes:[[gate,...],...] (each takes the one whose first gate is nearest) }],
//   measure: [{ rect:[x0,y0,x1,y1] }]  -> density (people/m²) every 0.5 s,
//   call: { at: s, share, route } (a steward calls: that share of the people still inside, those nearest the new exit compared with their own, take the new route),
//   vmax: m/s (speed cap, default 2.0),
//   avoid: true (step aside for oncoming people), noise: m/s per sqrt(s) (random sway) }
import { writeFileSync, readFileSync } from "node:fs";

const P = { m: 80, tau: 0.5, A: 2000, B: 0.08, k: 1.2e5, kappa: 2.4e5, lambda: 0.5, vmax: 2.0, dt: 0.005 };

function rng(seed) { return () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296); }

const cross = (ax, ay, bx, by, cx, cy, dx, dy) => {  // do segments AB and CD intersect?
  const d1 = (dx - cx) * (ay - cy) - (dy - cy) * (ax - cx), d2 = (dx - cx) * (by - cy) - (dy - cy) * (bx - cx);
  const d3 = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax), d4 = (bx - ax) * (dy - ay) - (by - ay) * (dx - ax);
  return d1 * d2 < 0 && d3 * d4 < 0;
};

export function simulate(o) {
  const R = rng(o.seed), G = o.groups, N = G.reduce((s, g) => s + g.n, 0), segs = o.walls, sinkAfter = o.sinkAfter ?? 2;
  const gates = o.gates.map((g) => {
    const [ax, ay] = g.a, [bx, by] = g.b, L = Math.hypot(bx - ax, by - ay);
    return { ...g, mx: (ax + bx) / 2, my: (ay + by) / 2, tx: (bx - ax) / L, ty: (by - ay) / L, half: L / 2, nx: g.n[0], ny: g.n[1] };
  });
  const x = new Float64Array(N), y = new Float64Array(N), vx = new Float64Array(N), vy = new Float64Array(N);
  const r = new Float64Array(N), v0 = new Float64Array(N), start = new Float64Array(N), grp = new Int16Array(N), leg = new Int8Array(N);
  const hx = new Float64Array(N), hy = new Float64Array(N), phase = new Float64Array(N), born = new Float64Array(N);
  const outT = new Float64Array(N).fill(-1), inT = new Float64Array(N).fill(-1), routeOf = new Array(N), active = new Uint8Array(N), gone = new Uint8Array(N);
  const free = (px, py, n, d) => { for (let j = 0; j < n; j++) if (active[j] && !gone[j] && (px - x[j]) ** 2 + (py - y[j]) ** 2 < d * d) return false; return true; };

  let i0 = 0;
  for (const [gi, g] of G.entries()) {
    for (let i = i0; i < i0 + g.n; i++) {
      grp[i] = gi; routeOf[i] = g.route; r[i] = 0.25 + R() * 0.05; v0[i] = g.v0 + (R() - 0.5) * 2 * (g.v0spread ?? 0.15);
      const [p0, p1] = g.pre ?? [0, 0]; start[i] = g.preMean ? -g.preMean * Math.log(1 - R()) : p0 + R() * (p1 - p0); phase[i] = R() * 6.28; born[i] = g.rect ? 0 : (g.from ?? 0) + (i - i0) / g.rate;
      if (g.rect) {  // place without overlap
        const [ax, ay, bx, by] = g.rect;
        for (let tries = 0; ; tries++) {
          if (tries > 2e5) throw new Error("area too full");
          const px = ax + 0.3 + R() * (bx - ax - 0.6), py = ay + 0.3 + R() * (by - ay - 0.6);
          if (free(px, py, N, 0.55)) { x[i] = px; y[i] = py; active[i] = 1; inT[i] = 0; break; }
        }
      }
    }
    i0 += g.n;
  }
  for (let i = 0; i < N; i++) {  // route: the given one, or the one whose first gate is nearest
    const g = G[grp[i]];
    if (g.routes) { const d = (rt) => Math.hypot(gates[rt[0]].mx - x[i], gates[rt[0]].my - y[i]); routeOf[i] = g.routes.reduce((a, b) => (d(b) < d(a) ? b : a)); }
    hx[i] = gates[routeOf[i][0]].nx; hy[i] = gates[routeOf[i][0]].ny;
  }

  const xs = [...segs.flatMap((s) => [s[0], s[2]]), ...gates.flatMap((g) => [g.a[0], g.b[0]])];
  const ys = [...segs.flatMap((s) => [s[1], s[3]]), ...gates.flatMap((g) => [g.a[1], g.b[1]])];
  const cell = 1.2, gx0 = Math.min(...xs) - 6, gy0 = Math.min(...ys) - 6;
  const GW = Math.ceil((Math.max(...xs) + 6 - gx0) / cell), GH = Math.ceil((Math.max(...ys) + 6 - gy0) / cell);
  const head = new Int32Array(GW * GH), next = new Int32Array(N), fx = new Float64Array(N), fy = new Float64Array(N);
  const cellOf = (i) => Math.min(GW - 1, Math.max(0, Math.floor((x[i] - gx0) / cell))) + GW * Math.min(GH - 1, Math.max(0, Math.floor((y[i] - gy0) / cell)));
  const g0 = (z) => (z > 0 ? z : 0);
  const frames = [], dens = (o.measure ?? []).map(() => []);
  const laneS = [];
  let t = 0, nextRec = 0, nextMeas = 0, left = N, lastOut = 0;

  const pairForce = (i, nx, ny, d, rij, dvx, dvy) => {
    const ov = rij - d, tx = -ny, ty = nx;
    const cos = -(nx * hx[i] + ny * hy[i]);  // anisotropy: people react less to what is behind them
    const w = P.lambda + (1 - P.lambda) * (1 + cos) / 2;
    const fn = P.A * Math.exp(ov / P.B) * w + P.k * g0(ov);
    const ft = P.kappa * g0(ov) * (dvx * tx + dvy * ty);
    fx[i] += fn * nx + ft * tx; fy[i] += fn * ny + ft * ty;
  };

  const vmax = o.vmax ?? P.vmax;
  let called = !o.call;
  while (left > 0 && t < o.maxT) {
    if (!called && t >= o.call.at) {
      called = true;
      const e = gates[o.call.route[0]], gain = (i) => { const m = gates[routeOf[i][leg[i]]]; return Math.hypot(m.mx - x[i], m.my - y[i]) - Math.hypot(e.mx - x[i], e.my - y[i]); };
      const inside = [...x.keys()].filter((i) => active[i] && !gone[i] && outT[i] < 0).sort((a, b) => gain(b) - gain(a));
      for (const i of inside.slice(0, Math.round(inside.length * o.call.share))) { routeOf[i] = o.call.route; leg[i] = 0; }
    }
    for (let i = 0; i < N; i++)  // arrivals: step in when the spot is clear
      if (!active[i] && t >= born[i]) {
        const g = G[grp[i]], [ax, ay, bx, by] = g.line, u = R(), px = ax + u * (bx - ax), py = ay + u * (by - ay);
        if (free(px, py, N, 0.6)) { x[i] = px; y[i] = py; active[i] = 1; inT[i] = t; const gt = gates[routeOf[i][0]]; vx[i] = gt.nx * v0[i] * .8; vy[i] = gt.ny * v0[i] * .8; start[i] = t; }
      }
    if (t >= nextRec - 1e-9) {
      const f = new Float32Array(N * 4);
      for (let i = 0; i < N; i++) {
        f[4 * i] = !active[i] || gone[i] ? NaN : x[i]; f[4 * i + 1] = y[i];
        f[4 * i + 2] = Math.atan2(hy[i], hx[i]); f[4 * i + 3] = 0.14 * Math.sin(phase[i]);
      }
      frames.push(f); nextRec += o.recordEvery;
    }
    if (t >= nextMeas - 1e-9) {
      (o.measure ?? []).forEach((m, k) => {
        const [ax, ay, bx, by] = m.rect; let c = 0;
        for (let i = 0; i < N; i++) if (active[i] && !gone[i] && x[i] > ax && x[i] < bx && y[i] > ay && y[i] < by) c++;
        dens[k].push(c / ((bx - ax) * (by - ay)));
      });
      if (o.lanes) {  // lane order: of people within 0.4 m sideways and 3 m along, the share walking the same way (by group)
        const [lx0, lx1] = o.lanes; let same = 0, tot = 0;
        for (let i = 0; i < N; i++) if (active[i] && !gone[i] && x[i] > lx0 && x[i] < lx1)
          for (let j = 0; j < N; j++) if (j !== i && active[j] && !gone[j] && x[j] > lx0 && x[j] < lx1 && Math.abs(y[i] - y[j]) < 0.4 && Math.abs(x[i] - x[j]) < 3) { tot++; if (grp[i] === grp[j]) same++; }
        if (tot) laneS.push(same / tot);
      }
      nextMeas += 0.5;
    }
    head.fill(-1);
    for (let i = 0; i < N; i++) if (active[i] && !gone[i]) { const c = cellOf(i); next[i] = head[c]; head[c] = i; }
    for (let i = 0; i < N; i++) {
      if (!active[i] || gone[i]) continue;
      const route = routeOf[i], e = gates[route[leg[i]]];
      const rx = x[i] - e.mx, ry = y[i] - e.my, s = rx * e.nx + ry * e.ny, lat = rx * e.tx + ry * e.ty;
      let tx, ty;
      if (s < 0) {
        const c = Math.min(Math.max(lat, -e.half + 0.45), e.half - 0.45);
        if (e.door && Math.hypot(rx, ry) > 1.5) [tx, ty] = [e.mx - 0.8 * e.nx, e.my - 0.8 * e.ny];  // queue fans out in front of a door
        else [tx, ty] = [e.mx + c * e.tx + e.nx, e.my + c * e.ty + e.ny];
      } else [tx, ty] = [x[i] + 5 * e.nx + lat * 0.3 * e.tx, y[i] + 5 * e.ny + lat * 0.3 * e.ty];
      let dx = tx - x[i], dy = ty - y[i];
      const dl = Math.hypot(dx, dy) || 1; dx /= dl; dy /= dl;
      if (o.avoid) {
        // step aside early for someone walking towards you (people do this, with a slight preference for one side:
        // Moussaid et al. 2009); without it the bare model locks two-way flow into a solid jam
        let side = 0;
        const ci = Math.floor((x[i] - gx0) / cell), cj = Math.floor((y[i] - gy0) / cell);
        for (let a = ci - 3; a <= ci + 3; a++) for (let b = cj - 3; b <= cj + 3; b++) {
          if (a < 0 || b < 0 || a >= GW || b >= GH) continue;
          for (let j = head[a + GW * b]; j >= 0; j = next[j]) {
            const ax = x[j] - x[i], ay = y[j] - y[i], ahead = ax * dx + ay * dy, l = dx * ay - dy * ax;
            if (j === i || ahead <= 0 || ahead > 3.5 || Math.abs(l) > 0.8 || vx[j] * dx + vy[j] * dy > -0.2) continue;
            side += (Math.abs(l) < 0.1 ? 1 : Math.sign(l)) * (1 - ahead / 3.5);  // >0: step right. Dodge away from them; head-on: one fixed side
          }
        }
        if (side) { const k = Math.max(-0.6, Math.min(0.6, side * 0.5)), ex = dx + k * dy, ey = dy - k * dx, q = Math.hypot(ex, ey); dx = ex / q; dy = ey / q; }
      }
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
      if (!active[i] || gone[i]) continue;
      vx[i] += fx[i] / P.m * P.dt; vy[i] += fy[i] / P.m * P.dt;
      if (o.noise) {  // small random sway (the fluctuation term of Helbing, Farkas & Vicsek, PRL 2000); stops perfectly symmetric deadlocks
        const u = Math.sqrt(-2 * Math.log(1 - R())), th = 6.283185 * R(), k = o.noise * Math.sqrt(P.dt);
        vx[i] += k * u * Math.cos(th); vy[i] += k * u * Math.sin(th);
      }
      const s = Math.hypot(vx[i], vy[i]);
      if (s > vmax) { vx[i] *= vmax / s; vy[i] *= vmax / s; }
      const ox = x[i], oy = y[i];
      x[i] += vx[i] * P.dt; y[i] += vy[i] * P.dt;
      // hard walls: crowd pressure must never squeeze anyone through a wall (forces alone allow it)
      for (const [ax, ay, bx, by] of segs) if (cross(ox, oy, x[i], y[i], ax, ay, bx, by)) {
        x[i] = ox; y[i] = oy; const wl = Math.hypot(bx - ax, by - ay), nx = -(by - ay) / wl, ny = (bx - ax) / wl, vn = vx[i] * nx + vy[i] * ny;
        vx[i] -= vn * nx; vy[i] -= vn * ny; break;
      }
      const sp = Math.min(s, vmax);
      if (sp > 0.1) { const k = Math.min(1, P.dt * 6); hx[i] += (vx[i] / s - hx[i]) * k; hy[i] += (vy[i] / s - hy[i]) * k; }
      const hl = Math.hypot(hx[i], hy[i]) || 1; hx[i] /= hl; hy[i] /= hl;
      phase[i] += sp * P.dt * Math.PI / 0.7;
      // gate passed (within its span): next leg, or out
      const route = routeOf[i], e = gates[route[leg[i]]];
      const rx = x[i] - e.mx, ry = y[i] - e.my, sg = rx * e.nx + ry * e.ny;
      if (sg > 0 && Math.abs(rx * e.tx + ry * e.ty) < e.half + 0.3) {
        if (leg[i] < route.length - 1) leg[i]++;
        else if (outT[i] < 0) { outT[i] = t; lastOut = t; }
      }
      if (outT[i] >= 0 && sg > sinkAfter) { gone[i] = 1; left--; }
    }
    t += P.dt;
  }
  const byGroup = G.map((_, k) => [...outT].filter((v, i) => grp[i] === k));
  return { frames, grp: [...grp], outT: [...outT], inT: [...inT], start: [...start], total: lastOut, times: byGroup.map((v) => Math.max(...v)), done: left === 0,
    density: dens.map((d) => ({ peak: Math.max(0, ...d), series: d })), lanes: laneS.length ? laneS.reduce((a, b) => a + b) / laneS.length : null };
}

if (process.argv[1] && process.argv[1].endsWith("sim2.js")) {
  const [cfgPath, outPath] = process.argv.slice(2);
  const o = JSON.parse(readFileSync(cfgPath, "utf8"));
  const res = simulate(o), N = res.grp.length;
  if (outPath) {
    // positions in cm and angles in milli-radians as int16; NaN (not in view) -> -32768
    const q = new Int16Array(res.frames.length * N * 4);
    res.frames.forEach((f, k) => f.forEach((v, j) => { q[k * N * 4 + j] = Number.isNaN(v) ? -32768 : Math.round(v * (j % 4 < 2 ? 100 : 1000)); }));
    writeFileSync(outPath, Buffer.from(q.buffer));
  }
  const { frames, ...meta } = res;
  console.log(JSON.stringify({ ...meta, nFrames: frames.length }));
}
