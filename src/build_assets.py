from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import *
import vehicle, depot, site_assets, transfer, json

REG = {
    "Hauler": vehicle.build,
    "ServiceHall": depot.build,
    "TowerCrane": site_assets.crane,
    "ThermalPlant": site_assets.reactor,
    "ProcessYard": site_assets.yard,
    "Range": site_assets.mountains,
    "Barrier": site_assets.barrier,
    "TransferBridge": transfer.build,
}
keys = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else list(REG)
REV.mkdir(parents=True, exist_ok=True)
for key in keys:
    s = reset()
    s.name = "Lookdev / " + key
    c = group("ASSET | " + key)
    target, r, view = REG[key](c)
    c.asset_mark()
    s.frame_set(1)
    cycles(s, 36)
    review_stage(s, c, target, r, view)
    s.camera.data.clip_end = max(1500, r * 10)
    meshes = [o for o in c.all_objects if o.type == "MESH"]
    dg = bpy.context.evaluated_depsgraph_get()
    tri = 0
    for o in meshes:
        me = o.evaluated_get(dg).data
        me.calc_loop_triangles()
        tri += len(me.loop_triangles)
    info = {
        "asset": key,
        "objects": len(c.all_objects),
        "mesh_objects": len(meshes),
        "unique_meshes": len({o.data for o in meshes}),
        "evaluated_mesh_triangles": tri,
        "chain_links": sum(o.get("fabricated_links", 0) for o in meshes),
        "visible_load_fragments": sum(o.get("cargo_fragment", 0) for o in meshes),
    }
    if key == "ThermalPlant":
        info.update(
            source_mesh_records=c["upstream_mesh_records"],
            source_named_assemblies=c["upstream_assemblies"],
        )
    (REV / (key + ".json")).write_text(json.dumps(info, indent=2))
    print("ASSET_METRICS", info, flush=True)
    s.render.filepath = "//../review/" + key + ".jpg"
    s.render.image_settings.file_format = "JPEG"
    save(AS / (key + ".blend"))
    snapshot(s, REV / (key + ".jpg"))
    if key in ("Hauler", "TowerCrane", "ServiceHall"):
        clay = mat("Clay / warm grey", (0.46, 0.48, 0.47), 0, 0.66)
        s.view_layers[0].material_override = clay
        s.cycles.samples = 20
        s.render.resolution_percentage = 70
        snapshot(s, REV / (key + "-clay.jpg"))
