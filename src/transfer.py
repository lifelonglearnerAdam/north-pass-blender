"""Covered ore conveyor and access gantry. One metre workshop modules, assembled at scale."""

from lib import *


def build(c):
    tr = group("01 | Box truss and portal bents", c)
    work = group("02 | Conveyor idlers and return belt", c)
    walk = group("03 | Walkway and service fixtures", c)
    steel = mat("Transfer | grey zinc", (0.23, 0.25, 0.245), 0.66, 0.42)
    green = mat("Transfer | industrial enamel", (0.096, 0.17, 0.16), 0.46, 0.48)
    rust = mat("Transfer | oxidised beam", (0.28, 0.15, 0.082), 0.47, 0.59)
    belt = mat("Transfer | rubber belt", (0.038, 0.046, 0.05), 0.05, 0.72)
    snow = mat("Transfer | top frost", (0.48, 0.59, 0.66), 0, 0.7)
    light = mat("Transfer | work lantern", (1, 0.43, 0.11), 0.08, 0.3, 5)
    rivet = mat("Transfer | bolt", (0.18, 0.19, 0.18), 0.78, 0.38)
    for m in (steel, green, rust):
        frost(m, 0.48, 0.3)
    for y in (-1.13, 1.13):
        for z in (7.20, 9.40):
            box("Main chord", tr, (0, y, z), (32, 0.16, 0.20), green, 0.022)
        for k in range(16):
            x = -16 + k * 2
            beam(
                "Diagonal",
                tr,
                (x, y, 7.27 if k % 2 == 0 else 9.34),
                (x + 2, y, 9.34 if k % 2 == 0 else 7.27),
                0.11,
                0.13,
                steel,
            )
            box("Stanchion", tr, (x, y, 8.29), (0.12, 0.14, 2.24), green)
            for z in (7.3, 9.34):
                box("Gusset", tr, (x, y + math.copysign(0.105, y), z), (0.34, 0.028, 0.26), rust, 0.014)
                for d in (-0.107, 0.107):
                    box(
                        "Bolt head",
                        tr,
                        (x + d, y + math.copysign(0.131, y), z),
                        (0.048, 0.041, 0.048),
                        rivet,
                        0.006,
                    )
    for side in (-1, 1):
        x = side * 15.3
        for y in (-1.68, 1.68):
            box("Concrete shoe", tr, (x, y, 0.4), (1.04, 0.92, 0.84), steel, 0.075)
            beam(
                "Splayed trestle", tr, (x, y, 0.75), (x - side * 0.52, y * 0.65, 7.24), 0.26, 0.28, green
            )
        beam("Support X", tr, (x, -1.57, 1.1), (x, 1.1, 6.85), 0.15, 0.14, rust)
        beam("Support X", tr, (x, 1.57, 1.1), (x, -1.1, 6.85), 0.15, 0.14, rust)
    box("Return belt", work, (0, 0.26, 7.98), (32.1, 0.91, 0.11), belt)
    box("Walkway", walk, (0, -0.74, 7.65), (32, 0.64, 0.11), steel)
    box("Top belt", work, (0, 0.23, 8.53), (32.1, 0.99, 0.15), belt)
    for x in np.linspace(-15.6, 15.6, 32):
        beam("Roller cradle", work, (x, -0.33, 8.25), (x, 0.83, 8.25), 0.095, 0.14, steel)
        for j in (-1, 1):
            beam(
                "Troughing idler",
                work,
                (x, 0.23 + j * 0.13, 8.43),
                (x, 0.23 + j * 0.55, 8.63),
                0.13,
                0.12,
                rust,
            )
    for y in (-1.19, -0.39):
        for z in (8.18, 8.62):
            tube("Walkway rail", walk, [(-16, y, z), (16, y, z)], 0.029, steel)
    for x in range(-15, 16, 2):
        for y in (-1.18, -0.40):
            box("Handrail post", walk, (x, y, 8.14), (0.056, 0.057, 0.98), steel)
        box("Roof crossbeam", tr, (x, 0, 9.43), (0.085, 2.49, 0.09), green)
    for x in np.arange(-15.5, 16, 1):
        for sign in (-1, 1):
            o = box("Folded hood", tr, (x, sign * 0.59, 9.65), (1.02, 1.24, 0.076), snow)
            o.rotation_euler.x = -sign * 0.27
    for x in (-12, -4, 4, 12):
        box("Work-light housing", walk, (x, -1.2, 7.31), (0.37, 0.26, 0.24), green, 0.04)
        box("Lamp face", walk, (x, -1.35, 7.29), (0.25, 0.042, 0.15), light, 0.02)
        point(walk, "Lamp spill", (x, -1.45, 7.04), (1, 0.43, 0.15), 65, 0.25)
    return (0, 0, 5.0), 19, (0.76, -1.38, 0.64)
