# An unchained gas cylinder is knocked over, the valve breaks off on a kerb and it goes through a block wall. Then the same knock with a chain and a cap.
# Speed: 13.4 m/s (30 mph) after 3 m (Miami University). The path is drawn, the blocks are physics (run 8 times slower for accuracy).
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import lib; from lib import *

TOTAL, SL = 465, 8
S = setup("interior", .28, .6, bg=(.012, .015, .022), exposure=.25, look="AgX - High Contrast", gravity=9.81 / SL ** 2)
rnd = random.Random(4)
paint = mat("paint", (.16, .19, .21), .34, 0, .12, 9, .03, (.23, .26, .28), coat=.25); brown = mat("brown", (.23, .085, .03), .35, coat=.3); brass = mat("brass", (.75, .5, .17), .28, 1, .1, 20)
steel = mat("steel", (.6, .61, .63), .3, 1, .12, 15); black = mat("black", (.018, .018, .02), .42, 0, .1, 40, .1); wallm = mat("block", (.33, .32, .3), .92, 0, .05, 14, .9, (.45, .44, .42)); rubber = mat("rubber", (.02, .02, .02), .8)
conc = mat("conc", (.085, .087, .09), .42, 0, .12, .9, .12, (.14, .14, .145), detail=14); yellow = mat("yellow", (.85, .5, .02), .5, 0, .1, 12)
floor = box("floor", (40, 40, .4), conc, (0, 0, -.2))
HC, RC = 1.46, .115
prof = [(0, .02), (.095, 0), (RC, .025), (RC, 1.18), (.112, 1.22), (.1, 1.28), (.075, 1.335), (.045, 1.365), (.038, 1.38), (.038, 1.41), (0, 1.41)]
cyl = lathe("cyl", prof, paint); sh = lathe("shoulder", [(RC + .001, 1.18), (.113, 1.22), (.101, 1.28), (.076, 1.336), (.046, 1.366)], brown); sh.parent = cyl
label("HELIUM", .075, mat("w", (.9, .9, .9), .5), (0, -RC - .002, .8), (math.pi / 2, math.pi / 2, 0), cyl)
hole = lathe("hole", [(0, 1.4115), (.02, 1.4115)], black); hole.parent = cyl
valve = lathe("valve", [(0, 1.38), (.024, 1.38), (.026, 1.43), (.02, 1.44), (.02, 1.5), (.012, 1.505), (.012, 1.53), (.034, 1.53), (.036, 1.54), (.034, 1.55), (0, 1.55)], brass)
out = lathe("outlet", [(0, 0), (.016, 0), (.016, .055), (.019, .056), (.019, .075), (0, .075)], brass, (0, 0, 1.465), (0, -math.pi / 2, 0)); out.parent = valve
me = valve.data; me.transform(Matrix.Translation((0, 0, -1.45))); out.location.z -= 1.45  # origin at the valve body
cap = lathe("cap", [(.044, 1.375), (.05, 1.375), (.052, 1.5), (.045, 1.56), (.028, 1.585), (0, 1.59)], steel)
kerb = box("kerb", (.3, 1.6, .13), yellow, (-1.52, 0, .065), bevel=.012)
# road case on wheels
case = box("case", (.7, .62, .75), black, (0, 0, .52), bevel=.012)
for sx in (-1, 1):
    for sy in (-1, 1):
        e = box("edge", (.03, .03, .76), steel, (sx * .345, sy * .305, 0), bevel=.004); e.parent = case
        for sz in (-1, 1): b = lathe("ball", [(0, -.035), (.025, -.025), (.035, 0), (.025, .025), (0, .035)], steel, (sx * .35, sy * .31, sz * .375), seg=24); b.parent = case
        w = lathe("wheel", [(0, -.02), (.055, -.02), (.06, -.012), (.06, .012), (.055, .02), (0, .02)], rubber, (sx * .27, sy * .23, -.46), (math.pi / 2, 0, 0), 32); w.parent = case
for sy in (-1, 1):
    for sz in (-1, 1): e = box("edge", (.7, .03, .03), steel, (0, sy * .305, sz * .37), bevel=.004); e.parent = case
    e = box("latch", (.1, .02, .1), steel, (.12, sy * .315, .05), bevel=.01); e.parent = case
# balloons on a small weight
weight = lathe("weight", [(0, 0), (.09, 0), (.09, .05), (0, .06)], steel, (.42, .75, 0))
for i, (c, x, y, z) in enumerate([((.75, .02, .03), .15, .8, 2.02), ((.02, .2, .7), .62, .95, 2.22), ((.9, .55, .02), .5, .5, 1.88), ((.85, .85, .87), .8, .7, 1.72)]):
    b = lathe(f"balloon{i}", [(0, -.19), (.018, -.185), (.012, -.17), (.05, -.13), (.105, -.06), (.135, .02), (.125, .09), (.085, .14), (.04, .162), (0, .167)], mat(f"bal{i}", c, .12, coat=1), (x, y, z))
    tube(f"string{i}", [(.42, .75, .05), (.45 + (x - .42) * .3, .75, z * .5), (x, y, z - .18)], .0022, mat("str", (.8, .8, .8), .6))
    for f in range(1, TOTAL + 40, 40): key(b, f, val=(x + .02 * math.sin(f / 30 + i), y, z + .012 * math.sin(f / 22 + 2 * i)))
# block wall in the plane x = WX, running bond; blocks near the hit are pre-cut into pieces
WX, BW, BH, BT, HY, HZ = 3.0, .44, .215, .15, 0, .72
rows, blocks, still_blocks = 12, [], []
for j in range(rows):
    for i in range(-7, 8):
        y = i * BW + (BW / 2 if j % 2 else 0)
        if abs(y) > 2.55: continue
        z = BH * (j + .5); d = math.hypot((y - HY) * .8, z - HZ)
        b = box(f"b{i}_{j}", (BT, BW - .006, BH - .004), wallm, (WX, y, z), bevel=0 if d < .62 else .006)
        if d < .62: blocks += shatter(b, 3 if d < .3 else 2, rnd)
        elif d < 1.35 or (z > HZ and abs(y) < .9): blocks.append(b)
        else: still_blocks.append(b)
dark = mat("dark", (.06, .068, .08), .75, 0, 0, 3, .15); box("back", (.1, 14, 5), dark, (9, 0, 2.5)); box("back2", (24, .1, 5), dark, (0, 4.6, 2.5))
slat = mat("slat", (.17, .2, .24), .45, .4, .1, 6, .05)
for i in range(26): box("slat", (3.2, .05, .115), slat, (-.4, 4.5, .06 + i * .12), bevel=.018)
for x in (-2.1, 1.3): box("jamb", (.16, .2, 3.3), yellow, (x, 4.48, 1.65), bevel=.01)
for y in (-2.62, 2.62): box("pillar", (.3, .3, 2.75), conc, (WX, y, 1.375), bevel=.01)
light("AREA", (-.4, 3.6, 3.6), 120, 1.2, (1, .8, .55), (-.4, 4.5, .6))
light("AREA", (-2.6, -3.4, 3.6), 210, 1.6, (1, .87, .7), (0, 0, .9)); light("AREA", (.8, 3, 3.4), 130, 1.4, (.5, .72, 1), (.4, 0, .8)); light("AREA", (6.6, -2.6, 3.2), 260, 1.4, (1, .82, .62), (3.4, 0, .8)); back_l = light("SPOT", (.4, 1.0, 1.4), 700, .15, (.75, .87, 1), (5.5, -.2, .75), 1.5)

# --- motion. phases in render frames ---
B0, HIT, SNAP, CUT2, CUT3, CUT4 = 82, 100, 172, 186, 214, 338
def fall():  # inverted pendulum about the lower left edge, pushed at 1.3 rad/s
    a, w, out_ = 0, 1.15, []
    while a < math.radians(86.3): out_.append(a); w += 9.81 * (.72 * math.sin(a) - RC * math.cos(a)) / (4 / 3 * .72 ** 2 + RC ** 2) / 240; a += w / 240
    return out_ + [math.radians(86.3)]
FALL = fall(); print("FALL s", len(FALL) / 240)
def tip(a):  # pose when leaning left by a about the edge (-RC, 0, 0)
    q = Quaternion((0, 1, 0), -a); return Vector((-RC, 0, 0)) + q @ Vector((RC, 0, 0)), q
TW = math.sqrt(2 * 2.95 / 30)
def fly(t):  # t in seconds after the snap: 30 m/s2 along +x, base first, rising to the hit height; the wall takes about half of the speed
    p, q = tip(FALL[-1]); x = .5 * 30 * t * t if t < TW else 2.95 + 6.5 * (t - TW); rise = min(1, max(0, x / 2.9)); lift = rise * rise * (3 - 2 * rise)
    return p + Vector((x, .05 * math.sin(3 * x) * (1 - lift), .51 * lift - (0 if t < TW else 4.9 * (t - TW) ** 2))), Quaternion((0, 1, 0), -math.radians(4) * lift) @ q
def pose(o, f, lq): o.rotation_mode = "QUATERNION"; key(o, f, val=lq[0]); key(o, f, "rotation_quaternion", lq[1])
off = lambda lq: (lq[0] + lq[1] @ Vector((0, 0, 1.45)), lq[1])

# physics of the wall: physics frame n = n / (30 * SL) s after the snap
T0 = math.sqrt(2 * 2.55 / 30); n0, N = int(T0 * 30 * SL), 250
hit = lathe("hitter", [(0, -.02), (.165, 0), (.165, 1.4), (0, 1.4)], None, seg=16); hit.hide_render = True
for n in range(0, N + 1): pose(hit, n + 1, fly((n0 + n) / 30 / SL))
for b in blocks: rb = rigid(b, mass=max(.05, 1900 * abs(b.dimensions.x * b.dimensions.y * b.dimensions.z) * (.45 if "_" in b.name[3:] else 1) / 10), friction=.7, bounce=.05, margin=0); rb.use_deactivation = rb.use_start_deactivated = True; rb.deactivate_linear_velocity, rb.deactivate_angular_velocity = .02, .02
for b in still_blocks: rigid(b, "PASSIVE", shape="BOX", friction=.8)
rigid(floor, "PASSIVE", shape="BOX", friction=.8, bounce=.1); rigid(hit, "PASSIVE", friction=.3).kinematic = True
trk = simulate(blocks, N, 40, 40)
print("MOVED", sum((t[-1][0] - t[0][0]).length > .2 for t in trk.values()), len(blocks), "early", max((t[max(1, 5)][0] - t[0][0]).length for t in trk.values()))
freeze(blocks + still_blocks + [floor, hit]); 

W0 = CUT3 + 16  # wall shot: the cylinder arrives here
nmap = pieces([(CUT3, 0), (W0, (math.sqrt(2 * 2.88 / 30) - T0) * 30 * SL), (W0 + 34, 62), (CUT4 - 1, 245)])
for b in blocks:  # whole wall again after the cut
    b.rotation_mode = "QUATERNION"
play(trk, nmap, CUT3, CUT4 - 1)
for b, t in trk.items():
    for f in (1, CUT3 - 1, CUT4): b.location, b.rotation_quaternion = t[0]; b.keyframe_insert("location", frame=f); b.keyframe_insert("rotation_quaternion", frame=f)

up = (Vector((0, 0, 0)), Quaternion())
for f in list(range(1, SNAP)) + list(range(SNAP, TOTAL + 1)):
    if f < HIT: p = up
    elif f < SNAP: p = tip(FALL[min(len(FALL) - 1, int(len(FALL) * ((f - HIT) / (SNAP - HIT)) ** .8))])
    elif f < SNAP + 5: p = (tip(FALL[-1])[0] + Vector((0, 0, .004 * (f - SNAP))), tip(FALL[-1])[1])
    elif f < CUT2: p = fly((f - SNAP - 5) / 30 / 6)
    elif f < CUT3: p = fly(.055 + (f - CUT2) / 30 / 2.6)
    elif f < CUT4: p = fly((n0 + nmap(f)) / 30 / SL)
    else: a = math.radians(1.1) * math.exp(-max(0, f - CUT4 - 42) / 9) * math.sin(max(0, f - CUT4 - 42) / 2.2) if f > CUT4 + 42 else 0; p = tip(a) if a > 0 else up
    pose(cyl, f, p)
    if f < SNAP: pose(valve, f, off(p))
    elif f < CUT3:
        k = (f - SNAP) / 30 / 2; q0 = off(tip(FALL[-1])); pose(valve, f, (q0[0] + Vector((-1.9 * k, -.7 * k, 1.9 * k - 4.9 * k * k + .02)), Quaternion((.3, 1, .2), -14 * k) @ q0[1]))
    elif f >= CUT4: pose(valve, f, off(p))
    pose(cap, f, p)
hide(cap, CUT4, None); hide(valve, None, CUT3)
case.location = (3.2, .1, .52)
for f in range(1, TOTAL + 1):
    if f < CUT4: x = 1.9 - 1.42 * ease(B0 - 45, HIT, f) - .05 * ease(HIT, HIT + 25, f) + (.0 if f < CUT2 else 1.6)
    else: x = 1.9 - 1.42 * ease(CUT4 + 4, CUT4 + 42, f) + .12 * ease(CUT4 + 42, CUT4 + 70, f)
    key(case, f, val=(x, .02 if f < CUT2 or f >= CUT4 else 3.2, .52))
# chain round the cylinder, fixed to a post
post = box("post", (.09, .09, 1.7), steel, (.02, .3, .85), bevel=.006); foot = box("foot", (.34, .34, .02), steel, (.02, .3, .01)); hide(post, CUT4, None); hide(foot, CUT4, None)
lk = bpy.data.meshes.new("link"); bm = bmesh.new()
ring = [Vector((.017 * math.cos(a) , .011 * math.sin(a), 0)) + Vector((.008 * (1 if math.cos(a) > 0 else -1), 0, 0)) for a in [2 * math.pi * i / 20 for i in range(20)]]
vs = []
for i, p in enumerate(ring):
    t = (ring[(i + 1) % 20] - ring[i - 1]).normalized(); n = Vector((0, 0, 1)); s_ = t.cross(n); vs.append([bm.verts.new(p + .0042 * (math.cos(b) * s_ + math.sin(b) * n)) for b in [2 * math.pi * j / 8 for j in range(8)]])
for i in range(20):
    for j in range(8): bm.faces.new((vs[i][j], vs[(i + 1) % 20][j], vs[(i + 1) % 20][(j + 1) % 8], vs[i][(j + 1) % 8]))
bm.to_mesh(lk); bm.free(); lk.materials.append(mat("zinc", (.8, .8, .82), .22, 1)); lk.shade_smooth()
path = [Vector((-RC - .008, .29, .96))] + [Vector(((RC + .008) * math.cos(a), (RC + .008) * math.sin(a), .96)) for a in [math.pi - math.pi * i / 30 * -1 for i in range(31)]] + [Vector((RC + .008, .29, .96))]
seglen, acc, k = .036, 0, 0
for a, b in zip(path, path[1:]):
    L = (b - a).length
    while acc < L:
        o = bpy.data.objects.new("lk", lk); S.collection.objects.link(o); d = (b - a).normalized(); o.location = a + d * acc
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("X", "Z") @ Quaternion((1, 0, 0), math.pi / 2 * (k % 2) + .3); hide(o, CUT4, None); acc += seglen; k += 1
    acc -= L

hide(back_l, CUT3, CUT4)
cam = camera(40, 4)
for f in range(1, TOTAL + 1):
    if f < SNAP - 14: k = ease(1, 100, f); j = ease(100, SNAP - 14, f); cam_key(cam, f, (-1.35 - .25 * k - .5 * j, -3.0 + .1 * k - .75 * j, .62 + .1 * k), (.1 - .42 * j, .1, .98 - .3 * j), 3.0 + .8 * j)
    elif f < CUT2: k = (f - SNAP + 14) / 28; cam_key(cam, f, (-1.95 + .05 * k, -1.02, .42), (-1.36, 0, .24), 1.13)
    elif f < CUT3: k = ease(CUT2, CUT3, f); cam_key(cam, f, (-2.6, -4.3, .95), (-1.15 + 1.9 * k, 0, .6), 4.6 + k)
    elif f < CUT4: k = ease(CUT3, CUT4, f); cam_key(cam, f, (6.5 - .25 * k, -1.35 - .25 * k, .62 + .15 * k), (3.0, 0, .86), 3.3)
    else: k = ease(CUT4, TOTAL, f); cam_key(cam, f, (-1.35 + .35 * k, -2.65 + .75 * k, 1.12), (.12 - .05 * k, .05, .92 + .1 * k), 2.75 - .75 * k)

jet, dust = puff_mat("jet", (.85, .92, 1), .75, 2.6), puff_mat("dust", (.5, .47, .43), .03, 1.1)
tipp = lambda lq: lq[0] + lq[1] @ Vector((0, 0, 1.43))
for f in range(SNAP + 1, CUT3 - 1):
    slow = f < CUT2; c = fly(max(0, f - SNAP - 5) / 30 / 6) if slow else fly(.055 + (f - CUT2) / 30 / 2.6); p0 = tipp(c); ax = c[1] @ Vector((0, 0, 1))
    for i in range(7):
        v = (ax * (.085 if slow else .1) * rnd.uniform(.5, 1.6) + Vector((rnd.gauss(0, .009), rnd.gauss(0, .009), rnd.gauss(.004, .008)))) ; life = rnd.randint(8, 14); life = min(life, (CUT2 if slow else CUT3) - f)
        if life > 1: puff(jet, cam, f, life, lambda a, p0=p0, v=v: p0 + v * a * (1 - .025 * a), .02, rnd.uniform(.14, .34), .9, 2)
for i in range(70):
    b = W0 + int(abs(rnd.gauss(0, 14))); p0 = Vector((WX + .1, rnd.gauss(0, .22), HZ + rnd.gauss(0, .2))); v = Vector((rnd.uniform(.004, .045), rnd.gauss(0, .009), rnd.gauss(.002, .006))); life = min(rnd.randint(40, 100), CUT4 - b)
    puff(dust, cam, b, life, lambda a, p0=p0, v=v: p0 + v * a * (1 - .004 * a), .06, rnd.uniform(.3, .75), .42, 6)
render("cylinder", TOTAL, (158, CUT2, CUT3, CUT4))
