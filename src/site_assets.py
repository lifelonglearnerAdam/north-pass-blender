from lib import *
import json, gzip, base64


def crane(c):
    src = import_gltf(SRC / "geometry/works_crane.glb")
    rig = group("01 | Mast, boom, trolley and hook", c)
    signal = group("02 | Airside obstruction lamps", c)
    for o in src:
        if o.type == "MESH":
            n = place_data(o, rig)
            n.name = o.parent.name if o.parent else o.name
            for m in n.data.materials:
                frost(m, 0.46, 0.3)
    purge_import(src)
    light = mat("Obstruction light", (0.99, 0.035, 0.004), 0.12, 0.22, 6.5)
    for x, y, z in ((0, -0.4, 42.74), (0, -40, 34.9)):
        box("Signal", signal, (x, y, z), (0.22, 0.24, 0.25), light, 0.06)
        point(signal, "Marker glow", (x, y, z + 0.25), (1, 0.095, 0.03), 12, 0.22)
    return (0, -11.6, 21), 36, (1.4, -0.62, 0.59)


def reactor(c):
    content = json.load(gzip.open(SRC / "geometry/engine-meshes.json.gz"))
    parts = {}
    mats = {}
    f32 = lambda p: np.frombuffer(base64.b64decode(p), dtype="<f4")
    u32 = lambda p: np.frombuffer(base64.b64decode(p), dtype="<u4")
    geos = [(f32(g["v"]).reshape(-1, 3), u32(g["i"]).reshape(-1, 3)) for g in content["geometries"]]
    for key, d in content["materials"].items():
        col = np.array(d["color"])
        emitted = key in {"plasma", "plasmaCore", "strip", "statusLight", "beacon"}
        color = np.clip(col * 0.68 + 0.030, 0, 1)
        if key in ("plasma", "plasmaCore"):
            color = (0.24, 0.71, 0.86)
        if key == "coilCryo":
            color = (0.074, 0.15, 0.18)
        if key in ("statusLight", "beacon", "strip"):
            color = (0.97, 0.37, 0.095)
        m = mat(
            "Plant / " + key,
            tuple(color),
            min(0.82, d["metal"]),
            max(0.33, d["rough"]),
            2.9 if emitted else 0,
        )
        mats[key] = m
        if not emitted:
            frost(m, 0.55, 0.28)
    for record in content["uses"]:
        geom, faces = geos[record["g"]]
        part = record["part"]
        key = (part, record["mat"])
        vlist, flist, num = parts.get(key, ([], [], 0))
        trans = f32(record["m"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        for mw in trans:
            v = geom @ mw[:3, :3].T + mw[:3, 3]
            v = np.stack([0.012 * v[:, 0], -0.012 * v[:, 2], 0.0065 * v[:, 1]], axis=1)
            vlist.append(v)
            flist.append(faces + num)
            num += len(v)
        parts[key] = (vlist, flist, num)
    groups = {}
    for (part, ma), (v, f, num) in parts.items():
        if part not in groups:
            groups[part] = group(part, c)
        obj(part + " / " + ma, arrays(part, np.vstack(v), np.vstack(f), mats[ma]), groups[part])
    c["upstream_mesh_records"] = len(content["uses"])
    c["upstream_assemblies"] = len(groups)
    c["credit"] = "nova-fable / planet-engine, MIT. Cinema adaptation; not an official film asset."
    return (0, 0, 33), 49, (1.25, -1.8, 0.72)


def yard(c):
    src = import_gltf(SRC / "geometry/process_yard.glb")
    obs = [o for o in src if o.type == "MESH"]
    v = np.vstack([np.array([list(o.matrix_world @ Vector(p)) for p in o.bound_box]) for o in obs])
    lo, hi = v.min(0), v.max(0)
    sx = 82 / max((hi - lo)[:2])
    xf = Matrix.Scale(sx, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    a = group("Plant modules | CAD assembly", c)
    for o in obs:
        no = place_data(o, a, xf)
        for m in no.data.materials:
            if m and not m.get("winter_skin"):
                bs = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
                if bs and not bs.inputs["Base Color"].is_linked:
                    palette = {
                        "yellow": (0.46, 0.27, 0.047),
                        "red": (0.31, 0.088, 0.042),
                        "rouge": (0.32, 0.069, 0.035),
                        "black": (0.032, 0.046, 0.052),
                        "silver": (0.24, 0.28, 0.28),
                        "chrome": (0.37, 0.40, 0.39),
                        "suelopablo": (0.18, 0.21, 0.23),
                        "white": (0.33, 0.37, 0.38),
                        "titan": (0.21, 0.25, 0.27),
                        "glass": (0.061, 0.13, 0.16),
                        "blue": (0.074, 0.12, 0.15),
                        "arctic": (0.32, 0.36, 0.37),
                    }
                    tone = next(
                        (rgb for key, rgb in palette.items() if key in m.name.lower()),
                        (0.135, 0.16, 0.17),
                    )
                    bs.inputs["Base Color"].default_value = (*tone, 1)
                    bs.inputs["Roughness"].default_value = 0.50
                    bs.inputs["Metallic"].default_value = 0.49 if "suelo" not in m.name.lower() else 0.04
                frost(m, 0.44, 0.33)
    purge_import(src)
    z = float((hi[2] - lo[2]) * sx)
    c["source_height_m"] = z
    return (0, 0, z * 0.38), 49, (1.25, -1.6, 0.72)


def barrier(c):
    src = import_gltf(SRC / "geometry/concrete_road_barrier_02/concrete_road_barrier_02.gltf")
    for o in src:
        if o.type == "MESH":
            n = place_data(o, c)
            for m in n.data.materials:
                frost(m, 0.79, 0.32)
    purge_import(src)
    return (0, 0, 0.54), 1.25, (1.1, -1.6, 0.7)


def mountains(c):
    height = np.load(SRC / "dem/rainier.npy")[::2, ::2]
    ny, nx = height.shape
    # USGS elevations sampled from 13/1323..1326/2885..2887, north up.
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
    width, depth = 2670, 2010
    forward = 1 - v
    x = (u - 0.55) * width
    y = 405 + depth * forward
    z = (height - 1620) * 0.108
    fade = np.clip(forward / 0.13, 0, 1)
    z = z * fade - 7 * (1 - fade)
    vertices = np.column_stack((x.ravel(), y.ravel(), z.ravel()))
    ix = np.arange(nx * ny).reshape(ny, nx)
    a = ix[:-1, :-1].ravel()
    b = a + 1
    d = a + nx
    cc = d + 1
    faces = np.vstack([np.column_stack((a, d, cc)), np.column_stack((a, cc, b))])
    m = mat("Rainier | wind-exposed stone and snow", (0.43, 0.51, 0.56), 0.04, 0.74)
    t = m.node_tree
    bs = t.nodes.get("Principled BSDF")
    geo = t.nodes.new("ShaderNodeNewGeometry")
    co = geo.outputs["Position"]
    xyz = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(geo.outputs["Normal"], xyz.inputs[0])
    grain = noise(t, co, 0.073, 5)
    slope = calc(t, "ADD", xyz.outputs["Z"], calc(t, "MULTIPLY_ADD", grain, 0.67, -0.36))
    mask = ramp(t, slope, [(0.74, 0), (0.965, 1)])
    rock = tex(t, "rock_boulder_cracked", "Diffuse", co, 0.18)
    rock = mix(t, 0.60, rock, (0.066, 0.085, 0.10))
    sn = tex(t, "snow_02", "Diffuse", co, 0.18)
    t.links.new(mix(t, mask, rock, sn), bs.inputs["Base Color"])
    bn = node(t, "ShaderNodeBump", Strength=0.30, Distance=0.19)
    t.links.new(noise(t, co, 1.25, 4), bn.inputs["Height"])
    t.links.new(bn.outputs[0], bs.inputs["Normal"])
    obj("Measured glacier topography", arrays("Rainier south face", vertices, faces, m), c)
    c["source"] = "USGS / Mapzen elevation tiles; re-scaled as a fictional setting"
    return (0, 1050, 180), 1260, (0.12, -1.2, 0.36)
