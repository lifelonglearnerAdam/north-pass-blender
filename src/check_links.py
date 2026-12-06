from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
files = []
missing = []
for b in [*bpy.data.libraries, *bpy.data.images, *bpy.data.volumes]:
    fp = b.filepath
    if not fp or getattr(b, "packed_file", None):
        continue
    resolved = Path(bpy.path.abspath(fp, library=b.library)).resolve()
    files.append(resolved)
    if not resolved.exists():
        missing.append((b.name, str(resolved)))
    if not resolved.is_relative_to(root):
        raise ValueError(f"External dependency: {b.name}: {resolved}")
if missing:
    raise FileNotFoundError(missing)
assert len(bpy.data.libraries) == 8
assert len(list((root / "sources/vdb").glob("crosswind-*.vdb"))) == 48
s = bpy.context.scene
assert s.camera and s.frame_end == 120 and s.render.fps == 24
print(
    "VERIFIED",
    len(bpy.data.libraries),
    "linked asset files;",
    len(set(files)),
    "distinct external paths; 48 VDB frames and a 120-frame camera move",
)
