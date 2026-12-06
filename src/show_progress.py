"""UI only. Used on a new, dedicated NorthPass window; never changes a user's other project."""

from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
expected = Path(bpy.data.filepath)
allowed = {root / "shot/NorthPass.blend", root / "assets/Hauler.blend"}


def visual_board():
    if bpy.app.background or expected not in allowed or Path(bpy.data.filepath) != expected:
        return None
    if not (root / "review/live-progress.jpg").is_file():
        print("Generate a board first: python src/progress_board.py assets (or ore).")
        return None
    win = bpy.context.window_manager.windows[0]
    screen = win.screen
    main = max(
        (a for a in screen.areas if a.type == "VIEW_3D"), key=lambda a: a.width * a.height, default=None
    )
    if not main:
        return None
    with bpy.context.temp_override(window=win, screen=screen, area=main):
        bpy.ops.screen.area_split(direction="HORIZONTAL", factor=0.46)
    panes = sorted([a for a in screen.areas if a.type == "VIEW_3D"], key=lambda a: a.y)
    if len(panes) < 2:
        return None
    board = panes[0]
    board.type = "IMAGE_EDITOR"
    im = bpy.data.images.load(str(root / "review/live-progress.jpg"), check_existing=True)
    im.name = "NORTH PASS | LIVE LOOKDEV"
    board.spaces.active.image = im
    board.spaces.active.show_region_ui = False
    view = panes[-1].spaces.active
    view.shading.type = "SOLID"
    view.shading.color_type = "MATERIAL"
    view.region_3d.view_perspective = "CAMERA"
    view.region_3d.view_camera_zoom = 8
    view.overlay.show_overlays = False
    view.clip_end = 6500

    def fit():
        if Path(bpy.data.filepath) != expected:
            return None
        if board.type == "IMAGE_EDITOR":
            reg = next((r for r in board.regions if r.type == "WINDOW"), None)
            if reg:
                with bpy.context.temp_override(window=win, screen=screen, area=board, region=reg):
                    bpy.ops.image.view_all(fit_view=True)
        return None

    bpy.app.timers.register(fit, first_interval=0.6)
    # Only refresh our one preview image when its file was replaced. No scene changes or view resets.
    state = [(root / "review/live-progress.jpg").stat().st_mtime_ns]

    def refresh():
        if Path(bpy.data.filepath) != expected:
            return None
        try:
            current = (root / "review/live-progress.jpg").stat().st_mtime_ns
            if current != state[0] and bpy.data.images.get("NORTH PASS | LIVE LOOKDEV") == im:
                im.reload()
                state[0] = current
                for a in screen.areas:
                    if a.type == "IMAGE_EDITOR" and a.spaces.active.image == im:
                        a.tag_redraw()
        except (OSError, ReferenceError):
            return None
        return 2.0

    bpy.app.timers.register(refresh, first_interval=2.0)
    print("NORTH PASS | live progress board ready", flush=True)
    return None


if not bpy.app.background:
    bpy.app.timers.register(visual_board, first_interval=1.2)
