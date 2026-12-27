#!/usr/bin/env python3
"""Generate and verify SHA256SUMS manifests and check ZIP archives for path traversal."""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from verify_release import compute_sha256


def check_zip_safety(path: Path) -> List[str]:
    """Return a list of unsafe member paths (absolute or parent traversal)."""
    unsafe: List[str] = []
    with zipfile.ZipFile(path, "r") as zf:
        for info in zf.infolist():
            name = info.filename.replace("\\", "/")
            if name.startswith("/") or name.startswith("../") or "/../" in name or name == "..":
                unsafe.append(info.filename)
    return unsafe


def generate_sums(directory: Path, pattern: str = "*.zip") -> List[Tuple[str, str, int]]:
    rows: List[Tuple[str, str, int]] = []
    for item in sorted(directory.glob(pattern)):
        if item.is_file():
            rows.append((item.name, compute_sha256(item), item.stat().st_size))
    return rows


def format_sums(rows: List[Tuple[str, str, int]]) -> str:
    return "\n".join(f"{digest}  {name}" for name, digest, _ in rows) + ("\n" if rows else "")


def parse_sums(text: str) -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) == 2:
            mapping[parts[1].strip()] = parts[0].strip().lower()
    return mapping


def verify_directory(directory: Path, sums_path: Path) -> Tuple[int, int, List[str]]:
    expected = parse_sums(sums_path.read_text(encoding="utf-8"))
    passed = 0
    failed = 0
    errors: List[str] = []
    for name, exp_digest in expected.items():
        target = directory / name
        if not target.is_file():
            failed += 1
            errors.append(f"MISSING: {name}")
            continue
        actual = compute_sha256(target)
        if actual.lower() != exp_digest:
            failed += 1
            errors.append(f"MISMATCH: {name} (expected {exp_digest[:12]}..., got {actual[:12]}...)")
            continue
        if zipfile.is_zipfile(target):
            bad = check_zip_safety(target)
            if bad:
                failed += 1
                errors.append(f"UNSAFE ZIP ENTRIES in {name}: {bad[:3]}")
                continue
        passed += 1
    return passed, failed, errors


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Generate or verify SHA256SUMS for release archives.")
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="Generate SHA256SUMS for a directory of archives")
    g.add_argument("directory", type=Path)
    g.add_argument("--pattern", default="*.zip")
    g.add_argument("--out", type=Path, default=None)
    g.add_argument("--json", action="store_true", dest="as_json")

    v = sub.add_parser("verify", help="Verify archives against a SHA256SUMS file")
    v.add_argument("directory", type=Path)
    v.add_argument("--sums", type=Path, required=True)
    return p.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    if args.cmd == "generate":
        rows = generate_sums(args.directory, args.pattern)
        out_text = (
            json.dumps(
                [{"file": n, "sha256": d, "bytes": s} for n, d, s in rows],
                indent=2,
            )
            + "\n"
            if args.as_json
            else format_sums(rows)
        )
        if args.out:
            args.out.write_text(out_text, encoding="utf-8")
        else:
            sys.stdout.write(out_text)
        return 0

    passed, failed, errors = verify_directory(args.directory, args.sums)
    print(f"Verified: {passed} passed, {failed} failed")
    for err in errors:
        print(f"  - {err}", file=sys.stderr)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
