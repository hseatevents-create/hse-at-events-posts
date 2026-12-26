"""Liquid simulation for oilfire.py: one cup of water leaving the tipped cup. Writes $TMPDIR/film/oilfire_sim/water/0001.npz ... (frame 1 = the cup starts to tip)."""
import math, os, shutil, sys, tempfile, time
from pathlib import Path
import bpy
import numpy as np

N, TS, X, Z0, Z1 = 64, .3, .0, 1.05, 1.66
RES = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 150
out = Path(tempfile.gettempdir()) / "film/oilfire_sim/water"; tmp = out.with_name("water_tmp"); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps, S.frame_end = 30, N
bpy.ops.mesh.primitive_cube_add(size=1, location=(X, 0, (Z0 + Z1) / 2)); dom = bpy.context.object; dom.scale = (.2, .36, Z1 - Z0); bpy.ops.object.transform_apply(scale=True, location=True)
m = dom.modifiers.new("f", "FLUID"); m.fluid_type = "DOMAIN"; d = m.domain_settings; d.domain_type = "LIQUID"; d.resolution_max, d.time_scale, d.use_mesh, d.mesh_scale, d.mesh_particle_radius = RES, TS, True, 2, 1.6
d.cache_directory, d.cache_type, d.cache_frame_start, d.cache_frame_end = str(tmp), "ALL", 1, N
for b in ("bottom", "left", "right", "front", "back", "top"): setattr(d, f"use_collision_border_{b}", False)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12); q = bpy.context.object; q.scale = (.021, .009, .009)
g = q.modifiers.new("f", "FLUID"); g.fluid_type = "FLOW"; s = g.flow_settings; s.flow_type, s.flow_behavior, s.use_initial_velocity, s.subframes = "LIQUID", "INFLOW", True, 4
def ease(a, b, x): x = max(0, min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x)
for f in range(1, N + 1):  # the source follows the lip of the cup in oilfire.py (centre 0, .035, 1.56; tips 118 degrees over 26 frames)
    a = math.radians(118) * ease(1, 27, f); y, z = -.034, .036; q.location = (0, .035 + y * math.cos(a) - z * math.sin(a), 1.56 + y * math.sin(a) + z * math.cos(a)); q.keyframe_insert("location", frame=f)
for f, v in ((1, False), (12, True), (32, False)): s.use_inflow = v; s.keyframe_insert("use_inflow", frame=f)
for f, v in ((12, (0, -.1, -.05)), (22, (0, -.24, -.25)), (32, (0, -.05, -.4))): s.velocity_coord = v; s.keyframe_insert("velocity_coord", frame=f)
t = time.time(); bpy.context.view_layer.objects.active = dom; bpy.ops.fluid.bake_all()
shutil.rmtree(out, ignore_errors=True); out.mkdir(); n = 0
for f in range(1, N + 1):
    S.frame_set(f); e = dom.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); tr = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", tr)
    empty = len(me.vertices) <= 8  # before any water exists Blender returns the domain box
    np.savez_compressed(out / f"{f:04d}.npz", v=v.reshape(-1, 3)[: 0 if empty else None], t=tr.reshape(-1, 3)[: 0 if empty else None]); n = max(n, 0 if empty else len(me.vertices)); e.to_mesh_clear()
assert n, "no water"
print("SIM water", RES, f"{time.time() - t:.0f}s", "max verts", n); shutil.rmtree(tmp)
