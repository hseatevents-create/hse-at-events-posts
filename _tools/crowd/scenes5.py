"""Second batch of layouts for make4.py (sim23 onwards). Same conventions as scenes4.py: y grows towards the camera."""
from scenes4 import CAM, MODEL, OUT, box, clock, pillar, slower


def rect(x0, y0, x1, y1):
    return [[x0, y0, x1, y0], [x1, y0, x1, y1], [x1, y1, x0, y1], [x0, y1, x0, y0]]


def base(walls, gates, groups, **k):
    return {"seed": 7, "maxT": 900, "walls": walls, "gates": gates, "groups": groups, "noise": .2, "sinkAfter": 3, **k}


def route_block(blocks, gap=None, n=200, W=6, L=20):
    """People leave along a W m wide route; blocks = extra walls in it, gap = [x0, x1, y] left free beside them."""
    walls = [[0, -14, 0, L], [W, -14, W, L], [0, -14, W, -14]] + list(blocks)
    gates = [{"a": [0, L], "b": [W, L], "n": [0, 1]}] + ([{"a": [gap[0], gap[2]], "b": [gap[1], gap[2]], "n": [0, 1]}] if gap else [])
    return base(walls, gates, [{"n": n, "rect": [0, -14, W, 7], "v0": 1.3, "pre": [0, 4], "route": [1, 0] if gap else [0]}])


def queue_across(xs, y):
    return [w for x in xs for w in pillar(x, y, .27, 6)]


def seats(both, rows=12, per=12):
    """Rows of chairs, 1.0 m apart, `per` people in each; a 1.4 m aisle on the right only, or one on each side."""
    W, x0, x1, H = 11.6, 1.6, 10, rows + 2.5
    left = 0 if both else x0 - .2
    walls = [[left, -.5, left, H], [W, -.5, W, H], [left, -.5, W, -.5], [left, H, 4.6, H], [7, H, W, H]]
    gates = [{"a": [4.6, H], "b": [7, H], "n": [0, 1], "door": True}, {"a": [x1 + .1, rows + .3], "b": [W, rows + .3], "n": [0, 1]}, {"a": [0, rows + .3], "b": [x0 - .1, rows + .3], "n": [0, 1]}]
    gr = []
    for y in range(rows):
        walls.append([x0, y + 1, x1, y + 1])
        gates += [{"a": [x1, y], "b": [x1, y + 1], "n": [1, 0]}, {"a": [x0, y], "b": [x0, y + 1], "n": [-1, 0]}]
        r = len(gates) - 2
        for k in range(per):  # one person in front of every chair
            a, w = x0 + k * (x1 - x0) / per, (x1 - x0) / per
            left_half = both and k < per // 2
            gr.append({"n": 1, "rect": [a, y, a + w, y + 1], "v0": 1.3, "pre": [0, 4], "route": [r + 1, 2, 0] if left_half else [r, 1, 0]})
    return base(walls, gates, gr)


def second_gate(at, n=260, rate=3.0):
    """People arrive at a fence with two 1.2 m gates; the second one opens after `at` seconds (None = never)."""
    walls, gates = box(14, 16, [("bottom", 3.4, 4.6), ("bottom", 9.4, 10.6)])
    a = n if at is None else round(at * rate)
    gr = [{"n": a, "line": [2, .5, 12, .5], "rate": rate, "v0": 1.3, "route": [0]}] if a else []
    for k, x in ((0, 2), (1, 7)):  # everyone who comes later takes the nearer gate
        if a < n: gr.append({"n": (n - a) // 2, "line": [x, .5, x + 5, .5], "rate": rate / 2, "from": at, "v0": 1.3, "route": [k]})
    c = base(walls, gates, gr, measure=[{"rect": [2, 13, 6, 16]}, {"rect": [0, 0, 14, 16]}])
    if at: c["call"] = {"at": at, "share": .5, "route": [1]}
    return c


def fence_outside(d, n=250):
    """A 5 m fence stands `d` m outside a 2 m exit; people have to turn left or right behind the door."""
    walls, gates = box(14, 16, [("bottom", 6, 8)])
    if d:
        walls = walls + [[4.5, 16 + d, 9.5, 16 + d]]
        gates = gates + [{"a": [4.6, 16], "b": [4.6, 16 + d], "n": [-1, 0]}, {"a": [9.4, 16], "b": [9.4, 16 + d], "n": [1, 0]}]
    gr = [{"n": n // 2, "rect": r, "v0": 1.3, "pre": [0, 4], "route": [0, k] if d else [0]} for k, r in ((1, [0, 0, 7, 12.8]), (2, [7, 0, 14, 12.8]))]
    return base(walls, gates, gr)


def turn(corner, W=2.4, n=220):
    """A hall with a W m wide exit corridor behind the door: straight on, or with one right-angle turn after 4 m. Same length."""
    a, b = 7 - W / 2, 7 + W / 2
    walls = [[0, 0, 0, 14], [14, 0, 14, 14], [0, 14, a, 14], [b, 14, 14, 14], [0, 0, 14, 0]]
    gates = [{"a": [a, 14], "b": [b, 14], "n": [0, 1], "door": True}]
    if corner:
        walls += [[a, 14, a, 18 + W], [b, 14, b, 18], [a, 18 + W, b + 7, 18 + W], [b, 18, b + 7, 18]]
        gates += [{"a": [b, 18], "b": [b, 18 + W], "n": [1, 0]}, {"a": [b + 7, 18], "b": [b + 7, 18 + W], "n": [1, 0]}]
    else:
        walls += [[a, 14, a, 26], [b, 14, b, 26]]
        gates.append({"a": [a, 26], "b": [b, 26], "n": [0, 1]})
    return base(walls, gates, [{"n": n, "rect": [0, 0, 14, 11], "v0": 1.3, "pre": [0, 4], "route": list(range(len(gates)))}])


def bolted(half):
    walls, gates = box(14, 16, [("bottom", 5.5, 7 if half else 8.5)])
    return base(walls, gates, [{"n": 250, "rect": [0, 0, 14, 12.8], "v0": 1.3, "pre": [0, 4], "route": [0]}], sinkAfter=5)


# ---------------------------------------------------------------- the videos
NOT = "Not an assessment of a real venue."
LANES = [2, 4.5, 7, 9.5, 12]
WAITCAM = {"x": 7, "y": 6.0, "nx": 7, "ny": 4.8, "d": 19.5, "p": .8, "zoom": .78}


def waiting(m):
    """The most people inside the fence at one moment."""
    n = top = 0
    for _, d in sorted([(t, 1) for t in m["inT"]] + [(t, -1) for t in m["outT"]]):
        n += d
        top = max(top, n)
    return top


def one_aisle():
    row = lambda a: [[a, y + .93, 10, y + 1.07, .45] for y in range(12)]
    b = {"all": True, "speed": 9, "doors": [[5.8, 14.5, 2.4, 1]], "signs": [[9.2, 14.5, 1.5, "EXIT"]], "boxes": row(1.6)}
    w = lambda c: [v for v in c["walls"] if not (v[1] == v[3] and v[0] == 1.6 and v[2] == 10)]
    return {"title": ["12 rows of chairs.", "One aisle or two?"], "bed": "light", "tune": 0, "floor": [[0, -.5, 11.6, 14.5]], "cam": {"x": 5.8, "y": 8.0, "nx": 5.8, "ny": 11.5, "d": 23.5, "p": .8, "zoom": .55},
            "runs": [dict(b, name="Aisle on one side", cfg=seats(False), walls=w(seats(False)), t0=5, tone="bad", caps=[[0, "144 people, 12 chairs in a row"], [30, "Everyone walks past up to 11 chairs"]]),
                     dict(b, name="Aisle on both sides", cfg=seats(True), walls=w(seats(True)), t0=3, tone="good", caps=[[0, "Same people, same chairs, second aisle"]])],
            "check": lambda v, res: slower(v[1], v[0], 1.3),
            "lesson": "With an aisle at one end, UK guidance allows <b>7 to 12 chairs in a row</b>. With an aisle at both ends, twice as many.", "ask": "How many chairs are in your longest row?",
            "small": MODEL + "Rows 1 m apart, aisles 1.4 m, one 2.4 m exit. The 7 to 12 depends on the space between the rows. " + NOT}


def half_door():
    b = {"speed": 11, "signs": [[10.6, 16, 1.5, "EXIT"]]}
    return {"title": ["Half of the double door", "is bolted. So what?"], "bed": "light", "tune": 1, "floor": [OUT], "cam": CAM,
            "runs": [dict(b, name="Both halves open", cfg=bolted(False), doors=[[7, 16, 3, 1]], t0=8, tone="good", caps=[[0, "250 people, a 3 m double door"]]),
                     dict(b, name="One half bolted", cfg=bolted(True), doors=[[6.25, 16, 1.5, 1]], boxes=[[7, 15.86, 8.5, 16.14, 2.0]], t0=10, tone="bad", caps=[[0, "Somebody forgot the bolt on one half"], [75, "Half the door. More than twice the time"]], notes=[{"x": 7.9, "y": 16, "z": 2.7, "t0": 14, "t1": 120, "text": "BOLTED"}])],
            "check": lambda v, res: slower(v[0], v[1], 1.9),
            "lesson": "A door only counts for <b>the part that opens</b>. Check every bolt before the public comes in.", "ask": "Who checks the bolts at your venue?",
            "small": MODEL + "Narrow doors jam more in this model than in most tests with calm people, where the time grows roughly in line with the width. " + NOT}


def merch_stand():
    b = {"speed": 6, "signs": [[7.5, 16.5, 1.5, "EXIT"]], "doors": [[3, 20, 6, 1]]}
    clear = route_block([])["walls"]
    return {"title": ["One merch stand.", "Twice the time to get out."], "bed": "light", "tune": 2, "floor": [[0, -14, 6, 20], [-4.2, 8.6, 0, 12.4]], "cam": {"x": 2.6, "y": 10.5, "nx": 3, "ny": 12, "d": 22, "p": .8, "zoom": .6},
            "runs": [dict(b, name="Stand on the route", cfg=route_block(rect(0, 9, 3.6, 12), [3.6, 6, 9.2]), walls=clear, boxes=[[0, 9, 3.6, 12, 1.1]], t0=4, speed=8, tone="bad", caps=[[0, "200 people walk out along a 6 m route"], [28, "The stand leaves them 2.4 m"]], notes=[{"x": 1.8, "y": 10.5, "z": 1.6, "t0": 5, "t1": 80, "text": "T-SHIRTS"}]),
                     dict(b, name="Stand beside the route", cfg=route_block([]), walls=clear, boxes=[[-4.0, 9, -.4, 12, 1.1]], t0=2, speed=5, tone="good", caps=[[0, "Same stand, moved off the route"]], notes=[{"x": -2.2, "y": 10.5, "z": 1.6, "t0": 2, "t1": 80, "text": "T-SHIRTS"}])],
            "check": lambda v, res: slower(v[1], v[0], 1.9),
            "lesson": "A route is only as wide as <b>its narrowest point</b>. Put stands beside the way out, never on it.", "ask": "What is standing on your exit route right now?",
            "small": MODEL + "Nobody stops to buy here; real customers would take even more space. " + NOT}


def fence():
    f = lambda d: dict(name=f"Fence {d} m away", cfg=fence_outside(d), walls=box(14, 16, [("bottom", 6, 8)])[0], boxes=[[4.5, 15.93 + d, 9.5, 16.07 + d, 1.05]])
    b = {"all": True, "speed": 13, "doors": [[7, 16, 2, 1]], "signs": [[10.2, 16, 1.5, "EXIT"]], "walls": box(14, 16, [("bottom", 6, 8)])[0]}
    return {"title": ["The exit is open.", "The fence is the problem."], "bed": "light", "tune": 3, "floor": [OUT], "cam": dict(CAM, y=10.4, ny=15),
            "runs": [{**b, **f(1), "t0": 10, "tone": "bad", "caps": [[0, "250 people. A fence 1 m outside the door"], [60, "Everyone has to stop and turn"]]},
                     {**b, **f(3), "t0": 10, "tone": "mid", "caps": [[0, "Move the fence to 3 m"]]},
                     dict(b, name="No fence", cfg=fence_outside(0), t0=10, tone="good", caps=[[0, "And with nothing in front of the door"]])],
            "check": lambda v, res: slower(v[1], v[0], 1.15) and slower(v[2], v[1], 1.05),
            "lesson": "People need <b>open space behind the door</b>, not only the door. Look at the exit from the outside too.", "ask": "Have you walked out of your own fire exit?",
            "small": MODEL + "A 5 m long fence across a 2 m exit. Half of the people turn left, half turn right. " + NOT}


def open_second():
    b = {"all": True, "stamp": "UP TO {} WAITING", "speed": 14, "signs": [[6.6, 16, 1.5, "GATE 1"]]}
    both = {"doors": [[4, 16, 1.2, 1], [10, 16, 1.2, 1]], "signs": [[6.6, 16, 1.5, "GATE 1"], [12.6, 16, 1.5, "GATE 2"]]}
    shut = {"boxes": [[9.4, 15.86, 10.6, 16.14, 1.1]]}
    return {"title": ["When do you open", "the second gate?"], "bed": "light", "tune": 4, "floor": [OUT], "cam": CAM,
            "runs": [dict(b, name="Gate 2 stays shut", cfg=second_gate(None), doors=[[4, 16, 1.2, 1]], t0=25, speed=20, tone="bad", caps=[[0, "260 people arrive, 3 every second"], [95, "One gate lets in fewer than that"], [160, "The number: most people waiting"]], **shut),
                     dict(b, name="Opens after 1 minute", cfg=second_gate(60), t0=20, tone="mid", caps=[[0, "The queue is already long"], [60, "Now gate 2 opens"]], notes=[{"x": 10, "y": 15, "t0": 60, "t1": 85, "text": "OPEN"}], **both),
                     dict(b, name="Open from the start", cfg=second_gate(0), t0=14, tone="good", caps=[[0, "Both gates open from the start"]], **both)],
            "score": waiting, "fmt": str, "live": "count", "check": lambda v, res: slower(v[1], v[0], 1.15) and slower(v[2], v[1], 1.25),
            "extra": lambda res: ["all through after: " + ", ".join(f"{clock(min(m['total'] for m in r))} to {clock(max(m['total'] for m in r))} (shown {clock(r[0]['total'])})" for r in res)],
            "lesson": "A queue that is already there <b>does not disappear</b> when you open a gate. Open it before you need it.", "ask": "Who decides at your gate, and when?",
            "small": MODEL + "Numbers: the most people in front of the gates at one time. Two gates 1.2 m wide, no ticket check. " + NOT}


def toilets():
    xs = [1 + 12 * i / 11 for i in range(12)]
    c = {"n": 110, "rate": 10.5, "kinds": [(.5, 60, 120), (.5, 40, 80)], "aside": True}
    b = {"speed": 75, "stamp": "LONGEST WAIT {}", "t0": 180, "walls": [], "boxes": [[x - .47, .2, x + .47, 1.5, 2.1] for x in xs]}
    return {"title": ["Same number of toilets.", "Why is one queue longer?"], "bed": "light", "tune": 5, "floor": [[0, 0, 14, 13]], "cam": dict(WAITCAM, y=4.9, ny=4.0), "tint": "wait", "wait": 300, "served": "in the cabin", "score": lambda m: m["worst"],
            "runs": [dict(b, name="6 women, 6 men: longest wait", lines=dict(c, groups=[{"x": xs[:6], "kinds": [0]}, {"x": xs[6:], "kinds": [1]}]), tone="bad", signs=[[3.7, 1.5, 2.9, "WOMEN"], [10.3, 1.5, 2.9, "MEN"]], caps=[[0, "6 cabins each. As many women as men"], [420, "Women need about 1.5 times as long"]]),
                     dict(b, name="12 for everyone: longest wait", lines=dict(c, groups=[{"x": xs, "kinds": [0, 1]}]), tone="good", signs=[[7, 1.5, 2.9, "EVERYONE"]], caps=[[0, "Same people, same 12 cabins, shared"]])],
            "check": lambda v, res: slower(v[1], v[0], 1.4) and all(m["avgK"][0] > 1.8 * m["avgK"][1] for m in res[0]),
            "extra": lambda res: [f"{n}: women average {clock(min(m['avgK'][0] for m in r))} to {clock(max(m['avgK'][0] for m in r))} (shown {clock(r[0]['avgK'][0])}), men {clock(min(m['avgK'][1] for m in r))} to {clock(max(m['avgK'][1] for m in r))} (shown {clock(r[0]['avgK'][1])})" for n, r in zip(("separate", "shared"), res)],
            "lesson": "Equal numbers do <b>not give equal queues</b>. Shared cabins, or more for women, even it out.", "ask": "What is the longest you have queued for a toilet?",
            "small": "Our own queue model, cabins only, no urinals: 110 people, women 60 to 120 s, men 40 to 80 s each. Sharing makes the men wait longer than before."}


def bag_lanes():
    c = lambda share, k=None: {"n": 120, "rate": 17, "kinds": [(share, 25, 45), (1 - share, 5, 9)], "groups": [{"x": [x], "kinds": [0, 1] if k is None else [0] if j < k else [1]} for j, x in enumerate(LANES)]}
    b = {"speed": 65, "stamp": "AVERAGE WAIT {}", "t0": 90, "walls": [], "boxes": [[x + .55, 1.5, x + 1.25, 2.9, .9] for x in LANES], "still": [[x + 1.6, 2.2, "vest"] for x in LANES]}
    five = [[x, 1.2, 2.2, "BAGS"] for x in LANES[:3]] + [[x, 1.2, 2.2, "NO BAG"] for x in LANES[3:]]
    return {"title": ["Do “no bag” lanes", "make the queue faster?"], "bed": "light", "tune": 6, "floor": [[0, -3, 14, 13]], "cam": WAITCAM, "tint": "wait", "wait": 120, "live": "avg", "bag": 0, "served": "being checked", "score": lambda m: m["avg"],
            "runs": [dict(b, name="Everyone mixed", lines=c(.4), tone="bad", caps=[[0, "120 people, 4 in 10 carry a bag"], [250, "A bag takes about 5 times as long"]]),
                     dict(b, name="Two no-bag lanes", lines=c(.4, 3), signs=five, tone="bad", caps=[[0, "2 of the 5 lanes only for people without a bag"], [250, "They fly through. The others wait longer"]]),
                     dict(b, name="Half as many bags", lines=c(.2), tone="good", caps=[[0, "Mixed again, but 2 in 10 carry a bag"]])],
            "check": lambda v, res: all(.7 < q / a < 1.4 for a, q in zip(v[0], v[1])) and slower(v[2], v[0], 1.5),
            "extra": lambda res: [f"{n}: with a bag {clock(min(m['avgK'][0] for m in r))} to {clock(max(m['avgK'][0] for m in r))} (shown {clock(r[0]['avgK'][0])}), without {clock(min(m['avgK'][1] for m in r))} to {clock(max(m['avgK'][1] for m in r))} (shown {clock(r[0]['avgK'][1])})" for n, r in zip(("mixed", "lanes", "fewer bags"), res)],
            "lesson": "The lanes only decide who waits. <b>Fewer bags</b> cut the wait for everyone. Tell people before they leave home.", "ask": "Bag or no bag: what do you take to a concert?",
            "small": "Our own queue model: a bag search takes 25 to 45 s, no bag 5 to 9 s. Numbers are average waits. Other lane numbers can give other results."}


def last_minute():
    c = lambda rate: {"n": 120, "rate": rate, "kinds": [(1, 12, 20)], "groups": [{"x": [x], "kinds": [0]} for x in LANES]}
    b = {"stamp": "LONGEST WAIT {}", "walls": [], "boxes": [[x + .55, 1.5, x + 1.05, 2.9, 1.0] for x in LANES], "still": [[x - .85, 2.2, "vest"] for x in LANES]}
    return {"title": ["Same people, same gates.", "Why 5 times the wait?"], "bed": "light", "tune": 7, "floor": [[0, -3, 14, 13]], "cam": WAITCAM, "tint": "wait", "wait": 240, "served": "at the gate", "score": lambda m: m["worst"],
            "runs": [dict(b, name="All at once: longest wait", lines=c(40), t0=60, speed=45, tone="bad", caps=[[0, "120 people arrive within 3 minutes"], [230, "The gates work all the time. The queue is there anyway"]]),
                     dict(b, name="Spread out: longest wait", lines=c(16), t0=60, speed=50, tone="good", caps=[[0, "Same 120 people, over 7 to 8 minutes"]])],
            "check": lambda v, res: slower(v[1], v[0], 4) and all(b["total"] < 1.45 * a["total"] for a, b in zip(*res)),
            "extra": lambda res: [f"{n}: last one in after {clock(min(m['total'] for m in r))} to {clock(max(m['total'] for m in r))} (shown {clock(r[0]['total'])}); last arrival {clock(min(max(m['inT']) for m in r))} to {clock(max(max(m['inT']) for m in r))} (shown {clock(max(r[0]['inT']))})" for n, r in zip(("rush", "spread"), res)],
            "lesson": "The gates were not slow. <b>Everyone came at the same moment</b>. Give people a reason to come early.", "ask": "Do you arrive early, or for the first song?",
            "small": "Our own queue model: 5 gates, 12 to 20 s for each person, people join the shortest line. " + NOT}


def queue_block():
    ppl = [[.35 + .62 * i, 11] for i in range(6)]
    side = [[.35, 8 + .62 * i] for i in range(7)]
    b = {"signs": [[7.5, 16.5, 1.5, "EXIT"]], "doors": [[3, 20, 6, 1]], "walls": route_block([])["walls"]}
    return {"title": ["Six people queue for coffee.", "200 wait behind them."], "bed": "light", "tune": 8, "floor": [[0, -14, 6, 20], [-3.4, 9.6, 0, 12.4]], "cam": {"x": 2.6, "y": 10.5, "nx": 3, "ny": 12, "d": 22, "p": .8, "zoom": .6},
            "runs": [dict(b, name="Queue across the route", cfg=route_block(queue_across([p[0] for p in ppl], 11), [3.8, 6, 11]), still=[[*p, "friend"] for p in ppl], boxes=[[-2.6, 10, -.3, 12, 1.1]], t0=4, speed=8, tone="bad", caps=[[0, "The queue (in purple) crosses the way out"], [30, "It leaves 2 m of a 6 m route"]], notes=[{"x": -1.4, "y": 11, "z": 1.6, "t0": 4, "t1": 80, "text": "COFFEE"}]),
                     dict(b, name="Queue along the wall", cfg=route_block([w for p in side for w in pillar(*p, .27, 6)], [.8, 6, 8]), still=[[*p, "friend"] for p in side[:6]], boxes=[[-2.6, 10, -.3, 12, 1.1]], t0=2, speed=5, tone="good", caps=[[0, "Same queue, turned along the wall"]], notes=[{"x": -1.4, "y": 11, "z": 1.6, "t0": 2, "t1": 80, "text": "COFFEE"}])],
            "check": lambda v, res: slower(v[1], v[0], 1.7),
            "lesson": "A queue is <b>a barrier made of people</b>. Mark where it goes before it grows across the way out.", "ask": "Where does your bar queue go when it gets long?",
            "small": MODEL + "The people in the queue never step aside here; real people often do. " + NOT}


def one_corner():
    b = {"speed": 12}
    return {"title": ["One corner in the", "exit route. Who cares?"], "bed": "light", "tune": 9, "floor": [[0, 0, 14, 14], [5.8, 14, 8.2, 26]], "cam": {"x": 8.2, "y": 12.6, "nx": 7.4, "ny": 15.5, "d": 28, "p": .82, "zoom": .55},
            "runs": [dict(b, name="Straight corridor", cfg=turn(False), t0=7, tone="good", caps=[[0, "220 people, a 2.4 m corridor"]]),
                     dict(b, name="One right-angle turn", cfg=turn(True), floor=[[0, 0, 14, 14], [5.8, 14, 8.2, 20.4], [8.2, 18, 15.2, 20.4]], t0=10, tone="bad", caps=[[0, "Same width, one turn to the right"], [60, "Everyone wants the inside of the corner"]], notes=[{"x": 8.4, "y": 17.4, "t0": 24, "t1": 70, "text": "HERE"}])],
            "check": lambda v, res: slower(v[0], v[1], 1.5),
            "lesson": "A corner <b>slows a crowd down</b>, even when the route stays just as wide. Keep the first metres after a door straight.", "ask": "How many corners are on your exit route?",
            "small": MODEL + "Our model makes the effect of a corner larger than most tests with people do. " + NOT}


SCENES = {"sim23-one-aisle": one_aisle, "sim24-half-door": half_door, "sim25-merch-stand": merch_stand, "sim26-fence-outside": fence, "sim27-second-gate": open_second,
          "sim28-toilet-queue": toilets, "sim29-bag-lanes": bag_lanes, "sim30-last-minute": last_minute, "sim31-coffee-queue": queue_block, "sim32-one-corner": one_corner}
