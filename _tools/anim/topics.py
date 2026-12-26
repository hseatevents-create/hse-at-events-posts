"""One function per animated Reel. The numbers on screen are computed here and asserted, not typed in."""
import json, math, tempfile
from pathlib import Path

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


def rain():
    area, mm = 6 * 6, 20
    kg = area * mm                                            # 1 mm of rain on 1 m2 is 1 litre, 1 kg
    assert kg == 720
    fall = 11.2
    return {
        "js": "rain", "len": 14.6, "kick": "RAIN ON A FLAT ROOF", "title": "It is only a puddle.",
        "theme": {"bg": "#F6EAD7", "fg": "#20475A", "muted": "#5A6B70", "accent": "#C8362B", "font": '"Gill Sans", "Trebuchet MS"', "h1": 54, "ok": "#1E7A4F"},
        "data": {"rain": [[0, 0], [1.2, 0], [fall, mm], [30, mm]], "leave": 7.6, "fall": fall},
        "captions": [(0, 2.8, "Scenario: 6 × 6 m roof that cannot drain.", "#5A6B70"), (3, 6, "Every 1 mm of rain adds 36 kg.", "#20475A"), (6.2, 8.6, "The fabric sags, so it holds even more.", "#20475A"),
                     (8.8, 11.1, "Everyone out before anyone touches it.", "#C8362B"), (11.3, 14.6, "20 mm of rain: 720 kg over your head.", "#C8362B")],
        "sound": {"bed": "puddles", "fx": [[6.3, "creak"], [8.4, "creak", 1.2], [10.3, "creak", 1.5], [fall, "crash"], [fall + .3, "splash"]], "card": ["drip", 76]},
        "card": {"rows": [("1 mm OF RAIN ON 1 m²", "1 kg", ""), ("20 mm ON A 6 × 6 m ROOF", "720 kg", "")],
                 "text": "Keep the fabric tight so water runs off. If it pools: people out first, then clear it.",
                 "small": "Weight = area × depth of rain, with none of it draining away. Real roofs drain some, so the load can be lower. The moment of collapse is an illustration, "
                          "not a prediction. Follow the tent supplier's instructions."},
    }


def cable():
    watts, volts = 3000, 230
    assert round(watts / volts) == 13
    melt = 9.6
    return {
        "js": "cable", "len": 13.6, "kick": "HEAT CAMERA STYLE", "title": "Unwind it first.",
        "theme": {"bg": "#0A0418", "fg": "#fff", "muted": "#A99BC9", "accent": "#FFB000", "font": '"Avenir Next"', "h1": 66},
        "data": {"melt": melt},
        "captions": [(0, 2.6, "One is still wound up. One is laid out.", "#A99BC9"), (2.8, 6, "A 3 kW heater pulls about 13 amps.", "#fff"), (6.2, 9.4, "In the coil, the heat cannot get out.", "#FFB000"), (9.7, 13.6, "Plastic melts. That is how a fire starts.", "#FF7A5A")],
        "sound": {"bed": "hum", "fx": [[1, "click"], [7.4, "zap", .25, .5], [8.6, "zap", .4, .7], [melt, "zap", .9, 1.2], [melt + .6, "pop"]], "card": ["click", 1.3]},
        "card": {"rows": [("HEATER ON A LEAD", "13 A", ""), ("MANY REELS ARE RATED ONLY", "10 A or less", "sm")],
                 "text": "Unwind the whole reel before you plug in anything that heats.",
                 "small": "3,000 W ÷ 230 V = 13 A. Many cable reels are rated 10 A or less: Electrical Safety First. Read the label on yours, it gives a wound and an unwound limit. "
                          "The heat colours are an illustration, not measured temperatures. Many reels have a cut-out; do not rely on it."},
    }


def forklift():
    truck, load, half, radius = 3500, 1200, .5, 3
    cg = lambda h: (truck * .6 + load * (h + .4)) / (truck + load)       # height of the shared centre of gravity
    tip = lambda h: 3.6 * math.sqrt(G * radius * half / cg(h))           # km/h at which the sideways pull beats the wheels
    lo, hi = .2, 3.0
    assert round(tip(hi)) == 12 and round(tip(lo)) == 18
    speed = [[0, 3], [1.5, 3], [9, 13], [30, 13]]
    return {
        "js": "forklift", "len": 13.6, "kick": "LEVEL 1: THE TURN", "title": "Load up. Game over.",
        "theme": {"bg": "#1B1240", "fg": "#fff", "muted": "#A79BE8", "accent": "#FFE66D", "font": 'Monaco, Menlo', "h1": 58, "ok": "#37F27B"},
        "data": {"speed": speed, "radius": radius, "trucks": [{"load": h, "cg": cg(h), "tip": tip(h)} for h in (lo, hi)]},
        "captions": [(0, 2.8, "Two trucks. Same load. Same turn.", "#A79BE8"), (3, 6, "Dot = balance point.", "#fff"), (6.2, 7.7, "Line leaves the wheels = tip.", "#FFE66D"), (8.1, 10.4, "Load up: tips at 12 km/h.", "#FF8A5A"), (10.6, 13.6, "Load low: still standing.", "#37F27B")],
        "sound": {"bed": "chiptune", "fx": [[6.2, "coin"], [8.9, "crash"], [9.1, "lose"], [10.7, "coin"]], "card": ["coin"]},
        "card": {"rows": [("LOAD 3 m UP TIPS AT", "12 km/h", ""), ("LOAD LOW TIPS AT", "18 km/h", "ok")],
                 "text": "Forks low, mast tilted back, slow before the turn. Seat belt on.",
                 "small": "Example: 3.5 t truck, 1.2 t load, 3 m turn. Tips when v² ÷ (g × radius) = half width ÷ balance height. Simplified: a real truck stands on a triangle, "
                          "tyres and floor give way, so it can go sooner. These are not safe speeds."},
    }


def bbqco():
    ppm, t0, step = [400, 1600, 3200], 3.4, 2.7
    out = t0 + 3 * step + .3
    return {
        "js": "bbqco", "len": out + 2.7, "kick": "CARBON MONOXIDE", "title": "No smell. No warning.",
        "theme": {"bg": "#F4E3B2", "fg": "#1F3B34", "muted": "#5B6B4C", "accent": "#C23B4B", "font": 'Rockwell, "American Typewriter"', "h1": 62, "ok": "#2F5D4C"},
        "data": {"ppm": ppm, "t0": t0, "step": step, "out": out, "fill": [[0, 0], [2, 0], [out, 1], [30, 1]],
                 "effect": ["Headache in 1 to 2 hours.", "Headache and dizziness in 20 minutes.", "Headache in 5 to 10 min. Deadly within 30."]},
        "captions": [(0, 3.2, "A barbecue in a tent, just to keep warm.", "#5B6B4C"), (3.5, 6.1, "We drew the gas red. In real life: invisible.", "#1F3B34"), (6.3, 8.8, "It feels like tiredness.", "#1F3B34"), (9, out - .1, "The time you have gets shorter.", "#C23B4B"), (out + .1, out + 2.7, "Feel ill in a tent? Get out first.", "#C23B4B")],
        "sound": {"bed": "campfire", "fx": [[t0 + i * step, "bell", 57 - 4 * i] for i in range(3)] + [[out, "whoosh", .6]], "card": ["bell", 62]},
        "card": {"rows": [("AT 1,600 ppm", "20 min to a headache", "sm"), ("AT 3,200 ppm", "deadly within 30 min", "sm")],
                 "text": "Never bring a barbecue inside a tent, even when it looks out.",
                 "small": "Times are from published carbon monoxide tables (OSHA, Kidde) and vary with the person. The numbers show what each level does. They are not a measurement or a forecast for this tent. "
                          "Fresh air first, then call emergency services."},
    }


def queue():
    people, sec = 3000, 10
    arrive, rate = people / 60, 60 / sec
    left = lambda lanes: 60 * (arrive - lanes * rate)
    clear = lambda lanes: left(lanes) / (lanes * rate)
    assert left(4) == 1560 and clear(4) == 65 and left(8) == 120 and clear(8) == 2.5
    end = 11.2
    return {
        "js": "queue", "len": end + 3.4, "kick": "GATE MATHS · 1 HOUR IN 10 SECONDS", "title": "4 lanes or 8?",
        "theme": {"bg": "#FFF7E6", "fg": "#2D2A4A", "muted": "#6E6A8C", "accent": "#E0352B", "font": '"Arial Rounded MT Bold", "Avenir Next"', "h1": 72, "ok": "#1B8A4B"},
        "data": {"arrive": arrive, "rate": rate, "end": end},
        "captions": [(0, 2.8, "Scenario: 3,000 people arrive in one hour.", "#6E6A8C"), (3, 6, "Bag check: 10 seconds each.", "#2D2A4A"), (6.2, end - .1, "One counter = 10 people waiting.", "#2D2A4A"), (end + .1, end + 3.4, "Doors were an hour ago. Look at the top.", "#E0352B")],
        "sound": {"bed": "oompah", "fx": [[1 + .9 * i, "pop"] for i in range(11)] + [[end + .4, "bell", 72]], "card": ["pop"]},
        "card": {"rows": [("4 LANES: STILL WAITING", "1,560", ""), ("8 LANES: STILL WAITING", "120", "ok")],
                 "text": "People per minute ÷ (60 ÷ seconds per check) = lanes you need. Then add spare.",
                 "small": "50 people a minute ÷ 6 a minute per lane = 8.3 lanes, so even 8 falls slightly behind. Arrivals are spread evenly here; real crowds come in peaks. "
                          "Time your own check. The UK Green Guide caps any entry point at 660 people an hour."},
    }


def bacteria():
    n = lambda m: 2 ** (m // 20)
    assert n(120) == 64 and n(240) == 4096
    end = 13
    return {
        "js": "bacteria", "len": end + 2.4, "kick": "FOOD LEFT OUT · 4 HOURS IN 12 SECONDS", "title": "It starts with one.",
        "theme": {"bg": "#F3E8F6", "fg": "#3A1B4A", "muted": "#7A6288", "accent": "#C8102E", "font": '"Trebuchet MS", "Avenir Next"', "h1": 70, "ok": "#1E8E5A"},
        "data": {"end": end},
        "captions": [(0, 3, "One germ on a warm tray of chicken.", "#7A6288"), (3.2, 6.9, "It can split in two every 20 minutes.", "#3A1B4A"), (7.1, 9, "2 hours: 64. Time is up.", "#C8102E"), (9.2, end - .2, "Every split now adds more than all before.", "#3A1B4A"), (end, end + 2.4, "4 hours: 4,096. Into the bin.", "#C8102E")],
        "sound": {"bed": "minimal", "fx": [[1.2 + (end - 1.2) * i / 12, "drip", 60 + 2 * i] for i in range(1, 13)], "card": ["drip", 84]},
        "card": {"rows": [("AFTER 2 HOURS", "64", ""), ("AFTER 4 HOURS", "4,096", "")],
                 "text": "Hot food above 63 °C, cold food below 8 °C. Write down the time it left the fridge or the heat.",
                 "small": "Fastest case: doubling every 20 minutes between 4 and 60 °C (USDA). Real growth depends on the food, the germ and the temperature. "
                          "US advice: throw it away after 2 hours out, or 1 hour above 32 °C. 63 °C and 8 °C are the limits in England."},
    }


def ladder():
    kg = 80
    push = lambda a: kg * .75 / math.tan(math.radians(a))      # smooth wall, light ladder, worker 3/4 of the way up
    assert round(push(75)) == 16 and round(push(56)) == 40
    slip = 10.4
    return {
        "js": "ladder", "len": 14, "kick": "LADDER ANGLE", "title": "4 up, 1 out.",
        "theme": {"bg": "#FBFBF6", "fg": "#3B4252", "muted": "#7A8294", "accent": "#D7263D", "font": 'Noteworthy, "Bradley Hand"', "h1": 64, "ok": "#1E8E5A"},
        "data": {"kg": kg, "angles": [[0, 75], [4.6, 75], [slip, 56], [30, 56]], "slip": slip, "slipA": 56, "rule": [.8, 4.5]},
        "captions": [(0, 4.4, "4 up, 1 out is about 75 degrees.", "#1E8E5A"), (4.6, 7.6, "Now pull the foot out a little.", "#3B4252"), (7.8, slip - .1, "The push on the foot more than doubles.", "#D7263D"), (slip + .1, 14, "The floor lets go first.", "#D7263D")],
        "sound": {"bed": "pizzicato", "fx": [[.9 + i * .25, "pop"] for i in range(4)] + [[8.6, "creak"], [slip, "slide", .7], [slip + .72, "crash"]], "card": ["step", 1.6]},
        "card": {"rows": [("SIDEWAYS PUSH AT 75°", "16 kg", "sm ok"), ("SIDEWAYS PUSH AT 56°", "40 kg", "sm")],
                 "text": "For every 4 units up, put the foot 1 unit out. Firm dry ground, and secure it.",
                 "small": "80 kg person three quarters of the way up, smooth wall, ladder weight ignored: push = weight × 0.75 ÷ tan(angle), shown as the weight it equals. "
                          "The slip point is an example for a poor floor. The right angle does not make a wet floor safe."},
    }


def fire():
    q = lambda s: 1055 * (s / 150) ** 2
    assert round(q(30)) == 42 and round(q(150) / q(30)) == 25
    end = 12
    return {
        "js": "fire", "len": end + 2.2, "kick": "FIRE GROWTH · 150 SECONDS IN 11", "title": "It looks small. Go.",
        "theme": {"bg": "#070302", "fg": "#FFF1E0", "muted": "#C09A80", "accent": "#FF7A1A", "font": 'Impact, "Arial Narrow"', "h1": 76},
        "data": {"end": end, "leave": 5.4},
        "captions": [(0, 2.8, "Boxes behind a bar catch fire.", "#C09A80"), (3, 5.2, "30 seconds: you think you have time.", "#FFF1E0"), (5.5, 8.6, "Double the time, 4 times the heat.", "#FFD08A"), (8.8, end - .4, "Smoke is already filling the top.", "#FFD08A"), (end - .2, end + 2.2, "150 seconds: flames taller than you.", "#FF8A5A")],
        "sound": {"bed": "taiko", "fx": [[5.4, "alarm", 2.6]], "card": ["crash"]},
        "card": {"rows": [("HEAT AT 30 SECONDS", "42 kW", ""), ("HEAT AT 150 SECONDS", "1,055 kW", "")],
                 "text": "5 times longer, 25 times more heat. Raise the alarm and get people out first.",
                 "small": "The standard \"fast\" design fire used in fire engineering: 1,055 kW × (seconds ÷ 150)². Some fires grow quicker, some slower. "
                          "Flame height from Heskestad's formula for a 1.2 m wide fire. Only use an extinguisher if you are trained, the fire is small and your exit is behind you."},
    }


def push():
    kg = lambda n: n / G
    assert round(kg(1370), -1) == 140 and round(kg(3430), -1) == 350 and round(kg(4500), -1) == 460
    return {
        "js": "push", "len": 13.4, "kick": "CROWD PRESSURE", "title": "5 people. 1 rail.",
        "theme": {"bg": "#fff", "fg": "#111", "muted": "#666", "accent": "#E30613", "font": '"Helvetica Neue", Helvetica', "h1": 70, "ok": "#111"},
        "data": {"join": [1, 1.6, 2.2, 5.4, 6], "force": [[0, 0], [2.4, 0], [3, 140], [5.7, 140], [6.4, 350], [9.6, 350], [10.3, 460], [30, 460]],
                 "steps": [{"t": 3, "txt": "140 kg", "sub": "from 3 people"}, {"t": 6.3, "txt": "350 kg", "sub": "from 5 people"}, {"t": 9.8, "txt": "460 kg", "sub": "bent real steel railings", "crowd": True}]},
        "captions": [(0, 2.8, "They lean and push on a rail.", "#666"), (3, 6.1, "Measured in tests, not guessed.", "#111"), (6.3, 9.6, "Two more people. More than double.", "#E30613"), (9.9, 13.4, "In crowd disasters it goes past this.", "#E30613")],
        "sound": {"bed": "industrial", "fx": [[t + .3, "step", 1.6] for t in (1, 1.6, 2.2, 5.4, 6)] + [[3, "stab", 45], [6.3, "stab", 48], [9.8, "crash"], [9.8, "stab", 52], [10.2, "creak", 1.6]], "card": ["step", 2]},
        "card": {"rows": [("5 PEOPLE PUSHING", "350 kg", ""), ("RAILS HAVE BENT AT", "460 kg", "")],
                 "text": "Stop the crowd building up. Do not count on the barrier to hold it.",
                 "small": "Fruin, The Causes and Prevention of Crowd Disasters: 1,370 N from 3 people, 3,430 N from 5, and railings bent after crowd incidents show more than 4,500 N. "
                          "Force shown as the weight it equals. Figures are drawn as an illustration. Use barriers rated for the crowd load."},
    }


def car():
    f = [(0, 0), (10, 19), (20, 29), (30, 34), (60, 43)]       # average rise in degrees F measured in parked cars
    rise = [[m, d / 1.8] for m, d in f]
    assert round(25 + rise[1][1]) == 36 and round(25 + rise[4][1]) == 49
    end = 12
    return {
        "js": "car", "len": end + 2.2, "kick": "EVENT CAR PARK · SPEEDED UP", "title": "Just 10 minutes?",
        "theme": {"bg": "#FFF3D6", "fg": "#3B1F3F", "muted": "#8A5F70", "accent": "#C8402F", "font": '"American Typewriter", Rockwell', "h1": 68, "ok": "#1F7E78"},
        "data": {"rise": rise, "clock": [[0, 0], [1.4, 0], [3.4, 10], [5.8, 10], [end, 60], [30, 60]]},
        "captions": [(0, 3, "It is 25 °C outside. A nice day.", "#8A5F70"), (3.2, 5.9, "10 minutes: 36 °C inside.", "#C8402F"), (6.1, 9, "A window left open a bit hardly helps.", "#3B1F3F"), (9.2, end - .4, "The first 10 minutes heat up fastest.", "#3B1F3F"), (end - .2, end + 2.2, "1 hour: 49 °C inside.", "#C8402F")],
        "sound": {"bed": "bossa", "fx": [[1.4, "click", 1.4], [3.4, "bell", 72], [8.9, "bell", 67], [end, "bell", 60]], "card": ["bell", 65]},
        "card": {"rows": [("INSIDE AFTER 10 MINUTES", "36 °C", ""), ("INSIDE AFTER 1 HOUR", "49 °C", "")],
                 "text": "Never leave a child or a dog in the car. Tell guests before they arrive, and patrol the car park.",
                 "small": "Average rise measured in parked cars: 10.6 °C in 10 minutes and 23.9 °C in an hour, added here to a 25 °C day. Your car, the sun and the wind change it. "
                          "See someone trapped and unwell? Call emergency services at once."},
    }


def radar():
    signal, stop = 9.2, 10.4
    return {
        "js": "radar", "len": 14, "kick": "REVERSING VEHICLE", "title": "They cannot see you.",
        "theme": {"bg": "#04140C", "fg": "#D6FFE6", "muted": "#7FBF9B", "accent": "#39FF88", "font": 'Menlo, Monaco', "h1": 58, "ok": "#39FF88"},
        "data": {"tail": [[0, 860], [1, 860], [stop, 1150], [30, 1150]], "walkX": [[0, 190], [1.2, 190], [5, 500], [30, 500]], "walkY": [[0, 1370], [5, 1310], [30, 1310]], "signal": signal, "stop": stop, "sig": [330, 1280]},
        "captions": [(0, 2.6, "Green = what the mirrors show.", "#7FBF9B"), (2.8, 5.4, "Walk behind it and you vanish.", "#D6FFE6"), (5.6, 9, "It beeps. You are wearing ear defenders.", "#FF8A96"), (signal, 11.4, "A signaller in the mirror.", "#FFD60A"), (11.6, 14, "Better: a route with no reversing.", "#39FF88")],
        "sound": {"bed": "sonar", "fx": [[1, "reverse", stop - 1.2], [signal, "whoosh", .5], [stop, "skid", .6, .7], [stop + .1, "hit"]], "card": ["beep", 81]},
        "card": {"rows": [("DEATHS WITH VEHICLES AT WORK", "nearly 1 in 4", "sm"), ("HAPPENED WHILE", "reversing", "sm")],
                 "text": "One-way routes first. If you must reverse, use a trained signaller and keep everyone else out.",
                 "small": "Share of deaths: HSE (Great Britain). Mirror zones are simplified; every vehicle is different, so sit in the seat and check yours. "
                          "The signaller must stay visible to the driver. If the driver loses sight of them: stop."},
    }


def lift():
    lim = lambda d: 23 * 25 / d
    assert lim(50) == 11.5 and lim(25) == 23 and 38 < 23 * 25 / 15 < 39
    return {
        "js": "lift", "len": 14, "kick": "LIFTING", "title": "Hug the box.",
        "theme": {"bg": "#EFE3C8", "fg": "#2B2A33", "muted": "#77694C", "accent": "#C7402D", "font": 'Futura, "Avenir Next"', "h1": 66, "ok": "#1F6F78"},
        "data": {"kg": 15, "dist": [[0, 25], [2.8, 25], [8.6, 50], [11, 50], [12.4, 25], [30, 25]]},
        "captions": [(0, 2.6, "One 15 kg flight case.", "#77694C"), (2.8, 5.8, "Same case, now further from your body.", "#2B2A33"), (6, 8.6, "Past 38 cm it is over the limit.", "#C7402D"), (8.8, 11, "At 50 cm the limit is cut in half.", "#C7402D"), (11.2, 14, "Pull it in. Same case, under the limit.", "#1F6F78")],
        "sound": {"bed": "walkjazz", "fx": [[2.8, "creak", .8], [5.9, "stab", 45], [8.6, "creak", 1.2], [12.3, "pop"], [12.4, "step", 1.6]], "card": ["step", 1.8]},
        "card": {"rows": [("LIMIT HELD AT 25 cm", "23 kg", "ok"), ("LIMIT HELD AT 50 cm", "11.5 kg", "")],
                 "text": "Step in close, hold it against you, then lift. Or use the trolley.",
                 "small": "NIOSH lifting equation: 23 kg × 25 ÷ distance in cm, measured from the ankles to the hands. That is the best case. Lifting from the floor, twisting, or repeating it lowers the limit more. "
                          "A guide, not a legal or personal safe limit."},
    }


def rcd():
    ma = 230 / 1000 * 1000                                     # 230 V through about 1,000 ohms of body
    assert ma == 230 and ma > 5 * 30 and ma / 1000 < 13 / 50
    touch, trip = 3.6, 7.4
    return {
        "js": "rcd", "len": 13, "kick": "ELECTRIC SHOCK · SLOW MOTION", "title": "The fuse won't save you!",
        "theme": {"bg": "#FFF200", "fg": "#111", "muted": "#5C5700", "accent": "#D7141A", "font": '"Chalkboard SE", "Comic Sans MS"', "h1": 52, "ok": "#0B7A3B"},
        "data": {"touch": touch, "trip": trip},
        "captions": [(0, 3.4, "A damaged cable on a wet field.", "#5C5700"), (touch, 7.2, "230 mA through you. It can stop your heart.", "#D7141A"), (trip, 9.8, "The RCD cuts the power in 0.04 seconds.", "#0B6B34"), (10, 13, "The fuse needs over 13 amps. It waits.", "#D7141A")],
        "sound": {"bed": "bigband", "fx": [[touch, "zap", trip - touch, .8], [touch, "stab", 57], [trip, "click", 1.8], [trip, "stab", 60], [trip + .1, "zap", 13 - trip, .35]], "card": ["stab", 57]},
        "card": {"rows": [("CURRENT THROUGH YOU", "0.23 A", ""), ("TO BLOW A 13 A FUSE", "over 13 A", "sm")],
                 "text": "Put a 30 mA RCD on every outdoor supply. Press its test button before use.",
                 "small": "230 V ÷ about 1,000 Ω of body = 0.23 A (example). A 30 mA RCD must trip within 40 ms at 150 mA or more. It detects current leaking to earth: "
                          "it does not help if you touch live and neutral together. Damaged cables still go in the bin."},
    }


def dry_tree():
    kw, kettle = 7362, 3
    assert round(kw / kettle) == 2454
    ign, peak = 3.2, 12.2
    return {
        "js": "tree3d", "len": 17, "kick": "REAL FIRE TEST · RE-DRAWN IN 3D", "title": "Which one is dry?",
        "theme": {"bg": "#050A1C", "fg": "#F4F7FF", "muted": "#9DB0D8", "accent": "#FFB84D", "font": 'Copperplate, "Avenir Next"', "h1": 64, "ok": "#5CF0A0"},
        "data": {"ign": ign, "peak": peak, "out": 5.8},
        "captions": [(0, 3, "Cut the same day. One got no water.", "#9DB0D8"), (ign, 5.7, "A small flame touches both.", "#F4F7FF"), (5.9, 8.7, "With water: it goes out by itself.", "#5CF0A0"),
                     (8.9, peak - .1, "Without water: it climbs the tree.", "#FFB84D"), (peak, 14.6, "31 seconds. The whole tree.", "#FF8A5A"), (14.8, 17, "That is about 2,450 kettles at once.", "#FF8A5A")],
        "sound": {"bed": "musicbox", "ign": ign, "peak": peak, "fx": [[ign, "pop"], [5.8, "splash"], [peak - .5, "whoosh", .8], [peak, "crash"], [peak + .1, "hit"]], "card": ["bell", 79]},
        "card": {"rows": [("DRY TREE, 31 SECONDS", "7,362 kW", ""), ("WATERED TREE, 3 TRIES", "went out", "ok")],
                 "text": "Water it every day. 1 m from any heat. Never in front of an exit. Lights off when you close.",
                 "small": "Peak heat measured by NIST (Technical Note 2131): one dry and one watered 2.1 m Douglas fir, cut four weeks before, each in a mock room corner with a chair and a shelf. One test each, not a forecast for your tree. "
                          "The clock is for the dry tree and runs about 3 times faster than life. The spread between start and peak is drawn, not measured. Kettle = 3 kW."},
    }



def film(scene, n, hook, caps, look, theme, over, bed, fx, card, hook_end=2.65, meta=None, hold=0, **data):
    """A Blender film (../film/<scene>.py, n frames at 30 fps, last one held for hold seconds) with the text layer of film.js."""
    d = Path(tempfile.gettempdir()) / "film"
    return {
        "js": "film", "len": n / 30 + hold, "kick": "", "title": "", "theme": {"fg": "#fff", "muted": "rgba(255,255,255,.82)"} | theme, "captions": [],
        "data": {"frames": (d / scene).as_uri(), "n": n, "hook": hook, "hookEnd": hook_end, "caps": caps, "look": look, "over": over, "meta": json.loads((d / f"{scene}.json").read_text()) if meta else None} | data,
        "sound": {"bed": bed, "fx": fx[0], "card": fx[1]}, "card": card,
    }


def domino_film():
    assert 1.5 ** 12 > 129 and 2.1e6 < 1.5 ** 36 < 2.3e6 and abs(8 * 1.5 ** 12 - 1038) < 1  # 13 pieces, each 1.5 times larger in every direction
    at = lambda f: round((f - 1) / 30, 2)
    run = [[at(98 + 13 * i), "knock", 86 - 4 * i, .45 + .06 * i] for i in range(12)]
    red = "#E8281C"
    return film(
        "domino", 525, [["This 8 mm domino"], ["can knock over"], ["a 1 metre one", red]],
        [[2.75, 5.3, "Each one is 1.5 times bigger than the last."], [5.4, 8.0, "Small knock. Bigger knock."], [8.2, 10.75, "The last one weighs 2 million times more."],
         [10.95, 13.0, "Now take out just one."], [13.1, 15.7, "Accidents can build up the same way."], [15.9, 18.4, "Fix one cause. The big one never falls."]],
        {"size": 118, "cap": 66, "box": "#fff", "boxFg": "#111", "r": 14, "hl": 1}, {"bg": "rgba(16,14,12,.86)", "accent": "#FF5A4D", "font": '"Futura Condensed ExtraBold", "Futura"'},
        [], "ragtime", (run + [[at(254), "knock", 38, 1.3], [at(288), "crash"], [at(288), "hit"], [at(326), "whoosh", .8], [at(352), "pop", 62], [at(380), "bell", 84]] + [[at(402 + 11 * i), "knock", 86 - 4 * i, .45 + .06 * i] for i in range(7)] + [[16.6, "bell", 79]], ["knock", 60, 1.2]),
        {"rows": [("FIRST DOMINO TO LAST", "8 mm to 1 m", "sm"), ("DOMINOES YOU MUST REMOVE", "one", "ok")],
         "text": "A loose cable, a blocked exit, a skipped check. Fix one today.",
         "small": "Simulated and shown in slow motion. Every piece is 1.5 times larger in height, width and thickness, the known limit is a little higher. Accidents as falling dominoes: H. W. Heinrich, 1931. "
                  "It is a simple picture. Real accidents often have several causes at once."},
        shake=[[at(288), 14]], hold=1)


def cylinder_film():
    assert 2000 / 32 > 60
    y, w = "#FFD60A", "#fff"
    return film(
        "cylinder", 465, [["One knock turns this"], ["into a rocket", y]],
        [[2.8, 5.6, "No chain. No cap. Over 2,000 psi inside."], [5.75, 7.6, "The valve snaps off."], [7.75, 9.4, "It can go through a block wall."], [9.5, 11.2, "60 times the pressure of a car tyre."],
         [11.4, 13.3, "Same knock. Now chained, cap on."], [13.4, 15.45, "It stays where it is."]],
        {"size": 168, "cap": 74, "box": y, "boxFg": "#111", "upper": True}, {"bg": "rgba(10,12,16,.87)", "accent": y, "font": '"DIN Condensed", "Impact"', "ok": "#3DDC84"},
        [{"k": "flash", "a": 5.72}], "surf",
        ([[1.2, "slide", 1.6], [3.3, "clang", .7], [3.35, "creak", 1], [5.72, "clang", 1.6], [5.75, "jet", 1.9], [6.2, "whoosh"], [7.65, "crash"], [7.65, "hit"], [7.9, "crash"], [8.6, "slide", 1.1], [11.27, "whoosh", .6], [11.5, "slide", 1.1], [12.65, "chain"], [12.65, "clang", .5]], ["clang", .5]),
        {"rows": [("PRESSURE INSIDE A FULL CYLINDER", "over 2,000 psi", ""), ("ONE CHAIN AND ONE CAP", "stays put", "ok")],
         "text": "Store it upright and chained. Cap on whenever it is not in use.",
         "small": "2,000 psi is about 140 bar. A car tyre is about 32 psi. Drawn from published accident reports, in slow motion. How far a real cylinder goes depends on its pressure, its size and how the valve breaks."},
        shake=[[5.72, 16], [7.65, 30]])


def trench_film():
    slab = .75 * 1.32 * 1.9                                      # m3 of loose side in the scene
    assert slab * 1500 > 2800
    o = "#FFB26B"
    return film(
        "trench", 470, [["This wall of soil"], ["outweighs a car", o]],
        [[2.8, 5.0, "And it can fall with no warning."], [5.1, 8.3, "A buried worker can suffocate before help arrives."], [8.5, 11.2, "Just 1 cubic metre of soil: about 1.5 tonnes."],
         [11.4, 13.3, "Same soil. Now with a trench box."], [13.4, 15.6, "The box holds the wall back.", "#8CF0B0"]],
        {"size": 128, "cap": 60, "stroke": .16, "w": 700}, {"bg": "rgba(20,12,6,.88)", "accent": o, "font": '"Rockwell", "Georgia"', "ok": "#8CF0B0"},
        [], "heartbeat",
        ([[2.7, "creak", 1], [3.2, "crumble", 3.2], [3.9, "thunder", .2], [4.3, "hit"], [8.37, "whoosh", .7]] + [[8.5 + .12 * i, "beep", 60 + i, .35] for i in range(10)] + [[11.23, "whoosh", .7], [12.5, "crumble", 1.6], [12.9, "clang", .8]], ["hit"]),
        {"rows": [("1 CUBIC METRE OF SOIL", "about 1.5 t", "sm"), ("TIME TO RUN", "almost none", "sm")],
         "text": "Never go into a trench without a box, a support or a safe slope. Not even for a minute.",
         "small": "Soil weight: HSE says 1 m³ can weigh more than 1.5 tonnes. Wet soil weighs more. The loose side here is about 1.9 m³. A computer simulation with a test dummy. "
                  "Shallow trenches are risky too. A competent person must choose the support and inspect it before every shift."},
        shake=[[4.3, 16], [12.9, 6]], hookY=300)


def sparkler_film():
    g = "#FFC44D"
    return film(
        "sparkler", 470, [["This toy can"], ["melt gold", g]],
        [[2.8, 4.7, "It can burn at about 1,100 °C."], [4.8, 6.7, "Gold melts at 1,064 °C."], [6.95, 8.7, "It goes out. Safe now?"], [8.9, 11.35, "No. It can still burn you badly.", "#FF9B6B"],
         [11.6, 13.4, "Put it straight into a bucket of water."], [13.5, 15.6, "Hot end down. Leave it there.", "#8FE3FF"]],
        {"size": 158, "cap": 62, "w": 900}, {"bg": "rgba(6,8,20,.86)", "accent": g, "font": '"Avenir Next"', "ok": "#8FE3FF"},
        [{"k": "sparks", "out": 6.8}, {"k": "heat", "a": 8.75, "c": 11.45}, {"k": "tag", "a": 9.0, "c": 11.4, "big": "HEAT VIEW", "label": "illustration", "x": 540, "y": 330, "size": 56, "col": "#fff"}], "trap",
        ([[0, "sizzle", 6.9], [6.8, "pop", 50], [8.75, "whoosh", .7], [8.9, "beep", 64], [9.15, "beep", 64], [11.47, "whoosh", .6], [12.05, "quench"]], ["bell", 76]),
        {"rows": [("A LIT SPARKLER", "1,100 °C", ""), ("AFTER IT GOES OUT", "bucket of water", "ok sm")],
         "text": "One at a time, gloves on, arm's length. Never for under 5s, never in a crowd.",
         "small": "1,100 °C is the common published figure (2,000 °F). Others run from 1,000 to 2,000 °C, and some tests measured less. The sparks are cooler to touch than the wire because each one is tiny. Heat view is drawn, not recorded."},
        meta=True, hookY=1060)


def cork_film():
    assert abs(1.1 / (50 * .44704) - .049) < .001 and 90 / 30 == 3
    p = "#FFE27A"
    return film(
        "cork", 455, [["This can hit your eye"], ["before you blink", p]],
        [[2.7, 4.1, "Up to 50 mph."], [4.25, 6.7, "Fast enough to shatter glass."], [6.95, 9.55, "Up to 3 times the pressure of a car tyre."],
         [9.75, 11.3, "Chill it. Tilt it 45° away from people."], [11.4, 13.0, "Towel on. Twist the bottle, not the cork."], [13.15, 15.1, "A quiet pop. Nobody gets hurt."]],
        {"size": 132, "cap": 62, "w": 700, "box": "rgba(0,38,44,.82)", "boxFg": "#fff", "r": 40}, {"bg": "rgba(0,34,40,.88)", "accent": p, "font": '"Bodoni 72", "Didot"', "ok": "#9BF0D0"},
        [{"k": "count", "a": 2.62, "b": 4.1, "c": 6.7, "v0": 0, "v1": .05, "dec": 3, "unit": " s", "x": 540, "y": 400, "size": 150, "col": p, "label": "1.1 metres, 30 times slower"}, {"k": "flash", "a": 4.12},
         {"k": "tag", "a": 7.1, "c": 9.6, "big": "30 psi", "label": "car tyre", "x": 370, "y": 440}, {"k": "tag", "a": 7.9, "c": 9.6, "big": "90 psi", "label": "in the bottle", "x": 880, "y": 700}], "waltz",
        ([[0, "cork"], [2.6, "whoosh", .7], [4.1, "glass"], [4.1, "hit"], [6.8, "whoosh", .5], [7.1, "pop", 62], [7.9, "pop", 74], [9.6, "whoosh", .5], [11.4, "creak", .5], [13.05, "pop", 48, 1.6]], ["glassting"]),
        {"rows": [("TIME TO REACH YOUR EYE", "0.05 s", ""), ("UNDER A TOWEL", "quiet pop", "ok")],
         "text": "Chill it well, never shake it, and point it away from every face.",
         "small": "Up to 50 mph and under 0.05 s: BMJ. Up to 90 psi: American Academy of Ophthalmology, whose newer page gives 34 mph. Drawn 30 times slower than life. "
                  "Cork hit an eye? Do not rub or press it. Get emergency eye care."},
        shake=[[4.12, 20]])



def oilfire_film():
    assert 400 <= .237 * 1700 < 430  # one US cup, litres of steam
    o = "#FF8A1F"
    return film(
        "oilfire", 480, [["One cup of water"], ["did this", o]],
        [[2.85, 4.35, "Seconds earlier: a pan of oil on fire."], [4.45, 5.9, "Then one cup of water."], [6.1, 7.45, "Water is heavier. It sinks under the oil."], [7.55, 8.92, "Then it turns to steam, 1,700 times bigger."],
         [9.15, 11.55, "The steam throws the burning oil out."], [11.85, 13.75, "Small, and safe to reach? Lid on, heat off."], [13.9, 15.95, "Not sure? Get out and call for help.", "#A8F0B4"]],
        {"size": 142, "cap": 62, "w": 900, "upper": True, "stroke": .11}, {"bg": "rgba(16,8,4,.88)", "accent": o, "font": '"Futura"', "ok": "#A8F0B4"},
        [{"k": "flash", "a": 8.97}], "strings",
        ([[0, "roar", 2.75, 1.1], [.8, "burn", 1.95, 1], [2.68, "whoosh", .5], [2.75, "burn", 3.3, 1], [4.9, "pour", 1.0], [6.0, "burn", 3.0, .7], [6.35, "drip", 62], [6.7, "drip", 58], [7.1, "drip", 65], [7.6, "sizzle", 1.35], [8.98, "roar", 2.75, 1.4], [9.0, "hit"], [10, "burn", 1.7, 1],
          [11.67, "burn", 2.2, 1], [13.2, "slide", .5], [13.72, "clang", .5], [13.74, "quench"], [14.25, "click"]], ["bell", 74]),
        {"rows": [("ONE CUP OF WATER MAKES ABOUT", "400 litres of steam", "sm"), ("WATER ON BURNING OIL", "never", "ok")],
         "text": "Food stall with a fryer? Class F extinguisher (US: class K), fire blanket, trained staff.",
         "small": "UK fire services say do not fight a pan fire at home: get out and call 999. The US NFPA accepts a lid on a small one. The fire and the water are computer simulations, shown slower than life."},
        hookY=1290)

TOPICS = {"a01-gazebo-wind": gazebo_wind, "a02-dropped-spanner": drop, "a03-flash-to-bang": lightning, "a04-stopping-distance": stopping,
          "a05-sling-angle": sling, "a06-crowd-density-3d": density, "a07-noise-time": noise,
          "a08-rain-on-roof": rain, "a09-coiled-cable": cable, "a10-forklift-tip": forklift, "a11-bbq-in-tent": bbqco, "a12-entry-lanes": queue,
          "a13-food-left-out": bacteria, "a14-ladder-angle": ladder, "a15-fire-growth": fire, "a16-push-on-rail": push, "a17-hot-car": car,
          "a18-reversing-blind-spot": radar, "a19-lift-close": lift, "a20-fuse-or-rcd": rcd,
          "a21-dry-christmas-tree": dry_tree,
          "v01-domino-chain": domino_film, "v02-gas-cylinder-rocket": cylinder_film, "v03-trench-collapse": trench_film, "v04-sparkler-heat": sparkler_film, "v05-champagne-cork": cork_film, "v06-water-on-oil-fire": oilfire_film}
