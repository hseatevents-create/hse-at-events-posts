"""Queue model for sim23 onwards (toilets, bag search): people of different kinds, groups of service points, one line per group.
Same record format as sim2.js. cfg: n, rate (arrivals per minute), kinds: [(share, shortest, longest service in s)],
groups: [{x: [service points], kinds: [who may use it]}]; people join the allowed line with the fewest people per service point."""
import math, random, struct

STEP, WALK, DT = .85, 1.3, .1


def simulate(c, seed, rec=None):
    R, n, G = random.Random(seed), c["n"], c["groups"]
    arr, t = [], 0
    for _ in range(n):
        t += R.expovariate(c["rate"] / 60); arr.append(t)
    kind = [k for k, (s, _, _) in enumerate(c["kinds"]) for _ in range(round(n * s))][:n]
    kind += [0] * (n - len(kind)); R.shuffle(kind)
    need = [R.uniform(*c["kinds"][k][1:]) for k in kind]
    P = [{"x": 7 + R.uniform(-3, 3), "y": 17.5, "s": "new", "h": -1.57, "ph": R.random() * 6} for _ in range(n)]
    lines, at = [[] for _ in G], [[None] * len(g["x"]) for g in G]

    def spot(g, j):  # place j in the line of group g: a snake as wide as its service points
        xs = G[g]["x"]; w = max(1, int((xs[-1] - xs[0]) / STEP) + 1) if len(xs) > 1 else 1
        r, q = divmod(j, w)
        x0 = (xs[0] + xs[-1]) / 2 - (w - 1) * STEP / 2
        return x0 + STEP * (q if r % 2 == 0 else w - 1 - q), (4.6 if w > 1 else 2.2 + STEP) + (1.2 if w > 1 else STEP) * r
    start, end, frames, t, nxt = [None] * n, [None] * n, [], 0, 0
    while any(p["s"] != "gone" for p in P):
        for i, p in enumerate(P):
            if p["s"] == "new" and t >= arr[i]:
                ok = [g for g in range(len(G)) if kind[i] in G[g]["kinds"]]
                g = min(ok, key=lambda g: (len(lines[g]) + sum(a is not None for a in at[g])) / len(at[g]))
                lines[g].append(i); p.update(s="line", g=g)
        for g, a in enumerate(at):
            for k in range(len(a)):
                if a[k] is None and lines[g]:
                    a[k] = i = lines[g].pop(0); P[i].update(s="at", k=k)
        goal = {i: spot(g, j) for g, q in enumerate(lines) for j, i in enumerate(q)}
        for i, p in enumerate(P):
            if p["s"] in ("new", "gone"):
                continue
            if p["s"] == "at":
                go = (G[p["g"]]["x"][p["k"]], 2.2)
                if start[i] is None and math.hypot(p["x"] - go[0], p["y"] - go[1]) < .05: start[i] = t
                if start[i] is not None and t >= start[i] + need[i]:
                    end[i] = t; at[p["g"]][p["k"]] = None; p["s"] = "off"
            if p["s"] == "off": go = (-1.5 if p["x"] < 7 else 15.5, 2.9) if c.get("aside") else (p["x"], -2.5)  # past the cabins to the side, or straight on through the gate
            elif p["s"] == "line": go = goal[i]
            dx, dy = go[0] - p["x"], go[1] - p["y"]; d = math.hypot(dx, dy)
            if d > 1e-6:
                m = min(d, WALK * DT); p["x"] += dx / d * m; p["y"] += dy / d * m; p["ph"] += m * 4.5; p["h"] = math.atan2(dy, dx)
            if d < .05:
                p["h"] = -1.57
                if p["s"] == "off": p["s"] = "gone"
        if rec and t >= nxt - 1e-9:
            frames.append([v for p in P for v in ((-32768, 0, 0, 0) if p["s"] in ("new", "gone") else (round(p["x"] * 100), round(p["y"] * 100), round(p["h"] * 1000), round(140 * math.sin(p["ph"]))))]); nxt += rec
        t += DT
        assert t < 9000
    wait = [s - a for s, a in zip(start, arr)]
    per = lambda f: [f([w for w, k in zip(wait, kind) if k == q]) for q in range(len(c["kinds"]))]
    return {"grp": [0] * n, "kind": kind, "inT": arr, "start": start, "outT": end, "total": max(start), "done": True, "avg": sum(wait) / n, "worst": max(wait),
            "avgK": per(lambda w: sum(w) / len(w)), "worstK": per(max), "bin": b"".join(struct.pack(f"<{4 * n}h", *f) for f in frames)}


if __name__ == "__main__":
    W, M = (.5, 60, 120), (.5, 40, 80)  # cabin times: women about 1.5 times as long as men
    xs = [1 + 12 * i / 11 for i in range(12)]
    sep = lambda k: [{"x": xs[:k], "kinds": [0]}, {"x": xs[k:], "kinds": [1]}]
    T = {"6+6": sep(6), "7+5": sep(7), "8+4": sep(8), "12 shared": [{"x": xs, "kinds": [0, 1]}]}
    L = [2, 4.5, 7, 9.5, 12]
    lanes = lambda b: [{"x": [x], "kinds": [0, 1] if b is None else [0] if j < b else [1]} for j, x in enumerate(L)]
    show = lambda r: [round(v) for v in (r["avg"], *r["avgK"], *r["worstK"], r["total"])]
    for s in (7, 1, 2, 3, 4, 5):
        print("toilets", s, {k: show(simulate({"n": 110, "rate": 10.5, "kinds": [W, M], "groups": g}, s)) for k, g in T.items()})
        print("bags   ", s, {k: show(simulate({"n": 120, "rate": 17, "kinds": [(.4, 25, 45), (.6, 5, 9)], "groups": lanes(b)}, s)) for k, b in (("mixed", None), ("3+2", 3), ("4+1", 4))})
