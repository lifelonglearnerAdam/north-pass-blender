import hashlib
from http.client import IncompleteRead
from io import BytesIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from fetch_sources import Input, inputs, matches, obtain


class ProductionReceiptTests(unittest.TestCase):
    def test_manifest_covers_the_published_inputs(self):
        files = list(inputs())
        self.assertEqual(len(files), 78)
        self.assertEqual(sum(f.size for f in files), 229130442)
        self.assertTrue(all(len(bytes.fromhex(f.digest)) == 32 for f in files))
        self.assertEqual(sum(f.path.suffix == ".glb" for f in files), 3)
        self.assertEqual(sum(f.path.parent == ROOT / "sources/dem" for f in files), 12)
        self.assertEqual(len(list(inputs(group="hauler"))), 5)

    def test_offline_check_rejects_a_same_length_change(self):
        with tempfile.TemporaryDirectory() as w:
            f = Path(w) / "stone.bin"
            f.write_bytes(b"abc")
            item = Input(f, "https://example.invalid", 3, hashlib.sha256(b"abc").hexdigest())
            with patch("fetch_sources.urlopen", side_effect=AssertionError("network in offline mode")):
                self.assertEqual(obtain(item, verify=True), "cached")
                f.write_bytes(b"abd")
                self.assertFalse(matches(f, item))
                with self.assertRaisesRegex(ValueError, "Missing or different"):
                    obtain(item, verify=True)
                self.assertEqual(f.read_bytes(), b"abd")

    @patch("fetch_sources.time.sleep")
    @patch("fetch_sources.urlopen")
    def test_download_hashes_each_retry_independently(self, request, sleep):
        data = b"a" * (512 * 1024) + b"b"
        request.side_effect = [IncompleteRead(b"a"), BytesIO(data[:-1]), BytesIO(data)]
        with tempfile.TemporaryDirectory() as w:
            path = Path(w) / "rock.bin"
            item = Input(path, "https://example.invalid", len(data), hashlib.sha256(data).hexdigest())
            with patch("fetch_sources.matches", wraps=matches) as verify:
                self.assertEqual(obtain(item), "downloaded")
                verify.assert_called_once_with(path, item)
            self.assertEqual(sleep.call_count, 2)
            self.assertTrue(matches(path, item))
            self.assertEqual(list(path.parent.iterdir()), [path])

    @patch("fetch_sources.time.sleep")
    @patch("fetch_sources.urlopen")
    def test_bad_download_never_replaces_existing_file(self, request, sleep):
        request.side_effect = [BytesIO(b"abcd"), BytesIO(b""), BytesIO(b"abd")]
        with tempfile.TemporaryDirectory() as w:
            path = Path(w) / "rock.bin"
            path.write_bytes(b"old")
            item = Input(path, "https://example.invalid", 3, hashlib.sha256(b"abc").hexdigest())
            with self.assertRaisesRegex(RuntimeError, "SHA-256"):
                obtain(item)
            self.assertEqual(path.read_bytes(), b"old")
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_example_movie_and_artist_credits(self):
        b = (ROOT / "examples/north-pass.mp4").read_bytes()
        self.assertEqual(
            hashlib.sha256(b).hexdigest(),
            "8347cdabd959a8968601ff3727f2352fde9fd559e9aef9f052307c013dcb4506",
        )
        credits = (ROOT / "examples/CREDITS.txt").read_text(encoding="utf-8")
        for r in json.loads((ROOT / "sources/community.json").read_text(encoding="utf-8")):
            self.assertIn(r["creator"], credits)
        metrics = json.loads((ROOT / "examples/metrics.json").read_text(encoding="utf-8"))
        self.assertEqual(len(metrics), 8)
        truck = next(x for x in metrics if x["asset"] == "Hauler")
        self.assertEqual((truck["chain_links"], truck["visible_load_fragments"]), (1260, 264))


if __name__ == "__main__":
    unittest.main()
