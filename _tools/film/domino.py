# 13 dominoes, 8 mm to 1.04 m, each 1.5 times bigger (Whitehead 1983). Real sizes x10 with gravity x10, so the timing is true before the slow motion.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import lib; from lib import *

N, R, K, OUT, TOTAL = 13, 1.5, 10, 8, 525
H = [.008 * K * R ** i for i in range(N)]
X = [0.0]
for i in range(1, N): X.append(X[-1] + H[i - 1] / 16 + .5 * H[i - 1] + H[i] / 16)  # gap = half the height of the smaller one
S = setup("interior", .5, 2.2, exposure=.1, look="AgX - High Contrast", gravity=9.81 * K)
woods = [mat(f"wood{i}", (.33, .15, .055), .34, 0, .1, .9 * 8 / H[i], .08, (.55, .29, .11), (1, 1, .09), coat=.5) for i in range(N)]
red = mat("red", (.62, .012, .012), .22, coat=.8)
white, gold = mat("white", (.95, .95, .95), .5), mat("gold", (.83, .58, .2), .25, 1)
floor = box("floor", (400, 400, 1), mat("concrete", (.075, .078, .084), .3, 0, .07, .35, .05, (.115, .118, .122), detail=15), (0, 0, -.5))
D = [box(f"d{i}", (H[i] / 8, H[i] / 2, H[i]), red if i == N - 1 else woods[i], (X[i], 0, H[i] / 2), bevel=H[i] * .012) for i in range(N)]
label("ACCIDENT", H[-1] * .083, white, (-H[-1] / 16 - .012, 0, H[-1] * .2), (math.pi / 2, 0, -math.pi / 2), D[-1])
# things of known size: a 23 mm coin and a 75 cm road cone
lathe("coin", [(0, 0), (.115, 0), (.118, .003), (.118, .017), (.115, .02), (.1, .02), (.098, .016), (0, .016)], gold, (.14, -.13, 0))
orange = mat("orange", (.9, .13, .01), .45)
cx, cy = X[-1] - 2.5, 5.2
box("cone0", (4, 4, .3), orange, (cx, cy, .15), bevel=.08)
lathe("cone1", [(1.35, .3), (.28, 7.5), (.18, 7.5), (0, 7.3)], orange, (cx, cy, 0)); lathe("cone2", [(1.09, 2.3), (.7, 4.9)], mat("band", (.9, .9, .9), .3), (cx, cy, 0))
light("AREA", (X[-1] * .3, -16, 20), 4200, 7, (1, .88, .74), (X[-1] * .6, 0, 2)); light("AREA", (X[-1] + 14, 14, 16), 3800, 6, (.55, .74, 1), (X[-1] * .7, 0, 3)); light("AREA", (-3, -2, 2.6), 16, .8, (1, .95, .88), (.3, 0, 0))

for i, d in enumerate(D): rigid(d, mass=.001 * R ** (3 * i), shape="BOX", friction=.25, bounce=0, damp=0)
rigid(floor, "PASSIVE", shape="BOX", friction=4, bounce=0)
START = [d.matrix_world.copy() if 0 else (d.location.copy(), d.rotation_euler.copy()) for d in D]


def run(skip):
    a = math.radians(9)  # the first one starts tipped past its balance point (7.1 degrees)
    for i, d in enumerate(D):
        d.location, d.rotation_euler = START[i]
        if i == skip: d.location = (0, 60, H[i] / 2)
    h, w = H[0], H[0] / 8
    D[0].rotation_euler = (0, a, 0); D[0].location = (X[0] + w / 2 - w / 2 * math.cos(a) + h / 2 * math.sin(a), 0, w / 2 * math.sin(a) + h / 2 * math.cos(a) + .0005)
    S.rigidbody_world.point_cache.frame_start = 1; S.frame_set(1); bpy.context.view_layer.update()
    tr = simulate(D, 170, 200, 120)
    hit = [next((f for f, (_, q) in enumerate(tr[d]) if 2 * math.acos(min(1, abs(q.w))) > math.radians(2.5)), None) for d in D]
    return tr, hit


A, ha = run(None); B, hb = run(OUT)
print("HIT", ha, hb)
print("RED", [(f, round(math.degrees(2 * math.acos(min(1, abs(A[D[-1]][f][1].w)))))) for f in range(110, 170, 5)])
freeze(D)
assert all(h is not None for h in ha), "the chain must reach the last domino"
assert hb[OUT - 1] is not None and all(h is None for h in hb[OUT + 1:]), "one missing domino must stop the chain"
# first domino: from upright to the 9 degree start of the physics is a push
UP = {d: START[i] for i, d in enumerate(D)}
G0, G1 = 88, 262  # first run: push at 88, last one down at about 262 + fall
mapA = pieces([(G0, 0)] + [(G0 + 10 + 13 * i, ha[i] if i else .3) for i in range(1, N)] + [(G0 + 10 + 13 * 12 + 40, ha[-1] + 36), (G0 + 240, 168)])
C0, L0, L1, P0 = 326, 346, 380, 392  # cut, lift one out, push again
mapB = pieces([(P0, 0)] + [(P0 + 10 + 11 * i, hb[i]) for i in range(1, OUT)] + [(P0 + 10 + 11 * OUT + 6, hb[OUT - 1] + 12), (TOTAL, 168)])
for tr, tm, f0, f1, push in ((A, mapA, G0, C0 - 1, 76), (B, mapB, P0, TOTAL, P0 - 12)):
    s0 = 1 if tr is A else C0
    for i, d in enumerate(D):
        d.rotation_mode = "QUATERNION"; d.location = START[i][0]; d.rotation_quaternion = (1, 0, 0, 0)
        for f in (s0, push if i == 0 else f0 - 1): d.keyframe_insert("location", frame=f); d.keyframe_insert("rotation_quaternion", frame=f)
    if tr is B:
        d = D[OUT]; p = START[OUT][0]
        for f in range(L0, L1 + 1): k = ease(L0, L1, f); key(d, f, val=(p.x, p.y - .2 * k, p.z + 4.2 * k)); key(d, f, "rotation_quaternion", Quaternion((0, 0, 1), 1.2 * k))
        tr = {d: v for d, v in tr.items() if d is not D[OUT]}
    play(tr, tm, f0, f1)
hide(D[OUT], None, P0 + 30)

cam = camera(38, 5.6)
pos = pieces([(i, math.log(H[i])) for i in range(N)])
px = pieces([(i, X[i]) for i in range(N)])
def shot(f, s, back, side, up, ahead=.6, tz=.55):
    h, x = math.exp(pos(s)), px(s); loc = Vector((x - back * h, -side * h, up * h)); t = Vector((x + ahead * h, 0, tz * h))
    cam_key(cam, f, loc, t, (Vector((x, 0, h * .5)) - loc).length)
wave = pieces([(G0, 0)] + [(G0 + 10 + 13 * i, i) for i in range(1, N)])
waveB = pieces([(P0, 0)] + [(P0 + 10 + 11 * i, i) for i in range(1, OUT)])
sm = lambda g, f, w=16: sum(g(f + k) for k in range(-w, w + 1)) / (2 * w + 1)
for f in range(1, TOTAL + 1):
    if f < C0:
        s = min(sm(wave, f), 12); k, e = ease(70, 120, f), ease(240, 285, f)
        if f < 122: # opening: ant's view, the red giant behind the tiny one
            a = Vector((-.31 + .0004 * f, -.2, .05)); b = a + Vector((1, .3, .37)); h, x = math.exp(pos(s)), px(s)
            c, t = Vector((x - 1.9 * h, -3.6 * h, 1.7 * h)), Vector((x + 1.1 * h, 0, .55 * h)); loc = a.lerp(c, k); cam_key(cam, f, loc, b.lerp(t, k), (Vector((x, 0, .04)) - loc).length * (1 + .5 * (1 - k)), 24 + 14 * k)
        else: shot(f, s, 1.9 - .75 * e, 3.6 - .85 * e, 1.7 - .75 * e, 1.0 - .75 * e, .55 - .05 * e)
    elif f < P0 - 6: k = ease(C0, P0, f); shot(f, OUT + .4, 1.7 + .3 * k, 4.2, 1.9, .3)
    else: k = ease(P0 - 6, P0 + 20, f); shot(f, lerp(OUT + .4, max(3.2, min(OUT + .4, sm(waveB, f) + 1.2)), k) if 0 else OUT + .4 - 2.6 * k * (1 - ease(P0 + 30, P0 + 100, f)) + 1.6 * ease(P0 + 95, TOTAL, f), 2.0, 4.2 - .2 * k, 1.9, .3 + .5 * ease(P0 + 95, TOTAL, f))
render("domino", TOTAL, (C0,))
