"""Crowd layouts for make4.py (sim16 onwards). y grows towards the camera, so an exit at the bottom of the picture has the largest y."""


def box(w, h, doors=()):
    """Room w x h with door gaps [(side 'top'|'bottom', from, to), ...]; returns walls, gates."""
    walls, gates = [[0, 0, 0, h], [w, 0, w, h]], []
    for side, y, n in (("top", 0, -1), ("bottom", h, 1)):
        x = 0
        for s, a, b in doors:
            if s == side:
                walls.append([x, y, a, y]); gates.append({"a": [a, y], "b": [b, y], "n": [0, n], "door": True}); x = b
        walls.append([x, y, w, y])
    return walls, gates


def pillar(cx, cy, r, n=8):
    from math import cos, pi, sin
    p = [(cx + r * cos(2 * pi * (k + .5) / n), cy + r * sin(2 * pi * (k + .5) / n)) for k in range(n)]
    return [[*p[k], *p[(k + 1) % n]] for k in range(n)]


def two_exits(call=None):
    walls, gates = box(16, 22, [("top", 6.7, 9.3), ("bottom", 6.7, 9.3)])
    c = {"seed": 7, "maxT": 600, "walls": walls, "gates": gates, "groups": [{"n": 350, "rect": [0, 0, 16, 22], "v0": 1.3, "pre": [0, 4], "route": [1]}]}
    if call is not None:
        c["call"] = {"at": call, "share": .5, "route": [0]}
    return c


def one_door(extra=(), door=2.0, n=250, h=16, **k):
    walls, gates = box(14, h, [("bottom", 7 - door / 2, 7 + door / 2)])
    g = {"n": n, "rect": [0, 0, 14, h - 3.2], "v0": 1.3, "pre": [0, 4], "route": [0]}
    top = {a: k.pop(a) for a in ("vmax", "noise") if a in k}
    g.update(k)
    if "preMean" in g: g.pop("pre")
    return {"seed": 7, "maxT": 1500, "walls": walls + list(extra), "gates": gates, "groups": [g], "measure": [{"rect": [5.5, h - 2.2, 8.5, h - .2]}], **top}


def narrowing(rate=None):
    W, w, L, l = 10, 3, 18, 7
    a, b = (W - w) / 2, (W + w) / 2
    walls = [[0, -14, 0, L], [W, -14, W, L], [0, L, a, L], [b, L, W, L], [a, L, a, L + l], [b, L, b, L + l]]
    gates = [{"a": [a, L], "b": [b, L], "n": [0, 1]}, {"a": [a, L + l], "b": [b, L + l], "n": [0, 1]}]
    g = {"n": 300, "v0": 1.3, "route": [0, 1]}
    g.update({"rect": [0, -13, W, 13], "pre": [0, 4]} if rate is None else {"line": [.5, -1, W - .5, -1], "rate": rate})
    return {"seed": 7, "maxT": 900, "walls": walls, "gates": gates, "groups": [g],
            "measure": [{"rect": [a - .5, L - 3, b + .5, L]}, {"rect": [a, L + 1, b, L + l - 1]}, {"rect": [0, 4, W, 8]}]}


def friends(at=None):
    """Five people stop to talk outside the exit; `at` = centre of the group."""
    extra = []
    if at:
        for dx, dy in ((0, -.55), (.62, -.1), (.4, .6), (-.4, .6), (-.62, -.1)):
            extra += pillar(at[0] + dx, at[1] + dy, .27, 6)
    c = one_door(extra, noise=.2)
    return dict(c, sinkAfter=5)


def go_back(n):
    """200 people leave; n who are already out turn round and walk back in."""
    c = one_door(n=250, noise=.3, door=2.4)
    c.update(avoid=True, sinkAfter=5)
    if n:
        d = c["gates"][0]
        c["gates"] += [{"a": d["a"], "b": d["b"], "n": [0, -1]}, {"a": [0, 8], "b": [14, 8], "n": [0, -1]}]
        c["groups"].append({"n": n, "line": [6.2, 20.5, 7.8, 20.5], "rate": .5, "from": 15, "v0": 1.3, "route": [1, 2]})
    return c


def alarm(door, mean):
    walls, gates = box(14, 16, [("bottom", 7 - door / 2, 7 + door / 2)])
    return {"seed": 7, "maxT": 900, "walls": walls, "gates": gates, "sinkAfter": 5, "noise": .2,
            "groups": [{"n": 200, "rect": [0, 0, 14, 13], "v0": 1.3, "pre": [0, 2 * 60 * mean], "route": [0]}]}


def clock(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


MODEL = "Simulation: social force model (Helbing et al., Nature 2000), people walking at about 1.3 m/s. "
CAM = {"x": 7, "y": 9.2, "nx": 7, "ny": 13.5, "d": 25.5, "p": .8, "zoom": .5}
OUT = [0, 0, 14, 16]


def slower(lo, hi, k=1.0):
    """Every crowd: the second list is higher than the first by at least the factor k."""
    return all(b > a * k for a, b in zip(lo, hi))


def both_exits():
    base = {"speed": 11, "doors": [[8, 0, 2.6, -1], [8, 22, 2.6, 1]], "signs": [[12.2, 0, .9, "EXIT 2"], [11.4, 22, 1.5, "EXIT 1"]]}
    st = [[10.4, 1.2, "vest"]]
    return {"title": ["Both exits are open.", "Why does everyone use one?"], "tune": 0, "floor": [[0, 0, 16, 22]],
            "cam": {"x": 8, "y": 12, "nx": 8, "ny": 17.5, "d": 30, "p": .72, "zoom": .5},
            "runs": [dict(base, name="Nobody guides", cfg=two_exits(), t0=12, tone="bad", caps=[[0, "They all go back to the door they came in by"], [60, "Exit 2 is open. Nobody uses it"]], notes=[{"x": 8, "y": 4.2, "z": 0, "t0": 22, "t1": 88, "text": "OPEN AND EMPTY"}]),
                     dict(base, name="Steward, 30 s late", cfg=two_exits(30), t0=22, tone="mid", still=st, caps=[[0, "Same 350 people. A steward calls after 30 s"], [32, "Half of those still inside turn round"]], notes=[{"x": 10.4, "y": 1.2, "t0": 30, "t1": 40, "text": "THIS WAY!"}]),
                     dict(base, name="Steward at once", cfg=two_exits(0), t0=0, tone="good", still=st, caps=[[0, "Now the steward calls straight away"]], notes=[{"x": 10.4, "y": 1.2, "t0": 0, "t1": 12, "text": "THIS WAY!"}])],
            "check": lambda v, res: slower(v[2], v[1], 1.2) and slower(v[1], v[0], 1.2),
            "lesson": "People leave the way they came in. <b>A person pointing at the other exit</b> changes that.", "ask": "At your last event, did you know where the second exit was?",
            "small": MODEL + "We assumed half of the crowd follows the steward and that nobody changes exit alone. Real people sometimes do. Not an assessment of a real venue."}


def danger_spot():
    z = {"r": [3, 15, 7, 18], "c": "226,51,31"}
    base = {"speed": 11, "stamp": "PEAK {}"}
    dens = lambda m, k=0: sorted(m["density"][k]["series"], reverse=True)[20]  # the level held for 10 s
    return {"title": ["Where does a crowd get", "dangerous first?"], "tune": 1, "floor": [[0, -14, 10, 18], [3.5, 18, 6.5, 25]],
            "cam": {"x": 5, "y": 14, "nx": 5, "ny": 16, "d": 23, "p": .8, "zoom": .6}, "score": dens, "fmt": lambda v: f"{v:.1f} per m²",
            "runs": [dict(base, name="Everyone at once", cfg=dict(narrowing(), noise=.2), t0=9, tone="bad", zones=[z], caps=[[0, "300 people. A 10 m route narrows to 3 m"], [32, "Not in the narrow part. Just before it"]], notes=[{"x": 5, "y": 16, "t0": 34, "t1": 70, "text": "HERE"}]),
                     dict(base, name="Held back, 3 a second", cfg=dict(narrowing(3.0), noise=.2), t0=22, speed=14, tone="good", caps=[[0, "Same 300 people, let through 3 a second"], [70, "It takes longer, but nobody is squeezed"]])],
            "check": lambda v, res: slower(v[1], v[0], 1.6) and all(dens(m) > 1.25 * dens(m, 1) for m in res[0]),
            "extra": lambda res: [f"{n}: inside the narrow part {min(dens(m, 1) for m in r):.2f} to {max(dens(m, 1) for m in r):.2f} per m2; time {clock(min(m['total'] for m in r))} to {clock(max(m['total'] for m in r))}, shown {clock(r[0]['total'])}" for n, r in zip(("at once", "held back"), res)],
            "lesson": "The crush builds <b>just before the narrow part</b>, not inside it. Watch that spot, and slow people down before they reach it.", "ask": "Where is that spot on your site?",
            "small": MODEL + "The model packs people less tightly than real crowds: in lab tests it was about 5 per m² in front of a narrowing and 1.8 inside. Not an assessment of a real venue."}


def pillar_door():
    base = {"speed": 12, "doors": [[7, 16, 2, 1]], "signs": [[10.2, 16, 1.5, "EXIT"]], "stamp": "95% OUT IN {}"}
    one = lambda x: dict(one_door(pillar(x, 14.0, .5), noise=.2), sinkAfter=5)
    shown = one_door()["walls"]
    return {"title": ["Put a pillar in front", "of the exit. Faster or slower?"], "tune": 2, "floor": [OUT], "cam": CAM, "share": .95,
            "runs": [dict(base, name="Clear exit", cfg=dict(one_door(noise=.2), sinkAfter=5), t0=12, tone="good", caps=[[0, "250 people, one 2 m exit, nothing in the way"]]),
                     dict(base, name="Pillar in the middle", cfg=one(7), walls=shown, t0=12, tone="bad", pillars=[[7, 14, .5, 2.4]], caps=[[0, "Some studies say a pillar helps the flow"], [55, "Not here"]]),
                     dict(base, name="Pillar to one side", cfg=one(7.8), walls=shown, t0=12, tone="mid", pillars=[[7.8, 14, .5, 2.4]], caps=[[0, "Move it to one side?"], [55, "Still slower than a clear exit"]])],
            "check": lambda v, res: slower(v[0], v[1], 1.05) and slower(v[0], v[2], 1.05),
            "lesson": "In this crowd the pillar <b>slowed everyone down</b>. Tests with real people disagree with each other, so keep the exit clear.", "ask": "Did you guess faster or slower?",
            "small": MODEL + "One layout, one pillar 1 m wide. Times are for 95% of the crowd. Other sizes and distances can give other results. Not an assessment of a real venue."}


def bags():
    base = {"speed": 12, "doors": [[7, 16, 2.4, 1]], "signs": [[10.4, 16, 1.5, "EXIT"]], "stamp": "250 OUT IN {}"}
    return {"title": ["10 people go back", "for their bags"], "tune": 3, "floor": [OUT], "cam": CAM,
            "runs": [dict(base, name="Nobody goes back", cfg=go_back(0), t0=10, tone="good", caps=[[0, "250 people leave through one 2.4 m exit"]]),
                     dict(base, name="5 go back", cfg=go_back(5), t0=12, tone="mid", caps=[[0, "5 people (in purple) walk back in for their bags"]]),
                     dict(base, name="10 go back", cfg=go_back(10), t0=12, tone="bad", caps=[[0, "And now 10 (in purple)"], [60, "Everyone behind them has to wait"]])],
            "check": lambda v, res: slower(v[0], v[1], 1.08) and slower(v[1], v[2], 1.08),
            "lesson": "A few people walking the wrong way <b>hold up everyone else</b>. Put a steward outside the exit, not only inside.", "ask": "Would you go back for your phone? Be honest.",
            "small": MODEL + "The people going back were already outside; the time is for the 250 leaving. Not an assessment of a real venue."}


def door_or_message():
    base = {"speed": 24}
    d = lambda w: {"doors": [[7, 16, w, 1]], "signs": [[7 + w / 2 + 2, 16, 1.5, "EXIT"]]}
    return {"title": ["The alarm rings.", "Why is nobody moving?"], "tune": 4, "floor": [OUT], "cam": dict(CAM, ny=9.5),
            "runs": [dict(base, **d(2), name="Alarm bell", cfg=alarm(2, 1.68), t0=8, tone="bad", caps=[[0, "A bell rings. Most people wait and look around"], [110, "Some take 3 minutes to start walking"]]),
                     dict(base, **d(4), name="Door twice as wide", cfg=alarm(4, 1.68), t0=60, tone="bad", caps=[[0, "So we made the door twice as wide"], [130, "It changed nothing. The door was never the problem"]]),
                     dict(base, **d(2), name="Clear spoken message", cfg=alarm(2, .68), t0=4, tone="good", caps=[[0, "Old door, but a voice says what to do"]])],
            "check": lambda v, res: slower(v[2], v[0], 1.7) and all(abs(a - b) < 6 for a, b in zip(v[0], v[1])),
            "lesson": "Twice the door saved nothing. <b>Telling people what to do</b> cut the time in half.", "ask": "What does your alarm say to people?",
            "small": MODEL + "Average time before walking: 1.68 min after a bell, 0.68 min after a recorded message (van der Wal et al. 2021). We assumed start times spread evenly around that average. Not an assessment of a real venue."}


def chat():
    at = (7, 17.4)
    ppl = lambda x, y: [[x + a, y + b, "friend"] for a, b in ((0, -.55), (.62, -.1), (.4, .6), (-.4, .6), (-.62, -.1))]
    base = {"speed": 12, "doors": [[7, 16, 2, 1]], "signs": [[10.2, 16, 1.5, "EXIT"]], "walls": one_door()["walls"]}
    return {"title": ["5 friends stop to talk.", "250 people wait."], "tune": 5, "floor": [OUT], "cam": dict(CAM, y=10.6, ny=15),
            "runs": [dict(base, name="Just outside the exit", cfg=friends(at), t0=14, tone="bad", still=ppl(*at), caps=[[0, "The exit is open and nothing is broken"], [50, "Five people (in purple) are standing in the way"]], notes=[{"x": 7, "y": 18, "t0": 20, "t1": 60, "text": "SO, WHERE NEXT?"}]),
                     dict(base, name="5 metres to the side", cfg=friends((11.5, 18.5)), t0=8, tone="good", still=ppl(11.5, 18.5), caps=[[0, "Same chat, 5 metres to the side"]])],
            "check": lambda v, res: slower(v[1], v[0], 1.4),
            "lesson": "An exit is only as good as <b>the space right outside it</b>. Keep people moving for the first few metres.", "ask": "Tag the friend who always stops in the doorway.",
            "small": MODEL + "The five friends never step aside here; real people often do. Not an assessment of a real venue."}


def one_line():
    from queue_bar import BAR
    base = {"boxes": [[0, .55, 14, 1.35, 1.1]], "still": [[x, .2, "bar"] for x in BAR], "walls": [[0, 0, 0, 13], [14, 0, 14, 13]], "speed": 70, "stamp": "LONGEST WAIT {}"}
    return {"title": ["One long line or five short", "ones. Which is better?"], "tune": 6, "floor": [[0, 0, 14, 13]], "tint": "wait",
            "cam": {"x": 7, "y": 6.4, "nx": 7, "ny": 5, "d": 18.5, "p": .8, "zoom": .75}, "score": lambda m: m["worst"],
            "runs": [dict(base, name="Five lines: longest wait", bar=False, t0=260, tone="bad", caps=[[0, "Five bartenders, 60 customers"], [420, "One big order and your line stops"]]),
                     dict(base, name="One line: longest wait", bar=True, t0=260, tone="good", caps=[[0, "Same customers, same orders, one line"], [420, "A slow order no longer blocks a whole line"]])],
            "check": lambda v, res: slower(v[1], v[0], 1.1) and all(b["passed"] < a["passed"] for a, b in zip(*res)),
            "extra": lambda res: [f"{n}: average {clock(min(m['avg'] for m in r))} to {clock(max(m['avg'] for m in r))}, shown {clock(r[0]['avg'])}; overtaken {min(m['passed'] for m in r)} to {max(m['passed'] for m in r)}, shown {r[0]['passed']}" for n, r in zip(("five", "one"), res)],
            "lesson": "The average wait was about the same. But with one line <b>nobody gets stuck</b> behind the big order.", "ask": "Which one do you pick at the bar?",
            "small": "Our own queue model: 60 customers, orders of 20 to 40 s, one in five takes 90 to 150 s. People join the shortest line and stay in it. Bars show the longest wait."}


SCENES = {"sim16-both-exits-open": both_exits, "sim17-danger-spot": danger_spot, "sim18-pillar-at-exit": pillar_door, "sim19-back-for-bags": bags,
          "sim20-door-or-message": door_or_message, "sim21-chat-at-exit": chat, "sim22-one-line-or-five": one_line}
