"""Show milestone frames from a background Blender render without touching the user's viewport."""

import os, re, subprocess, sys, time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
log = Path(sys.argv[1])
pid = int(sys.argv[2])
board = root / "src/progress_board.py"
last = -1


def update(*args):
    subprocess.run([sys.executable, str(board), *map(str, args)], check=True)


with log.open(errors="replace") as f:
    for _ in range(2400):
        lines = f.readlines()
        nums = [int(m.group(1)) for line in lines if (m := re.search(r"Append frame (\d+)", line))]
        frame = max(nums, default=-1)
        if (root / "renders/03-quarry.png").exists() and last < 0:
            update("blocking")
            last = 0
        if frame > 0 and (bucket := frame // 24) > last and bucket < 5:
            update("rendering", bucket * 24)
            last = bucket
        try:
            os.kill(pid, 0)
            alive = True
        except ProcessLookupError:
            alive = False
        # A detached Blender may be a zombie momentarily after writing its trailer.
        stat = Path(f"/proc/{pid}/stat")
        ended = (
            (not alive)
            or (stat.exists() and ") Z " in stat.read_text())
            or any("Blender quit" in line for line in lines)
        )
        if ended:
            video = root / "renders/NorthPass-preview.mp4"
            if video.is_file():
                r = subprocess.run(["gst-discoverer-1.0", str(video)], capture_output=True, text=True)
                if r.returncode == 0 and re.search(r"0:00:05\.0+", r.stdout):
                    update("final")
            break
        time.sleep(2)
