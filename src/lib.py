"""Small offline Blender asset-build utilities. Lengths are in metres."""

from pathlib import Path
import math, os, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "sources"
AS = ROOT / "assets"
REV = ROOT / "review"
TAU = math.tau
BG_W = (0.24, 0.31, 0.42)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    return s


def group(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def obj(name, data, c, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    c.objects.link(o)
    o.location = loc
    return o


def mat(name, col, metal=0, rough=0.55, em=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*col, 1)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if em:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = em
    return m


def node(t, typ, **values):
    n = t.nodes.new(typ)
    for k, v in values.items():
        n.inputs[k].default_value = v
    return n


def calc(t, op, a, b=0, c=0):
    n = t.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, x in enumerate((a, b, c)):
        if isinstance(x, bpy.types.NodeSocket):
            t.links.new(x, n.inputs[i])
        else:
            n.inputs[i].default_value = x
    return n.outputs[0]


def ramp(t, s, stops):
    n = t.nodes.new("ShaderNodeValToRGB")
    r = n.color_ramp
    r.interpolation = "EASE"
    r.elements.remove(r.elements[1])
    for i, (p, v) in enumerate(stops):
        e = r.elements[0] if i == 0 else r.elements.new(p)
        e.position = p
        e.color = (*(v if isinstance(v, (tuple, list)) else (v,) * 3), 1)
    t.links.new(s, n.inputs[0])
    return n.outputs[0]


def mix(t, fac, a, b):
    n = t.nodes.new("ShaderNodeMixRGB")
    for i, x in enumerate((fac, a, b)):
        if isinstance(x, bpy.types.NodeSocket):
            t.links.new(x, n.inputs[i])
        elif isinstance(x, (list, tuple)):
            n.inputs[i].default_value = (*x[:3], 1)
        else:
            n.inputs[i].default_value = x
    return n.outputs[0]


def noise(t, coord, scale, detail=3, dist=0.13):
    n = node(t, "ShaderNodeTexNoise", Scale=scale, Detail=detail, Distortion=dist)
    t.links.new(coord, n.inputs["Vector"])
    return n.outputs["Fac"]


def tex(t, slug, key, coord, scale, boxproj=True):
    name = next((SRC / "maps" / slug).glob(key + ".*"))
    im = bpy.data.images.load(str(name), check_existing=True)
    im.colorspace_settings.name = "sRGB" if key == "Diffuse" else "Non-Color"
    n = t.nodes.new("ShaderNodeTexImage")
    n.image = im
    if boxproj:
        n.projection = "BOX"
        n.projection_blend = 0.17
    v = t.nodes.new("ShaderNodeVectorMath")
    v.operation = "SCALE"
    v.inputs["Scale"].default_value = scale
    t.links.new(coord, v.inputs[0])
    t.links.new(v.outputs[0], n.inputs[0])
    return n.outputs[0]


def frost(m, amount=0.52, dirt=0.24):
    if not m or not m.use_nodes or m.get("winter_skin"):
        return
    t = m.node_tree
    s = next((n for n in t.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not s:
        return
    b = s.inputs["Base Color"]
    base = b.links[0].from_socket if b.is_linked else tuple(b.default_value)
    co = t.nodes.new("ShaderNodeTexCoord").outputs["Generated"]
    g = t.nodes.new("ShaderNodeNewGeometry")
    sep = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(g.outputs["Normal"], sep.inputs[0])
    macro = noise(t, co, 8, 5)
    grain = noise(t, co, 94, 3)
    field = calc(t, "ADD", calc(t, "MULTIPLY", sep.outputs["Z"], 0.72), calc(t, "MULTIPLY", macro, 0.72))
    mask = ramp(t, field, [(0.69, 0), (0.93, amount), (0.99, min(1, amount * 1.25))])
    stain = ramp(t, macro, [(0.17, dirt), (0.48, dirt * 0.34), (0.71, 0)])
    enamel = mix(t, stain, base, (0.079, 0.064, 0.048))
    snow = mix(t, grain, (0.34, 0.43, 0.48), (0.78, 0.82, 0.81))
    t.links.new(mix(t, mask, enamel, snow), b)
    r = s.inputs["Roughness"]
    prior = r.links[0].from_socket if r.is_linked else float(r.default_value)
    val = calc(t, "MULTIPLY_ADD", mask, 0.26, prior)
    t.links.new(val, r)
    m["winter_skin"] = True
    return mask.node


def arrays(name, v, f, matl=None):
    v = np.asarray(v, dtype=np.float32)
    f = np.asarray(f, dtype=np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, f.shape[1], dtype=np.int32))
    me.update(calc_edges=True)
    if matl:
        me.materials.append(matl)
    return me


def mesh(name, verts, faces, m):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(m)
    me.update()
    return me


def box(name, c, loc, dims, m, bevel=0):
    key = f"{m.name} / {tuple(round(x, 4) for x in dims)}"
    me = bpy.data.meshes.get(key)
    if me is None:
        coords = [
            (-1, -1, -1),
            (1, -1, -1),
            (1, 1, -1),
            (-1, 1, -1),
            (-1, -1, 1),
            (1, -1, 1),
            (1, 1, 1),
            (-1, 1, 1),
        ]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me = mesh(
            key, [(x * dims[0] / 2, y * dims[1] / 2, z * dims[2] / 2) for x, y, z in coords], faces, m
        )
    o = obj(name, me, c, loc)
    if bevel:
        b = o.modifiers.new("Edge radii", "BEVEL")
        b.width = bevel
        b.segments = 2
        b.harden_normals = True
        o.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return o


def beam(name, c, a, b, w, h, m):
    a, b = Vector(a), Vector(b)
    o = box(name, c, (a + b) * 0.5, (w, h, (b - a).length), m)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return o


def tube(name, c, points, r, m, steps=2):
    d = bpy.data.curves.new(name, "CURVE")
    d.dimensions = "3D"
    d.resolution_u = 1
    d.bevel_depth = r
    d.bevel_resolution = steps
    s = d.splines.new("POLY")
    s.points.add(len(points) - 1)
    for v, pt in zip(s.points, points):
        v.co = (*pt, 1)
    d.materials.append(m)
    return obj(name, d, c)


def text(body, c, loc, size, m, rot=(math.pi / 2, 0, 0), align="CENTER"):
    d = bpy.data.curves.new(body, "FONT")
    d.body = body
    d.align_x = align
    d.size = size
    d.space_character = 1.08
    d.materials.append(m)
    o = obj("Mark / " + body, d, c, loc)
    o.rotation_euler = rot
    return o


def point(c, name, loc, rgb, energy, radius=0.25):
    l = bpy.data.lights.new(name, "POINT")
    l.color = rgb
    l.energy = energy
    l.shadow_soft_size = radius
    return obj(name, l, c, loc)


def area(c, name, loc, aim, rgb, energy, size):
    l = bpy.data.lights.new(name, "AREA")
    l.color = rgb
    l.energy = energy
    l.shape = "DISK"
    l.size = size
    o = obj(name, l, c, loc)
    o.rotation_euler = (Vector(aim) - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def import_gltf(path):
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path), import_pack_images=True)
    bpy.context.view_layer.update()
    return list(set(bpy.data.objects) - old)


def place_data(o, c, xform=None, name=None):
    me = o.data.copy()
    mw = o.matrix_world.copy()
    me.transform((xform @ mw) if xform is not None else mw)
    return obj(name or o.name, me, c)


def purge_import(objects):
    for o in objects:
        bpy.data.objects.remove(o, do_unlink=True)


def cast(name, c, target, loc=(0, 0, 0), scale=(1, 1, 1), rotation=0):
    e = obj(name, None, c, loc)
    e.instance_type = "COLLECTION"
    e.instance_collection = target
    e.empty_display_size = 0.32
    e.scale = scale
    e.rotation_euler.z = rotation
    return e


def look(o, at):
    o.rotation_euler = (Vector(at) - o.location).to_track_quat("-Z", "Y").to_euler()


def cycles(s, samples=48):
    s.render.engine = "CYCLES"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 5
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 2
    s.cycles.volume_bounces = 0
    s.cycles.volume_step_rate = 1.5
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.045
    s.cycles.device = "CPU"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    if os.environ.get("NORTH_PASS_DEVICE", "").upper() != "CPU":
        try:
            prefs.compute_device_type = "OPTIX"
            prefs.refresh_devices()
            if any(d.type == "OPTIX" for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == "OPTIX"
                s.cycles.device = "GPU"
        except (TypeError, RuntimeError):
            pass  # The CPU path needs no graphics driver.
    s.cycles.denoising_use_gpu = s.cycles.device == "GPU"


def review_stage(s, coll, target, radius, view=(1.1, -1.5, 0.72)):
    # Only the model collection will be linked into the shot. Cameras and the plinth stay here.
    stage = group("LOOKDEV | not linked into shot")
    v = Vector(target)
    r = radius
    cam = obj(
        "Asset inspection camera",
        bpy.data.cameras.new("Study lens"),
        stage,
        v + Vector(view).normalized() * r * 2.92,
    )
    cam.data.lens = 47
    cam.data.clip_end = max(1000, r * 12)
    look(cam, v)
    s.camera = cam
    area(
        stage,
        "Large soft key",
        v + Vector((-1.4, -1.2, 2)) * r,
        v,
        (1, 0.85, 0.71),
        r * r * 140,
        r * 1.4,
    )
    area(stage, "Rim strip", v + Vector((0.7, 1.7, 1.1)) * r, v, (0.60, 0.77, 1), r * r * 170, r)
    area(
        stage, "Camera bounce", v + Vector((1.15, -1, 0.65)) * r, v, (0.68, 0.79, 1), r * r * 58, r * 1.8
    )
    world = bpy.data.worlds.new("Neutral lookdev")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.19, 0.23, 0.29, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    s.world = world
    if coll.name.endswith(("ThermalPlant", "ProcessYard", "TowerCrane")):
        bpy.context.view_layer.update()
        basis = cam.rotation_euler.to_quaternion().inverted()
        points = [
            basis @ (o.matrix_world @ Vector(p) - v)
            for o in coll.all_objects
            if o.type == "MESH"
            for p in o.bound_box
        ]
        tx = 36 / (2 * cam.data.lens)
        ty = tx * 800 / 1280
        dist = max(max(abs(q.x) / (0.89 * tx), abs(q.y) / (0.86 * ty)) + q.z for q in points)
        cam.location = v + Vector(view).normalized() * dist
    if radius < 140:
        box(
            "Lookdev cyclorama",
            stage,
            (v.x, v.y, -0.20),
            (r * 90, r * 90, 0.35),
            mat("Review | slate", (0.065, 0.084, 0.104), 0.12, 0.44),
        )
    s.render.resolution_x = 1280
    s.render.resolution_y = 800
    s.render.resolution_percentage = 100
    for a in bpy.context.screen.areas:
        if a.type == "VIEW_3D":
            a.spaces.active.region_3d.view_perspective = "CAMERA"
            a.spaces.active.overlay.show_overlays = False
            a.spaces.active.clip_end = 10000
    return stage


def save(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    for block in [*bpy.data.images, *bpy.data.volumes, *bpy.data.libraries]:
        fp = block.filepath
        if block.library or not fp or fp.startswith("//") or getattr(block, "packed_file", None):
            continue
        if os.path.isabs(fp):
            block.filepath = bpy.path.relpath(fp, start=str(path.parent))
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, relative_remap=False)


def snapshot(s, path):
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 94
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
