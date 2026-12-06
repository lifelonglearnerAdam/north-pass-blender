"""Render verified master frames and/or an H.264 proof from the saved shot, without resaving it."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import *

s = bpy.context.scene
assert s.name == "NORTH PASS / Aggregate Shift"
mode = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "all"
if mode not in {"all", "stills", "preview"}:
    raise ValueError("Choose all, stills or preview.")
out = ROOT / "renders"
out.mkdir(parents=True, exist_ok=True)
cycles(s, 112)
s.cycles.adaptive_threshold = 0.021
if mode in ("all", "stills"):
    for frame, name in ((1, "01-cab"), (60, "02-crosswind"), (120, "03-quarry")):
        s.frame_set(frame)
        s.render.resolution_x = 1920
        s.render.resolution_y = 804
        s.render.resolution_percentage = 100
        s.render.image_settings.file_format = "PNG"
        s.render.image_settings.color_mode = "RGB"
        s.render.image_settings.color_depth = "8"
        s.render.filepath = str(out / (name + ".png"))
        bpy.ops.render.render(write_still=True)
if mode in ("all", "preview"):
    s.render.resolution_x = 1280
    s.render.resolution_y = 536
    s.render.resolution_percentage = 100
    s.cycles.samples = 32
    s.cycles.adaptive_threshold = 0.056
    s.render.image_settings.file_format = "FFMPEG"
    s.render.ffmpeg.format = "MPEG4"
    s.render.ffmpeg.codec = "H264"
    s.render.ffmpeg.constant_rate_factor = "HIGH"
    s.render.ffmpeg.audio_codec = "NONE"
    s.render.filepath = str(out / "NorthPass-preview.mp4")
    s.frame_set(1)
    bpy.ops.render.render(animation=True)
