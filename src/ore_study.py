"""Render the same cargo twice, changing only frost coverage. Never save the input .blend."""

from pathlib import Path
import argparse
import json
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import ROOT, REV, bpy, cycles, snapshot

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--frost", type=float, nargs=2, default=[0.44, 0.095], metavar=("A", "B"))
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
if not all(math.isfinite(x) and 0 <= x <= 1 for x in args.frost):
    parser.error("Frost coverage must be in [0, 1].")
scene = bpy.context.scene
if scene.name != "Lookdev / Hauler" or not scene.camera:
    raise ValueError("Open a generated Hauler.blend with its inspection camera.")
mat = bpy.data.materials["Basalt | scanned fracture faces"]
ramp = mat.node_tree.nodes["Ore frost coverage"].color_ramp
out = REV / "ore-study"
out.mkdir(parents=True, exist_ok=True)
scene.frame_set(1)
cycles(scene, 48)
scene.cycles.seed = 17
scene.render.resolution_percentage = 100
scene.render.use_border = scene.render.use_crop_to_border = True
scene.render.border_min_x, scene.render.border_max_x = 0.24, 0.84
scene.render.border_min_y, scene.render.border_max_y = 0.44, 0.85
samples = []
for letter, amount in zip(("a", "b"), args.frost):
    for i, level in enumerate((0.0, amount, min(1.0, 1.25 * amount))):
        ramp.elements[i].color = (level, level, level, 1)
    filename = f"ore-{letter}.jpg"
    snapshot(scene, out / filename)
    samples.append({"image": filename, "frost": amount})
info = {
    "scene": scene.name,
    "frame": scene.frame_current,
    "camera": scene.camera.name,
    "seed": scene.cycles.seed,
    "samples_per_pixel_max": scene.cycles.samples,
    "independent_variable": "ore frost coverage",
    "variants": samples,
}
(out / "settings.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
print("Ore study:", out, "(the input .blend was not saved)")
