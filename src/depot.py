"""Genuine modular facade pieces assembled as a service hall, with a lit working bay."""

from lib import *


def build(c):
    walls = group("01 | Modular brick envelope", c)
    roof = group("02 | Purlins, glazing and snow cap", c)
    bay = group("03 | Traversing hoist and service bay", c)
    kit = group("04 | Services and lights", c)
    src = import_gltf(SRC / "geometry/modular_factory_facade/modular_factory_facade.gltf")
    lookup = {o.name: o for o in src if o.type == "MESH"}
    cache = {}

    def panel(key, base, p, yaw=0):
        orig = lookup[key]
        k = (key, base)
        if k not in cache:
            me = orig.data.copy()
            me.transform(Matrix.Translation(-Vector(base)) @ orig.matrix_world)
            cache[k] = me
            for m in me.materials:
                if "glass" not in m.name.lower():
                    frost(m, 0.43, 0.2)
        o = obj(key, cache[k], walls, p)
        o.rotation_euler.z = yaw
        return o

    steel = mat("Purlins | hot dip", (0.17, 0.20, 0.21), 0.73, 0.45)
    black = mat("Bay | iron", (0.065, 0.075, 0.073), 0.72, 0.5)
    patina = mat("Steel flashing | zinc", (0.33, 0.39, 0.41), 0.68, 0.45)
    snow = mat("Roof snow", (0.71, 0.78, 0.80), 0.02, 0.68)
    brown = mat("Ridge cap | ochre", (0.44, 0.22, 0.074), 0.38, 0.51)
    light = mat("Tungsten | polycarbonate", (0.83, 0.43, 0.155), 0.05, 0.46, 0.92)
    white = mat("Stencil / milk", (0.75, 0.78, 0.75), 0.02, 0.56)
    floor = mat("Slab | traffic", (0.13, 0.14, 0.14), 0.08, 0.63)
    glass = mat("North light | wired glass", (0.12, 0.21, 0.25), 0.46, 0.21)
    for m in (patina, steel, brown):
        frost(m, 0.56, 0.3)
    # front looks down -Y; right side +X. Each original PH window and matching wall share one tile origin.
    for origin, n, ang in [
        ((-9, -12), 6, 0),
        ((9, -12), 8, math.pi / 2),
        ((9, 12), 6, math.pi),
        ((-9, 12), 8, -math.pi / 2),
    ]:
        for k in range(n):
            x = origin[0] + 3 * k * math.cos(ang)
            y = origin[1] + 3 * k * math.sin(ang)
            for j in range(3):
                if ang == 0 and k in (2, 3) and j in (0, 1):
                    continue
                pos = (x, y, 3 * j)
                if j in (1, 2) and (k + j) % 4 != 0:
                    panel("wall_window_tall_large_01", (-12, 0, 4), pos, ang)
                    panel("window_tall_large_01", (-12, 0, 4), pos, ang)
                    if (2 * k + j) % 4 != 0:
                        xx = x + 1.5 * math.cos(ang) - 0.18 * math.sin(ang)
                        yy = y + 1.5 * math.sin(ang) + 0.18 * math.cos(ang)
                        o = box("Warm panes", walls, (xx, yy, j * 3 + 1.95), (2.55, 0.04, 1.55), light)
                        o.rotation_euler.z = ang
                else:
                    panel("wall_standard_standard_01", (-20, 0, 0), pos, ang)
    purge_import(src)
    box("Reinforced slab", bay, (0, 0, 0.03), (18.8, 24.8, 0.38), floor, 0.09)
    # Three sawtooth roof spans with north-light glazing and a row of exterior mullions.
    for j in range(3):
        x = -9 + j * 6
        ang = math.atan2(1.55, 5.3)
        o = box("Snow-bearing roof", roof, (x + 2.65, 0, 9.78), (5.57, 24.55, 0.18), snow, 0.04)
        o.rotation_euler.y = -ang
        o = box("North-light glazing", roof, (x + 5.69, 0, 9.78), (1.72, 24.34, 0.09), glass)
        o.rotation_euler.y = math.atan2(1.55, 0.7)
        for y in np.linspace(-12.07, 12.07, 34):
            beam("Standing roof seam", roof, (x, y, 9.13), (x + 5.31, y, 10.69), 0.035, 0.043, patina)
        for y in np.linspace(-12, 12, 25):
            beam("Glazing bar", roof, (x + 5.30, y, 10.54), (x + 6, y, 9.02), 0.055, 0.065, steel)
        for y in (-12.1, 12.1):
            g = mesh(
                "End flashing", [(x, y, 9), (x + 5.3, y, 10.55), (x + 6, y, 9)], [(0, 1, 2)], patina
            )
            obj("Sawtooth end", g, roof)
    for xx, yy in ((-6.0, 5.2), (0.4, 7.9), (5.2, 3.5)):
        tube("Galvanised flue", roof, [(xx, yy, 9.40), (xx, yy, 12.05)], 0.27, patina, 4)
        box("Flue cap / snow", roof, (xx, yy, 12.14), (0.87, 0.82, 0.12), snow, 0.04)
    gantry = import_gltf(SRC / "geometry/overhead_crane/overhead_crane.gltf")
    mx = Matrix.Translation((0, -6.7, 7.65))
    for o in gantry:
        if o.type == "MESH":
            place_data(o, bay, mx, "Indoor hoist / " + o.name)
    purge_import(gantry)
    for y in (-10, -6, -2, 2, 6, 10):
        for x in (-8.65, 8.65):
            box("Portal column", bay, (x, y, 4.35), (0.29, 0.34, 8.7), steel)
        beam("Lower chord", bay, (-8.65, y, 8.68), (8.65, y, 8.68), 0.17, 0.24, steel)
    box("Rear of service hall", bay, (0, 8, 3.4), (17, 0.18, 6.8), patina)
    box("Open door / lintel", bay, (0, -12.05, 6.13), (6.2, 0.55, 0.39), steel, 0.08)
    for j in range(7):
        box("Raised door slat", bay, (0, -12.12, 5.63 + j * 0.061), (5.9, 0.13, 0.054), patina)
    for x in (-3.42, 3.42):
        box("Door jamb", bay, (x, -12.03, 3.0), (0.26, 0.43, 6), steel, 0.035)
        box("Caged threshold lamp", kit, (x, -12.38, 4.2), (0.20, 0.20, 0.61), light, 0.065)
        point(kit, "Threshold practical", (x, -12.58, 4.13), (1, 0.44, 0.14), 170, 0.24)
        for z in (0.68, 1.1, 1.52):
            box("Safety band", bay, (x, -12.27, z), (0.265, 0.03, 0.16), brown)
    box("Enamel station plaque", kit, (0, -12.32, 7.72), (5.70, 0.14, 1.22), black, 0.06)
    text("NORTH   /   07", kit, (0, -12.41, 7.56), 0.72, white)
    text("AGGREGATE WORKS", kit, (0, -12.414, 7.20), 0.16, white)
    for j in range(3):
        y = -9 + j * 6
        box("Bay ceiling strip", kit, (1.4, y, 6.63), (3.1, 0.19, 0.13), light, 0.045)
        area(kit, "Bay light", (0, y, 6.38), (0, y - 1, 0), (1, 0.48, 0.17), 490, 2)
    for x in (-8.74, -4.9, 8.77):
        tube(
            "Rainwater downpipe",
            kit,
            [(x, -12.12, 9), (x, -12.32, 8.73), (x, -12.32, 0.40), (x, -12.67, 0.2)],
            0.072,
            patina,
        )
    gen = import_gltf(SRC / "geometry/portable_generator/portable_generator.gltf")
    m = Matrix.Translation((3.65, -12.85, 0.25)) @ Matrix.Rotation(0.44, 4, "Z")
    for o in gen:
        if o.type == "MESH":
            place_data(o, kit, m, "Portable generator / " + o.name)
    purge_import(gen)
    for y in range(-10, 12, 3):
        tube(
            "Heating return elbow", kit, [(9.08, y, 1.0), (9.36, y, 1.22), (9.36, y, 1.80)], 0.09, brown
        )
    for z in (1.82, 2.17):
        tube(
            "Heating main",
            kit,
            [(9.35, -12.10, z), (9.35, 11.7, z), (9.14, 12.33, z + 0.2)],
            0.125,
            patina,
        )
    return (0, 0, 4.7), 18.5, (1.36, -1.45, 0.78)
