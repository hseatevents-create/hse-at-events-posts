# A trench seen in section, like behind glass. The unsupported side comes down on a test dummy; then the same side against a steel trench box.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import lib; from lib import *

TOTAL = 470
S = setup("forest", .7, 1.2, samples=28, exposure=.15, look="AgX - High Contrast")
rnd = random.Random(11)
clay = mat("clay", (.075, .043, .024), .96, 0, .03, 6.5, 2.2, (.17, .105, .06), detail=15); top_ = mat("topsoil", (.018, .012, .008), .97, 0, 0, 11, 2.4, (.05, .033, .02), detail=15)
stone = mat("stone", (.3, .28, .25), .7, 0, .1, 9, .3, (.42, .4, .37)); steel = mat("steel", (.09, .2, .36), .42, .2, .14, 6, .05, (.12, .25, .42)); strut = mat("strut", (.75, .42, .02), .4, 0, .1, 9)
navy = mat("navy", (.018, .028, .06), .85, 0, 0, 90, .2)
yel, blk, hiv, tape, hat = mat("dummy", (.75, .4, .06), .5, 0, .1, 14, .03), mat("joint", (.02, .02, .022), .6), mat("hiviz", (1, .2, .01), .65, 0, 0, 60, .06), mat("tape", (.75, .78, .8), .2, .7), mat("hat", (.92, .92, .92), .18, coat=.6)
DP, W, FY, BY = 1.9, .55, -.6, 3.2  # depth, half width, front cut, back end
def soil(name, x0, x1, y0, y1, z0, z1, m=clay, seg=.09):
    """Block with a rough surface."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=int(min(28, max(x1 - x0, z1 - z0) / seg)), use_grid_fill=True)
    for v in bm.verts:
        v.co = Vector((x0 + (v.co.x + .5) * (x1 - x0), y0 + (v.co.y + .5) * (y1 - y0), z0 + (v.co.z + .5) * (z1 - z0)))
        n = mathutils.noise.noise_vector(v.co * 3.1) * .035 + mathutils.noise.noise_vector(v.co * 9) * .014
        if abs(v.co.y - y0) > .01: v.co += Vector((n.x, 0, n.z * .7))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name, me, m)
import mathutils
SLAB = .75
left = soil("left", -5, -W, FY, BY + 2, -4, -.22); lt = soil("lefttop", -5, -W + .01, FY - .005, BY + 2, -.24, 0, top_)
right = soil("right", W + SLAB, 5, FY, BY + 2, -4, -.22); rt = soil("righttop", W + SLAB, 5, FY - .005, BY + 2, -.24, 0, top_)
right2 = soil("rightb", W, W + SLAB + .1, .72, BY + 2, -4, -.2); bott = soil("bottom", -W - .1, W + SLAB + .1, FY, BY + 2, -4, -DP); end = soil("end", -W - .1, W + .3, BY, BY + 2, -DP - .1, -.05)
for i in range(130):  # stones in the cut face and on top
    x = rnd.uniform(-2.2, 2.4); z = rnd.uniform(-3.2, -.3)
    if -W - .03 < x < W + SLAB + .05 and z > -DP - .05: continue
    r = abs(rnd.gauss(0, .022)) + .008; o = lathe("st", [(0, -1), (.7, -.7), (1, 0), (.75, .6), (0, .9)], stone, (x, FY - .002, z), (rnd.random() * 6, rnd.random() * 6, 0), 9); o.scale = (r * 1.3, r * .6, r)
# grass blades on top
gm = mat("grass", (.06, .14, .02), .8, 0, 0, 3, 0, (.16, .24, .04)); v, fc = [], []
for i in range(9000):
    x, y = rnd.uniform(-3.4, 3.6), FY + 2.6 * rnd.random() ** 1.6
    if -W - .02 < x < W + SLAB: continue
    h, a, b = rnd.uniform(.03, .1), rnd.random() * 6.28, rnd.gauss(0, .03); k = len(v)
    v += [(x - .003 * math.cos(a), y - .003 * math.sin(a), -.01), (x + .003 * math.cos(a), y + .003 * math.sin(a), -.01), (x + b, y + b * .5, h)]; fc.append((k, k + 1, k + 2))
g = bpy.data.meshes.new("grass"); g.from_pydata(v, [], fc); obj("grass", g, gm, smooth=False)

# test dummy, feet on the trench floor
B = Vector((-.08, .02, -DP))
def cap_(name, a, b, r0, r1, m, seg=28):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    pr = [(r0 * math.sin(t), -r0 * math.cos(t)) for t in [i * math.pi / 2 / 8 for i in range(9)]] + [(r1 * math.cos(t), L + r1 * math.sin(t)) for t in [i * math.pi / 2 / 8 for i in range(9)]]
    o = lathe(name, pr, m, B + a, seg=seg); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); return o
body = []
for s_ in (-1, 1):
    body += [cap_("shin", (s_ * .105, 0, .1), (s_ * .1, 0, .47), .052, .066, navy), cap_("thigh", (s_ * .1, 0, .5), (s_ * .085, 0, .88), .07, .1, navy), cap_("knee", (s_ * .1, 0, .485), (s_ * .1, .0, .49), .068, .068, navy), cap_("boot", (s_ * .11, -.12, .045), (s_ * .105, .05, .055), .045, .052, blk),
             cap_("uarm", (s_ * .235, 0, 1.38), (s_ * .275, -.03, 1.12), .058, .048, hiv), cap_("elb", (s_ * .275, -.03, 1.1), (s_ * .275, -.03, 1.101), .05, .05, blk), cap_("farm", (s_ * .275, -.04, 1.08), (s_ * .2, -.24, .98), .043, .036, yel), cap_("hand", (s_ * .185, -.27, .97), (s_ * .15, -.31, .97), .042, .036, blk)]
tor = [cap_("torso", (0, 0, .93), (0, 0, 1.36), .135, .15, hiv), cap_("shl", (-.17, 0, 1.4), (.17, 0, 1.4), .075, .075, hiv), cap_("neck", (0, 0, 1.45), (0, 0, 1.55), .05, .05, blk), cap_("head", (0, -.01, 1.64), (0, -.01, 1.72), .088, .1, yel)]
tor[0].scale = (1.18, .8, 1); body += tor
for z in (1.02, 1.17): t = lathe("tape", [(.147 * 1.18 + .001 * (z - 1), -.022), (.15 * 1.18, .022)], tape, B + Vector((0, 0, z))); t.scale = (1.01, .81, 1); body.append(t)
for sx in (-1, 1): body.append(box("strap", (.045, .006, .3), tape, B + Vector((sx * .085, -.128, 1.27)), (math.radians(-5), 0, 0)))
h_ = lathe("hat", [(.155, 0), (.158, .006), (.13, .012), (.128, .05), (.112, .1), (.075, .138), (0, .152)], hat, B + Vector((0, -.02, 1.735)), (math.radians(4), 0, 0)); h_.scale = (.9, 1.05, 1); body.append(h_)
rid = box("ridge", (.03, .2, .02), hat, B + Vector((0, -.02, 1.885)), bevel=.008); body.append(rid)
for sx in (-1, 1): e = lathe("eye", [(.0, 0), (.017, 0), (.02, .002), (.02, .004)], blk, B + Vector((sx * .036, -.104, 1.69)), (math.pi / 2, 0, 0), 20); body.append(e)
shaft = cap_("shaft", (-.36, -.3, .2), (.3, -.3, 1.32), .016, .016, mat("ash", (.5, .3, .13), .5), 16); blade = box("blade", (.2, .012, .28), mat("bl", (.35, .36, .38), .35, 1), B + Vector((-.44, -.3, .1)), (0, math.radians(30), 0), bevel=.004); body += [shaft, blade]

# the loose side, cut into pieces
def slab():
    b0 = box("s", (SLAB, .72 - FY, DP - .24), clay, (W + SLAB / 2, (FY + .72) / 2, -.24 - (DP - .24) / 2)); b1 = box("t", (SLAB, .72 - FY, .23), top_, (W + SLAB / 2, (FY + .72) / 2, -.12))
    r_ = random.Random(5); return shatter(b0, 9, r_) + shatter(b1, 7, r_)
P = slab(); print("PIECES", len(P))
def rough(p, amp=.02):
    """Clod surface: finer mesh pushed in and out by noise (the physics keeps using the plain convex shape)."""
    bm = bmesh.new(); bm.from_mesh(p.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(4):
        e = [x for x in bm.edges if x.calc_length() > .035]
        if e: bmesh.ops.subdivide_edges(bm, edges=e, cuts=1); bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3])
    bm.normal_update()
    for v in bm.verts:
        w = v.co + Vector(p.location); n = mathutils.noise.noise(w * 14) * .9 + mathutils.noise.noise(w * 38) * .5; v.co += v.normal * n * amp - v.co * .03
    bm.to_mesh(p.data); bm.free(); p.data.shade_smooth()
crumbs = []
for i in range(150):
    r = rnd.uniform(.014, .034); o = lathe("cr", [(0, -r), (r * .8, -r * .6), (r, .1 * r), (r * .7, .7 * r), (0, r * .9)], clay if i % 3 else top_, (W + SLAB * rnd.random() * .8 + .03, rnd.uniform(FY + .05, .68), .03 + .05 * (i % 4)), (rnd.random() * 6, 0, 0), 8); crumbs.append(o)
A_ = P + crumbs
for p in A_: rb = rigid(p, mass=max(.05, 1700 * p.dimensions.x * p.dimensions.y * p.dimensions.z * .45), friction=.55, bounce=0, damp=.12)
for o in (left, lt, right, rt, right2, bott): rigid(o, "PASSIVE", shape="MESH", friction=.9)
glass = box("glass", (8, .1, 6), None, (0, FY - .055, -1)); backg = box("bg", (1.05, .1, 6), None, (0, .85, -1)); glass.hide_render = backg.hide_render = True; rigid(glass, "PASSIVE", shape="BOX", friction=0); rigid(backg, "PASSIVE", shape="BOX", friction=.2)
for o in body: rigid(o, "PASSIVE", friction=.6)
push = box("push", (.06, 1.28, 2.0), None, (W + SLAB + .02, .06, -.95)); push.hide_render = True; rigid(push, "PASSIVE", shape="BOX", friction=.4).kinematic = True
for f, dx, a in ((1, 0, 0), (4, 0, 0), (22, -.3, -9), (34, -.42, -15), (40, -.42, -15)): key(push, f, val=(W + SLAB + .02 + dx, .06, -.95)); key(push, f, "rotation_euler", (0, math.radians(a), 0))
P0 = {p: (p.location.copy(), p.rotation_euler.copy()) for p in A_}
# trench box: two steel plates and struts
boxp = []
for sx in (-1, 1):
    boxp.append(box("plate", (.05, 1.3, 1.95), steel, (sx * .5, .08, -DP + 1.0), bevel=.006))
    for yy in (-.5, -.05, .4, .68): boxp.append(box("rib", (.035, .06, 1.95), steel, (sx * .463, yy, -DP + 1.0), bevel=.006))
for z in (.55, 1.8): boxp += [cap_("strut", (-.36, .52, z), (.52, .52, z), .038, .038, strut, 24)]
N = 105
def run(boxed):
    for p in A_: p.location, p.rotation_euler = P0[p]
    for q in boxp[:1] + boxp[5:6]: q.location.x = q.location.x if boxed else q.location.x + 60 * (1 if q.location.x > 0 else -1)
    if not boxed: pass
    S.frame_set(1); return simulate(A_, N, 25, 25)
for q in (boxp[0], boxp[5]): rigid(q, "PASSIVE", shape="BOX", friction=.4)
T1 = run(False)
for q in (boxp[0], boxp[5]): q.location.x -= 60 * (1 if q.location.x > 0 else -1)
push.animation_data_clear()
for f, dx, a in ((1, 0, 0), (4, 0, 0), (30, -.05, -2), (40, -.05, -2)): key(push, f, val=(W + SLAB + .02 + dx, .06, -.95)); key(push, f, "rotation_euler", (0, math.radians(a), 0))
T2 = run(True)
zt = lambda T: sorted((T[p][-1][0].z + DP for p in A_ if abs(T[p][-1][0].x) < .45), reverse=True)[:8]
print("FILL", len([1 for p in A_ if abs(T1[p][-1][0].x) < .5]), [round(z, 2) for z in zt(T1)], "BOXED inside", len([1 for p in A_ if abs(T2[p][-1][0].x) < .42]))
freeze(list(S.rigidbody_world.collection.objects))
for p in P: rough(p)
solid = [soil("solid", W, W + SLAB + .1, FY, .74, -DP - .1, -.22, clay, .05), soil("solidtop", W, W + SLAB + .1, FY - .005, .74, -.24, 0, top_, .05)]
CR, GO, C2, C3, GO2 = 84, 100, 252, 338, 378
for q in solid:
    for f, h in ((0, False), (GO - 6, True), (C3, False), (GO2 - 2, True)): q.hide_render = h; q.keyframe_insert("hide_render", frame=f)
for q in P:
    for f, h in ((0, True), (GO - 6, False), (C3, True), (GO2 - 2, False)): q.hide_render = h; q.keyframe_insert("hide_render", frame=f)
m1 = pieces([(CR, 1), (GO, 4), (GO + 100, 62), (C2, N - 2)]); m2 = pieces([(GO2 - 6, 1), (GO2, 4), (GO2 + 62, 62), (TOTAL, N - 2)])
play(T1, m1, 1, C2 - 1); play(T2, m2, C3, TOTAL)
for q in boxp: hide(q, C3, None)

# 1 m3 of soil on a floor scale, in its own corner of the world (x = 40)
O = Vector((40, 0, 0)); cf = mat("cf", (.17, .175, .18), .45, 0, .1, .8, .08, (.23, .235, .24)); box("floor2", (16, 16, .2), cf, O + Vector((0, 0, -.1))); box("wall2", (16, .2, 8), mat("w2", (.3, .32, .34), .8, 0, 0, 2, .08), O + Vector((0, 3, 4)))
box("plat", (1.35, 1.35, .09), mat("pl", (.42, .43, .45), .32, .9, .12, 12, .1), O + Vector((0, 0, .055)), bevel=.01)
c1 = soil("cube", 40 - .5, 40.5, -.5, .5, .1, 1.1, clay, .05)
for vx in c1.data.vertices:
    n = mathutils.noise.noise_vector(vx.co * 6) * .025; vx.co += Vector((n.x * .6, n.y, n.z * .5))
for i in range(60):
    a, r = rnd.random() * 6.28, rnd.uniform(.56, .66); q = rnd.uniform(.01, .03); o = lathe("cr2", [(0, -1), (.8, -.6), (1, .1), (.7, .7), (0, .9)], clay, O + Vector((r * math.cos(a), -abs(r * math.sin(a)), .1 + q * .6)), (rnd.random() * 6, 0, 0), 8); o.scale = (q, q, q)
box("pole", (.05, .05, 1.2), steel, O + Vector((-.62, -.72, .6)), bevel=.006); hd = box("head2", (.46, .08, .22), blk, O + Vector((-.45, -.75, 1.26)), (math.radians(-12), 0, 0), bevel=.015)
led = mat("led", (1, .08, .02), .5, emit=7)
for k in range(0, 61, 3):
    kg = 1500 * (1 - (1 - k / 60) ** 3); t = label(f"{int(round(kg, -1)):,} kg", .1, led, O + Vector((-.45, -.797, 1.262)), (math.radians(78), 0, 0), font="/System/Library/Fonts/Supplemental/Courier New Bold.ttf"); f = C2 + 3 + k // 3 * 2; hide(t, f, f + 2 if k < 60 else C3)
light("AREA", O + Vector((-2.2, -2.6, 3)), 170, 1.5, (1, .9, .78), O + Vector((0, 0, .6))); light("AREA", O + Vector((2.6, -1, 2.4)), 90, 1.2, (.6, .78, 1), O + Vector((0, 0, .6)))
light("SUN", (3, -4, 6), 3.6, .02, (1, .92, .8), (0, 0, -1.2)); light("AREA", (-.4, -3.2, .3), 55, 1.8, (1, .95, .88), (0, 0, -1.2))
dust = puff_mat("dust", (.3, .2, .13), .02, 1)
cam = camera(35, 4)
for f in range(1, TOTAL + 1):
    sh = .012 * math.exp(-max(0, f - GO - 38) / 14) * (1 if f > GO + 38 else 0); jx, jz = sh * math.sin(f * 2.3), sh * math.cos(f * 3.1)
    if f < C2: k, j = ease(1, 95, f), ease(GO + 20, C2, f); cam_key(cam, f, (.1 + .06 * k + jx, -3.75 + .42 * k + .45 * j, -.62 - .1 * j + jz), (.12, 0, -.93 - .1 * j), 3.6 - .4 * k - .45 * j)
    elif f < C3: k = (f - C2) / (C3 - C2); cam_key(cam, f, O + Vector((-.95 + .5 * k, -2.95 + .25 * k, 1.3)), O + Vector((-.06, 0, .68)), 2.4)
    else: k = ease(C3, TOTAL, f); cam_key(cam, f, (.12, -3.35 + .4 * k, -.68), (.1, 0, -.95), 3.2 - .4 * k)
for i in range(34):
    b = GO + 40 + int(abs(rnd.gauss(0, 22))); p0 = Vector((rnd.uniform(-.4, .9), rnd.uniform(-.5, .3), rnd.uniform(-1.6, -.5))); v_ = Vector((rnd.gauss(-.001, .002), -.001, rnd.uniform(.001, .006))); puff(dust, cam, b, min(rnd.randint(50, 100), C2 - b), lambda a, p0=p0, v=v_: p0 + v * a, .1, rnd.uniform(.3, .6), .35, 8)
render("trench", TOTAL, (C2, C3))
