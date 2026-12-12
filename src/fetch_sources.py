"""Download only the public inputs named in the production manifests; no account required."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import hashlib
from http.client import IncompleteRead
import json
from pathlib import Path
import tempfile
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {
    "dl.polyhaven.org": "/file/ph-assets/",
    "s3.amazonaws.com": "/elevation-tiles-prod/terrarium/",
    "huggingface.co": "/datasets/allenai/objaverse/resolve/",
}


@dataclass(frozen=True)
class Input:
    path: Path
    url: str
    size: int
    digest: str


def inputs(root=ROOT, group="all"):
    def read(name):
        return json.loads((root / "sources" / name).read_text(encoding="utf-8"))

    records = [r for r in read("community.json") if group == "all" or r["key"] == "haul_truck"]
    for asset in read("polyhaven.json"):
        if group == "all" or asset["slug"] == "rock_boulder_cracked":
            records.extend(asset["files"])
    if group == "all":
        records.extend(read("dem/tiles.json"))
    seen = set()
    for r in records:
        rel = Path(r["path"])
        dest = (root / rel).resolve()
        if (
            rel.is_absolute()
            or ".." in rel.parts
            or rel.parts[:2] not in {("sources", "geometry"), ("sources", "maps"), ("sources", "dem")}
            or not dest.is_relative_to(root / "sources")
            or rel in seen
        ):
            raise ValueError(f"Unexpected manifest path: {rel}")
        url = r.get("mirror") or r["url"]
        parts = urlsplit(url)
        if (
            parts.scheme != "https"
            or parts.netloc not in ALLOWED
            or not parts.path.startswith(ALLOWED[parts.netloc])
        ):
            raise ValueError(f"Unexpected source: {url}")
        seen.add(rel)
        yield Input(dest, url, int(r["bytes"]), r["sha256"])


def matches(path, item):
    if not path.is_file() or path.stat().st_size != item.size:
        return False
    sha = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest() == item.digest


def obtain(item, verify=False):
    if matches(item.path, item):
        return "cached"
    if verify:
        raise ValueError(f"Missing or different from the production manifest: {item.path.name}")
    item.path.parent.mkdir(parents=True, exist_ok=True)
    last = None
    for attempt in range(3):
        # A fresh request on retry also gets a new public CDN redirect for large GLBs.
        url = item.url + ("?download=true" if urlsplit(item.url).netloc == "huggingface.co" else "")
        req = Request(
            url, headers={"User-Agent": "NorthPass-Blender/1.0", "Accept-Encoding": "identity"}
        )
        with tempfile.NamedTemporaryFile(dir=item.path.parent, suffix=".part", delete=False) as tmp:
            partial = Path(tmp.name)
        try:
            with urlopen(req, timeout=35) as src, partial.open("wb") as dst:
                count = 0
                digest = hashlib.sha256()
                for block in iter(lambda: src.read(512 * 1024), b""):
                    count += len(block)
                    if count > item.size:
                        raise ValueError("File exceeds manifest size")
                    dst.write(block)
                    digest.update(block)
            # Verify the stream before publishing it, without reading the file twice.
            if count != item.size or digest.hexdigest() != item.digest:
                raise ValueError("SHA-256 or size differs from the manifest")
            partial.replace(item.path)
            print("Downloaded", item.path.name, flush=True)
            return "downloaded"
        except (OSError, ValueError, IncompleteRead) as exc:
            last = exc
        finally:
            partial.unlink(missing_ok=True)
        if attempt < 2:
            time.sleep(attempt + 1)
    raise RuntimeError(f"{item.path.name}: {last}. Expected {item.digest}; source: {item.url}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify", action="store_true", help="Check existing files without using the network."
    )
    parser.add_argument("--group", choices=["all", "hauler"], default="all")
    args = parser.parse_args()
    files = list(inputs(group=args.group))
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda item: obtain(item, args.verify), files))
    print(
        f"Verified {len(files)} inputs ({sum(i.size for i in files):,} bytes), {results.count('downloaded')} downloaded."
    )


if __name__ == "__main__":
    main()
