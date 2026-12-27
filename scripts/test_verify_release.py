import tempfile
import unittest
import zipfile
from pathlib import Path

from verify_release import compute_sha256, inspect_zip, verify_file


class TestVerifyRelease(unittest.TestCase):
    def test_sha256_and_zip_inspect(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            zp = Path(td) / "sample.zip"
            with zipfile.ZipFile(zp, "w") as zf:
                zf.writestr("hello.txt", "pcl release archive")

            digest = compute_sha256(zp)
            self.assertEqual(len(digest), 64)

            _, ok = verify_file(zp, digest.upper())
            self.assertTrue(ok)

            _, bad = verify_file(zp, "0" * 64)
            self.assertFalse(bad)

            entries = inspect_zip(zp)
            self.assertEqual(entries, [("hello.txt", len("pcl release archive"))])


if __name__ == "__main__":
    unittest.main()
