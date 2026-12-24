# A champagne cork: the pop, the flight into a glass pane printed with an eye, the pressure next to a car tyre, and the safe way under a towel.
# Speed 22.35 m/s (50 mph) over 1.1 m = 0.049 s, shown 30 times slower. The break pattern and the shard paths are drawn, not simulated.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import lib; from lib import *

TOTAL, B1, HITF, B2, C1, D1, POP = 455, 79, 124, 122, 205, 290, 392
S = setup("studio", .55, .8, samples=32, exposure=.1, look="AgX - Medium High Contrast")
rnd = random.Random(8)
teal = mat("teal", (.006, .13, .15), .6, 0, .05, 2, .03); green = mat("glass", (.004, .022, .009), .06, coat=1); gold = mat("gold", (.95, .58, .16), .3, 1, .1, 60, .25); paper = mat("paper", (.82, .76, .62), .7)
ink = mat("ink", (.05, .04, .03), .6); corkm = mat("cork", (.42, .24, .11), .85, 0, 0, 220, .06, (.6, .38, .2), detail=8); wet = mat("wet", (.85, .9, .95), .05, alpha=.75, coat=1); steel = mat("steel", (.72, .73, .75), .16, 1, .05, 5)
def cyc(O, back=2.2, w=8):
    pr = [(-6, 0), (back - 1, 0)] + [(back - 1 + math.sin(a), 1 - math.cos(a)) for a in [math.pi / 2 * i / 12 for i in range(1, 13)]] + [(back, 6)]
    v = [(x, y, z) for x in (-w, w) for y, z in pr]; n = len(pr); me = bpy.data.meshes.new("cyc"); me.from_pydata(v, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
    o = obj("cyc", me, teal, O); return o
LIP = .3
def bottle(name, loc, q=Quaternion()):
    e = bpy.data.objects.new(name, None); S.collection.objects.link(e); e.location = loc; e.rotation_mode = "QUATERNION"; e.rotation_quaternion = q
    parts = [lathe("b", [(0, .012), (.03, .004), (.041, 0), (.0445, .006), (.0445, .135), (.043, .155), (.037, .178), (.027, .2), (.0195, .218), (.016, .235), (.0148, .262), (.0145, .284), (.0165, .285), (.0165, .293), (.0147, .294), (.0147, LIP), (.0095, LIP), (.0095, .28), (0, .279)], green),
             lathe("foil", [(.0283, .199), (.0201, .2182), (.0166, .2352), (.0154, .262), (.0151, .279)], gold), lathe("lab", [(.0448, .035), (.0448, .11)], paper), lathe("line", [(.04485, .041), (.04485, .043)], gold), lathe("line", [(.04485, .102), (.04485, .104)], gold)]
    t = label("BRUT", .021, ink, (0, -.0452, .074), (math.pi / 2, 0, 0)); parts.append(t)
    for p in parts: p.parent = e
    return e
def cork_(name): return lathe(name, [(0, 0), (.0118, 0), (.0125, .004), (.0112, .018), (.0106, .026), (.0128, .029), (.0155, .031), (.016, .038), (.014, .0445), (.009, .047), (0, .0475)], corkm, seg=48)

# --- A: the pop, 400 times slower
A = Vector((0, 0, 0)); cyc(A, 1.6); tilt = Quaternion((0, 1, 0), math.radians(9)); ba = bottle("ba", A, tilt); ca = cork_("ca"); ca.rotation_mode = "QUATERNION"
ax = tilt @ Vector((0, 0, 1)); lip = A + ax * LIP
rise = lambda f: .010 + .00135 * (f - 1)
for f in range(1, B1): key(ca, f, val=lip + ax * rise(f)); key(ca, f, "rotation_quaternion", tilt @ Quaternion((.3, 1, 0), .0035 * f) @ Quaternion((0, 0, 1), .012 * f))
light("AREA", A + Vector((-.7, -.5, .8)), 9, .35, (1, .93, .85), lip); light("AREA", A + Vector((.7, .35, .6)), 14, .3, (.75, .92, 1), lip); light("AREA", A + Vector((0, .9, .2)), 5, .5, (1, .7, .4), A + Vector((0, 1.6, .5)))
# --- B: the flight and the eye
O = Vector((10, 0, 0)); cyc(O, 3.2); Z, YP = 1.05, 1.1
W, H = .44, .58
def eye(n=900):
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; x, y = x * 1.0, y * H / W; r = np.hypot(x, y); a = np.arctan2(y, x)
    lid = np.clip((.52 * np.clip(1 - (np.abs(x) / .88) ** 2, 0, 1) ** .8 - np.abs(y)) * 60, 0, 1)
    rs = np.random.RandomState(2); st = sum(np.sin(a * k + p) * w for k, p, w in zip(rs.randint(20, 150, 14), rs.rand(14) * 6, rs.rand(14))) / 5
    iris = np.stack([.03 + .1 * st, .2 + .16 * st, .32 + .2 * st], -1) * (1.25 - 1.3 * np.abs(r - .29))[..., None]
    iris = np.where(((r > .37)[..., None]), iris * .25, iris); wh = np.stack([.82 - .25 * r, .78 - .32 * r, .76 - .33 * r], -1)
    c = np.where((r < .42)[..., None], iris, wh); c = np.where((r < .17)[..., None], .004, c); c = np.where((np.hypot(x + .12, y - .15) < .055)[..., None], 1, c)
    rim = np.clip((.56 * np.clip(1 - (np.abs(x) / .93) ** 2, 0, 1) ** .8 - np.abs(y)) * 60, 0, 1); c = c * lid[..., None] + (1 - lid[..., None]) * .02
    img = np.dstack([np.clip(c, 0, 1), np.clip(np.maximum(rim, .13), 0, 1)]).astype(np.float32); im = bpy.data.images.new("eye", n, n, alpha=True, float_buffer=True); im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(img.ravel()); im.update(); im.pack(); return im
pm = mat("print", (1, 1, 1), .04, coat=1); nn, ll = pm.node_tree.nodes, pm.node_tree.links; tx = nn.new("ShaderNodeTexImage"); tx.image = eye(); ll.new(tx.outputs[0], nn["Principled BSDF"].inputs["Base Color"]); ll.new(tx.outputs[1], nn["Principled BSDF"].inputs["Alpha"])
edge = mat("edge", (.45, .85, .8), .08, alpha=.8, coat=1)
corner = [math.atan2(sy * H, sx * W) % (2 * math.pi) for sx in (1, -1) for sy in (1, -1)]
ang = sorted(corner + [2 * math.pi * (i + rnd.uniform(-.3, .3)) / 17 for i in range(17)]); ang = [a for i, a in enumerate(ang) if a in corner or all(abs(a - c) > .08 for c in corner)]
def edge_r(a): return min(W / 2 / max(1e-6, abs(math.cos(a))), H / 2 / max(1e-6, abs(math.sin(a))))
R = [.012, .03, .055, .085, .125, .175, .235]; NA = len(ang)
grid = [[min(r * rnd.uniform(.82, 1.18), edge_r(a) * .96) for a in ang] for r in R] + [[edge_r(a) for a in ang]]
polys = [[(grid[0][i], ang[i]) for i in range(NA)]] + [[(grid[j][i], ang[i]), (grid[j + 1][i], ang[i]), (grid[j + 1][(i + 1) % NA], ang[(i + 1) % NA]), (grid[j][(i + 1) % NA], ang[(i + 1) % NA])] for j in range(len(grid) - 1) for i in range(NA)]
P0 = O + Vector((0, YP, Z)); shards = []
for poly in polys:
    p2 = [(r * math.cos(a), r * math.sin(a)) for r, a in poly]; n = len(p2)
    if abs(sum(p2[i][0] * p2[(i + 1) % n][1] - p2[(i + 1) % n][0] * p2[i][1] for i in range(n))) < 2e-6: continue
    cx, cz = sum(p[0] for p in p2) / n, sum(p[1] for p in p2) / n; v = [(x - cx, y, z - cz) for y in (-.0015, .0015) for x, z in p2]
    me = bpy.data.meshes.new("sh"); me.from_pydata(v, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]); me.materials.append(pm); me.materials.append(edge)
    uv = me.uv_layers.new()
    for pl in me.polygons:
        pl.material_index = 0 if pl.index < 2 else 1
        for li in pl.loop_indices: q = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = ((q.x + cx) / W + .5, (q.z + cz) / H + .5)
    o = bpy.data.objects.new("sh", me); S.collection.objects.link(o); d = math.hypot(cx, cz); s = math.exp(-d / .075)
    vel = Vector((cx / (d + .01) * (1.6 + 5 * s) * rnd.uniform(.5, 1.4), (11 * s + .8) * rnd.uniform(.6, 1.25), cz / (d + .01) * (1.6 + 5 * s) * rnd.uniform(.5, 1.4))); axr = Vector((rnd.gauss(0, 1), rnd.gauss(0, .4), rnd.gauss(0, 1))).normalized(); om = rnd.uniform(8, 48) * (.35 + s); t0 = d / 60
    o.rotation_mode = "QUATERNION"; shards.append(o)
    for f in [1, HITF - 1] + list(range(HITF, C1 + 1)):
        t = max(0, (f - HITF) / 30 / 30 * (1 if f < HITF + 50 else 1 + (f - HITF - 50) / 30) - t0); key(o, f, val=P0 + Vector((cx, 0, cz)) + vel * t - Vector((0, 0, 4.9 * t * t))); key(o, f, "rotation_quaternion", Quaternion(axr, om * t))
wd = mat("frame", (.55, .38, .2), .4, 0, .1, 14, .1, (.68, .5, .3), (.15, 1, 1), coat=.3)
for sx in (-1, 1): box("fr", (.035, .035, H + .07), wd, P0 + Vector((sx * (W / 2 + .0165), 0, 0)), bevel=.004); box("leg", (.03, .03, Z - H / 2), wd, P0 + Vector((sx * (W / 2 + .0165), 0, -Z + (Z - H / 2) / 2 - .02)), bevel=.004)
for sz in (-1, 1): box("fr", (W + .066, .035, .035), wd, P0 + Vector((0, 0, sz * (H / 2 + .0165))), bevel=.004)
bb = bottle("bb", O + Vector((0, -.02 - LIP, Z)), Quaternion((1, 0, 0), -math.pi / 2)); cb = cork_("cb"); cb.rotation_mode = "QUATERNION"
def fl(f): y = 1.1 * (f - B1) / (HITF - B1); return y if f < HITF else 1.1 + (f - HITF) * .0128
for f in range(B1, C1): key(cb, f, val=O + Vector((0, fl(f) - .0475, Z - .0004 * max(0, f - HITF)))); key(cb, f, "rotation_quaternion", Quaternion((1, 0, 0), -math.pi / 2 + .0035 * (f - B1) + .024 * max(0, f - HITF)) @ Quaternion((0, 0, 1), .09 * (f - B1)))
light("AREA", O + Vector((-1.6, -.3, 2.3)), 75, .8, (1, .94, .86), P0); light("AREA", O + Vector((1.5, 2.6, 2.0)), 95, .7, (.8, .93, 1), P0); light("AREA", O + Vector((0, 1.7, 3)), 45, 1.4, (1, .9, .75), O + Vector((0, 3, 1)))
box("wall", (16, .1, 8), teal, O + Vector((0, -2.6, 4)))
# --- C: bottle and tyre
C = Vector((20, 0, 0)); cyc(C, 2.2); rub = mat("rubber", (.014, .014, .015), .62, 0, .1, 30, .08); alloy = mat("alloy", (.62, .63, .65), .24, 1, .08, 9)
ty = bpy.data.objects.new("ty", None); S.collection.objects.link(ty); ty.location = C + Vector((-.1, .3, .315)); ty.rotation_euler = (math.pi / 2, 0, math.radians(24))
for o in [lathe("tyre", [(.2, -.085), (.215, -.1), (.25, -.108), (.285, -.104), (.306, -.09), (.312, -.075), (.313, 0), (.312, .075), (.306, .09), (.285, .104), (.25, .108), (.215, .1), (.2, .085)], rub, seg=120), lathe("rim", [(.2, -.09), (.206, -.094), (.2, -.098), (.19, -.088), (.186, .05), (.186, .085), (.2, .094), (.206, .092), (.2, .085)], alloy, seg=96), lathe("hub", [(0, .062), (.028, .062), (.04, .05), (.042, .0), (0, 0)], alloy), lathe("disc", [(0, -.02), (.14, -.02), (.14, -.01), (0, -.01)], steel)]: o.parent = ty
for i in range(5):
    for s_ in (-1, 1):
        a = 2 * math.pi * i / 5 + s_ * .13; b = box("spoke", (.165, .022, .03), alloy, (.11 * math.cos(a), .11 * math.sin(a), .045), (0, 0, a + s_ * .1), bevel=.006); b.parent = ty
for i in range(72):
    a = 2 * math.pi * i / 72
    for z in (-.058, 0, .058): b = box("tread", (.009, .0205, .05), rub, (.3155 * math.cos(a + z), .3155 * math.sin(a + z), z), (0, 0, a + z), bevel=.0015); b.parent = ty
bc = bottle("bc", C + Vector((.21, -.12, 0))); cc = cork_("cc"); cc.parent = bc; cc.location = (0, 0, LIP - .024)
light("AREA", C + Vector((-1.2, -1.4, 1.7)), 60, .8, (1, .94, .86), C + Vector((0, 0, .3))); light("AREA", C + Vector((1.4, -.2, 1.1)), 46, .6, (.75, .92, 1), C + Vector((0, 0, .3)))
# --- D: chilled, at 45 degrees, under a towel
D = Vector((30, 0, 0)); cyc(D, 2.2); qd = Quaternion((0, 1, 0), math.radians(45)); axd = qd @ Vector((0, 0, 1)); base = D + Vector((-.035, 0, .075)); bd = bottle("bd", base, qd)
for f in range(D1, TOTAL + 1): key(bd, f, "rotation_quaternion", qd @ Quaternion((0, 0, 1), -.2 + 1.5 * ease(D1 + 25, POP, f)))
lathe("cooler", [(0, 0), (.085, 0), (.09, .004), (.1, .1), (.112, .17), (.118, .172), (.118, .178), (.112, .178), (.098, .1), (.086, .012), (0, .012)], steel, D, seg=96)
ice = mat("ice", (.8, .93, 1), .08, 0, .05, 14, .25, alpha=.5, coat=1); ir = random.Random(3)
for i in range(46):
    a, r = ir.random() * 6.28, .088 * math.sqrt(ir.random()); z = .135 + .05 * ir.random()
    if abs(r * math.sin(a)) < .055 and r * math.cos(a) > -.04 and z > .14: z = .125
    box("ice", (.029, .029, .026), ice, D + Vector((r * math.cos(a), r * math.sin(a), z)), (ir.random() * 3, ir.random() * 3, 0), bevel=.005)
tw = mat("towel", (.86, .85, .82), .95, 0, 0, 420, .6, detail=2); blue = mat("stripe", (.05, .13, .3), .95, 0, 0, 420, .6, detail=2)
NT, NS = 160, 60; topz = LIP - .024 + .0475 + .004
def cloth(up):  # up = how far the cork has pushed the towel up, metres
    v = []
    for i in range(NS + 1):
        for j in range(NT):
            a = 2 * math.pi * j / NT; L = .175 + .05 * abs(math.cos(2 * a)) ** 2; s = i / NS * L; cap = .021 * math.pi / 2
            if s < cap: r, z = .021 * math.sin(s / .021), topz + up - .021 * (1 - math.cos(s / .021))
            else:
                k = (s - cap) / (L - cap); r = .021 + .05 * k ** 1.25 + (.018 * k ** .8) * (.5 + .5 * math.cos(7 * a + .8 + 1.2 * k)) + .006 * k * math.cos(13 * a); z = topz + up * max(0, 1 - 1.7 * k) - .021 - (s - cap) * .93
            p = base + qd @ Vector((r * math.cos(a), r * math.sin(a), z)); k = max(0, s - .06); p.z -= 1.9 * k * k * (1 + .4 * math.sin(3 * a)); p.x -= .5 * k * k; v.append(p)
    return v
vs = cloth(0); me = bpy.data.meshes.new("towel"); me.from_pydata(vs, [], [(i * NT + j, i * NT + (j + 1) % NT, (i + 1) * NT + (j + 1) % NT, (i + 1) * NT + j) for i in range(NS) for j in range(NT)]); to = obj("towel", me, tw); me.materials.append(blue)
for p in me.polygons: p.material_index = 1 if p.index // NT in (47, 48, 49, 52) else 0
to.shape_key_add(name="Basis"); kb = to.shape_key_add(name="up")
for i, p in enumerate(cloth(.03)): kb.data[i].co = p
for f in range(D1, TOTAL + 1): t = f - POP; kb.value = 0 if t < 0 else min(1, t / 3) * (.55 + .45 * math.exp(-t / 9) * math.cos(t / 3)) if t < 60 else .55; kb.keyframe_insert("value", frame=f)
to.modifiers.new("t", "SOLIDIFY").thickness = .0016
light("AREA", D + Vector((-.9, -1, 1.2)), 24, .6, (1, .94, .86), D + Vector((0, 0, .25))); light("AREA", D + Vector((1, .2, .8)), 20, .5, (.75, .92, 1), D + Vector((.05, 0, .25)))

cam = camera(50, 4)
for f in range(1, TOTAL + 1):
    if f < B1: k = f / B1; tgt = lip + ax * (.035 + .075 * k); cam_key(cam, f, A + Vector((.06 - .05 * k, -.46 - .03 * k, .29 + .06 * k)), tgt, (A + Vector((.06, -.46, .3)) - lip).length)
    elif f < B2: y = fl(f); cam_key(cam, f, O + Vector((.055, y - .30, Z + .075)), O + Vector((0, y + .6, Z - .03)), .30 + .9 * max(0, 1 - y) ** 2 * 0 + .02)
    elif f < C1: k = (f - B2) / (C1 - B2); loc = O + Vector((-.12, 2.35 - .1 * k, Z + .05)); cam_key(cam, f, loc, O + Vector((0, 1.1, Z - .01)), max(.3, 2.3 - fl(f)))
    elif f < D1: k = (f - C1) / (D1 - C1); cam_key(cam, f, C + Vector((.35 - .3 * k, -2.02 + .15 * k, .6)), C + Vector((.035, 0, .33)), 1.95)
    else: k = ease(D1, TOTAL, f); cam_key(cam, f, D + Vector((-.12 + .16 * k, -1.02 + .1 * k, .42)), D + Vector((.065, 0, .225)), 1.0)
jet, soft = puff_mat("jet", (.86, .95, 1), .3, 1.6), puff_mat("soft", (.86, .95, 1), .2, 1.1)
for f in range(-34, B1 - 3):  # carbon dioxide mist, drawn in the same slow motion
    for i in range(4):
        d = (ax * rnd.uniform(.4, 1.5) + Vector((rnd.gauss(0, .42), rnd.gauss(0, .35), 0))) * .0011; life = min(rnd.randint(26, 58), B1 - f)
        if f + life > 2: puff(jet, cam, f, life, lambda a, d=d: lip + d * a * (1 - .006 * a), .006, rnd.uniform(.014, .036), .6, 6)
for i in range(70):
    d = (ax * rnd.uniform(.3, 1.8) + Vector((rnd.gauss(0, .7), rnd.gauss(0, .7), 0))) * .0011; b0 = rnd.randint(-40, 30); q = rnd.uniform(.0006, .0021); o = lathe("dr", [(0, -q), (q * .7, -q * .7), (q, 0), (q * .7, q * .7), (0, q)], wet, seg=14); key(o, b0, val=lip + d * 3); key(o, B1, val=lip + d * (B1 - b0)); hide(o, max(1, b0), B1)
for i in range(26): b0 = POP + rnd.randint(0, 24); p0 = base + qd @ Vector((rnd.gauss(0, .02), rnd.gauss(0, .02), .27)); v_ = axd * .0007 + Vector((rnd.gauss(0, .0006), -.0006, .0005)); puff(soft, cam, b0, 38, lambda a, p0=p0, v_=v_: p0 + v_ * a, .02, .05, .3, 8)
render("cork", TOTAL, (B1, B2, C1, D1))
