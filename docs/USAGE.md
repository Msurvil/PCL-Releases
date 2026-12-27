# Release Archive Usage & Verification Guide

This document describes the recommended workflow for archiving, indexing, and verifying PCL2 release packages stored in this repository.

## 1. Archiving Workflow

1. Download the official release package from the upstream release channel.
2. Compute its SHA-256 digest using `scripts/verify_release.py`.
3. Inspect the archive entries (`--list`) to confirm the directory structure before storing.
4. Create a tagged GitHub Release (e.g. `v2.14.0.0`) and attach the zip asset.
5. Update `CHANGELOG.md` and `manifests/releases.json` with the tag, filename, byte size, and SHA-256 checksum.

## 2. Verifying a Downloaded Package

```bash
python scripts/verify_release.py PCL-2.14.0.0.zip --list
python scripts/verify_release.py PCL-2.14.0.0.zip --expect <64-hex-sha256>
```

## 3. Generating & Validating SHA256SUMS

```bash
python scripts/release_manifest.py generate ./downloads --out SHA256SUMS.txt
python scripts/release_manifest.py verify ./downloads --sums SHA256SUMS.txt
```

## 4. Supported Archive Checks

- Streaming SHA-256 hashing in 1 MiB chunks (constant memory usage regardless of archive size)
- Non-extracting ZIP central-directory inspection (`zipfile.ZipFile.infolist()`)
- Path-traversal safety check (`..` or absolute paths inside ZIP entries)
- Deterministic `SHA256SUMS.txt` generation sorted by filename
