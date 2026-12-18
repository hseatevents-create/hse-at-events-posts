"""Scenes for make2.py: layouts, captions and result cards. Every on-screen claim is listed with its sources in the
scene folder's sources.md; numbers on the cards come only from the runs (shown crowd + extra random crowds)."""
import json
from pathlib import Path

B = json.loads((Path(__file__).parent.parent / "brand.json").read_text())
ACC, MUT, GRN, BLU, RED = B["accent"], B["muted"], "#3DDC84", "#5AC8FA", "#FF3B30"
MODEL = "Illustrative simulation, social force model (Helbing et al., Nature 2000)."


def clock(s):
    return f"{int(s) // 60}:{int(s) % 60:02d}"


def rng(t):
    return f"{clock(min(t))} to {clock(max(t))}"


def room(W, H, exits, x0=0, y0=0):
    """Walls of a W x H room with gaps; exits = [(side, a, b)] (a, b along the wall). Returns walls, gates (one per exit)."""
    walls, gates = [], []
    spans = {"top": (x0, x0 + W, lambda p, q: [p, y0, q, y0]), "bottom": (x0, x0 + W, lambda p, q: [p, y0 + H, q, y0 + H]),
             "left": (y0, y0 + H, lambda p, q: [x0, p, x0, q]), "right": (y0, y0 + H, lambda p, q: [x0 + W, p, x0 + W, q])}
    for side, (lo, hi, mk) in spans.items():
        c = lo
        for _, a, b in sorted([e for e in exits if e[0] == side], key=lambda e: e[1]):
            walls.append(mk(c, a))
            c = b
        walls.append(mk(c, hi))
    for side, a, b in exits:
        n = {"top": [0, -1], "bottom": [0, 1], "left": [-1, 0], "right": [1, 0]}[side]
        p, q = (mk := spans[side][2])(a, a), mk(b, b)
        A, Bp = [p[0], p[1]], [q[0], q[1]]
        walls += [[A[0], A[1], A[0] + .3 * n[0], A[1] + .3 * n[1]], [Bp[0], Bp[1], Bp[0] + .3 * n[0], Bp[1] + .3 * n[1]]]  # door jambs
        gates.append({"a": A, "b": Bp, "n": n, "door": True})
    return walls, gates


def door_flow(m, width, group=0):
    """People per metre per minute through one door, middle 60% of its crossings (saturated part)."""
    ts = sorted(v for v, g in zip(m["outT"], m["grp"]) if v >= 0 and g == group)
    lo, hi = ts[int(len(ts) * .2)], ts[int(len(ts) * .8)]
    return len(ts) * .6 / (hi - lo) / width * 60


def avg_trip(m, group=None):
    v = [o - s for o, s, g in zip(m["outT"], m["inT"], m["grp"]) if o >= 0 and (group is None or g == group)]
    return sum(v) / len(v)


def slower(res, a=0, b=1):
    ta, tb = [m["total"] for m in res[a]["all"]], [m["total"] for m in res[b]["all"]]
    assert min(ta) > max(tb), (ta, tb)


# ---------------------------------------------------------------- sim02: exit gate, one panel shut vs both open
def gate_panels():
    def cfg(open_to):
        walls, gates = room(20, 8, [("right", 1.6, open_to)])
        if open_to < 6.4:
            walls.append([20, open_to, 20, 6.4])  # the shut panel
        return {"seed": 7, "maxT": 600, "walls": walls, "gates": gates,
                "groups": [{"n": 250, "rect": [0, 0, 20, 8], "v0": 1.3, "pre": [0, 4], "routes": [[0]]}]}
    view = [-0.3, -0.3, 23.5, 8.3]
    mk = [{"text": "EXIT GATE", "x": 21.0, "y": 0.9, "colour": MUT, "size": 22}]
    panels = [{"label": "ONE PANEL SHUT", "colour": ACC, "cfg": cfg(4.0), "view": view, "floor": [[0, 0, 20, 8]], "marks": mk,
               "blocks": [{"r": [20, 4.0, 20.35, 6.4], "fill": RED, "stroke": RED}]},
              {"label": "BOTH PANELS OPEN", "colour": GRN, "cfg": cfg(6.4), "view": view, "floor": [[0, 0, 20, 8]], "marks": mk}]

    def card(res, t):
        a, b = res[0]["shown"], res[1]["shown"]
        return {"rows": [("ONE PANEL SHUT · 2.4 m", clock(a["total"]), ""), ("BOTH OPEN · 4.8 m", clock(b["total"]), "ok")],
                "text": f"Same crowd. Twice the clear width, {round((1 - b['total'] / a['total']) * 100 / 5) * 5:.0f}% less time.",
                "small": f"Across 6 random crowds: {rng(t[0])} vs {rng(t[1])}. Lab experiments find door flow rises in step with width "
                         f"(Seyfried et al. 2009; Kretz et al. 2006). Door flow in the model: {door_flow(b, 4.8):.0f} people per metre per minute "
                         f"(UK Green Guide maximum: 82). {MODEL}"}
    return {"folder": "sim02-gate-panels", "title": "One gate panel left shut.", "speed": 6, "panels": panels, "check": slower, "card": card,
            "captions": lambda L: [(0, 2.5, "Scenario: 250 people, one exit gate.", MUT), (2.5, 5, "Top: one of its two panels is shut.", ACC),
                                   (5, L, "Bottom: both panels open.", GRN)],
            "pulses": lambda L: [(0, 20, 5.2, 1.5, 2.5, 5, ACC), (1, 20, 4.0, 2.0, 5, L, GRN)],
            "report": lambda res: f"flow A {door_flow(res[0]['shown'], 2.4):.0f} B {door_flow(res[1]['shown'], 4.8):.0f}"}


# ---------------------------------------------------------------- sim03: biggest exit blocked (discounting rule)
def biggest_exit():
    exits = [("bottom", 10, 14), ("left", 3, 5), ("right", 3, 5)]

    def cfg(blocked):
        walls, gates = room(24, 8, exits)
        if blocked:
            walls.append([10, 8, 14, 8])
        return {"seed": 7, "maxT": 600, "walls": walls, "gates": gates,
                "groups": [{"n": 300, "rect": [0, 0, 24, 8], "v0": 1.3, "pre": [0, 4], "routes": [[1], [2]] if blocked else [[0], [1], [2]]}]}
    view = [-2.8, -0.3, 26.8, 10.6]
    mk = [{"text": "4 m", "x": 12, "y": 9.9, "colour": MUT, "align": "center", "size": 22},
          {"text": "2 m", "x": -1.6, "y": 2.6, "colour": MUT, "align": "center", "size": 22}, {"text": "2 m", "x": 25.6, "y": 2.6, "colour": MUT, "align": "center", "size": 22}]
    panels = [{"label": "ALL EXITS OPEN", "colour": GRN, "cfg": cfg(False), "view": view, "floor": [[0, 0, 24, 8]], "marks": mk},
              {"label": "BIGGEST EXIT BLOCKED", "colour": ACC, "cfg": cfg(True), "view": view, "floor": [[0, 0, 24, 8]], "marks": mk,
               "blocks": [{"r": [10, 8.05, 14, 9.0], "fill": "#5A1F1F", "stroke": RED, "text": "FIRE", "size": 22}]}]

    def card(res, t):
        a, b = res[0]["shown"], res[1]["shown"]
        return {"rows": [("ALL EXITS OPEN", clock(a["total"]), "ok"), ("BIGGEST EXIT BLOCKED", clock(b["total"]), "")],
                "text": "Fire services check exit capacity with the biggest exit taken away.",
                "small": f"Across 6 random crowds: {rng(t[0])} vs {rng(t[1])}. Rule: discount the largest exit (Northamptonshire Fire and Rescue "
                         f"Service; DfE Building Bulletin 100). Everyone uses their nearest open exit. {MODEL}"}
    return {"folder": "sim03-biggest-exit", "title": "Lose the biggest exit.", "speed": 5, "panels": panels, "card": card,
            "check": lambda res: slower(res, 1, 0),
            "captions": lambda L: [(0, 2.5, "Scenario: 300 people, 3 exits.", MUT), (2.5, 5, "Top: all three open.", GRN),
                                   (5, L, "Bottom: a fire blocks the biggest one.", ACC)],
            "pulses": lambda L: [(1, 12, 8.4, 2.2, 5, L, RED)]}


# ---------------------------------------------------------------- sim04: two routes merge
def merge():
    def cfg(wide):
        walls = [[0, 0, 12, 0], [0, 5.5, 12, 5.5], [0, 2.5, 12, 2.5], [0, 3, 12, 3], [12, 2.5, 12, 3]]
        if wide:
            walls += [[12, 0, 32, 0], [12, 5.5, 32, 5.5]]
            fin = {"a": [32, 0], "b": [32, 5.5], "n": [1, 0]}
        else:
            walls += [[12, 0, 14, 1.5], [12, 5.5, 14, 4.0], [14, 1.5, 32, 1.5], [14, 4.0, 32, 4.0]]
            fin = {"a": [32, 1.5], "b": [32, 4.0], "n": [1, 0]}
        gates = [{"a": [12, 0], "b": [12, 2.5], "n": [1, 0]}, {"a": [12, 3], "b": [12, 5.5], "n": [1, 0]}, fin]
        return {"seed": 7, "maxT": 900, "walls": walls, "gates": gates,
                "groups": [{"n": 200, "line": [0.3, 0.4, 0.3, 2.1], "rate": 2.5, "v0": 1.3, "route": [0, 2]},
                           {"n": 200, "line": [0.3, 3.4, 0.3, 5.1], "rate": 2.5, "v0": 1.3, "route": [1, 2]}]}
    view = [4, -0.3, 31, 5.8]
    panels = [{"label": "JOINS INTO 2.5 m", "colour": ACC, "cfg": cfg(False), "view": view, "floor": [[4, 0, 12, 5.5], [12, 1.5, 32, 4.0], [12, 0, 14, 5.5]],
               "countText": "THROUGH", "doneText": "ALL THROUGH"},
              {"label": "JOINS INTO 5.5 m", "colour": GRN, "cfg": cfg(True), "view": view, "floor": [[4, 0, 32, 5.5]],
               "countText": "THROUGH", "doneText": "ALL THROUGH"}]
    for p in panels:
        p["zones"] = []
        p["marks"] = [{"text": "2.5 m", "x": 5, "y": 1.6, "colour": MUT, "size": 20}, {"text": "2.5 m", "x": 5, "y": 4.6, "colour": MUT, "size": 20}]

    def card(res, t):
        a, b = res[0]["shown"], res[1]["shown"]
        return {"rows": [("JOINS INTO 2.5 m", clock(a["total"]), ""), ("JOINS INTO 5.5 m", clock(b["total"]), "ok")],
                "text": "Where two routes join, the joined route needs the width of both.",
                "small": f"Time until 400 people are through. Across 6 random crowds: {rng(t[0])} vs {rng(t[1])}. "
                         f"Guidance: exit routes should not narrow (SGSA); a shared final exit at least as wide as the routes feeding it "
                         f"(DfE Building Bulletin 100). {MODEL}"}
    return {"folder": "sim04-merging-routes", "title": "Two routes. One way out.", "speed": 10, "panels": panels, "card": card, "check": slower,
            "captions": lambda L: [(0, 2.5, "Scenario: two 2.5 m routes join.", MUT), (2.5, 5, "Top: the joined route is 2.5 m.", ACC),
                                   (5, L, "Bottom: it is as wide as both.", GRN)],
            "pulses": lambda L: [(0, 13, 2.75, 2.2, 2.5, 5, ACC)]}


# ---------------------------------------------------------------- sim05: two-way corridor, lanes form
def two_way():
    L, w = 34, 5

    def cfg(two):
        walls = [[0, 0, L, 0], [0, w, L, w]]
        gates = [{"a": [L, 0], "b": [L, w], "n": [1, 0]}, {"a": [0, w], "b": [0, 0], "n": [-1, 0]}]
        g = [{"n": 150, "line": [0.3, .4, 0.3, w - .4], "rate": 1.2 if two else 2.4, "v0": 1.3, "route": [0]}]
        if two:
            g.append({"n": 150, "line": [L - .3, .4, L - .3, w - .4], "rate": 1.2, "v0": 1.3, "route": [1]})
        else:
            g[0]["n"] = 300
        return {"seed": 7, "maxT": 900, "walls": walls, "gates": gates, "groups": g, "avoid": True, "noise": 0.3, "lanes": [10, 24]}
    panels = [{"label": "TWO-WAY CORRIDOR", "colour": "#fff", "cfg": cfg(True), "view": [10, -0.3, 24, 5.3], "floor": [[10, 0, 24, 5]],
               "heatmap": False, "countText": "THROUGH", "doneText": "ALL THROUGH",
               "marks": [{"text": "→", "x": 10.3, "y": 0.9, "colour": ACC, "size": 34}, {"text": "←", "x": 23.7, "y": 4.6, "colour": BLU, "size": 34, "align": "right"}]}]

    def card(res, t):
        two, one = res[0]["shown"], res[1]["shown"]
        ln = [m["lanes"] for m in res[0]["all"]]
        return {"rows": [("SIGNS OR BARRIERS", "NONE", "sm"), ("PEOPLE IN LANE WITH THEIR OWN DIRECTION", f"{min(ln) * 100:.0f}%+", "sm ok")],
                "text": "Lanes form by themselves. They also break up easily, so busy in and out routes are safer kept apart.",
                "small": f"Share of people within 0.4 m sideways and 3 m ahead or behind who walk the same way, averaged over the run, lowest of 6 random crowds. Lane formation: Kretz et al. 2006; Moussaïd et al. 2012 (who also found lanes break down when walking speeds differ). "
                         f"HSE lists reverse and cross flows in a dense crowd as a hazard. Model average walk along the 34 m corridor: "
                         f"{avg_trip(two):.0f} s two-way vs {avg_trip(one):.0f} s one-way. {MODEL[:-1]}, with people stepping aside for oncoming walkers and a small random sway."}

    def lanes(res):
        return f"avg trip two-way {avg_trip(res[0]['shown']):.1f}s one-way {avg_trip(res[1]['shown']):.1f}s lanes {[round(m['lanes'], 3) for m in res[0]['all']]}"
    return {"folder": "sim05-two-way-lanes", "title": "Nobody told them to.", "speed": 8, "panels": panels, "refs": [cfg(False)], "teams": True,
            "legend": False, "card": card, "check": lambda res: None, "report": lanes,
            "captions": lambda L: [(0, 4, "Scenario: 300 people, half walking each way.", MUT), (4, 9, "Orange walks right, blue walks left.", "#fff"),
                                   (9, L, "Watch the lanes form.", ACC)]}


# ---------------------------------------------------------------- sim06: alarm sound vs voice message (pre-movement)
def voice_alarm():
    def cfg(mean):
        walls, gates = room(20, 8, [("right", 2.8, 5.2)])
        return {"seed": 7, "maxT": 1500, "walls": walls, "gates": gates,
                "groups": [{"n": 200, "rect": [0, 0, 20, 8], "v0": 1.3, "pre": [0, 2 * mean], "routes": [[0]]}]}
    view = [-0.3, -0.3, 23.5, 8.3]
    panels = [{"label": "ALARM SOUND ONLY", "colour": ACC, "cfg": cfg(1.68 * 60), "view": view, "floor": [[0, 0, 20, 8]]},
              {"label": "VOICE MESSAGE", "colour": GRN, "cfg": cfg(0.68 * 60), "view": view, "floor": [[0, 0, 20, 8]]}]

    def card(res, t):
        a, b = res[0]["shown"], res[1]["shown"]
        return {"rows": [("ALARM SOUND ONLY", clock(a["total"]), ""), ("VOICE MESSAGE", clock(b["total"]), "ok")],
                "text": "Most of the difference is time spent before anyone starts walking.",
                "small": f"Everyone out. Across 6 random crowds: {rng(t[0])} vs {rng(t[1])}. Scenario: each person starts at a random time, "
                         f"averaging the response times found in drills and fires: 1.68 min after an alarm sound, 0.68 min after a pre-recorded "
                         f"voice message (Lovreglio et al. 2019, analysed by van der Wal et al. 2021). {MODEL}"}

    return {"folder": "sim06-voice-alarm", "title": "Alarm sound or voice?", "speed": 12, "panels": panels, "card": card, "check": slower,
            "captions": lambda L: [(0, 2.5, "Scenario: 200 people, the alarm goes off.", MUT), (3, 7, "Top: an alarm sound only.", ACC),
                                   (5, L, "Bottom: a spoken message tells them to leave.", GRN)],
    }


# ---------------------------------------------------------------- sim07: something parked in the exit route
def obstruction():
    def cfg(van):
        walls = [[0, 0, 12, 0], [0, 9, 12, 9], [0, 0, 0, 9], [12, 0, 12, 2.5], [12, 6.5, 12, 9], [12, 2.5, 26, 2.5], [12, 6.5, 26, 6.5]]
        if van:
            walls += [[17, 2.5, 17, 4.5], [17, 4.5, 22, 4.5], [22, 4.5, 22, 2.5]]
        gates = [{"a": [12, 2.5], "b": [12, 6.5], "n": [1, 0], "door": True},
                 {"a": [17, 4.5 if van else 2.5], "b": [17, 6.5], "n": [1, 0]}, {"a": [26, 2.5], "b": [26, 6.5], "n": [1, 0]}]
        return {"seed": 7, "maxT": 900, "walls": walls, "gates": gates,
                "groups": [{"n": 200, "rect": [0, 0, 12, 9], "v0": 1.3, "pre": [0, 4], "route": [0, 1, 2]}]}
    view = [-0.3, -0.3, 26.5, 9.3]
    fl = [[0, 0, 12, 9], [12, 2.5, 26, 6.5]]
    panels = [{"label": "EXIT ROUTE CLEAR", "colour": GRN, "cfg": cfg(False), "view": view, "floor": fl,
               "marks": [{"text": "EXIT ROUTE · 4 m", "x": 19, "y": 2.0, "colour": MUT, "size": 22, "align": "center"}]},
              {"label": "VAN PARKED IN IT", "colour": ACC, "cfg": cfg(True), "view": view, "floor": fl,
               "marks": [{"text": "EXIT ROUTE · 4 m", "x": 19, "y": 2.0, "colour": MUT, "size": 22, "align": "center"}],
               "blocks": [{"r": [17, 2.55, 22, 4.45], "fill": "#E8EEF5", "stroke": "#9FB0C3", "text": "VAN", "size": 24}]}]

    def card(res, t):
        a, b = res[0]["shown"], res[1]["shown"]
        return {"rows": [("ROUTE CLEAR", clock(a["total"]), "ok"), ("VAN IN THE ROUTE", clock(b["total"]), "")],
                "text": "Exit routes and exits must be kept clear at all times.",
                "small": f"Across 6 random crowds: {rng(t[0])} vs {rng(t[1])}. Duty: Regulatory Reform (Fire Safety) Order 2005, article 14 "
                         f"(England and Wales). {MODEL}"}
    return {"folder": "sim07-van-in-exit-route", "title": "Just parked for a minute.", "speed": 6, "panels": panels, "card": card,
            "check": lambda res: slower(res, 1, 0),
            "captions": lambda L: [(0, 2.5, "Scenario: 200 people, one exit route.", MUT), (2.5, 5, "Top: the route is clear.", GRN),
                                   (5, L, "Bottom: a van takes half of it.", ACC)],
            "pulses": lambda L: [(1, 19.5, 3.5, 3.2, 5, L, ACC)]}


# ---------------------------------------------------------------- sim08: does the Green Guide exit maths hold?
def formula():
    W, H, n, w = 22, 15, 600, 3.0
    walls, gates = room(W, H, [("bottom", W / 2 - w / 2, W / 2 + w / 2)])
    cfg = {"seed": 7, "maxT": 900, "walls": walls, "gates": gates, "groups": [{"n": n, "rect": [0, 0, W, H], "v0": 1.3, "pre": [0, 4], "routes": [[0]]}]}
    maths = n / (82 * w) * 60
    panels = [{"label": "600 PEOPLE · ONE 3 m EXIT", "colour": "#fff", "cfg": cfg, "view": [-0.3, -0.3, W + .3, H + 2.6], "floor": [[0, 0, W, H]],
               "marks": [{"text": "EXIT · 3 m", "x": W / 2 + w / 2 + 0.5, "y": H + 1.1, "colour": ACC, "size": 24}]}]

    def card(res, t):
        m = res[0]["shown"]
        return {"rows": [("GREEN GUIDE MATHS", clock(maths), ""), ("SIMULATION", clock(m["total"]), "ok")],
                "text": f"600 ÷ (82 per metre per minute × 3 m) = {n / (82 * w):.1f} minutes. The model lands within {abs(m['total'] - maths) / maths * 100:.0f}%.",
                "small": f"Across 6 random crowds: {rng(t[0])}. The maths gives the time to pass the exit at the UK Green Guide rate for a level route; "
                         f"walking to the exit and the first seconds add a little. Door flow in the model: {door_flow(m, w):.0f} people per metre "
                         f"per minute. {MODEL}"}

    def check(res):  # the point of the video: maths and model agree within 20 %
        for mm in res[0]["all"]:
            assert abs(mm["total"] - maths) / maths < 0.2, (mm["total"], maths)
    return {"folder": "sim08-exit-maths", "title": "Does the exit maths hold?", "speed": 12, "panels": panels, "card": card, "check": check,
            "captions": lambda L: [(0, 4, "Scenario: 600 people, one 3 m exit.", MUT), (4, 8.5, f"The Green Guide maths says {clock(maths)}.", ACC),
                                   (8.5, L, "Let's run it.", "#fff")],
            "pulses": lambda L: [(0, W / 2, H, 2.2, 4, 8.5, ACC)],
            "report": lambda res: f"maths {clock(maths)} flow {door_flow(res[0]['shown'], w):.0f}"}


# ---------------------------------------------------------------- sim09: two exits side by side count as one
def exits_apart():
    def cfg(together):
        ex = [("bottom", 16, 18.4), ("bottom", 19, 21.4), ("left", 2.8, 5.2)] if together else [("bottom", 16, 18.4), ("right", 2.8, 5.2), ("left", 2.8, 5.2)]
        walls, gates = room(24, 8, ex)
        walls += [[16, 8, 18.4, 8]] + ([[19, 8, 21.4, 8]] if together else [])   # lost to the fire
        return {"seed": 7, "maxT": 900, "walls": walls, "gates": gates,
                "groups": [{"n": 300, "rect": [0, 0, 24, 8], "v0": 1.3, "pre": [0, 4], "routes": [[2]] if together else [[1], [2]]}]}
    view = [-2.8, -0.3, 26.8, 10.6]
    fire = lambda x1: {"r": [15.6, 8.05, x1, 9.0], "fill": "#5A1F1F", "stroke": RED, "text": "FIRE", "size": 22}
    panels = [{"label": "EXITS SIDE BY SIDE", "colour": ACC, "cfg": cfg(True), "view": view, "floor": [[0, 0, 24, 8]], "blocks": [fire(21.8)]},
              {"label": "EXITS SPREAD OUT", "colour": GRN, "cfg": cfg(False), "view": view, "floor": [[0, 0, 24, 8]], "blocks": [fire(18.8)]}]

    def card(res, t):
        a, b = res[0]["shown"], res[1]["shown"]
        return {"rows": [("EXITS SIDE BY SIDE", clock(a["total"]), ""), ("EXITS SPREAD OUT", clock(b["total"]), "ok")],
                "text": "One fire can take out two exits that sit together. Fire services then count them as one.",
                "small": f"Same three 2.4 m exits, one fire. Across 6 random crowds: {rng(t[0])} vs {rng(t[1])}. Separation rules: Northamptonshire "
                         f"Fire and Rescue Service; Approved Document B (45° apart); US codes (half the diagonal). Everyone uses their nearest open exit. {MODEL}"}
    return {"folder": "sim09-exits-apart", "title": "Three exits. One fire.", "speed": 6, "panels": panels, "card": card, "check": slower,
            "captions": lambda L: [(0, 2.5, "Scenario: 300 people, three exits, one fire.", MUT), (2.5, 5, "Top: two exits sit side by side.", ACC),
                                   (5, L, "Bottom: the same exits, spread out.", GRN)],
            "pulses": lambda L: [(0, 18.7, 8.5, 3.6, 2.5, 5, RED)]}


# ---------------------------------------------------------------- sim10: more tickets, same exits
def tickets():
    def cfg(n):
        walls, gates = room(24, 8, [("left", 2.8, 5.2), ("right", 2.8, 5.2)])
        return {"seed": 7, "maxT": 900, "walls": walls, "gates": gates,
                "groups": [{"n": n, "rect": [0, 0, 24, 8], "v0": 1.3, "pre": [0, 4], "routes": [[0], [1]]}]}
    view = [-2.8, -0.3, 26.8, 8.3]
    panels = [{"label": "180 TICKETS", "colour": GRN, "cfg": cfg(180), "view": view, "floor": [[0, 0, 24, 8]]},
              {"label": "360 TICKETS", "colour": ACC, "cfg": cfg(360), "view": view, "floor": [[0, 0, 24, 8]]}]

    def card(res, t):
        a, b = res[0]["shown"], res[1]["shown"]
        return {"rows": [("180 PEOPLE", clock(a["total"]), "ok"), ("360 PEOPLE", clock(b["total"]), "")],
                "text": f"Same exits, twice the crowd, {b['total'] / a['total']:.1f} times as long. Exit width can set your ticket limit.",
                "small": f"Across 6 random crowds: {rng(t[0])} vs {rng(t[1])}. A venue's capacity is the lowest of its holding, entry, exit and "
                         f"emergency exit figures (UK Green Guide; SGSA worked example). {MODEL}"}
    return {"folder": "sim10-more-tickets", "title": "Sold twice the tickets.", "speed": 4, "panels": panels, "card": card,
            "check": lambda res: slower(res, 1, 0),
            "captions": lambda L: [(0, 2.5, "Scenario: same hall, same two exits.", MUT), (2.5, 5, "Top: 180 people.", GRN),
                                   (5, L, "Bottom: 360 people.", ACC)]}


# ---------------------------------------------------------------- sim11: the exit leads into a fenced yard
def yard():
    def cfg(fenced):
        walls = [[0, 0, 12, 0], [0, 9, 12, 9], [0, 0, 0, 9], [12, 0, 12, 2.5], [12, 6.5, 12, 9]]
        gates = [{"a": [12, 2.5], "b": [12, 6.5], "n": [1, 0], "door": True}]
        if fenced:
            walls += [[12, 0, 20, 0], [12, 9, 20, 9], [20, 0, 20, 3.5], [20, 5.5, 20, 9]]
            gates.append({"a": [20, 3.5], "b": [20, 5.5], "n": [1, 0], "door": True})
        else:
            gates.append({"a": [20, -3], "b": [20, 12], "n": [1, 0]})
        return {"seed": 7, "maxT": 900, "walls": walls, "gates": gates,
                "groups": [{"n": 200, "rect": [0, 0, 12, 9], "v0": 1.3, "pre": [0, 4], "route": [0, 1]}]}
    view = [-0.3, -0.3, 23.5, 9.3]
    panels = [{"label": "EXIT OPENS ONTO OPEN GROUND", "colour": GRN, "cfg": cfg(False), "view": view, "floor": [[0, 0, 12, 9]], "doneText": "ALL CLEAR",
               "marks": [{"text": "OPEN GROUND", "x": 17, "y": 0.9, "colour": MUT, "size": 22, "align": "center"}]},
              {"label": "EXIT OPENS INTO A FENCED YARD", "colour": ACC, "cfg": cfg(True), "view": view, "floor": [[0, 0, 12, 9], [12, 0, 20, 9]],
               "doneText": "ALL CLEAR", "zones": [{"r": [12, 0, 20, 9], "fill": "rgba(255,255,255,.03)"}],
               "marks": [{"text": "YARD · 2 m GATE", "x": 16, "y": 0.9, "colour": MUT, "size": 22, "align": "center"}]}]

    def card(res, t):
        a, b = res[0]["shown"], res[1]["shown"]
        return {"rows": [("OPEN GROUND", clock(a["total"]), "ok"), ("FENCED YARD", clock(b["total"]), "")],
                "text": "The queue just moves outside. Follow the route all the way to a place of safety.",
                "small": f"Time until all 200 are past the line 8 m outside the door. Across 6 random crowds: {rng(t[0])} vs {rng(t[1])}. Exit routes "
                         f"must lead as directly as possible to a place of safety (Fire Safety Order 2005, article 14) and should not narrow (SGSA). {MODEL}"}
    return {"folder": "sim11-fenced-yard", "title": "Out the door. Still stuck.", "speed": 5, "panels": panels, "card": card,
            "check": lambda res: slower(res, 1, 0),
            "captions": lambda L: [(0, 2.5, "Scenario: 200 people, one 4 m exit door.", MUT), (2.5, 5, "Top: it opens onto open ground.", GRN),
                                   (5, L, "Bottom: it opens into a yard with a 2 m gate.", ACC)],
            "pulses": lambda L: [(1, 20, 4.5, 1.8, 5, L, ACC)]}

SCENES = {"sim02-gate-panels": gate_panels, "sim03-biggest-exit": biggest_exit, "sim04-merging-routes": merge, "sim05-two-way-lanes": two_way,
          "sim06-voice-alarm": voice_alarm, "sim07-van-in-exit-route": obstruction, "sim08-exit-maths": formula, "sim09-exits-apart": exits_apart,
          "sim10-more-tickets": tickets, "sim11-fenced-yard": yard}
