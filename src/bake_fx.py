"""Bake a compact animated density field. Prescribed advection, not a CFD simulation."""

import math
from pathlib import Path
import numpy as np
import openvdb as vdb

root = Path(__file__).resolve().parents[1] / "sources/vdb"
root.mkdir(parents=True, exist_ok=True)
# One drifting puff sheet, 48 frames of seamless time. It is instanced at different phases and scales.
res = 0.24
x, y, z = np.ogrid[-16:73, -22:23, 0:45]
x = x.astype("f") * res
y = y.astype("f") * res
z = z.astype("f") * res
for i in range(1, 49):
    t = (i - 1) * math.tau / 48
    # Bent plume backbone, broadening as it entrains the surrounding air.
    h = np.maximum(0, x + 0.85)
    cz = 0.52 + 0.48 * h + 0.48 * np.sin(h * 0.49 - t * 0.0)
    rad = 0.39 + 0.155 * h
    wav = np.sin(1.14 * x - 0.55 * z + 1.15 * np.sin(0.75 * y + t) - t) + 0.55 * np.sin(
        2.33 * z + 0.83 * x + t + 0.77 * np.sin(1.57 * y - t)
    )
    eddy = np.cos(0.96 * z - 0.78 * x + t + 0.88 * np.cos(y + t)) + 0.52 * np.sin(
        2.27 * y - 0.69 * x - t
    )
    v = (y - 0.43 * np.sin(h * 0.71) + 0.53 * rad * wav) / (rad + 0.17)
    w = (z - cz + 0.48 * rad * eddy) / (rad * 0.93 + 0.11)
    core = np.exp(-1.64 * (v * v + w * w)) * np.minimum(1, h / 0.95) * np.clip((17 - h) / 7, 0, 1)
    grain = (
        0.52
        + 0.21 * np.sin(2.8 * x - 2.2 * z + t + 2.1 * np.sin(1.66 * y - t))
        + 0.15 * np.sin(3.4 * y + 1.6 * x - t + 1.7 * np.sin(z * 1.8 + t))
        + 0.07 * np.sin(5.2 * z + 2.4 * x + t)
    )
    density = np.maximum(0, core * (grain + 0.20) - 0.028).astype("f")
    density[density < 0.007] = 0
    g = vdb.FloatGrid()
    g.name = "density"
    g.gridClass = vdb.GridClass.FOG_VOLUME
    g.transform = vdb.createLinearTransform(voxelSize=res)
    g.copyFromArray(density, ijk=(-16, -22, 0), tolerance=0.006)
    vdb.write(str(root / f"crosswind-{i:04}.vdb"), g)
print("Baked 48 density frames to", root)
