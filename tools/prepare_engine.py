"""Rebuild the plant mesh archive from the exact upstream commit (Git and Node 22.13+)."""

import argparse
import gzip
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "33d59e3e0b6808477b7815800aa2a1599b4c79bb"
URL = "https://github.com/nova-fable/planet-engine.git"
# Hash the uncompressed stream, so gzip implementation changes do not matter.
SHA256 = "1cec3c6d0be61b65261df3b61559f81f63ecd89dbbf0f4f1eaaedd018bc16ee1"
TARGET = ROOT / "sources/geometry/engine-meshes.json.gz"


def valid(path):
    try:
        with gzip.open(path) as f:
            sha = hashlib.sha256()
            for block in iter(lambda: f.read(1024 * 1024), b""):
                sha.update(block)
            return sha.hexdigest() == SHA256
    except (OSError, EOFError):
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Check the generated archive offline.")
    args = parser.parse_args()
    if valid(TARGET):
        print("Verified plant geometry:", SHA256)
        return
    if args.verify:
        raise SystemExit("Missing or changed plant geometry. Run python3 tools/prepare_engine.py first.")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=TARGET.parent) as d:
        tmp = Path(d)
        repo = tmp / "upstream"
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "fetch", "-q", "--depth=1", URL, COMMIT], check=True)
        subprocess.run(["git", "-C", str(repo), "checkout", "-q", "--detach", COMMIT], check=True)
        export = ROOT / "src/extract_engine.mjs"
        archive = tmp / "mesh.json.gz"
        with archive.open("wb") as out:
            subprocess.run(
                [
                    "node",
                    "--permission",
                    f"--allow-fs-read={repo}",
                    f"--allow-fs-read={export}",
                    "--experimental-default-type=module",
                    str(export),
                    str(repo),
                ],
                stdout=out,
                check=True,
            )
        if not valid(archive):
            raise SystemExit("Plant export differs from the production geometry. Nothing was installed.")
        archive.replace(TARGET)
    print("Verified plant geometry:", SHA256)


if __name__ == "__main__":
    main()
