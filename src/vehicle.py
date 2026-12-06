"""Winter conversion of ElectroNick's CC BY 4.0 Dump Truck. Individual wheels remain rigged."""

from lib import *
from mathutils import noise as mn


def build(c):
    frame = group("01 | Chassis, cab and tipper", c)
    traction = group("02 | Running gear and removable chain webs", c)
    kit = group("03 | Work lights and winter equipment", c)
    load = group("04 | Visible crushed rock cargo", c)
    src = import_gltf(SRC / "geometry/haul_truck.glb")
    scale = 1.86
    xf = Matrix.Scale(scale, 4)
    wheels = None
    for o in src:
        if o.type != "MESH":
            continue
        new = place_data(o, frame, xf)
        new.name = "Original | " + o.name.split("truck_01_")[-1]
        if "_E_01" in o.name:
            wheels = new
        elif "glass" not in o.name:
            for m in new.data.materials:
                frost(m, 0.58, 0.48)
        else:
            for m in new.data.materials:
                bs = m.node_tree.nodes.get("Principled BSDF")
                if bs:
                    bs.inputs["Emission Strength"].default_value = 0
                    bs.inputs["Roughness"].default_value = 0.105
                    bs.inputs["Transmission Weight"].default_value = 0.78
                    bs.inputs["IOR"].default_value = 1.46
                    bs.inputs["Alpha"].default_value = 0.72
                    bs.inputs["Base Color"].default_value = (0.57, 0.68, 0.68, 1)
    purge_import(src)
    steel = mat("Chains | burnished steel", (0.22, 0.24, 0.245), 0.82, 0.31)
    zinc = mat("Hub hardware | galvanised", (0.44, 0.40, 0.30), 0.72, 0.32)
    rubber = mat("Flaps | road grime", (0.031, 0.036, 0.037), 0.03, 0.82)
    black = mat("Guard | graphite", (0.052, 0.061, 0.066), 0.61, 0.39)
    yellow = mat("Safety ochre", (0.74, 0.32, 0.041), 0.31, 0.45)
    frost(yellow, 0.5, 0.45)
    amber = mat("Clearance diode", (0.97, 0.30, 0.041), 0.08, 0.27, 4)
    red = mat("Stop lamps", (0.94, 0.035, 0.011), 0.1, 0.2, 6)
    white = mat("Halogen lens", (1, 0.79, 0.52), 0.07, 0.15, 8)
    letter = mat("Stencil | warm grey", (0.70, 0.72, 0.66), 0.1, 0.5)
    centres = [-1.7895, 0.7125, 1.885]
    rng = random.Random(171)
    s = bpy.context.scene
    # A single original material batch contained all six wheels. Split by axle and track, preserving UVs.
    for side in (-1, 1):
        for j, cy in enumerate(centres):
            bm = bmesh.new()
            bm.from_mesh(wheels.data)
            drop = []
            for v in bm.verts:
                axle = min(range(3), key=lambda k: abs(v.co.y / scale - centres[k]))
                if (v.co.x > 0) != (side > 0) or axle != j:
                    drop.append(v)
            bmesh.ops.delete(bm, geom=drop, context="VERTS")
            me = bpy.data.meshes.new("Original tyre / with UV")
            bm.to_mesh(me)
            bm.free()
            for m in wheels.data.materials:
                me.materials.append(m)
            y = cy * scale
            z = 0.426 * scale
            cx = (0.69 * side + 0.007) * scale
            hub = obj(f"Axle {j + 1} / {side:+d}", None, traction, (cx, y, z))
            hub.empty_display_size = 0.10
            me.transform(Matrix.Translation((-cx, -y, -z)))
            wh = obj("Tyre and rim", me, traction)
            wh.parent = hub
            # In service the webs have paired circumferential chains plus herringbone cross chains.
            verts = []
            faces = []
            link_count = 0
            r = 0.426 * scale
            half = 0.184 * scale
            xo = (0.864 * side + 0.009) * scale - cx

            def link_at(mid, direction, normal, length, neck, wire, twist):
                nonlocal link_count
                axis = Vector(direction).normalized()
                up = Vector(normal).normalized()
                t = axis.cross(up).normalized()
                up = t.cross(axis).normalized()
                t = t * math.cos(twist) + up * math.sin(twist)
                u = axis.cross(t).normalized()
                start = len(verts)
                angn, radn = 12, 5
                for k in range(angn):
                    a = TAU * k / angn
                    ctr = (
                        Vector(mid)
                        + axis * (length * 0.5 * math.cos(a))
                        + t * (neck * 0.5 * math.sin(a))
                    )
                    tang = (-axis * (length * math.sin(a)) + t * (neck * math.cos(a))).normalized()
                    v = tang.cross(u).normalized()
                    for h in range(radn):
                        b = TAU * h / radn
                        verts.append(tuple(ctr + wire * (v * math.cos(b) + u * math.sin(b))))
                for k in range(angn):
                    for h in range(radn):
                        faces.append(
                            (
                                start + k * radn + h,
                                start + ((k + 1) % angn) * radn + h,
                                start + ((k + 1) % angn) * radn + (h + 1) % radn,
                                start + k * radn + (h + 1) % radn,
                            )
                        )
                link_count += 1

            for band in (-1, 1):
                for k in range(42):
                    a = TAU * k / 42
                    rr = 0.89 * r
                    link_at(
                        (band * half, rr * math.sin(a), rr * math.cos(a)),
                        (0, math.cos(a), -math.sin(a)),
                        (band, 0, 0),
                        TAU * rr / 42 * 1.28,
                        0.062,
                        0.011,
                        0.84 * (k % 2),
                    )
            for k in range(18):
                a = TAU * k / 18
                for h in range(7):
                    q = (h + 0.5) / 7
                    aa = a + 0.108 * (1 - abs(2 * q - 1))
                    rr = r * (0.94 + 0.065 * math.sin(q * math.pi))
                    n = (0, math.sin(aa), math.cos(aa))
                    tangent = (
                        1,
                        (0.46 if q < 0.5 else -0.46) * math.cos(aa),
                        -(0.46 if q < 0.5 else -0.46) * math.sin(aa),
                    )
                    link_at(
                        ((2 * q - 1) * half, rr * n[1], rr * n[2]),
                        tangent,
                        n,
                        0.130,
                        0.063,
                        0.012,
                        0.92 * (h % 2),
                    )
            chain = obj(
                "Ice chains / " + str(link_count) + " forged links",
                arrays("Forged chain web", verts, faces, steel),
                traction,
            )
            chain.parent = hub
            chain["fabricated_links"] = link_count
            for k in range(10):
                a = TAU * k / 10
                nut = box(
                    "Lug indicator",
                    traction,
                    (xo + side * 0.017, 0.238 * math.sin(a), 0.238 * math.cos(a)),
                    (0.052, 0.044, 0.078),
                    zinc,
                    0.007,
                )
                nut.parent = hub
                nut.rotation_euler.x = -a
            hub.rotation_euler.x = 0
            hub.keyframe_insert(data_path="rotation_euler", index=0, frame=1)
            hub.rotation_euler.x = 11.4 / r
            hub.keyframe_insert(data_path="rotation_euler", index=0, frame=121)
    bpy.data.objects.remove(wheels, do_unlink=True)
    # Gravel load: an irregular interior mound rather than stones distributed inside invisible bulk.
    stone = mat("Basalt | scanned fracture faces", (0.16, 0.18, 0.18), 0.10, 0.79)
    t = stone.node_tree
    b = t.nodes.get("Principled BSDF")
    co = t.nodes.new("ShaderNodeTexCoord").outputs["Generated"]
    scan = tex(t, "rock_boulder_cracked", "Diffuse", co, 1)
    dark = t.nodes.new("ShaderNodeMixRGB")
    dark.blend_type = "MULTIPLY"
    dark.inputs[0].default_value = 1
    dark.inputs[2].default_value = (0.085, 0.095, 0.102, 1)
    t.links.new(scan, dark.inputs[1])
    t.links.new(dark.outputs[0], b.inputs["Base Color"])
    ore_mask = frost(stone, 0.095, 0.12)
    ore_mask.name = "Ore frost coverage"
    ore_mask.label = "Ore frost coverage (review control)"
    prototypes = []
    for k in range(14):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
        me = bpy.data.meshes.new("Ore fragment / " + str(k))
        for v in bm.verts:
            v.co *= rng.uniform(0.68, 1.13)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(stone)
        prototypes.append(me)
    for j in range(22):
        for k in range(12):
            u = (k + 0.5 + rng.uniform(-0.42, 0.42)) / 12
            v = (j + 0.5 + rng.uniform(-0.42, 0.42)) / 22
            x = (u - 0.50) * 3.05
            y = -2.36 + v * 7.15
            h = 3.65 + 0.52 * math.sin(math.pi * u) * math.sin(math.pi * v) + rng.uniform(-0.12, 0.12)
            o = obj("Ballast | exposed fragment", rng.choice(prototypes), load, (x, y, h))
            sz = rng.uniform(0.135, 0.285)
            o.scale = (sz * 1.26, sz * 0.9, sz * rng.uniform(0.64, 0.92))
            o.rotation_euler = (rng.random(), rng.random(), rng.random() * 6)
            o["cargo_fragment"] = 1
    # Removable radiator protection, paired latches, mesh intake and a faded motor pool code.
    box("Radiator grille surround", kit, (0, -5.19, 2.11), (2.42, 0.20, 0.66), black, 0.073)
    for i in range(26):
        box(
            "Vertical radiator vane",
            kit,
            (-1.09 + i * 0.087, -5.305, 2.1),
            (0.032, 0.054, 0.49),
            steel,
            0.004,
        )
    for zz in (1.94, 2.26):
        box("Grille stiffener", kit, (0, -5.334, zz), (2.24, 0.035, 0.034), black)
    for side in (-1, 1):
        for zz in (1.88, 2.34):
            box("Quick turn latch", kit, (side * 1.15, -5.307, zz), (0.072, 0.041, 0.06), zinc, 0.012)
    text("N O R T H   P A S S", kit, (0, -5.286, 2.53), 0.124, letter)
    box("Winter bumper | boxed section", kit, (0, -5.17, 1.03), (3.51, 0.48, 0.36), black, 0.072)
    tube(
        "Brush bar / continuous bent tube",
        kit,
        [
            (-1.64, -5.30, 1.12),
            (-1.60, -5.43, 1.45),
            (-0.96, -5.43, 1.48),
            (-0.78, -5.39, 1.23),
            (0.78, -5.39, 1.23),
            (0.96, -5.43, 1.48),
            (1.60, -5.43, 1.45),
            (1.64, -5.30, 1.12),
        ],
        0.042,
        steel,
    )
    box("Fleet identification plate", kit, (0, -5.42, 1.04), (0.82, 0.025, 0.26), yellow, 0.015)
    text("SK  017", kit, (0, -5.437, 0.973), 0.168, black)
    for side in (-1, 1):
        x = side * 1.14
        for k in range(6):
            y = -2.1 + k * 1.34
            box("Side marker plinth", kit, (side * 1.72, y, 1.79), (0.08, 0.275, 0.125), black, 0.018)
            box("Side clearance lens", kit, (side * 1.77, y, 1.79), (0.018, 0.18, 0.063), amber, 0.005)
        for k in range(3):
            box(
                "Tail LED / " + str(k),
                kit,
                (x + side * 0.104 * k, 5.37, 1.36),
                (0.078, 0.075, 0.155),
                red,
                0.016,
            )
        for k in range(2):
            box(
                "Driving lamp bezel",
                kit,
                (x + side * 0.24 * k, -5.41, 1.07),
                (0.215, 0.095, 0.153),
                black,
                0.022,
            )
            box(
                "Driving light insert",
                kit,
                (x + side * 0.24 * k, -5.466, 1.07),
                (0.167, 0.035, 0.106),
                white,
                0.012,
            )
        l = bpy.data.lights.new("Dipped beam", "SPOT")
        l.color = (1, 0.70, 0.38)
        l.energy = 850
        l.spot_size = math.radians(48)
        l.spot_blend = 0.72
        l.shadow_soft_size = 0.09
        o = obj("Low beam", l, kit, (x, -5.51, 1.07))
        look(o, (x, -16, 0.12))
        tube(
            "Rear step grab",
            kit,
            [
                (side * 1.58, 5.18, 2.45),
                (side * 1.72, 5.3, 2.52),
                (side * 1.72, 5.3, 3.32),
                (side * 1.58, 5.18, 3.4),
            ],
            0.025,
            black,
        )
    for side in (-1, 1):
        # Inspection panel and fasteners fixed to the bed top rail, facing across the lane.
        xx = side * 1.785
        y = 1.7
        box("Equipment ID plate", kit, (xx, y, 3.51), (0.065, 1.37, 0.50), black, 0.025)
        text(
            "17 / B",
            kit,
            (xx + side * 0.036, y, 3.43),
            0.28,
            letter,
            (math.pi / 2, 0, side * math.pi / 2),
        )
    for x in (-1.08, -0.59, -0.20, 0.20, 0.59, 1.08):
        box("Cab brow clearance", kit, (x, -4.72, 4.00), (0.12, 0.055, 0.062), amber, 0.014)
    s.frame_set(1)
    c["credit"] = (
        "Dump Truck by ElectroNick / CC BY 4.0. Winter equipment, material treatment, cargo, wheel rig and lighting added."
    )
    return (0, 0, 2), 7.1, (1.16, -1.24, 0.59)
