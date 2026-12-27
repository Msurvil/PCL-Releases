#!/usr/bin/env python3
"""Zero-dependency SHA-256 and ZIP inspection helper for release archives."""

from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path
from typing import List, Optional, Tuple


def compute_sha256(path: Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def inspect_zip(path: Path) -> List[Tuple[str, int]]:
    with zipfile.ZipFile(path, "r") as zf:
        return [(info.filename, info.file_size) for info in zf.infolist()]


def verify_file(path: Path, expected_sha256: Optional[str] = None) -> Tuple[str, bool]:
    digest = compute_sha256(path)
    if expected_sha256 is None:
        return digest, True
    return digest, digest.lower() == expected_sha256.strip().lower()


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Verify release archive SHA-256 and list ZIP entries.")
    p.add_argument("archive", type=Path, help="Path to release archive file")
    p.add_argument("--expect", default=None, help="Expected SHA-256 hex digest")
    p.add_argument("--list", action="store_true", dest="list_zip", help="List ZIP contents")
    return p.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    if not args.archive.is_file():
        print(f"File not found: {args.archive}", file=sys.stderr)
        return 2

    digest, ok = verify_file(args.archive, args.expect)
    print(f"file:   {args.archive.name}")
    print(f"size:   {args.archive.stat().st_size} bytes")
    print(f"sha256: {digest}")
    if args.expect is not None:
        print(f"match:  {'OK' if ok else 'MISMATCH'}")

    if args.list_zip and zipfile.is_zipfile(args.archive):
        entries = inspect_zip(args.archive)
        print(f"entries ({len(entries)}):")
        for name, size in entries:
            print(f"  {size:>10d}  {name}")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
