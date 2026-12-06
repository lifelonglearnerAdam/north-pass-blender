"""Reassemble the supplied public terrain tiles (Python, numpy, Pillow)."""

from pathlib import Path
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parents[1] / "sources/dem"
rows = []
for y in range(2885, 2888):
    row = []
    for x in range(1323, 1327):
        rgb = np.asarray(Image.open(root / f"13-{x}-{y}.png").convert("RGB"), dtype=np.float32)
        row.append(rgb[:, :, 0] * 256 + rgb[:, :, 1] + rgb[:, :, 2] / 256 - 32768)
    rows.append(np.hstack(row))
np.save(root / "rainier.npy", np.vstack(rows).astype(np.float32))
