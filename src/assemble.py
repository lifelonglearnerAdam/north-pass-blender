from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import *
import shot_ground

s = reset()
s.name = "NORTH PASS / Aggregate Shift"
s.frame_start = 1
s.frame_end = 120
s.render.fps = 24
rig = group("01 | Camera and exposure")
site = group("02 | Linked art department")
st = group("03 | Ice shelf and roadway")
dress = group("04 | Lines, lamps and railings")
fx = group("05 | Atmospherics and snow")
lights = group("06 | Lighting")
assets = {}
for name in (
    "Hauler",
    "ServiceHall",
    "TowerCrane",
    "ThermalPlant",
    "Range",
    "Barrier",
    "ProcessYard",
    "TransferBridge",
):
    with bpy.data.libraries.load(str(AS / (name + ".blend")), link=True) as (src, dst):
        dst.collections = ["ASSET | " + name]
    assets[name] = dst.collections[0]
truck = cast("SK17 / hero carriage", site, assets["Hauler"], (-0.22, 1.8, 0.024))
for f, y in [(1, 1.8), (121, -9.6)]:
    truck.location.y = y
    truck.keyframe_insert(data_path="location", frame=f)
cast(
    "Foundry | active repair bay", site, assets["ServiceHall"], (-19, 12, 0.11), rotation=math.radians(8)
)
cast("West service annexe", site, assets["ServiceHall"], (-39, 37, 0.14), (0.76, 0.78, 0.8), -0.42)
cast(
    "Lattice crane | assembly yard",
    site,
    assets["TowerCrane"],
    (20, 49, 0.1),
    (0.76, 0.76, 0.76),
    math.radians(79),
)
cast("Aggregate heat exchanger", site, assets["ThermalPlant"], (-16, 186, 0.3), (1.23, 1.23, 0.90), 0.24)
cast(
    "Distillation and sorting line",
    site,
    assets["ProcessYard"],
    (32, 79, -0.59),
    (0.83, 0.83, 0.83),
    -0.34,
)
cast("Measured alpine horizon", site, assets["Range"])
cast("Grade-separated ore conveyor", site, assets["TransferBridge"], (-0.6, 40, 0.05), rotation=0.20)
shot_ground.build(st)
# Heavy utility services and road protection. Camera passes outside the right line of the road.
coal = mat("Fixture | carbon steel", (0.045, 0.061, 0.068), 0.68, 0.42)
iron = mat("Weathered zinc", (0.23, 0.28, 0.29), 0.7, 0.42)
ochre = mat("Safety collar", (0.75, 0.30, 0.055), 0.36, 0.48)
pipe = mat("Seamed supply pipe", (0.16, 0.21, 0.22), 0.72, 0.45)
frost(pipe, 0.69, 0.35)
frost(ochre, 0.55, 0.25)
frost(iron, 0.56, 0.24)
warm = mat("Sodium practical", (1, 0.34, 0.083), 0.04, 0.19, 6.0)
paint = mat("Pale stencilling", (0.63, 0.67, 0.64), 0.06, 0.46)
lens = mat("Work light | arc", (1, 0.77, 0.50), 0, 0.25, 7)
rng = random.Random(712)
for k, y in enumerate(range(-27, 78, 4)):
    if k % 8 not in (3, 4):
        for side in (-1, 1):
            # Use staggered sections, not an unbroken fence through the loading bay.
            if side < 0 and -4 < y < 16:
                continue
            x = side * (6.55 + rng.uniform(-0.14, 0.14))
            cast(
                "Cast concrete / " + str(k),
                dress,
                assets["Barrier"],
                (x, y, 0.02),
                (1.75, 1.15, 1.03),
                math.pi / 2 + rng.uniform(-0.07, 0.07),
            )
            if k % 3 == 0:
                box(
                    "Inlaid amber reflector",
                    dress,
                    (x - side * 0.27, y, 0.80),
                    (0.035, 0.17, 0.085),
                    warm,
                    0.013,
                )
# PH floodlight head reused on mast cross arms (not the sheet of catalogue variants).
raw = import_gltf(SRC / "geometry/flood_lights/flood_lights.gltf")
heads = [o for o in raw if o.type == "MESH" and o.name.startswith("flood_lights_floor_single_a_light")]
head = None
if heads:
    o = heads[0]
    head = o.data.copy()
    v = np.array([list(o.matrix_world @ Vector(k)) for k in o.bound_box])
    cen = Vector((v.min(0) + v.max(0)) / 2)
    head.transform(Matrix.Translation(-cen) @ o.matrix_world)
purge_import(raw)
for side, ys in [(-1, (-18, 2, 28, 58, 88)), (1, (-26, 18, 52, 82))]:
    for j, y in enumerate(ys):
        x = side * (8.3 if side < 0 else 10.6)
        height = 6.35 if side < 0 else 8.40
        tube(
            "Mast | galvanised",
            dress,
            [
                (x, y, 0),
                (x, y, height - 0.45),
                (x - side * 0.36, y, height),
                (x - side * 1.42, y, height),
            ],
            0.089,
            iron,
        )
        for z in (0.31, 0.49):
            box("Safety band", dress, (x, y, z), (0.20, 0.21, 0.125), ochre, 0.025)
        if head:
            lam = obj("PH floodlight fixture", head, dress, (x - side * 1.32, y, height))
            lam.scale = (1.8, 1.8, 1.8)
            lam.rotation_euler = (math.radians(-48), 0, -side * 0.68)
        box("Underlight", dress, (x - side * 1.32, y, height - 0.15), (0.50, 0.22, 0.075), lens, 0.027)
        area(
            lights,
            "Service pool",
            (x - side * 1.32, y, height - 0.22),
            (x - side * 3.4, y - 0.2, 0),
            (1, 0.52, 0.20),
            560,
            1,
        )
# Two utility trunks on trestles, with flanges, insulation bands and expansion loops.
for y in np.arange(10, 148, 5.5):
    for x in (10.6, 13.1):
        box("Pipe bridge footing", dress, (x, y, 0.30), (0.83, 0.85, 0.7), iron, 0.047)
        beam("Pipe trestle", dress, (x, y, 0.48), (x, y, 2.68), 0.16, 0.22, coal)
    beam("Channel bearer", dress, (10.28, y, 2.63), (13.42, y, 2.63), 0.26, 0.18, iron)
for idx, x in enumerate((11.08, 12.22)):
    pts = [(x, 9, 2.99)]
    for y in (37, 65, 93, 121):
        pts.extend(
            [
                (x, y, 2.99),
                (x, y + 1, 3.28),
                (x + 0.77, y + 1.7, 3.54),
                (x + 0.77, y + 3.3, 3.54),
                (x, y + 4.1, 3.2),
                (x, y + 4.8, 2.99),
            ]
        )
    pts.append((x, 151, 2.99))
    tube("Insulated trunk " + str(idx), dress, pts, 0.32, pipe, 4)
    for y in np.arange(12, 148, 3.6):
        tube(
            "Seam band",
            dress,
            [
                (x + 0.327 * math.cos(a), float(y), 2.99 + 0.327 * math.sin(a))
                for a in np.linspace(0, TAU, 22)
            ],
            0.024,
            iron,
            1,
        )
# Power-line catenaries; silhouettes cross in front of the distant process plant.
for x0, side in [(-31, -1), (30, 1)]:
    yy = [-8, 22, 58, 97, 139]
    for y in yy:
        beam("Utility pole", dress, (x0, y, 0), (x0, y, 10.7), 0.27, 0.26, coal)
        box("Crossarm", dress, (x0, y, 10.39), (3.9, 0.21, 0.17), iron)
    for y0, y1 in zip(yy, yy[1:]):
        for off in (-1.6, -0.33, 1.24):
            tube(
                "Iced conductor",
                dress,
                [
                    (x0 + off, y0 + (y1 - y0) * q, 10.51 - 1.23 * 4 * q * (1 - q))
                    for q in np.linspace(0, 1, 17)
                ],
                0.025,
                coal,
                1,
            )
# Density volumes: 48 distinct VDB grids, played cyclically with offsets. No opaque beam mesh.
steam = bpy.data.materials.new("Steam | single scattering")
steam.use_nodes = True
t = steam.node_tree
t.nodes.clear()
out = t.nodes.new("ShaderNodeOutputMaterial")
v = t.nodes.new("ShaderNodeVolumePrincipled")
v.inputs["Density"].default_value = 0.46
v.inputs["Color"].default_value = (0.68, 0.75, 0.84, 1)
v.inputs["Anisotropy"].default_value = 0.27
t.links.new(v.outputs["Volume"], out.inputs["Volume"])


def plume(name, loc, scale, angle, phase):
    data = bpy.data.volumes.new(name)
    data.filepath = str(SRC / "vdb/crosswind-0001.vdb")
    data.is_sequence = True
    data.frame_duration = 48
    data.sequence_mode = "REPEAT"
    data.frame_offset = phase
    data.materials.append(steam)
    data.render.step_size = 0.60
    o = obj(name, data, fx, loc)
    o.scale = scale
    o.rotation_euler.z = angle
    return o


for name, loc, sz, angle, phase in [
    ("Roof stack bleed", (-24, 17, 10.4), (0.90, 1.28, 0.78), 0.34, 4),
    ("Yard heat exchanger", (22, 73, 7.1), (1.8, 1.45, 0.99), 0.32, 23),
    ("Stack exhaust", (-16, 186, 64.3), (2.5, 2.7, 3.4), 0.30, 9),
    ("Cold ground mist", (-9, 34, 0.10), (1.7, 2.3, 0.26), 0.12, 32),
    ("Eastern vent", (38, 82, 6.2), (1.6, 1.5, 0.94), 0.30, 17),
]:
    plume(name, loc, sz, angle, phase)
plume("Fine mist at road level", (-8, -15.1, -0.48), (1.5, 1.8, 0.30), 0.18, 8)
spray = plume("Tyre-thrown spindrift", (0, 0, 0), (0.64, 0.77, 0.19), 0, 0)
spray.parent = truck
spray.location = (0.9, 4.05, 0.12)
spray.rotation_euler.z = 1.04
flake = mat("Spindrift | ice grains", (0.64, 0.72, 0.79), 0.04, 0.58, 0.10)
for j in range(4):
    vv = []
    ff = []
    for k in range(790):
        x = rng.uniform(-39, 39)
        y = rng.uniform(-43, 68)
        z = rng.uniform(-2, 30)
        r = rng.uniform(0.003, 0.021)
        length = r * rng.uniform(2.3, 4.0)
        i = len(vv)
        vv.extend(
            [
                (x - r, y, z),
                (x + 0.48 * length, y, z - 0.72 * length),
                (x + r, y, z),
                (x - 0.48 * length, y, z + 0.72 * length),
            ]
        )
        ff.append((i, i + 1, i + 2, i + 3))
    o = obj("Windborne ice / band " + str(j), arrays("Near snow", vv, ff, flake), fx)
    o.keyframe_insert(data_path="location", frame=1)
    o.location = (8.8 + j * 1.7, 1.2 + j * 0.4, -5.25 - 0.48 * j)
    o.keyframe_insert(data_path="location", frame=121)
# Environment map supplies a physically consistent sky and reflections. One low sun and motivated practicals.
w = bpy.data.worlds.new("Snow field / late shift")
w.use_nodes = True
t = w.node_tree
co = t.nodes.new("ShaderNodeTexCoord")
mp = t.nodes.new("ShaderNodeMapping")
mp.inputs["Rotation"].default_value[2] = math.radians(195)
t.links.new(co.outputs["Generated"], mp.inputs["Vector"])
hdr = t.nodes.new("ShaderNodeTexEnvironment")
hdr.image = bpy.data.images.load(
    str(SRC / "maps/industrial_sunset_02_puresky/industrial_sunset_02_puresky.hdr"), check_existing=True
)
t.links.new(mp.outputs[0], hdr.inputs[0])
col = t.nodes.new("ShaderNodeMixRGB")
col.blend_type = "MULTIPLY"
col.inputs[0].default_value = 1
col.inputs[2].default_value = (0.60, 0.75, 1, 1)
t.links.new(hdr.outputs[0], col.inputs[1])
bg = t.nodes["Background"]
t.links.new(col.outputs[0], bg.inputs[0])
bg.inputs["Strength"].default_value = 0.42
s.world = w
sun = bpy.data.lights.new("Low winter sun", "SUN")
sun.energy = 1.45
sun.angle = math.radians(7)
sun.color = (1, 0.78, 0.59)
o = obj("Raking light", sun, lights, (15, 30, 32))
o.rotation_euler = Vector((-0.81, -0.41, -0.38)).to_track_quat("-Z", "Y").to_euler()
# Lamps motivated by the bay and the camera-side yard mast rather than full-scene ambient washes.
area(lights, "Repair bay kick", (-10, -0.4, 5), (-1, -2, 1), (1, 0.45, 0.20), 1250, 4.1)
area(lights, "Cool mast bounce", (8.4, -7.5, 8.0), (0, -1, 2), (0.61, 0.80, 1), 1300, 5.0)
cam = obj("A camera / tracking crane", bpy.data.cameras.new("Spherical 35 mm"), rig)
aim = obj("Sightline", None, rig)
focus = obj("Focus pull", None, rig)
con = cam.constraints.new("TRACK_TO")
con.target = aim
con.track_axis = "TRACK_NEGATIVE_Z"
con.up_axis = "UP_Y"
s.camera = cam
cam.data.clip_end = 6500
cam.data.dof.use_dof = True
cam.data.dof.focus_object = focus
cam.data.dof.aperture_blades = 7
for f, loc, tar, fp, lensv, stop in [
    (1, (6.8, -14.5, 2.00), (-0.84, -0.5, 2.54), (-0.2, -2.3, 1.65), 38, 3.1),
    (49, (8.5, -25.4, 3.85), (-1.14, 1.4, 3.51), (-0.2, -6.1, 2.20), 35, 4.0),
    (120, (16.5, -58.5, 10.0), (2.8, 32, 11.95), (0.0, 19.0, 8.2), 31, 5.6),
]:
    cam.location = loc
    aim.location = tar
    focus.location = fp
    for ob in (cam, aim, focus):
        ob.keyframe_insert(data_path="location", frame=f)
    cam.data.lens = lensv
    cam.data.keyframe_insert(data_path="lens", frame=f)
    cam.data.dof.aperture_fstop = stop
    cam.data.keyframe_insert(data_path="dof.aperture_fstop", frame=f)
for f, label in (
    (1, "01 / Tyre chains and dipped beam"),
    (49, "02 / Leaving the bay"),
    (120, "03 / North Pass works"),
):
    s.timeline_markers.new(label, frame=f)
cycles(s, 96)
s.render.resolution_x = 1920
s.render.resolution_y = 804
s.render.resolution_percentage = 100
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 0.40
s.render.use_persistent_data = True
s.view_settings.exposure = -0.10
w.mist_settings.start = 17
w.mist_settings.depth = 550
w.mist_settings.falloff = "LINEAR"
s.view_layers[0].use_pass_mist = True
s.use_nodes = True
t = s.node_tree
rl = t.nodes.get("Render Layers")
wt = t.nodes.new("CompositorNodeMath")
wt.operation = "MULTIPLY"
wt.inputs[1].default_value = 0.40
t.links.new(rl.outputs["Mist"], wt.inputs[0])
at = t.nodes.new("CompositorNodeMixRGB")
t.links.new(wt.outputs[0], at.inputs[0])
at.inputs[2].default_value = (0.20, 0.29, 0.40, 1)
t.links.new(rl.outputs["Image"], at.inputs[1])
gl = t.nodes.new("CompositorNodeGlare")
gl.glare_type = "FOG_GLOW"
gl.inputs["Threshold"].default_value = 2.0
gl.inputs["Strength"].default_value = 0.23
t.links.new(at.outputs[0], gl.inputs[0])
t.links.new(gl.outputs["Image"], t.nodes["Composite"].inputs[0])
s.render.image_settings.file_format = "FFMPEG"
s.render.ffmpeg.format = "MPEG4"
s.render.ffmpeg.codec = "H264"
s.render.ffmpeg.constant_rate_factor = "HIGH"
s.render.filepath = "//../renders/NorthPass-master.mp4"
s.frame_set(1)
for a in bpy.context.screen.areas:
    if a.type == "VIEW_3D":
        a.spaces.active.region_3d.view_perspective = "CAMERA"
        a.spaces.active.shading.color_type = "MATERIAL"
        a.spaces.active.shading.show_shadows = True
        a.spaces.active.overlay.show_overlays = False
        a.spaces.active.clip_end = 6500
save(ROOT / "shot/NorthPass.blend")
print("SHOT_READY", [(b.name, b.filepath) for b in bpy.data.libraries], flush=True)
