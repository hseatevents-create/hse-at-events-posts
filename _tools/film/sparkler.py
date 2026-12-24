# A sparkler burns down in a pot of sand, goes out, and then goes hot end down into a bucket of water. The sparks are drawn on top by film.js (meta.json gives the screen positions).
import json, math, random, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import lib; from lib import *

TOTAL, OUT, C2 = 470, 205, 345  # frames: burnt out, cut to the bucket
S = setup(None, 1, bg=(.0035, .005, .011), samples=28, exposure=.35, look="AgX - High Contrast")
rnd = random.Random(3)
wood = mat("table", (.09, .042, .018), .36, 0, .14, 5, .25, (.2, .1, .045), (.14, 1, 1), coat=.15); terra = mat("terra", (.36, .115, .05), .85, 0, .06, 12, .25, (.45, .17, .085)); sand = mat("sand", (.4, .3, .19), .95, 0, 0, 70, 1.4, (.6, .48, .32))
wire = mat("wire", (.45, .45, .47), .35, 1); zinc = mat("zinc", (.5, .52, .54), .36, 1, .14, 7, .06, (.68, .7, .72)); stone = mat("slab", (.1, .1, .105), .55, 0, .2, 2.2, .35, (.17, .165, .16), detail=14)
for i in range(7): box("plank", (2.4, .145, .04), wood, (rnd.uniform(-.2, .2), -.3 + i * .15, -.02), bevel=.004)
lathe("pot", [(0, 0), (.052, 0), (.068, .085), (.076, .087), (.079, .112), (.071, .114), (.068, .1), (0, .1)], terra)
sd = lathe("sand", [(.069, .098), (.05, .104), (.02, .107), (0, .106)], sand)
Z0, Z1, LOW = .1, .40, .175  # wire from the sand to the tip, coating down to LOW
lathe("w", [(0, Z0 - .02), (.00105, Z0 - .02), (.00105, Z1), (0, Z1)], wire, seg=12)

hot = bpy.data.materials.new("hot"); hot.use_nodes = True; n, l = hot.node_tree.nodes, hot.node_tree.links; b = n["Principled BSDF"]; oi = n.new("ShaderNodeObjectInfo"); tn = n.new("ShaderNodeTexNoise"); bp = n.new("ShaderNodeBump")
b.inputs["Base Color"].default_value = (.2, .2, .205, 1); b.inputs["Roughness"].default_value = .95; l.new(oi.outputs["Color"], b.inputs["Emission Color"]); l.new(oi.outputs["Alpha"], b.inputs["Emission Strength"])
tn.inputs["Scale"].default_value = 420; bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .8, .001; l.new(tn.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"])
M = 46; dz = (Z1 - LOW) / M
def heat(o, f, h):  # h: 0 cold ... 1 white hot
    o.color = (1, .09 + .6 * h ** 2.2, .005 + .45 * h ** 4.5, 14 * h ** 2.2 if h > .02 else 0); o.keyframe_insert("color", frame=f)
def bar(name, x, y, zf, up=1):
    out = []
    for i in range(M):
        r = .0021 + .00025 * rnd.random(); o = lathe(name, [(0, -dz * .56), (r, -dz * .5), (r * 1.08, 0), (r, dz * .5), (0, dz * .56)], hot, (x, y, zf - up * (i + .5) * dz), seg=14); o.color = (0, 0, 0, 0); out.append(o)
    return out
segs = bar("c", 0, 0, Z1)
front = lambda f: min(1, max(0, (f + 12) / (OUT + 12)))  # share of the coating that has burnt; already lit at the first frame
for i, o in enumerate(segs):
    fb = (i + .5) / M * (OUT + 12) - 12
    for f in range(1, C2 + 1, 3):
        a = f - fb; h = 0 if a < -4 else (1 + a / 4 if a < 0 else max(0, .86 * math.exp(-a / 26) - .02)); heat(o, f, h)

# party lights out of focus, a dark hedge
for i in range(46):
    y = rnd.uniform(2.2, 6.5); x = rnd.uniform(-.42, .42) * (y + 1.3); z = .1 + rnd.uniform(.0, .85) * (y + 1.3) * .8; c = rnd.choice([(1, .5, .14), (1, .62, .25), (1, .4, .08), (.3, .5, 1), (1, .2, .12)])
    lathe("bulb", [(0, -.016), (.014, -.008), (.016, 0), (.014, .008), (0, .016)], mat(f"bulb{i}", c, .5, emit=rnd.uniform(1.6, 4)), (x, y, z), seg=12)
fl = light("POINT", (0, -.012, Z1), 1, .012, (1, .78, .46))
for f in range(1, C2 + 1):
    z = Z1 - (Z1 - LOW) * front(f); on = 1 if f < OUT else math.exp(-(f - OUT) / 5); fl.data.energy = on * (5.2 + 2.4 * hash(f) % 1 if 0 else 4.6 + 2.6 * random.Random(f).random()); fl.data.keyframe_insert("energy", frame=f); key(fl, f, val=(0, -.012, z))
light("AREA", (-.8, .7, .9), 15, .5, (1, .6, .3), (0, 0, .15)); light("AREA", (.8, -.7, .8), 9, .6, (.45, .6, 1), (0, 0, .15))

# bucket on stone slabs, 20 m away
O = Vector((20, 0, 0))
for i in range(-2, 3):
    for j in range(-2, 4): box("slab", (.592, .592, .05), stone, O + Vector((i * .6 + .1, j * .6, -.025)), bevel=.006)
lathe("bucket", [(0, .012), (.1, .012), (.102, 0), (.108, 0), (.109, .02), (.127, .16), (.1285, .165), (.129, .175), (.1275, .18), (.142, .262), (.146, .268), (.146, .276), (.14, .277), (.1385, .262), (.106, .025), (0, .025)], zinc, O)
wm = mat("water", (.02, .035, .05), .03, 0, 0, 5, .25, coat=0); W = lathe("water", [(0, .222)] + [(.1345 * i / 14, .222) for i in range(1, 15)], wm, O, seg=96)
tube("handle", [O + Vector(p) for p in ((.145, 0, .255), (.15, -.06, .2), (.11, -.15, .13), (0, -.19, .105), (-.11, -.15, .13), (-.15, -.06, .2), (-.145, 0, .255))], .0032, zinc)
for sx in (-1, 1): lathe("ear", [(0, 0), (.014, 0), (.014, .006), (0, .008)], zinc, O + Vector((sx * .143, 0, .255)), (0, sx * math.pi / 2, 0), 20)
used = [tube("old", [O + Vector(a), O + Vector(b_)], .0011, wire) for a, b_ in (((.03, .03, .05), (.142, .075, .42)), ((-.02, .04, .05), (.02, .15, .43)))]
rig = bpy.data.objects.new("rig", None); S.collection.objects.link(rig)
w2 = lathe("w2", [(0, 0), (.00105, 0), (.00105, .75), (0, .75)], wire, seg=12); w2.parent = rig
s2 = [];
for i in range(M):
    r = .0021 + .00025 * rnd.random(); o = lathe("c2", [(0, -dz * .56), (r, -dz * .5), (r * 1.08, 0), (r, dz * .5), (0, dz * .56)], hot, (0, 0, (i + .5) * dz), seg=14); o.parent = rig; s2.append(o)
tip2 = lambda f: O + Vector((-.035, -.02, .46 - .40 * ease(C2 + 14, C2 + 40, f)))
rig.rotation_euler = (0, math.radians(-7), 0)
for f in range(C2, TOTAL + 1): key(rig, f, val=tip2(f))
for i, o in enumerate(s2):
    for f in range(C2, TOTAL + 1, 2):
        under = max(0, (.222 - (tip2(f).z + (i + .5) * dz)) / .02); dunk = next((g for g in range(C2, TOTAL) if tip2(g).z + (i + .5) * dz < .222), 9999)
        heat(o, f, max(0, .5 * (1 - .35 * i / M) - .0012 * (f - C2)) * (1 if f < dunk else math.exp(-(f - dunk) / 2.5)))
light("AREA", O + Vector((-.9, .8, 1.1)), 42, .4, (1, .64, .34), O + Vector((0, 0, .2))); light("AREA", O + Vector((.9, -.8, 1.0)), 30, .5, (.5, .66, 1), O + Vector((0, 0, .2)))
for i in range(30):
    y = rnd.uniform(1.8, 5); lathe("bulb", [(0, -.016), (.014, -.008), (.016, 0), (.014, .008), (0, .016)], mat(f"bb{i}", rnd.choice([(1, .5, .14), (1, .62, .25), (.3, .5, 1)]), .5, emit=rnd.uniform(1.6, 4)), O + Vector((rnd.uniform(-.4, .4) * (y + 1), y, rnd.uniform(.15, .8) * (y * .6 + .5))), seg=12)

cam = camera(50, 1.6)
for f in range(1, TOTAL + 1):
    if f < C2: k, j = ease(1, 100, f), ease(OUT + 20, C2, f); loc = Vector((-.1 + .06 * k, -.92 + .08 * k + .1 * j, .3 - .02 * k)); z = .262 - .012 * k; cam_key(cam, f, loc, (0, 0, z), (Vector((0, 0, .3)) - loc).length)
    else: k = (f - C2) / (TOTAL - C2); loc = O + Vector((-.1 - .05 * k, -.92 + .06 * k, .62)); cam_key(cam, f, loc, O + Vector((0, 0, .2)), (O + Vector((-.03, -.02, .24)) - loc).length)
st = puff_mat("steam", (.8, .85, .92), .16, 1.1)
for i in range(60):
    b_ = C2 + 21 + int(abs(rnd.gauss(0, 22))); p0 = O + Vector((-.035 + rnd.gauss(0, .012), -.02 + rnd.gauss(0, .012), .226)); v = Vector((rnd.gauss(.0002, .0006), rnd.gauss(0, .0004), rnd.uniform(.0022, .0055))); life = min(rnd.randint(28, 64), TOTAL + 1 - b_)
    if life > 3: puff(st, cam, b_, life, lambda a, p0=p0, v=v: p0 + v * a, .008, rnd.uniform(.035, .085), .5, 5)
meta = []
for f in range(1, TOTAL + 1):
    S.frame_set(f)
    if f < C2: meta.append(project(cam, [(0, 0, Z1 - (Z1 - LOW) * front(f)), (0, 0, Z1), (0, 0, LOW), (0, 0, Z0 + .005)]))
    else: q = rig.matrix_world; meta.append(project(cam, [q @ Vector((0, 0, 0)), q @ Vector((0, 0, M * dz)), O + Vector((-.035, -.02, .222)), O]))
(Path(tempfile.gettempdir()) / "film" / "sparkler.json").write_text(json.dumps(meta))
render("sparkler", TOTAL, (C2,))
