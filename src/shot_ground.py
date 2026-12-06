from lib import *


def build(c):
    # Dense tessellation in the tyre lane, coarse at the limits of the valley.
    xs = np.r_[
        np.linspace(-340, -21, 36, endpoint=False),
        np.linspace(-21, -9, 32, endpoint=False),
        np.linspace(-9, 9, 164, endpoint=False),
        np.linspace(9, 21, 32, endpoint=False),
        np.linspace(21, 340, 37),
    ]
    ys = np.r_[
        np.linspace(-95, -42, 24, endpoint=False),
        np.linspace(-42, 86, 244, endpoint=False),
        np.linspace(86, 305, 65),
    ]
    x, y = np.meshgrid(xs, ys)
    ax = np.abs(x)
    rut = np.exp(-(((ax - 1.38 - 0.045 * np.sin(0.1 * y)) / 0.39) ** 4))
    m = np.clip((ax - 5.3) / 1.85, 0, 1)
    drift = (
        np.sin(0.65 * x + 0.16 * y + 1.7 * np.sin(0.14 * x)) * 0.12
        + np.cos(0.91 * y + 0.11 * x) * 0.048
        + np.sin(2.37 * x + 0.07 * y) * 0.031
    )
    z = -0.006 + 0.009 * np.sin(1.8 * x + 0.22 * y) - 0.010 * rut + (0.12 + drift) * m
    z += np.exp(-(((ax - 6.9 - 0.53 * np.sin(0.12 * y)) / 0.95) ** 2)) * (
        0.32 + 0.22 * np.sin(0.42 * y + 0.5 * np.sin(0.19 * y))
    )
    nx = len(xs)
    ix = np.arange(x.size).reshape(x.shape)
    a = ix[:-1, :-1].ravel()
    b = a + 1
    d = a + nx
    e = d + 1
    me = arrays(
        "Snow bed: ruts and plough berms",
        np.c_[x.ravel(), y.ravel(), z.ravel()],
        np.array([a, b, e, d]).T,
    )
    o = obj("Haul road / compacted ice and shale", me, c)
    # World-planar coordinates in metres; the scans were captured over two-metre patches.
    g = mat("Ground | scanned slush, polished wheel paths and wind crust", (0.32, 0.39, 0.43))
    t = g.node_tree
    s = t.nodes.get("Principled BSDF")
    geo = t.nodes.new("ShaderNodeNewGeometry")
    co = geo.outputs["Position"]
    se = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(co, se.inputs[0])
    macro = noise(t, co, 0.32, 5, 0.40)
    fine = noise(t, co, 1.19, 4)
    dx = calc(
        t, "ABSOLUTE", calc(t, "ADD", se.outputs["X"], calc(t, "MULTIPLY_ADD", macro, 0.38, -0.19))
    )
    edge = ramp(t, calc(t, "MULTIPLY_ADD", dx, 0.53, -2.65), [(0.04, 0), (0.92, 1)])
    dist = calc(t, "ABSOLUTE", calc(t, "SUBTRACT", dx, 1.39))
    tracks = ramp(t, dist, [(0.20, 1), (0.53, 0)])
    islands = ramp(
        t,
        calc(t, "ADD", macro, calc(t, "MULTIPLY_ADD", fine, 0.41, -0.20)),
        [(0.32, 0.05), (0.64, 0.72), (0.77, 0.96)],
    )
    snowfac = calc(
        t, "MAXIMUM", edge, calc(t, "MULTIPLY", islands, calc(t, "MULTIPLY_ADD", tracks, -0.94, 1.0))
    )
    asphalt = tex(t, "asphalt_snow", "Diffuse", co, 0.46)
    snow = tex(t, "snow_02", "Diffuse", co, 0.34)
    wet = mix(t, calc(t, "MULTIPLY_ADD", tracks, 0.25, 0.44), asphalt, (0.025, 0.038, 0.047))
    t.links.new(mix(t, snowfac, wet, snow), s.inputs["Base Color"])
    aspr = tex(t, "asphalt_snow", "Rough", co, 0.46)
    snowr = tex(t, "snow_02", "Rough", co, 0.34)
    r = mix(t, tracks, aspr, (0.19, 0.19, 0.19))
    t.links.new(mix(t, snowfac, r, snowr), s.inputs["Roughness"])
    aspd = tex(t, "asphalt_snow", "Displacement", co, 0.46)
    snd = tex(t, "snow_02", "Displacement", co, 0.34)
    bm = node(t, "ShaderNodeBump", Strength=0.35, Distance=0.047)
    t.links.new(mix(t, snowfac, aspd, snd), bm.inputs["Height"])
    t.links.new(bm.outputs[0], s.inputs["Normal"])
    me.materials.append(g)
    # Distant continuation, below the displaced shelf to avoid coincident faces.
    box(
        "Valley floor",
        c,
        (0, 250, -2.3),
        (3900, 2300, 1),
        mat("Distant firn", (0.47, 0.57, 0.62), 0, 0.77),
    )
    # Photogrammetric rock outcrops; randomise silhouette and collect snow on their up-facing normals.
    rocks = import_gltf(SRC / "geometry/rock_face_02/rock_face_02.gltf")
    src = next(o for o in rocks if o.type == "MESH")
    me = src.data.copy()
    me.transform(src.matrix_world)
    for m in me.materials:
        frost(m, 0.74, 0.24)
    purge_import(rocks)
    rng = random.Random(3781)
    for k in range(64):
        side = rng.choice((-1, 1))
        x = side * rng.uniform(8.2, 62)
        y = rng.uniform(-32, 158)
        sz = rng.uniform(0.12, 1.04)
        o = obj("Glacial rock / shoulder", me, c, (x, y, -0.23))
        o.scale = (sz * rng.uniform(0.68, 1.65), sz, sz * rng.uniform(0.28, 0.63))
        o.rotation_euler.z = rng.random() * TAU
