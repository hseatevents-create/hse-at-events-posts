"""Helpers for the realistic Reels (v01 onwards): Blender scenes rendered with EEVEE to numbered JPEGs, which ../anim/film.js shows full screen.

Usage: blender -b --factory-startup -P _tools/film/<scene>.py -- [--still 30,75,200]
Frames go to $TMPDIR/film/<scene>/00001.jpg ... (30 fps); already rendered frames are kept, so a stopped render continues.
"""
import math, os, random, sys, tempfile
from pathlib import Path
import bmesh, bpy
from mathutils import Matrix, Quaternion, Vector

S = None
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HDRI = Path(bpy.utils.resource_path("LOCAL")) / "datafiles/studiolights/world"


def setup(hdri="interior", strength=.6, rot=0, bg=None, exposure=0, look="AgX - Medium High Contrast", samples=40, gravity=9.81):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.engine = "BLENDER_EEVEE"
    e = S.eevee
    e.taa_render_samples, e.use_raytracing, e.use_shadow_jitter_viewport = samples, True, True
    e.volumetric_tile_size, e.volumetric_samples = "4", 64
    r = S.render
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, 80, 30  # 864 x 1536, scaled up by film.js
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 95
    r.use_motion_blur, r.motion_blur_shutter, r.film_transparent = True, .45, False
    S.view_settings.view_transform, S.view_settings.exposure = "AgX", exposure
    try: S.view_settings.look = look
    except TypeError: pass
    S.gravity = (0, 0, -gravity)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links; n.clear()
    out, b = n.new("ShaderNodeOutputWorld"), n.new("ShaderNodeBackground")
    b.inputs[1].default_value = strength
    if hdri:
        t, m, c = n.new("ShaderNodeTexEnvironment"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexCoord")
        t.image = bpy.data.images.load(str(HDRI / f"{hdri}.exr")); m.inputs["Rotation"].default_value[2] = rot
        l.new(c.outputs["Generated"], m.inputs[0]); l.new(m.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs[0])
    else: b.inputs[0].default_value = (*(bg or (0, 0, 0)), 1)
    if hdri and bg:  # light from the photo, plain colour behind
        p, mx, b2 = n.new("ShaderNodeLightPath"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeBackground")
        b2.inputs[0].default_value = (*bg, 1)
        l.new(p.outputs["Is Camera Ray"], mx.inputs[0]); l.new(b.outputs[0], mx.inputs[1]); l.new(b2.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
    else: l.new(b.outputs[0], out.inputs[0])
    return S


def mat(name, col, rough=.5, metal=0, noise=0, scale=8, bump=0, col2=None, stretch=(1, 1, 1), emit=0, alpha=1, coat=0, trans=0, ior=1.45, detail=8):
    """Principled material; noise mixes col -> col2 (and roughness), bump adds surface relief."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; p = n["Principled BSDF"]
    I = p.inputs
    I["Base Color"].default_value, I["Roughness"].default_value, I["Metallic"].default_value = (*col, 1), rough, metal
    I["Coat Weight"].default_value, I["Transmission Weight"].default_value, I["IOR"].default_value, I["Alpha"].default_value = coat, trans, ior, alpha
    if emit: I["Emission Color"].default_value, I["Emission Strength"].default_value = (*col, 1), emit
    if trans: m.use_raytrace_refraction = True
    if col2 or bump:
        c, mp, t = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise")
        mp.inputs["Scale"].default_value = stretch; t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, detail
        l.new(c.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], t.inputs["Vector"])
        if col2:
            r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .38, .64
            r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*col, 1), (*col2, 1)
            l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], I["Base Color"])
        if noise:
            q = n.new("ShaderNodeMapRange"); q.inputs[3].default_value, q.inputs[4].default_value = max(0, rough - noise), min(1, rough + noise)
            l.new(t.outputs[0], q.inputs[0]); l.new(q.outputs[0], I["Roughness"])
        if bump:
            b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = min(1, bump); b.inputs["Distance"].default_value = .02 * max(1, bump)
            l.new(t.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], I["Normal"])
    return m


def obj(name, me, m=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True, bevel=0, sub=0):
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.location, o.rotation_euler = loc, rot
    if m: me.materials.append(m)
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(35))
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.harden_normals = bevel, 3, True
    if sub: o.modifiers.new("s", "SUBSURF").render_levels = sub
    return o


def box(name, size, m=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0, base=False):
    """base=True puts the origin at the middle of the bottom face."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if base: bmesh.ops.translate(bm, vec=(0, 0, size[2] / 2), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return obj(name, me, m, loc, rot, bevel=bevel)


def lathe(name, prof, m=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=64):
    """Solid of revolution around Z through [(radius, z), ...]."""
    v, f = [], []
    for r, z in prof: v += [(max(r, 1e-5) * math.cos(2 * math.pi * i / seg), max(r, 1e-5) * math.sin(2 * math.pi * i / seg), z) for i in range(seg)]
    for j in range(len(prof) - 1): f += [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for i in range(seg)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.validate()
    return obj(name, me, m, loc, rot)


def tube(name, pts, r, m=None, cyclic=False):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", r, 6
    s = c.splines.new("NURBS"); s.points.add(len(pts) - 1); s.use_endpoint_u, s.use_cyclic_u, s.order_u = True, cyclic, 3
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new(name, c); S.collection.objects.link(o)
    if m: c.materials.append(m)
    return o


def label(body, size, m, loc, rot, parent=None, font="/System/Library/Fonts/Supplemental/Arial Black.ttf", extrude=0):
    c = bpy.data.curves.new(body, "FONT"); c.body, c.size, c.align_x, c.align_y, c.extrude = body, size, "CENTER", "CENTER", extrude
    c.font = bpy.data.fonts.load(font, check_existing=True); c.materials.append(m)
    o = bpy.data.objects.new(body, c); S.collection.objects.link(o); o.location, o.rotation_euler = loc, rot
    if parent: o.parent = parent
    return o


def light(kind, loc, energy, size=1, col=(1, 1, 1), target=(0, 0, 0), spot=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy, d.color = energy, col
    if kind == "AREA": d.size = size
    elif kind == "SUN": d.angle = size
    else: d.shadow_soft_size = size
    if kind == "SPOT": d.spot_size, d.spot_blend = spot, .6
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc; aim(o, target)
    return o


def aim(o, target): o.rotation_euler = (Vector(target) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()


def camera(lens=35, fstop=None):
    c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); S.collection.objects.link(o); S.camera = o
    c.lens, c.sensor_fit, c.sensor_height, c.clip_start, c.clip_end = lens, "VERTICAL", 36, .005, 500
    if fstop: c.dof.use_dof, c.dof.aperture_fstop = True, fstop
    return o


def cam_key(cam, f, loc, target, focus=None, lens=None):
    cam.location = loc; q = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y"); cam.rotation_mode = "QUATERNION"
    if cam.rotation_quaternion.dot(q) < 0: q.negate()
    cam.rotation_quaternion = q; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    if focus is not None: cam.data.dof.focus_distance = focus; cam.data.dof.keyframe_insert("focus_distance", frame=f)
    if lens: cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)


def key(o, f, path="location", val=None):
    if val is not None: setattr(o, path, val)
    o.keyframe_insert(path, frame=f)


def hide(o, f0=None, f1=None):
    """Show o only for f0 <= frame < f1."""
    if f0 is not None and f0 < 1: f0 = None
    for f, h in ((0, f0 is not None), (f0, False), (f1, True)):
        if f is not None: o.hide_render = h; o.keyframe_insert("hide_render", frame=f)


def rigid(o, kind="ACTIVE", mass=1, shape="CONVEX_HULL", friction=.6, bounce=.1, margin=0, damp=.04):
    if not S.rigidbody_world:
        bpy.ops.rigidbody.world_add(); S.rigidbody_world.collection = bpy.data.collections.new("rb")
    S.rigidbody_world.collection.objects.link(o)
    b = o.rigid_body; b.type, b.collision_shape, b.friction, b.restitution = kind, shape, friction, bounce
    b.use_margin, b.collision_margin, b.linear_damping, b.angular_damping = True, margin, damp, damp * 2
    if kind == "ACTIVE": b.mass = mass
    return b


def simulate(objs, frames, substeps=60, iters=60, each=None):
    """Run the physics at 30 fps scene time and return {object: [(location, quaternion), ...]}, frame 0 = start."""
    w = S.rigidbody_world; w.substeps_per_frame, w.solver_iterations = substeps, iters; w.point_cache.frame_start, w.point_cache.frame_end = 1, frames + 2
    S.frame_start, S.frame_end = 1, frames + 2
    out = {o: [] for o in objs}
    for f in range(1, frames + 2):
        if each: each(f)
        S.frame_set(f)
        for o in objs:
            m = o.matrix_world; out[o].append((m.to_translation(), m.to_quaternion()))
    return out


def freeze(objs):
    for o in objs: S.rigidbody_world.collection.objects.unlink(o)
    for o in list(objs): o.animation_data_clear()


def play(track, timemap, f0, f1):
    """Keyframe the recorded motion: render frame f shows physics frame timemap(f) (fractions allowed), so slow motion is exact."""
    for o, tr in track.items():
        o.rotation_mode = "QUATERNION"; last = None; idle = False
        for f in range(f0, f1 + 1):
            x = max(0, min(len(tr) - 1, timemap(f))); i = min(int(x), len(tr) - 2); k = x - i
            loc, q = tr[i][0].lerp(tr[i + 1][0], k), tr[i][1].slerp(tr[i + 1][1], k)
            same = last and (loc - last[0]).length < 1e-6 and abs(q.dot(last[1])) > 1 - 1e-9
            if same and f != f1: idle = True; continue
            if idle and not same: o.location, o.rotation_quaternion = last; o.keyframe_insert("location", frame=f - 1); o.keyframe_insert("rotation_quaternion", frame=f - 1)
            idle = False
            if last and q.dot(last[1]) < 0: q.negate()
            o.location, o.rotation_quaternion = loc, q; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f); last = (loc.copy(), q.copy())


def shatter(o, cuts, rnd):
    """Cut a convex object into pieces with random planes; returns the pieces, origins at their centres."""
    bms = [bmesh.new()]; bms[0].from_mesh(o.data); bms[0].transform(o.matrix_basis)
    for _ in range(cuts):
        new = []
        for bm in bms:
            c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts); no = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            for sign in (1, -1):
                b = bm.copy(); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=c, plane_no=no * sign, clear_outer=True)
                e = [x for x in b.edges if x.is_boundary]
                if e: bmesh.ops.holes_fill(b, edges=e)
                new.append(b)
            bm.free()
        bms = [b for b in new if len(b.verts) > 3]
    out = []
    for k, bm in enumerate(bms):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); vs = [v.co for v in bm.verts]; c = sum(vs, Vector()) / len(vs); bmesh.ops.translate(bm, vec=-c, verts=bm.verts)
        me = bpy.data.meshes.new(f"{o.name}_{k}"); bm.to_mesh(me); bm.free()
        for m in o.data.materials: me.materials.append(m)
        n = bpy.data.objects.new(me.name, me); S.collection.objects.link(n); n.location = c; out.append(n)
    bpy.data.objects.remove(o)
    return out


def puff_mat(name, col, emit=.0, dens=1.0):
    """Soft round smoke sprite: alpha = radial falloff x noise x the object's own alpha."""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.surface_render_method = "BLENDED"; m.use_transparent_shadow = True
    n, l = m.node_tree.nodes, m.node_tree.links; p = n["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = 1; p.inputs["Specular IOR Level"].default_value = 0
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (*col, 1), emit
    c, le, r, t, oi = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeVectorMath"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeObjectInfo")
    le.operation = "LENGTH"; r.interpolation_type = "SMOOTHERSTEP"; r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = 0, 1, dens, 0
    t.noise_dimensions = "4D"; t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = 1.6, 6
    l.new(c.outputs["Object"], le.inputs[0]); l.new(le.outputs["Value"], r.inputs[0]); l.new(c.outputs["Object"], t.inputs["Vector"]); l.new(oi.outputs["Random"], t.inputs["W"])
    g = n.new("ShaderNodeMapRange"); g.inputs[1].default_value, g.inputs[2].default_value = .36, .66; l.new(t.outputs[0], g.inputs[0])
    a, b = n.new("ShaderNodeMath"), n.new("ShaderNodeMath"); a.operation = b.operation = "MULTIPLY"
    l.new(r.outputs[0], a.inputs[0]); l.new(g.outputs[0], a.inputs[1]); l.new(a.outputs[0], b.inputs[0]); l.new(oi.outputs["Alpha"], b.inputs[1]); l.new(b.outputs[0], p.inputs["Alpha"])
    return m


def puff(m, cam, born, life, pos, r0, r1, alpha=.6, step=3, spin=0):
    """One sprite facing cam: pos(age in frames) -> location, radius r0 -> r1, fading out over life."""
    me = bpy.data.meshes.new("puff"); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m)
    o = bpy.data.objects.new("puff", me); S.collection.objects.link(o); o.visible_shadow = False
    c = o.constraints.new("COPY_ROTATION"); c.target = cam; hide(o, born, born + life)
    for a in list(range(0, life, step)) + [life]:
        k = a / life; o.location = pos(a); r = r0 + (r1 - r0) * (1 - (1 - k) ** 2); o.scale = (r, r, r); o.color = (1, 1, 1, alpha * min(1, a / 3 + .3) * (1 - k) ** 1.3)
        for q in ("location", "scale", "color"): o.keyframe_insert(q, frame=born + a)
    return o


def pieces(pts):
    """Monotone piecewise-linear map through [(x, y), ...]."""
    def f(x):
        if x <= pts[0][0]: return pts[0][1]
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if x <= b: return u + (v - u) * (x - a) / (b - a)
        return pts[-1][1]
    return f


def ease(a, b, x): x = max(0, min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x)


def project(cam, pts):
    """Screen position of world points in 1080 x 1920 pixels at the current frame."""
    from bpy_extras.object_utils import world_to_camera_view as w
    return [[round(q.x * 1080, 1), round((1 - q.y) * 1920, 1)] for q in (w(S, cam, Vector(p)) for p in pts)]


def render(name, total, cuts=()):  # cuts: first frame of each new shot
    out = Path(tempfile.gettempdir()) / "film" / name; out.mkdir(parents=True, exist_ok=True)
    still = [int(x) for x in ARGS[ARGS.index("--still") + 1].split(",")] if "--still" in ARGS else None
    S.frame_start, S.frame_end = 1, total
    for f in still or range(1, total + 1):
        p = out / (f"s{f:05d}.jpg" if still else f"{f:05d}.jpg")
        if p.exists() and not still: continue
        S.frame_set(f); S.render.filepath = str(p.with_suffix(".tmp.jpg")); bpy.ops.render.render(write_still=True); os.replace(p.with_suffix(".tmp.jpg"), p)
    for c in () if still else cuts:  # motion blur smears both frames at a camera jump: use their clean neighbours
        for bad, good in ((c - 1, c - 2), (c, c + 1)): (out / f"{bad:05d}.jpg").write_bytes((out / f"{good:05d}.jpg").read_bytes())
    print("DONE", name, len(still or range(total)))
