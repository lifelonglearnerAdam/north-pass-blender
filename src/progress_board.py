"""Update the read-only visual board in the dedicated Blender window (system Python + Pillow)."""

from pathlib import Path
import os, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageOps

p = Path(__file__).resolve().parents[1]
rev = p / "review"
mode = sys.argv[1] if len(sys.argv) > 1 else "assets"
w, h = 1400, 500
fontpath = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size):
    try:
        return ImageFont.truetype(fontpath, size)
    except OSError:
        return ImageFont.load_default(size=size)


def tile(bg, name, rect, cover=False):
    im = Image.open(name).convert("RGB")
    x, y, w, h = rect
    if cover:
        im = ImageOps.fit(im, (w, h), method=Image.Resampling.LANCZOS)
    else:
        im.thumbnail((w, h), Image.Resampling.LANCZOS)
    bg.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2))


def board():
    out = Image.new("RGB", (w, h), "#111922")
    d = ImageDraw.Draw(out)
    d.rectangle((0, 0, 9, h), fill="#e3984b")
    label = {
        "assets": "01   /   ASSET LOOKDEV",
        "ore": "ORE STUDY   /   SAME LIGHT, ONE VARIABLE",
        "blocking": "02   /   CAMERA + LIGHTING",
        "rendering": "03   /   RENDERING",
        "final": "04   /   FINAL RENDER",
    }[mode]
    d.text((30, 16), "NORTH PASS     /     " + label, font=font(25), fill="#f0ece3")
    d.line((30, 62, w - 24, 62), fill="#675b4f")
    if mode == "assets":
        for i, k in enumerate(("Hauler", "ServiceHall", "ThermalPlant")):
            x = 26 + i * 461
            tile(out, rev / (k + ".jpg"), (x, 77, 446, 346))
            meta = json.loads((rev / (k + ".json")).read_text())
            d.text(
                (x + 8, 431),
                f"{k}    /    {meta['evaluated_mesh_triangles']:,} triangles",
                font=font(18),
                fill="#f0e8dd",
            )
    else:
        if mode == "ore":
            study = rev / "ore-study"
            variants = json.loads((study / "settings.json").read_text())["variants"]
            pairs = [
                (study / q["image"], f"{label}    /    Frost {q['frost']:g}")
                for label, q in zip("AB", variants)
            ]
        else:
            names = ([] if mode == "rendering" else [Path(x) for x in sys.argv[2:]]) or [
                p / "renders/01-cab.png",
                p / "renders/03-quarry.png",
            ]
            pairs = zip(names, ["01    /    Cab and running gear", "120    /    Works reveal"])
        for i, (name, lab) in enumerate(pairs):
            x = 26 + i * 687
            tile(out, name, (x, 75, 675, 345))
            d.text((x + 5, 428), lab, font=font(20), fill="#f0e8dd")
    if mode == "rendering":
        n = int(sys.argv[2])
        d.text((1020, 21), f"{n:03d} / 120 FRAMES", font=font(19), fill="#f0e8dd")
        d.rectangle((1235, 27, 1360, 37), fill="#3b4852")
        d.rectangle((1235, 27, 1235 + 125 * n // 120, 37), fill="#e3984b")
    d.text((30, 473), "BLENDER   /   CYCLES   |   ART DEPARTMENT", font=font(13), fill="#9caebc")
    tmp = rev / "live-progress.next.jpg"
    out.save(tmp, quality=94)
    os.replace(tmp, rev / "live-progress.jpg")
    print("Updated", mode, flush=True)


def contact():
    names = [
        "Hauler",
        "ServiceHall",
        "TowerCrane",
        "ThermalPlant",
        "ProcessYard",
        "TransferBridge",
        "Range",
        "Barrier",
    ]
    out = Image.new("RGB", (1440, 910), "#101821")
    d = ImageDraw.Draw(out)
    d.text((24, 17), "NORTH PASS   /   ASSET REGISTER", font=font(32), fill="white")
    for i, k in enumerate(names):
        x = i % 4 * 360
        y = 80 + i // 4 * 407
        tile(out, rev / (k + ".jpg"), (x + 4, y + 4, 352, 266))
        meta = json.loads((rev / (k + ".json")).read_text())
        d.text((x + 12, y + 283), k, font=font(22), fill="white")
        d.text(
            (x + 12, y + 319),
            f"{meta['mesh_objects']:,} meshes  /  {meta['evaluated_mesh_triangles']:,} tris",
            font=font(17),
            fill="#d7af80",
        )
        d.line((x + 10, y + 365, x + 345, y + 365), fill="#4a5260")
    out.save(rev / "asset-register.jpg", quality=94)


if __name__ == "__main__":
    board()
    if mode == "assets":
        contact()
