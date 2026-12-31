"""Bar queue model for sim22: 5 bartenders, the same customers and the same orders, either one shared line or five separate lines.
Writes the same record format as sim2.js. People join the shortest line and stay in it; service starts when the customer reaches the bar."""
import math, random, struct

BAR = [2, 4.5, 7, 9.5, 12]
STEP, WALK, DT = .85, 1.3, .1


def snake(k):
    """Place k in the shared line: rows of 10, turning at each end."""
    r, c = divmod(k, 10)
    return (3.2 + .85 * c if r % 2 == 0 else 10.85 - .85 * c), 4.6 + 1.25 * r


def simulate(shared, seed, rec=None, n=60):
    R = random.Random(seed)
    t, arr = 0, []
    for _ in range(n):
        t += R.expovariate(7.5 / 60)
        arr.append(t)
    need = [R.uniform(90, 150) if R.random() < .2 else R.uniform(20, 40) for _ in range(n)]  # one order in five is a big round
    P = [{"x": 7 + R.uniform(-1, 1), "y": 17.5, "s": "new", "h": -1.57, "ph": R.random() * 6} for _ in range(n)]
    lines = [[] for _ in range(1 if shared else 5)]
    at, start, end, frames, t, nxt = [None] * 5, [None] * n, [None] * n, [], 0, 0
    while any(p["s"] != "gone" for p in P):
        for i, p in enumerate(P):
            if p["s"] == "new" and t >= arr[i]:
                k = 0 if shared else min(range(5), key=lambda k: len(lines[k]) + (at[k] is not None))
                lines[k].append(i); p["s"] = "line"
        for k in range(5):
            q = lines[0 if shared else k]
            if at[k] is None and q:
                at[k] = i = q.pop(0); P[i].update(s="bar", k=k)
        goal = {i: (snake(j) if shared else (BAR[k], 2.2 + STEP * (j + 1))) for k, q in enumerate(lines) for j, i in enumerate(q)}
        for i, p in enumerate(P):
            if p["s"] in ("new", "gone"):
                continue
            if p["s"] == "bar":
                g = (BAR[p["k"]], 2.2)
                if start[i] is None and math.hypot(p["x"] - g[0], p["y"] - g[1]) < .05:
                    start[i] = t
                if start[i] is not None and t >= start[i] + need[i]:
                    end[i] = t; at[p["k"]] = None; p["s"] = "off"; p["side"] = -1 if p["k"] < 2 or (p["k"] == 2 and i % 2) else 1
            if p["s"] == "off":  # leave along the bar, then out of view at the side
                g = (7 + p["side"] * 8.5, 2.6)
            elif p["s"] == "line":
                g = goal[i]
            dx, dy = g[0] - p["x"], g[1] - p["y"]
            d = math.hypot(dx, dy)
            if d > 1e-6:
                m = min(d, WALK * DT); p["x"] += dx / d * m; p["y"] += dy / d * m; p["ph"] += m * 4.5
                p["h"] = math.atan2(dy, dx)
            if d < .05:
                p["h"] = -1.57
                if p["s"] == "off":
                    p["s"] = "gone"
        if rec and t >= nxt - 1e-9:
            frames.append([v for p in P for v in ((-32768, 0, 0, 0) if p["s"] in ("new", "gone") else (round(p["x"] * 100), round(p["y"] * 100), round(p["h"] * 1000), round(140 * math.sin(p["ph"]))))])
            nxt += rec
        t += DT
        assert t < 7200
    wait = [s - a for s, a in zip(start, arr)]
    passed = sum(any(arr[j] > arr[i] and start[j] < start[i] - 10 for j in range(n)) for i in range(n))  # someone who came later was served first, by more than 10 s
    return {"grp": [0] * n, "inT": arr, "start": start, "outT": end, "total": max(end), "done": True, "avg": sum(wait) / n, "worst": max(wait), "passed": passed,
            "bin": b"".join(struct.pack(f"<{4 * n}h", *f) for f in frames)}


if __name__ == "__main__":  # check: same customers, one shared line serves in order of arrival and has the shorter longest wait
    for s in (7, 1, 2, 3, 4, 5):
        a, b = simulate(False, s), simulate(True, s)
        assert b["worst"] < a["worst"] and b["passed"] < a["passed"], s
        print(s, [round(r[k]) for r in (a, b) for k in ("avg", "worst", "passed", "total")])
