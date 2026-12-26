# Water on burning oil in a food stall: the fireball (hook), the cup, a glass-pot cutaway, the fireball again, then a lid instead.
# Needs oilfire_sim.py (burst, pan, lid, water) first. Rendered with Cycles, because the fire has to light the stall.
# The fire is a fluid simulation, about 3 times slower than life in the burst. The cutaway is drawn, not simulated.
import math, random, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import lib; from lib import *

TOTAL, B, C, D, E = 480, 81, 181, 271, 351  # A fireball, B cup, C cutaway, D fireball close, E lid
SIM = Path(tempfile.gettempdir()) / "film/oilfire_sim"
S = setup("night", .35, 2.2, look="AgX - Medium High Contrast")
r = random.Random(6)
S.render.engine = "CYCLES"; import addon_utils; addon_utils.enable("cycles")
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.get_devices()
for x in pr.devices: x.use = x.type == "METAL"
cy = S.cycles; cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = "GPU", 36, True, .06
cy.use_denoising, cy.denoiser, cy.denoising_use_gpu = True, "OPENIMAGEDENOISE", True
cy.volume_bounces, cy.max_bounces, cy.transparent_max_bounces, cy.transmission_bounces, cy.sample_clamp_indirect, cy.caustics_reflective, cy.caustics_refractive = 0, 8, 16, 8, 3, False, False
S.render.use_persistent_data = True; S.render.motion_blur_shutter = .4
S.view_settings.view_transform = "Filmic"; S.view_settings.look = "High Contrast"

steel = mat("steel", (.56, .57, .58), .3, 1, .12, 30, .015, stretch=(1, 30, 30)); pan_m = mat("pan", (.3, .3, .31), .32, 1, .14, 14, .02); iron = mat("iron", (.02, .02, .022), .55, .6, .1, 60, .12); dark = mat("dark", (.03, .03, .035), .4)
wood = mat("wood", (.3, .16, .07), .5, 0, .12, 9, .06, (.46, .27, .13), (.08, 1, 1)); plank = mat("plank", (.16, .075, .035), .6, 0, .12, 7, .1, (.27, .14, .07), (.1, 1, 1))
red = mat("red", (.52, .025, .02), .7, bump=.05, scale=200); white = mat("white", (.72, .69, .62), .7, bump=.05, scale=200); canvas = mat("canvas", (.55, .52, .46), .8, 0, 0, 5, .1, (.64, .61, .55)); alu = mat("alu", (.7, .71, .73), .35, 1, .08, 20)
oil = mat("oil", (.55, .24, .02), .04, coat=1); brass = mat("brass", (.75, .5, .16), .25, 1); bulb = mat("bulb", (1, .55, .2), emit=22); blue = mat("blue", (.06, .2, 1), emit=9); kraft = mat("kraft", (.5, .34, .19), .85, bump=.03, scale=90)


def fire_mat(power=2.6, gain=34, smoke=20, thick=22, sfx=""):
    m = bpy.data.materials.new("fire"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o, v = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeVolumePrincipled"); l.new(v.outputs[0], o.inputs["Volume"])
    def at(k): x = n.new("ShaderNodeAttribute"); x.attribute_name = k + sfx; return x.outputs["Fac"]
    def mth(op, a, *b):
        x = n.new("ShaderNodeMath"); x.operation = op; l.new(a, x.inputs[0])
        for i, q in enumerate(b, 1):
            if isinstance(q, (int, float)): x.inputs[i].default_value = q
            else: l.new(q, x.inputs[i])
        return x.outputs[0]
    fl, de = at("flame"), at("density"); rp = n.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].color = (.5, .05, .002, 1); e[1].color = (1, .62, .2, 1)
    for p, c in ((.2, (.85, .1, .004)), (.45, (1, .22, .012)), (.75, (1, .42, .06))): q = e.new(p); q.color = (*c, 1)
    l.new(fl, rp.inputs[0]); l.new(rp.outputs[0], v.inputs["Emission Color"]); l.new(mth("MULTIPLY", mth("POWER", fl, power), gain), v.inputs["Emission Strength"])
    l.new(mth("MULTIPLY_ADD", fl, thick, mth("MULTIPLY", de, smoke)), v.inputs["Density"]); v.inputs["Density Attribute"].default_value = v.inputs["Temperature Attribute"].default_value = ""; v.inputs["Color"].default_value = (.06, .045, .035, 1)
    return m
def fire(name, f0, f1, first, corner, m, at=(0, 0, 0)):
    """Simulated fire on screen from f0 to f1 - 1, starting with simulation frame `first`."""
    v = bpy.data.volumes.new(name); v.filepath = str(SIM / name / "0001.vdb"); v.is_sequence, v.sequence_mode = True, "CLIP"; v.frame_duration, v.frame_start, v.frame_offset = len(list((SIM / name).glob("*.vdb"))), f0, first - 1
    v.materials.append(m); o = bpy.data.objects.new(name, v); S.collection.objects.link(o); o.location = Vector(corner) + Vector(at); hide(o, f0, f1); return o


# --- the stall
box("top", (2.5, .8, .035), steel, (0, 0, .9225), bevel=.006); box("lip", (2.5, .02, .07), steel, (0, -.41, .905), bevel=.004)
for i in range(17): box("plank", (.142, .03, .86), plank, (-1.18 + i * .1475, -.36, .44), bevel=.004)
box("ground", (30, 30, .1), mat("ground", (.03, .032, .03), .85, 0, .1, 3, .3, (.05, .048, .04)), (0, 0, -.05))
for sx in (-1, 1):
    for y in (-1.15, 1.4): box("leg", (.045, .045, 2.55), alu, (sx * 1.6, y, 1.27), bevel=.004)
    box("beam", (.04, 2.55, .06), alu, (sx * 1.6, .12, 2.52), bevel=.004)
for y in (-1.15, 1.4): box("beam", (3.2, .04, .06), alu, (0, y, 2.52), bevel=.004)
def sheet(name, nx, ny, fn, m, th=.0015):
    v = [fn(i / nx, j / ny) for j in range(ny + 1) for i in range(nx + 1)]; me = bpy.data.meshes.new(name); me.from_pydata(v, [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]); return obj(name, me, m)
fold = lambda u, v: .012 * math.sin(u * 23 + 2 * math.sin(v * 5)) * math.sin(v * 7 + u * 3)
sheet("roof", 60, 50, lambda u, v: (-1.62 + 3.24 * u, -1.17 + 2.6 * v, 2.56 + .32 * (1 - abs(2 * u - 1)) * (1 - abs(2 * v - 1)) ** .5 + fold(u, v)), canvas)
sheet("back", 80, 50, lambda u, v: (-1.6 + 3.2 * u, 1.42 + .02 * math.sin(u * 31) + fold(u, v), 2.52 * v), canvas)
va = sheet("valance", 160, 10, lambda u, v: (-1.64 + 3.28 * u, -1.185 - .012 * math.sin(u * 60) * (1 - v), 2.56 - (1 - v) * (.2 + .05 * abs(math.sin(u * math.pi * 14)))), red); va.data.materials.append(white)
for p in va.data.polygons: p.material_index = int((p.index % 160) / 160 * 28) % 2
# shelf with bottles, trays and a rail of tools
box("shelf", (2.4, .24, .03), wood, (0, 1.25, 1.42), bevel=.004)
for sx in (-.95, .95): box("br", (.03, .2, .14), iron, (sx, 1.27, 1.34))
for i, (x, m) in enumerate([(-1.02, red), (-.93, mat("mustard", (.75, .42, .02), .4)), (-.84, red), (-.74, white), (.62, white), (.72, red)]):
    lathe("bottle", [(0, 0), (.032, 0), (.034, .006), (.034, .13), (.026, .15), (.012, .156), (.006, .2), (0, .201)], m, (x, 1.24, 1.435))
for i in range(9): lathe("tray", [(0, 0), (.055, 0), (.075, .05), (.073, .05), (.054, .003)], kraft, (.95, 1.24, 1.435 + i * .013))
for i in range(6): lathe("cup", [(0, 0), (.03, 0), (.042, .1), (.04, .1), (.029, .003)], white, (-.42, 1.24, 1.435 + i * .016))
box("sign", (.78, .02, .5), mat("chalk", (.012, .016, .014), .8), (.05, 1.38, 1.9), bevel=.003); chalk = mat("chalkw", (.75, .75, .7), .9)
for t, z, s in (("CHIPS", 2.04, .13), ("small  3.50", 1.89, .07), ("large  5.00", 1.78, .07)): label(t, s, chalk, (.05, 1.366, z), (math.pi / 2, 0, 0), font="/System/Library/Fonts/Supplemental/Chalkduster.ttf")
tube("rail", [(-1.2, 1.36, 1.24), (0, 1.36, 1.24), (1.2, 1.36, 1.24)], .007, alu)
for x, k in ((-.8, 0), (-.62, 1), (-.44, 0), (.5, 1), (.68, 0)):
    box("h", (.014, .006, .24), alu, (x, 1.345, 1.11), bevel=.002); lathe("e", [(0, 0), (.03, .006), (.042, .025), (.04, .026), (0, .006)] if k else [(0, 0), (.045, 0), (.045, .004), (0, .004)], alu, (x, 1.33, .985), (math.pi / 2, 0, 0))
# a fryer, a crate and a stack of plates share the counter
box("fryer", (.42, .46, .24), steel, (-.86, .1, 1.06), bevel=.012); box("fin", (.36, .34, .02), dark, (-.86, .12, 1.181)); tube("basket", [(-.86, -.05, 1.2), (-.86, -.2, 1.25), (-.86, -.34, 1.26)], .008, iron); lathe("k", [(0, 0), (.022, 0), (.02, .022), (0, .022)], dark, (-.95, -.13, 1.04), (math.pi / 2, 0, 0))
box("crate", (.36, .3, .16), wood, (.88, .16, 1.02), bevel=.004)
pot = mat("potato", (.42, .27, .12), .85, 0, 0, 12, .2, (.55, .38, .19))
for i in range(26): o = lathe("p", [(0, -.04), (.02, -.035), (.032, -.012), (.03, .015), (.018, .036), (0, .04)], pot, (.88 + r.uniform(-.14, .14), .16 + r.uniform(-.11, .11), 1.1 + r.uniform(0, .04)), (r.random() * 6, r.random() * 6, 0), seg=20)
# bulbs on a cable
pts = [(-1.6 + 3.2 * i / 24, -1.1, 2.44 - .1 * abs(math.sin(math.pi * i / 24 * 3))) for i in range(25)]; tube("cable", pts, .005, dark)
for i in range(1, 24, 3): x, y, z = pts[i]; lathe("cap", [(0, 0), (.013, 0), (.013, -.03), (0, -.03)][::-1], dark, (x, y, z)); lathe("bulb", [(0, -.1), (.018, -.095), (.026, -.075), (.022, -.05), (.012, -.03), (0, -.03)], bulb, (x, y, z))
for i in range(60):  # lights of the festival far behind and beside the stall
    a = r.uniform(-1, 1); col = r.choice([(1, .5, .15), (1, .75, .4), (.3, .5, 1), (1, .15, .1)]); lathe("far", [(0, -.05), (.05, 0), (0, .05)], mat(f"far{i}", col, emit=r.uniform(8, 40)), (a * 14 + math.copysign(2.6, a), r.uniform(9, 16), r.uniform(.4, 4.5)), seg=10)
light("AREA", (-1.1, -1.9, 2.3), 16, .5, (1, .72, .45), (0, 0, 1)); light("AREA", (1.5, -2.2, 1.5), 7, .8, (.5, .65, 1), (0, 0, 1)); light("AREA", (0, .4, 2.45), 9, .8, (1, .75, .48), (0, .3, .9))
# burner, pan, oil
box("burner", (.4, .4, .05), dark, (0, 0, .965), bevel=.01); lathe("bh", [(0, 0), (.06, 0), (.06, .012), (.045, .02), (0, .02)], iron, (0, 0, .985))
for i in range(4): a = math.pi / 4 + i * math.pi / 2; box("tr", (.17, .012, .014), iron, (.105 * math.cos(a), .105 * math.sin(a), 1.008), (0, 0, a), bevel=.002)
PZ = 1.013; knob = lathe("knob", [(0, 0), (.02, 0), (.018, .024), (0, .024)], alu, (.12, -.2, .965), (math.pi / 2, 0, 0)); mk = box("mk", (.003, .016, .003), red, (0, .008, .025)); mk.parent = knob
gas = []
for i in range(22):
    a = 2 * math.pi * i / 22; g = lathe("gas", [(.0001, .02), (.0035, .008), (.003, 0), (0, 0)], blue, (.066 * math.cos(a), .066 * math.sin(a), .998), (.9 * math.sin(a) * -1, .9 * math.cos(a), 0), seg=10); gas.append(g)
prof = [(0, 0), (.146, 0), (.153, .004), (.156, .012), (.158, .105), (.163, .108), (.163, .111), (.1555, .111), (.1535, .014), (.146, .005), (0, .005)]
pan = lathe("pan", prof, pan_m, (0, 0, PZ), seg=128); tube("handle", [(.15, -.05, PZ + .085), (.22, -.075, PZ + .1), (.36, -.12, PZ + .112), (.46, -.153, PZ + .112)], .0095, iron)
ol = sheet("oil", 60, 60, lambda u, v: ((u - .5) * .312 * math.sqrt(1 - (2 * v - 1) ** 2 / 2), (v - .5) * .312 * math.sqrt(1 - (2 * u - 1) ** 2 / 2), 1.06), oil)
hot = light("POINT", (0, -.03, 1.2), 0, .07, (1, .36, .08))

# --- fire
import openvdb
fm, fp = fire_mat(2.9, 95, 22, 30, "_noise" if any(g.name == "flame_noise" for g in openvdb.readAllGridMetadata(str(SIM / "burst/0001.vdb"))) else ""), fire_mat(1.7, 95, 4, 34); BC, PC = (-1.4, -1.1, 1.0), (-.31, -.31, 1.0)
fire("burst", 1, B, 27, BC, fm); fire("burst", D, E, 1, BC, fm); fire("pan", B, C, 36, PC, fp); fire("lid", E, TOTAL + 1, 31, PC, fp)
CARD = SIM / "card"  # the pan fire rendered once on its own (--card), used as flat elements: real volumes here made a frame 6 times slower
if "--card" in ARGS:
    for o in list(S.collection.objects): S.collection.objects.unlink(o)
    bpy.app.handlers.frame_change_pre.clear()
    fire("pan", 1, 137, 1, PC, fp)
    for x in S.world.node_tree.nodes:
        if x.type == "BACKGROUND": x.inputs["Strength"].default_value = 0
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); S.collection.objects.link(c); c.data.type, c.data.ortho_scale = "ORTHO", .9; q = math.radians(16); c.location, c.rotation_euler = Vector((0, 0, 1.45)) + 3 * Vector((0, -math.cos(q), math.sin(q))), (math.pi / 2 - q, 0, 0); S.camera = c  # seen slightly from above, like the shots
    S.render.film_transparent, S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage, S.render.use_motion_blur, cy.samples = True, 256, 384, 100, False, 48
    im = S.render.image_settings; im.file_format, im.color_mode = "OPEN_EXR", "RGBA"; S.frame_start, S.frame_end = 30, 136 if "--fast" not in ARGS else 34; S.render.filepath = str(CARD / "####"); bpy.ops.render.render(animation=True); print("DONE card"); sys.exit()
def card(f0, s1, first, x, y, z, k, cam_xy):  # Cycles divides the image colour by its alpha, so the emission strength multiplies it back
    m = bpy.data.materials.new("card"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); t = n.new("ShaderNodeTexImage"); im = bpy.data.images.load(str(CARD / f"{first:04d}.exr")); im.source = "SEQUENCE"; im.alpha_mode = "PREMUL"
    t.image, t.extension = im, "CLIP"; u = t.image_user; u.frame_duration, u.frame_start, u.frame_offset, u.use_auto_refresh = 137 - first, f0, first - 1, True
    e, tr, ad, iv, o_ = (n.new(q) for q in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader", "ShaderNodeMath", "ShaderNodeOutputMaterial")); iv.operation, iv.use_clamp = "SUBTRACT", True; iv.inputs[0].default_value = 1
    l.new(t.outputs["Color"], e.inputs["Color"]); l.new(t.outputs["Alpha"], e.inputs["Strength"]); l.new(t.outputs["Alpha"], iv.inputs[1]); l.new(iv.outputs[0], tr.inputs["Color"]); l.new(e.outputs[0], ad.inputs[0]); l.new(tr.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], o_.inputs["Surface"])
    me = bpy.data.meshes.new("card"); me.from_pydata([(-.3, 0, 0), (.3, 0, 0), (.3, 0, .9), (-.3, 0, .9)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    o = obj("card", me, m); o.location = (x, y, z - .05 * k); o.rotation_euler = (0, 0, math.atan2(cam_xy[0] - x, y - cam_xy[1])); o.visible_shadow = False; hide(o, f0, s1); return o
# what the fireball leaves behind: the pan still burns, and so does the oil that landed on the counter and the shelf
for s0, s1, t0, cxy in ((1, B, 0, (.37, -2.7)), (D, E, 26, (-.88, -2.1))):
    card(s0 + t0, s1, 32, 0, 0, 1.06, 1, cxy)
    for i, (x, y, z, w, h) in enumerate(((-.33, -.22, .941, .85, .3), (.4, -.12, .941, .6, .52), (.56, -.2, .941, 1.05, .26), (-.5, .02, .941, .5, .55), (.2, -.33, .941, .55, .15), (-.13, -.34, .941, .4, .2), (.33, 1.22, 1.436, .7, .3), (.5, 1.24, 1.436, .4, .5))):
        f0 = s0 + (t0 + 1 if t0 else 3) + (i * 5) % 17; o = card(f0, s1, 30 + (i * 11) % 24, x, y, z, h, cxy); pool = lathe("pool", [(0, .003), (.13, .0025), (.142, 0)], oil, (x, y, z)); hide(pool, f0, s1)
        for f, g in ((f0, .1), (f0 + 12, 1)): key(o, f, "scale", (w * (1 if i % 2 else -1) * (.4 + .6 * g), w, h * g)); key(pool, f, "scale", (w * (.3 + .7 * g), h * (.3 + .7 * g), 1))
drop = mat("drop", (1, .3, .04), emit=60)
for s0, off in ((1, 26), (D, 0)):  # burning drops thrown clear of the fire
    q = random.Random(9)
    for i in range(70):
        a, sp, vz, b0, sz = q.random() * 6.283, q.uniform(.8, 3.6), q.uniform(2.2, 7), q.randint(1, 16), q.uniform(.002, .0055); o = lathe("dr", [(0, -sz), (sz, 0), (0, sz)], drop, seg=8); ks = []
        for f in range(s0, s0 + 80):
            t = (f - s0 + off - b0) * .34 / 30
            if t < 0: continue
            dr = (1 - math.exp(-.9 * t)) / .9; p = (sp * dr * math.cos(a), sp * dr * math.sin(a) * .8, 1.08 + vz * dr - 4.9 * t * t)
            if p[2] < .945 or p[2] > 2.5: break
            key(o, f, val=p); ks.append(f)
        if len(ks) < 3: bpy.data.objects.remove(o); continue
        hide(o, max(1, ks[0]), ks[-1])
# --- the cup on a pole
cup = bpy.data.objects.new("cupe", None); S.collection.objects.link(cup)
for o in (lathe("cup", [(0, 0), (.036, 0), (.038, .003), (.041, .092), (.043, .093), (.0425, .095), (.0395, .094), (.036, .004), (0, .004)], alu, (0, 0, -.05)), tube("pole", [(.043, 0, 0), (.5, 0, .02), (2.4, 0, .1)], .011, wood), box("cl", (.03, .03, .05), dark, (.052, 0, 0), bevel=.003)): o.parent = cup
P0, P1, TIP = B + 44, B + 62, 118
for f in range(B, C + 1):
    k = ease(B - 14, P0 - 4, f); key(cup, f, val=(.62 * (1 - k), .035, 1.66 - .1 * k)); key(cup, f, "rotation_euler", (math.radians(TIP) * ease(P0, P1 + 8, f), 0, 0))  # the pole is twisted, so the cup pours towards the camera
for o in cup.children: hide(o, B, C)
wat = bpy.data.objects.new("water", bpy.data.meshes.new("water")); S.collection.objects.link(wat); wm = mat("water", (.96, .98, 1), .0, trans=1, ior=1.33); wat.data.materials.append(wm); wfiles = SIM / "water"
def water(sc, *_):
    k = sc.frame_current - P0 + 1; p = wfiles / f"{k:04d}.npz"; me = wat.data; me.clear_geometry()
    if B <= sc.frame_current < C and p.exists():
        z = np.load(p); v, t = z["v"], z["t"]
        if len(v): me.from_pydata(v.tolist(), [], t.tolist()); me.shade_smooth()
bpy.app.handlers.frame_change_pre.append(water)
# --- the lid, pushed on with the same kind of pole
lid = bpy.data.objects.new("lide", None); S.collection.objects.link(lid); L0, L1 = E + 34, E + 63
for o in (lathe("lid", [(0, .03), (.05, .028), (.12, .016), (.165, .004), (.17, 0), (.172, .001), (.17, .006), (.12, .019), (.05, .031), (0, .033)], steel, seg=128), lathe("kn", [(0, .06), (.014, .058), (.018, .05), (.01, .04), (.008, .03), (0, .03)], dark), tube("pole2", [(.12, 0, .024), (.3, 0, .06), (2.2, 0, .28)], .011, wood)): o.parent = lid
for f in range(E, TOTAL + 1): k = ease(L0, L1, f); key(lid, f, val=(.9 * (1 - ease(E + 8, L0, f)) + .5 * (1 - k), 0, PZ + .112 + .02 * (1 - ease(L1 - 6, L1, f))))
for o in lid.children: hide(o, E, None)
for g in gas: hide(g, None, L1 + 16)
key(knob, L1 + 8, "rotation_euler", (math.pi / 2, 0, 0)); key(knob, L1 + 18, "rotation_euler", (math.pi / 2, math.radians(90), 0))
wisp = puff_mat("wisp", (.5, .5, .5), .02, .5)

# --- C: the cutaway, a glass pot in the dark
O = Vector((20, 0, 0)); Rg, H0 = .15, .17
box("table", (3, 2, .05), plank, O + Vector((0, 0, -.045)), bevel=.004); wall = box("bw", (6, .05, 4), mat("bw", (.02, .022, .028), .9), O + Vector((0, 1.4, 1)))
gl = mat("gl", (.97, 1, .99), .0, trans=1, ior=1.45); lathe("pot", [(0, -.012), (Rg + .004, -.012), (Rg + .008, -.004), (Rg + .008, .26), (Rg + .004, .263), (Rg + .001, .26), (Rg + .001, 0), (0, 0)], gl, O, seg=128)
om = mat("oilv", (1, .62, .12), .0, trans=1, ior=1.47); oc = sheet("oilc", 96, 40, lambda u, v: (0, 0, 0), om); NU, NV = 97, 41
def oil_mesh(f):
    """Oil as a closed body whose surface is lifted by the steam."""
    q = ease(C + 58, D, f); co = []
    for j in range(NV):
        for i in range(NU):
            a = 2 * math.pi * i / 96; s = j / 40
            if s < .3: rr, z = Rg * s / .3, .0005
            elif s < .6: rr, z = Rg, H0 * (s - .3) / .3
            else: rr, z = Rg * (1 - (s - .6) / .4), H0
            if s >= .45: w = max(0, 1 - (rr / Rg) ** 2); z += (s - .45 if s < .6 else .15) / .15 * (q ** 2 * .16 * w * (1 + .5 * math.sin(3 * a + f * .2) * rr / Rg) + .0016 * math.sin(rr * 90 - f * .5) * (1 + 3 * q))
            co += [rr * math.cos(a), rr * math.sin(a), z]
    return co
oc.location = O
def oil_step(sc, *_):
    if C <= sc.frame_current < D: oc.data.vertices.foreach_set("co", oil_mesh(sc.frame_current)); oc.data.update()
bpy.app.handlers.frame_change_pre.append(oil_step)
def meta(name, m, res): b = bpy.data.metaballs.new(name); b.resolution = b.render_resolution = res; b.threshold = .3; b.materials.append(m); o = bpy.data.objects.new(name, b); S.collection.objects.link(o); o.location = O; return b
wb, sb = meta("wblob", mat("wblob", (.2, .55, 1), .0, trans=1, ior=.9), .004), meta("steam", mat("steam", (1, 1, 1), .0, trans=1, ior=.68), .005)
rb = random.Random(3)
for i in range(16):  # water: heavier than oil, so it sinks and spreads on the bottom
    x, y, b0, rr = rb.gauss(0, .035), rb.gauss(0, .035), rb.randint(-6, 16), rb.uniform(.012, .024); e = wb.elements.new(); 
    for f in range(C, D, 2):
        t = max(0, f - C - b0); z = H0 - .012 + .02 - .0045 * t; g = ease(.03, 0, z); e.co = (x * (1 + 1.1 * g), y * (1 + 1.1 * g), max(rr * .55, z)); e.radius = rr * 1.5 * (1 - .8 * ease(C + 54, D - 4, f)) * (1 if t > 0 else .01); e.keyframe_insert("co", frame=f); e.keyframe_insert("radius", frame=f)
for i in range(46):  # steam: small bubbles first, then all at once
    x, y, b0 = rb.gauss(0, .045), rb.gauss(0, .045), C + 38 + int(44 * rb.random() ** .6); e = sb.elements.new(); g1 = rb.uniform(.012, .03) if b0 < C + 60 else rb.uniform(.04, .085)
    for f in range(C, D + 1, 2): t = max(0, f - b0); rr = g1 * (1 - math.exp(-t / 9)); z = .012 + rr * .7 + .0035 * t * (1 + .05 * t); top = H0 - rr * .9 + .1 * ease(C + 62, D, f); rr *= 1 - ease(top - .01, top + .02, z); q = min(1, .1 / max(1e-4, math.hypot(x, y) * (1 + .02 * t) + rr * .6)); e.radius = max(.0004, rr * 1.4); e.co = (x * (1 + .02 * t) * q, y * (1 + .02 * t) * q, min(z, top)); e.keyframe_insert("co", frame=f); e.keyframe_insert("radius", frame=f)
fire("pan", C, D, 46, PC, fp, O + Vector((0, 0, H0 - 1.055)))
light("AREA", O + Vector((-.9, -.5, .7)), 16, .4, (1, .9, .78), O + Vector((0, 0, .1))); light("AREA", O + Vector((.5, 1.0, .35)), 26, .7, (1, .72, .4), O + Vector((0, 0, .1))); light("AREA", O + Vector((1, -.6, .4)), 7, .5, (.6, .8, 1), O + Vector((0, 0, .1)))

cam = camera(32, 3.2)
for f in range(1, TOTAL + 1):
    if f < B: k = f / B; cam_key(cam, f, (.42 - .1 * k, -2.75 + .14 * k, 1.34), (.02, 0, 1.56), 2.7, 32)
    elif f < C: k = (f - B) / (C - B); cam_key(cam, f, (.34 - .16 * k, -1.62 + .16 * k, 1.42 - .02 * k), (.03, 0, 1.27 - .02 * k), 1.6, 36)
    elif f < D: k = ease(C, D, f); cam_key(cam, f, O + Vector((.12 - .16 * k, -.86 + .06 * k, .23)), O + Vector((0, 0, .072)), .8, 40)
    elif f < E: k = (f - D) / (E - D); cam_key(cam, f, (-.95 + .12 * k, -1.95 - .35 * k, 1.12), (.02, 0, 1.4 + .16 * k), 2.2, 27)
    else: k = ease(E, TOTAL, f); cam_key(cam, f, (.24 - .3 * k, -1.42 + .22 * k, 1.44), (.02, 0, 1.13 - .02 * k), 1.45, 36)
for i in range(26): b0 = L1 + 6 + i * 2; a = rb.random() * 6.28; p0 = Vector((.165 * math.cos(a), .165 * math.sin(a), PZ + .118)); d_ = Vector((rb.gauss(0, .0005), rb.gauss(0, .0004), rb.uniform(.0025, .0045))); puff(wisp, cam, b0, 44, lambda t, p0=p0, d_=d_: p0 + d_ * t, .012, .055, .22, 8)
if "--fast" in ARGS: S.render.resolution_percentage, cy.samples = 50, 32
render("oilfire", TOTAL, (B, C, D, E))
