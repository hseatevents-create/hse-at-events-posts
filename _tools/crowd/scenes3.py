"""Scenes for make3.py (sim12 onwards): question first, race bars, question and teaser at the end.
Numbers on the cards come only from the runs (shown crowd + 5 other random crowds); sources are in each folder's sources.md."""
from scenes import ACC, BLU, GRN, MODEL, MUT, RED, clock, rng, room, slower


def spread(v):
    return f"{min(v):.0f} to {max(v):.0f}"


def trip(m, group=None):
    """Average time from setting off to getting out, s."""
    v = [o - b for o, b, g in zip(m["outT"], m["start"], m["grp"]) if group is None or g == group]
    return sum(v) / len(v)


# ---------------------------------------------------------------- sim12: walk to the empty far exit
def far_exit():
    def cfg(split):
        walls, gates = room(30, 9, [("left", 3.2, 5.8), ("right", 3.2, 5.8)])
        return {"seed": 7, "maxT": 600, "walls": walls, "gates": gates,
                "groups": [{"n": 150, "rect": [0, 0, 9, 9], "v0": 1.3, "pre": [0, 4], "route": [0]},
                           {"n": 150, "rect": [9, 0, 18, 9], "v0": 1.3, "pre": [0, 4], "route": [1 if split else 0]}]}
    view = [-2.2, -.3, 32.2, 9.3]
    panels = [{"label": "A · EVERYONE USES THE NEAREST EXIT", "colour": ACC, "cfg": cfg(False), "view": view, "floor": [[0, 0, 30, 9]], "cam": [0, 4.5]},
              {"label": "B · HALF WALK TO THE FAR EXIT", "colour": GRN, "cfg": cfg(True), "view": view, "floor": [[0, 0, 30, 9]], "cam": [30, 4.5]}]

    def card(res, t):
        a, b = res[0]["shown"], res[1]["shown"]
        ta, tb = trip(a, 1), trip(b, 1)
        assert all(trip(x, 1) > trip(y, 1) for x, y in zip(res[0]["all"], res[1]["all"]))
        return {"rows": [("A · EVERYONE NEAREST", clock(a["total"]), ""), ("B · HALF WALK FURTHER", clock(b["total"]), "ok")],
                "text": f"The blue group walked further and still got out sooner: {tb:.0f} s on average instead of {ta:.0f} s.",
                "small": f"300 people, two 2.6 m exits. Across 6 random crowds: {rng(t[0])} vs {rng(t[1])}. Scenario: in A nobody switches exit. {MODEL}"}
    return {"folder": "sim12-far-exit", "hook": ["Would you walk", "to the far exit?"], "speed": 7, "panels": panels, "card": card, "check": slower, "teams": [0, 1],
            "captions": lambda L: [(0, 2.6, "300 people, all near one exit.", "#fff"), (2.6, 6, "A: everyone queues at the nearest one.", ACC), (6, L, "B: stewards send half to the far exit.", GRN)],
            "pulses": lambda L: [(0, 0, 4.5, 1.8, 2.6, 6, ACC), (1, 30, 4.5, 1.8, 6, 9, BLU)],
            "ask": "Be honest: would you leave the queue and walk?", "next": "One gate panel left shut.", "tune": 0}


# ---------------------------------------------------------------- sim13: queue barriers left in the exit route
def barriers():
    def cfg(left):
        walls = [[0, 0, 12, 0], [0, 9, 12, 9], [0, 0, 0, 9], [12, 0, 24, 0], [12, 9, 24, 9]]
        gates = [{"a": [12, 0], "b": [12, 9], "n": [1, 0]}]
        if left:
            walls += [[14, 0, 14, 6.3], [17, 2.7, 17, 9], [20, 0, 20, 6.3]]
            gates += [{"a": [14, 6.3], "b": [14, 9], "n": [1, 0]}, {"a": [17, 0], "b": [17, 2.7], "n": [1, 0]}, {"a": [20, 6.3], "b": [20, 9], "n": [1, 0]}]
        gates.append({"a": [24, 0], "b": [24, 9], "n": [1, 0]})
        return {"seed": 7, "maxT": 600, "walls": walls, "gates": gates,
                "groups": [{"n": 200, "rect": [0, 0, 12, 9], "v0": 1.3, "pre": [0, 4], "route": list(range(len(gates)))}]}
    view = [-.3, -.3, 26.2, 9.3]
    panels = [{"label": "A · BARRIERS LEFT IN PLACE", "colour": ACC, "cfg": cfg(True), "view": view, "floor": [[0, 0, 24, 9]], "cam": [14, 7.6], "barriers": [[14, 0, 14, 6.3], [17, 2.7, 17, 9], [20, 0, 20, 6.3]]},
              {"label": "B · BARRIERS MOVED", "colour": GRN, "cfg": cfg(False), "view": view, "floor": [[0, 0, 24, 9]], "cam": [18, 4.5]}]

    def card(res, t):
        a, b = res[0]["shown"]["total"], res[1]["shown"]["total"]
        return {"rows": [("A · BARRIERS LEFT", clock(a), ""), ("B · BARRIERS MOVED", clock(b), "ok")],
                "text": f"Same people, same exit. More than {int(a / b)} times as long, because of three rows of queue barriers.",
                "small": f"200 people, 9 m wide exit, 2.7 m gaps between barriers. Across 6 random crowds: {rng(t[0])} vs {rng(t[1])}. Scenario: nobody climbs or moves "
                         f"the barriers. {MODEL}"}
    return {"folder": "sim13-queue-barriers", "hook": ["Nobody moved the", "queue barriers."], "speed": 12, "panels": panels, "card": card, "check": slower,
            "captions": lambda L: [(0, 2.6, "The entrance is now the way out.", "#fff"), (2.6, 6.5, "B is empty. A has barely started.", GRN), (6.5, L, "A: one gap at a time, at every row.", ACC)],
            "pulses": lambda L: [(0, 14, 7.6, 1.7, 2.6, 6.5, ACC)],
            "ask": "Who moves the queue barriers at your event?", "next": "Three exits. One fire.", "tune": 1}


# ---------------------------------------------------------------- sim14: all at once or in waves
def waves():
    gap = 20

    def cfg(w):
        walls, gates = room(26, 9, [("right", 3, 6)])
        blocks = [[17.4, 0, 26, 9], [8.7, 0, 17.3, 9], [0, 0, 8.6, 9]]
        return {"seed": 7, "maxT": 900, "walls": walls, "gates": gates,
                "groups": [{"n": 120, "rect": b, "v0": 1.3, "pre": [w * i, w * i + 4], "routes": [[0]]} for i, b in enumerate(blocks)]}
    view = [-.3, -.3, 28.6, 9.3]
    panels = [{"label": "A · EVERYONE AT ONCE", "colour": ACC, "cfg": cfg(0), "view": view, "floor": [[0, 0, 26, 9]], "cam": [26, 4.5]},
              {"label": "B · THREE WAVES", "colour": GRN, "cfg": cfg(gap), "view": view, "floor": [[0, 0, 26, 9]], "cam": [26, 4.5]}]

    def check(res):  # same finish (within 10 %), far less time on the move and in the queue, in every random crowd
        for a, b in zip(res[0]["all"], res[1]["all"]):
            assert abs(a["total"] - b["total"]) / a["total"] < .1 and trip(b) < .65 * trip(a), (a["total"], b["total"], trip(a), trip(b))

    def card(res, t):
        a, b = res[0]["shown"], res[1]["shown"]
        qa, qb = [[trip(m) for m in r["all"]] for r in res[:2]]
        return {"rows": [("A · AT ONCE: AVERAGE TIME TO GET OUT", f"{trip(a):.0f} s", ""), ("B · IN WAVES", f"{trip(b):.0f} s", "ok")],
                "text": f"And the last person is out at almost the same time: {clock(a['total'])} against {clock(b['total'])}.",
                "small": f"Time from setting off to getting out. 360 people, one 3 m exit, a new block every {gap} s. Across 6 random crowds: {spread(qa)} s vs {spread(qb)} s; all out "
                         f"{rng(t[0])} vs {rng(t[1])}. For planned departures. In an emergency, follow the venue's evacuation plan. {MODEL}"}
    return {"folder": "sim14-leave-in-waves", "hook": ["Leave all at once,", "or in waves?"], "speed": 8, "panels": panels, "card": card, "check": check, "teams": [0, 1, 2],
            "captions": lambda L: [(0, 2.8, "The show is over. 360 people, one exit.", "#fff"), (2.8, 6.4, "A: everyone goes. Everyone queues.", ACC), (6.4, L, "B: each block waits for its turn.", GRN)],
            "pulses": lambda L: [(0, 25, 4.5, 2.4, 2.8, 6.4, ACC)],
            "ask": "Would your crowd wait for its turn?", "next": "300 people, two directions, no signs.", "tune": 2}


# ---------------------------------------------------------------- sim15: the slowest walkers set the time
def slowest():
    L_, w = 26, 6

    def cfg(k):
        walls = [[0, 0, L_, 0], [0, w, L_, w], [0, 0, 0, w]]
        gates = [{"a": [L_, 0], "b": [L_, w], "n": [1, 0]}]
        return {"seed": 7, "maxT": 600, "walls": walls, "gates": gates,
                "groups": [{"n": 95, "rect": [0, 0, 10, w], "v0": 1.3, "pre": [0, 4], "route": [0]},
                           {"n": 5, "rect": [1, 0, 6, w], "v0": .57 if k else 1.3, "v0spread": .02 if k else .15, "pre": [0, 4], "route": [0]}]}
    view = [-.3, -.3, L_ + 1.5, w + .3]
    panels = [{"label": "A · EVERYONE AT AVERAGE SPEED", "colour": GRN, "cfg": cfg(0), "view": view, "floor": [[0, 0, L_, w]], "cam": [6, 3]},
              {"label": "B · 5 OF 100 USE A WALKING FRAME", "colour": ACC, "cfg": cfg(1), "view": view, "floor": [[0, 0, L_, w]], "cam": [6, 3]}]

    def card(res, t):
        a, b = res[0]["shown"]["total"], res[1]["shown"]["total"]
        return {"rows": [("A · ALL AT AVERAGE SPEED", clock(a), "ok"), ("B · 5 WITH A WALKING FRAME", clock(b), "")],
                "text": "Plan the exit for the slowest person, not the average one. Shorter routes and help on hand both cut this time.",
                "small": f"100 people, exit line 26 m away. Across 6 random crowds: {clock(max(t[0]))} at most vs {rng(t[1])}. Speeds: 1.3 m/s, and 0.57 m/s, the measured average with a walking frame "
                         f"(Boyce et al. 1999, in Proulx and Fahy, NRC Canada). {MODEL}"}
    return {"folder": "sim15-slowest-walker", "hook": ["5 people decide", "your exit time."], "speed": 4, "panels": panels, "card": card, "check": lambda res: slower(res, 1, 0), "teams": [3, 0], "ring": 1,
            "captions": lambda L: [(0, 2.6, "100 people, one 26 m route.", "#fff"), (2.6, 6, "A: all walk at average speed.", GRN), (6, L, "B: the 5 in orange use a walking frame.", ACC)],
            "pulses": lambda L: [], "ask": "Whose walking speed is in your exit plan?", "next": "A van parked in the exit route.", "tune": 3}


SCENES = {"sim12-far-exit": far_exit, "sim13-queue-barriers": barriers, "sim14-leave-in-waves": waves, "sim15-slowest-walker": slowest}
