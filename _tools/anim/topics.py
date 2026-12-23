"""One function per animated Reel. The numbers on screen are computed here and asserted, not typed in."""
import math

AMBER, GREEN, RED, MUTED = "#FFB020", "#3DDC84", "#FF5A5F", "#9FB3C8"
G = 9.81


def gazebo_wind():
    mass, wall, span = 30, 3 * 2, 3          # kg, m² of side wall, m between legs
    lever = 1.0                              # m, half the height of the 2 m wall
    push = lambda v: .613 * v * v * wall / G  # kg-force on the wall: dynamic pressure 0.613 v² (N/m²) times area
    hold = mass * (span / 2) / lever         # the push at which it starts to tip over its downwind legs
    v_tip = math.sqrt(hold * G / (.613 * wall))
    wind = [[0, 2], [5.2, 10], [7.2, 10], [9.2, 12], [10.2, 13], [12.6, 20], [30, 20]]
    assert round(push(10)) == 37 and round(push(20)) == 150 and 10.9 < v_tip < 11.0
    return {
        "js": "gazebo_wind", "len": 14.8, "kick": "WIND ANIMATION", "title": "No weights. Watch.",
        "data": {"mass": mass, "wall": wall, "hold": hold, "wind": wind},
        "captions": [(0, 3, "Scenario: 3 × 3 m gazebo, 30 kg, one side wall.", MUTED), (3.1, 5.4, "Only its own weight holds it down.", "#fff"),
                     (5.5, 7.8, f"10 m/s: the wind pushes like {push(10):.0f} kg.", AMBER), (8, 11.2, f"Past {v_tip:.0f} m/s, the wind wins.", RED),
                     (11.4, 14.8, f"20 m/s: now it pushes like {push(20):.0f} kg.", RED)],
        "sound": {"bed": "tension", "wind": wind, "fx": [[8.3, "creak"], [9.0, "creak", 1.4], [10.35, "crash"], [11.2, "crash"]]},
        "card": {"rows": [("PUSH AT 10 m/s (36 km/h)", f"{push(10):.0f} kg", ""), ("PUSH AT 20 m/s (72 km/h)", f"{push(20):.0f} kg", "")],
                 "text": "Wind doubles, push goes up 4 times. Weigh down every leg, and take the walls off first.",
                 "small": "Push on one 3 × 2 m wall: 0.613 × wind speed² × area, shown as the weight it equals. Tipping point ignores lift under the roof, "
                          "so a real gazebo can go sooner. The tumble is an illustration. Not a ballast calculation: follow the supplier's instructions."},
    }


def drop():
    h, slow, slip = 20, 3, 2.6
    v, fall_t = math.sqrt(2 * G * h), math.sqrt(2 * h / G)
    assert round(v * 3.6) == 71 and round(fall_t, 1) == 2.0
    hit = slip + fall_t * slow
    catch = hit + 1.7 + 1 + .73
    return {
        "js": "drop", "len": 14.6, "kick": "DROPPED TOOL · 3× SLOW MOTION", "title": "One spanner. 20 m up.",
        "theme": {"bg": "#0B2F6B", "fg": "#EAF4FF", "muted": "#9DBDE8", "accent": "#FFD23F", "font": '"Avenir Next Condensed", "Helvetica Neue"', "h1": 70},
        "data": {"h": h, "slow": slow, "slip": slip, "fallT": fall_t, "v": v},
        "captions": [(0, 2.5, "Left loose on the edge of a platform.", "#9DBDE8"), (2.7, 5.6, "It takes 2 seconds to reach the ground.", "#EAF4FF"), (5.8, hit, "Faster every metre.", "#FFD23F"),
                     (hit + .1, hit + 1.6, "71 km/h. Good job nobody sat there.", "#FF9C8F"), (hit + 1.8, 14.6, "Same slip. This time it is on a lanyard.", "#3DDC84")],
        "sound": {"bed": "clockwork", "fx": [[slip, "clang", .4], [slip + .1, "fall", hit - slip - .1], [hit, "crash"], [hit + .05, "clang"], [hit + 1.7, "whoosh", .6], [hit + 2.7, "clang", .3], [catch, "creak"], [catch + .1, "bell", 76]], "card": ["clang", .7]},
        "card": {"rows": [("TIME TO GET OUT OF THE WAY", "2.0 s", ""), ("SPEED AT THE GROUND", "71 km/h", "")],
                 "text": "Tie tools on, fit toe boards, and keep people out of the area below.",
                 "small": "Free fall from 20 m: speed = √(2 × 9.81 × 20) = 19.8 m/s. Air resistance is ignored; for a steel spanner over this height it makes little difference. "
                          "The spanner is drawn larger than life. The lanyard clip is an illustration."},
    }


def lightning():
    strikes = [{"t": 1.6, "km": 2}, {"t": 9, "km": 1}, {"t": 13.4, "km": .3}]
    at = [s["t"] + s["km"] * 1000 / 343 for s in strikes]
    assert all(abs(s["km"] * 1000 / 343 / 3 - s["km"]) < .07 for s in strikes)  # "divide by 3" holds
    ticks = [[s["t"] + n, "beep", 81, .5] for s, a in zip(strikes, at) for n in range(1, int(a - s["t"]) + 1)]
    return {
        "js": "lightning", "len": 16.6, "kick": "STORM · REAL TIME", "title": "Flash. Now count.",
        "theme": {"bg": "#0D0720", "fg": "#F3EEFF", "muted": "#A79BD0", "accent": "#FFD60A", "font": 'Futura, "Avenir Next"', "h1": 62},
        "data": {"strikes": strikes, "cloud": [[0, 2.1], [2, 2], [9, 1], [13.4, .3], [20, .3]]},
        "captions": [(0, 1.5, "Get ready to count with me.", "#A79BD0"), (1.8, 7.2, "Count the seconds until you hear it.", "#F3EEFF"), (7.5, 9, "The storm is moving closer.", "#FFD60A"),
                     (9.2, 13, "Count again.", "#F3EEFF"), (13.5, 16.6, "No time to count. It is on top of you.", "#FF6B8F")],
        "sound": {"bed": "storm", "fx": ticks + [[a, "thunder", n] for a, n in zip(at, [.05, .35, 1])], "card": ["bell", 60]},
        "card": {"rows": [("EVERY 3 SECONDS", "1 km", ""), ("HEAR ANY THUNDER?", "GO INSIDE", "sm ok")],
                 "text": "Do not wait for the count to get short. Stay in for 30 minutes after the last thunder.",
                 "small": "Seconds from flash to thunder ÷ 3 = kilometres (÷ 5 = miles): NOAA. Go to a large building or a fully enclosed vehicle at the first thunder and wait 30 minutes after the last: NOAA, NWS, CDC. "
                          "Sound shown at 343 m/s. Distances not to scale with the stage."},
    }


def stopping():
    mph = .44704
    think, brake = 6 / (20 * mph), (20 * mph) ** 2 / 12       # from the Highway Code's 6 m + 6 m at 20 mph
    d = lambda s: s * mph * think + (s * mph) ** 2 / (2 * brake)
    assert abs(d(20) - 12) < 1e-9 and round(d(10), 1) == 4.5 and round(d(5), 1) == 1.9
    slow, t0, ball = 3.4, 3, 6
    hit = t0 + slow * ball / (20 * mph)
    return {
        "js": "stopping", "len": 13.4, "kick": "BRAKE TEST · SLOW MOTION", "title": "5, 10 or 20 mph?",
        "theme": {"bg": "#FFF6E3", "fg": "#1B2A38", "muted": "#6A7683", "accent": "#E4572E", "font": '"Avenir Next", "Helvetica Neue"', "ok": "#148A4B", "h1": 66},
        "data": {"slow": slow, "t0": t0, "ball": ball, "think": think, "brake": brake, "vans": [{"mph": 5, "col": "#1E88E5"}, {"mph": 10, "col": "#8E44AD"}, {"mph": 20, "col": "#E4572E"}]},
        "captions": [(0, 2.8, "Three vans on an event site.", "#6A7683"), (3, 5.2, "A ball rolls out, 6 m in front.", "#1B2A38"), (hit, 9.4, "At 20 mph the brakes have only just come on.", "#D7261E"),
                     (9.6, 13.4, "If a ball rolls out, a child may follow.", "#D7261E")],
        "sound": {"bed": "funk", "fx": [[0, "engine", hit + .4, .8], [t0, "pop", 74], [t0 + .12, "beep", 88], [hit, "crash"], [hit, "skid", 4.4], [t0 + slow * think, "skid", 2.2, .5], [9.6, "whoosh", .5]], "card": ["pop", 50, 2.5]},
        "card": {"rows": [("5 mph STOPS IN", "1.9 m", "ok"), ("20 mph STOPS IN", "12 m", "")],
                 "text": "4 times the speed, 6 times the distance. Set a low site limit and keep people and vehicles apart.",
                 "small": "20 mph figure: UK Highway Code (6 m thinking + 6 m braking). 5 and 10 mph use the same reaction time (0.67 s) and braking. "
                          "Dry road, alert driver. Wet grass, mud or a heavy load will take longer."},
    }


def sling():
    leg = lambda a: 1000 / (2 * math.cos(math.radians(a / 2)))
    assert [round(leg(a)) for a in (60, 90, 120, 150)] == [577, 707, 1000, 1932]
    return {
        "js": "sling", "len": 14.4, "kick": "LIFTING · ON THE CHALKBOARD", "title": "Same load. Wider angle.",
        "theme": {"bg": "#20392F", "fg": "#F5F2E8", "muted": "#A9BDB1", "accent": "#FFE27A", "font": '"Chalkboard SE", "Chalkboard"', "ok": "#8FE3A0", "h1": 60},
        "data": {"load": 1000, "angles": [[0, 60], [2.6, 60], [4.4, 90], [6, 90], [7.8, 120], [10, 120], [12, 150], [30, 150]]},
        "captions": [(0, 2.6, "One hook, two slings, 1,000 kg.", "#A9BDB1"), (2.8, 6, "Shorter slings open the angle.", "#F5F2E8"), (6.2, 10, "At 120° each leg carries the full 1,000 kg.", "#FFE27A"), (10.2, 14.4, "At 150° it is almost double the load.", "#FF8A80")],
        "sound": {"bed": "schoolroom", "fx": [[2.8, "creak", .7], [3.6, "creak", .8], [6.4, "creak"], [7.2, "creak"], [7.9, "bell", 65], [10.3, "creak", 1.4], [10.9, "creak", 1.5], [11.5, "creak", 1.7], [12, "clang", .8]], "card": ["pop", 62, 2.5]},
        "card": {"rows": [("EACH LEG AT 60°", "577 kg", "ok"), ("EACH LEG AT 120°", "1,000 kg", "")],
                 "text": "Nothing got heavier. Keep the angle small, never go past 120°, and use longer slings if you need to.",
                 "small": "Two equal legs, load in the middle: tension = load ÷ (2 × cos of half the angle between the legs). Many slings are rated for smaller angles, so check the tag. "
                          "Lifts must be planned by a competent person. Angles are measured between the legs."},
    }


def density():
    step = 2.4
    return {
        "js": "density", "len": 16, "kick": "CROWD DENSITY IN 3D", "title": "Would you stand here?",
        "theme": {"bg": "#EDF2FA", "fg": "#25324A", "muted": "#6C7A94", "accent": "#E23D28", "font": '"Helvetica Neue", Helvetica, Arial', "ok": "#15925A", "h1": 62},
        "data": {"step": step, "words": ["Plenty of room to walk around.", "Common planning figure for standing areas.", "Getting close. Walking takes effort.", "You bump into people without meaning to.", "The upper limit for standing crowds.", "You can no longer choose where you go."]},
        "captions": [(0, 4.7, "Scenario: a 4 × 4 m pen, filling up.", "#6C7A94"), (4.8, 9.4, "Watch how much room is left to move.", "#25324A"), (9.6, 11.9, "Stop letting people in before this.", "#D98200"), (12.1, 16, "Now the crowd moves you.", "#E23D28")],
        "sound": {"bed": "drumline", "step": step, "fx": [[i * step + k * .09, "pop", 64 + i * 2 + k % 3, .7] for i in range(6) for k in range(7)] + [[4 * step, "bell", 62], [5 * step, "hit"]], "card": ["hit"]},
        "card": {"rows": [("COMMON PLANNING FIGURE", "2 /m²", "ok"), ("UPPER LIMIT, STANDING", "5 /m²", "")],
                 "text": "Watch the busiest spot, not the average, and slow the flow in early.",
                 "small": "UK planning figure and limit: Prof. G. Keith Still; Purple Guide figure via InCrowd. Loss of control at 6 to 7 per m²: Fruin; Helbing et al. 2007. "
                          "Limits vary by country and venue. Illustrative animation of 16 m²."},
    }


def noise():
    step, levels = 2.3, [85, 88, 91, 94, 97, 100]
    allowed = [8 / 2 ** ((d - 85) / 3) for d in levels]
    assert allowed == [8, 4, 2, 1, .5, .25]
    hours = [[0, 8]] + [p for i in range(1, 6) for p in ([i * step, allowed[i - 1]], [i * step + .5, allowed[i]])] + [[40, .25]]
    return {
        "js": "noise", "len": 15.4, "kick": "NOISE · CREW HEARING", "title": "+3 dB halves your time",
        "theme": {"bg": "#0B0518", "fg": "#FFFFFF", "muted": "#A596C8", "accent": "#FF4FD8", "font": '"Avenir Next", "Helvetica Neue"', "ok": "#36E2FF", "h1": 62},
        "data": {"step": step, "levels": levels, "allowed": allowed, "hours": hours},
        "captions": [(0, 2.2, "Daily limit without ear protection (NIOSH).", "#A596C8"), (2.4, 6.8, "It only sounds a little louder.", "#fff"), (7, 11.4, "But your time keeps halving.", "#FFD23F"), (11.6, 15.4, "100 dB: your day is over in 15 minutes.", "#FF6BD9")],
        "sound": {"bed": "synthwave", "fx": [[i * step, "beep", 69 + i * 3, .8 + .12 * i] for i in range(1, 6)] + [[i * step, "whoosh", .4] for i in range(1, 6)], "card": ["beep", 57, 2.5]},
        "card": {"rows": [("AT 85 dB(A)", "8 hours", "sm ok"), ("AT 100 dB(A)", "15 min", "sm")],
                 "text": "Measure it, move people back, rotate crew, and wear protection that fits.",
                 "small": "NIOSH recommended daily limit: 85 dB(A) for 8 hours, halved for every 3 dB. Legal limits differ: UK law requires hearing protection from 85 dB(A) averaged over the day, "
                          "and US OSHA uses 90 dB(A) with a 5 dB step."},
    }


TOPICS = {"a01-gazebo-wind": gazebo_wind, "a02-dropped-spanner": drop, "a03-flash-to-bang": lightning, "a04-stopping-distance": stopping,
          "a05-sling-angle": sling, "a06-crowd-density-3d": density, "a07-noise-time": noise}
