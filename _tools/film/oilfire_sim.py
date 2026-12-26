"""Fire simulations for oilfire.py (Mantaflow): burst = water into burning oil, pan = steady pan fire, lid = pan fire covered by a lid.

Usage: blender -b --factory-startup -P oilfire_sim.py -- burst|pan|lid [resolution]
Result: $TMPDIR/film/oilfire_sim/<name>/0001.vdb ... (one file per video frame), read by oilfire.py as volumes.
"""
import math, os, random, shutil, sys, tempfile, time
from pathlib import Path
import bpy

NAME, *REST = sys.argv[sys.argv.index("--") + 1:]
OIL, R = 1.06, .142  # oil surface height, oil radius
WARM = 20; LID0, LID1 = 45 + WARM, 74 + WARM  # lid sim: frames for the fire to grow, then the lid slides in over these frames
# size, centre z range, frames, time scale (sim seconds per video second), resolution
CFG = {"burst": ((2.8, 2.2), (1.0, 2.52), 112, .34, 150), "pan": ((.62, .62), (1.0, 1.95), 136, .62, 150), "lid": ((.62, .62), (1.0, 1.95), 150 + WARM, .62, 150)}
(W, D), (Z0, Z1), N, TS, RES = CFG[NAME]
if REST: RES = int(REST[0])
if len(REST) > 1: N = int(REST[1])
out = Path(tempfile.gettempdir()) / "film/oilfire_sim" / NAME; tmp = out.with_name(NAME + "_tmp")
shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
os.chdir(tmp)  # Mantaflow drops a noise file in the current folder
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.fps, S.frame_end = 30, N


def fluid(o, kind): m = o.modifiers.new("f", "FLUID"); m.fluid_type = kind; return {"DOMAIN": m.domain_settings, "FLOW": m.flow_settings, "EFFECTOR": m.effector_settings}[kind] if kind != "NONE" else m
def switch(s, path, keys):
    for f, v in keys: setattr(s, path, v); s.keyframe_insert(path, frame=f)
def flow(o, fuel, **kw):
    s = fluid(o, "FLOW"); s.flow_type, s.flow_behavior, s.fuel_amount, s.subframes, s.use_initial_velocity = "FIRE", "INFLOW", fuel, 3, True
    for k, v in kw.items(): setattr(s, k, v)
    return s


bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, (Z0 + Z1) / 2)); dom = bpy.context.object; dom.scale = (W, D, Z1 - Z0); bpy.ops.object.transform_apply(scale=True, location=True)
d = fluid(dom, "DOMAIN"); d.domain_type, d.resolution_max, d.use_adaptive_domain = "GAS", RES, False  # an adaptive domain exports VDBs at the wrong scale
d.cache_directory, d.cache_type, d.cache_frame_start, d.cache_frame_end, d.time_scale = str(tmp), "ALL", 1, N, TS
d.use_noise, d.noise_scale, d.noise_strength = NAME == "burst", 2, 1
d.use_dissolve_smoke, d.dissolve_speed = True, 60
tx = bpy.data.textures.new("n", "CLOUDS"); tx.noise_scale, tx.noise_depth, tx.contrast = (.06, 2, 1.8) if NAME == "burst" else (.09, 1, 2.6)
bpy.ops.mesh.primitive_cylinder_add(radius=R, depth=.03, location=(0, 0, OIL)); src = bpy.context.object
if NAME == "burst":
    d.vorticity, d.alpha, d.beta, d.burning_rate, d.flame_smoke, d.flame_vorticity, d.flame_max_temp, d.flame_ignition, d.use_collision_border_top = .55, .5, 3.5, .27, 1.0, .8, 2.8, 1.4, True
    s = flow(src, 1.8, velocity_normal=.6, velocity_random=1.6, surface_distance=.8, use_texture=True, noise_texture=tx, texture_size=1)
    switch(s, "velocity_coord", [(1, (0, 0, 1.5)), (5, (0, 0, 6.5)), (22, (.4, 0, 5)), (38, (0, 0, .8))]); switch(s, "use_inflow", [(1, True), (40, False)]); switch(s, "texture_offset", [(1, 0.), (40, 1.2)])
    rn = random.Random(4)
    for k in range(34):  # blobs of burning oil thrown out by the steam, each trailing fire; spread evenly, so no single one sticks out
        a, sp, vz, b0, life, r = k * 2.39996 + rn.uniform(-.3, .3), (.3 + .7 * (k % 9) / 8) * 2.9, (4.2, 6.6, 5.2, 7.2, 3.6)[k % 5] * rn.uniform(.92, 1.08), 1 + k // 4 + rn.randint(0, 1), rn.randint(14, 25), rn.uniform(.04, .08)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=12, ring_count=8, location=(0, 0, OIL)); q = bpy.context.object
        h = flow(q, rn.uniform(1.2, 2.2), surface_distance=.6, velocity_factor=.55, velocity_random=1.2)
        for f in range(b0, b0 + life + 1):
            t = (f - b0) * TS / 30; dr = (1 - math.exp(-1.5 * t)) / 1.5
            q.location = ((.06 + sp * dr) * math.cos(a), (.06 + sp * dr * .75) * math.sin(a), min(Z1 - .1, OIL + vz * dr - 4.9 * t * t)); q.keyframe_insert("location", frame=f)
        switch(h, "use_inflow", [(0, False), (b0, True), (b0 + life, False)])
else:
    d.vorticity, d.alpha, d.beta, d.burning_rate, d.flame_smoke, d.flame_vorticity, d.flame_max_temp, d.flame_ignition = .5, .25, 1.8, 1.4 if NAME == "pan" else 2.1, .5, .7, 2.1, 1.15
    d.use_collision_border_bottom = True
    s = flow(src, 1.0, velocity_coord=(0, 0, .1), velocity_random=.45, surface_distance=.45, use_texture=True, noise_texture=tx, texture_size=1); switch(s, "texture_offset", [(1, 0.), (N, 5.)])
    if NAME == "lid":
        switch(s, "use_inflow", [(1, True), (LID1 - 4, False)])
        bpy.ops.mesh.primitive_cylinder_add(radius=.175, depth=.03, location=(.5, 0, 1.115)); L = bpy.context.object; e = fluid(L, "EFFECTOR"); e.effector_type, e.surface_distance, e.subframes = "COLLISION", .5, 3
        for f in range(1, N + 1): k = max(0, min(1, (f - LID0) / (LID1 - LID0))); k = k * k * (3 - 2 * k); L.location.x = .5 * (1 - k); L.keyframe_insert("location", frame=f)
t = time.time(); bpy.context.view_layer.objects.active = dom; bpy.ops.fluid.bake_all()
src_dir = tmp / ("noise" if d.use_noise else "data"); fs = sorted(src_dir.glob("*.vdb")); shutil.rmtree(out, ignore_errors=True); out.mkdir()
for i, f in enumerate(fs, 1): shutil.copy2(f, out / f"{i:04d}.vdb")
assert len(fs) == N, (len(fs), N)
import openvdb
for i in (1, N // 2, N):  # every frame must have the same cell size, or the fire jumps in scale
    for g in openvdb.readAllGridMetadata(str(out / f"{i:04d}.vdb")):
        if g.name.split("_")[0] in ("density", "flame"): assert abs(g.transform.voxelSize()[0] - max(W, D, Z1 - Z0) / RES / (2 if d.use_noise else 1)) < 2e-5, (i, g.name, g.transform.voxelSize())
print("SIM", NAME, RES, f"{time.time() - t:.0f}s", len(fs))
shutil.rmtree(tmp)
