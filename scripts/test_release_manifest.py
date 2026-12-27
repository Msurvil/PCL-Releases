import tempfile
import unittest
import zipfile
from pathlib import Path

from release_manifest import (
    check_zip_safety,
    format_sums,
    generate_sums,
    parse_sums,
    verify_directory,
)


class TestReleaseManifest(unittest.TestCase):
    def test_generate_and_verify_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            zp = root / "PCL-sample.zip"
            with zipfile.ZipFile(zp, "w") as zf:
                zf.writestr("PCL/readme.txt", "ok")

            rows = generate_sums(root)
            self.assertEqual(len(rows), 1)
            sums_file = root / "SHA256SUMS.txt"
            sums_file.write_text(format_sums(rows), encoding="utf-8")

            parsed = parse_sums(sums_file.read_text(encoding="utf-8"))
            self.assertIn("PCL-sample.zip", parsed)

            passed, failed, errors = verify_directory(root, sums_file)
            self.assertEqual((passed, failed, errors), (1, 0, []))

    def test_detects_zip_slip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            zp = Path(td) / "evil.zip"
            with zipfile.ZipFile(zp, "w") as zf:
                zf.writestr("../escape.txt", "bad")
            unsafe = check_zip_safety(zp)
            self.assertEqual(unsafe, ["../escape.txt"])


if __name__ == "__main__":
    unittest.main()
