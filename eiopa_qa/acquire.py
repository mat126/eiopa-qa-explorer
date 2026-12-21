"""Acquisition of the source file as a dated, hashed snapshot.

Block 1 works with a file downloaded manually from the EIOPA website. The file is
copied into ``data/raw/`` as ``eiopa-qa_<date>_<hash8>.xlsx`` and recorded in
``data/raw/manifest.json``. A file identical to an existing snapshot is not copied again.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from datetime import date
from pathlib import Path


def file_sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(raw_dir) -> dict:
    p = Path(raw_dir) / "manifest.json"
    if p.exists():
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return {"snapshots": []}


def snapshot_source(source, raw_dir, acquired_on: str | None = None, source_url: str | None = None) -> dict:
    """Copy ``source`` into ``raw_dir`` and return its manifest entry.

    ``acquired_on`` (ISO date) defaults to today. If a snapshot with the same hash
    already exists, that entry is returned and nothing is copied.
    """
    source, raw_dir = Path(source), Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    digest = file_sha256(source)
    manifest = load_manifest(raw_dir)
    for entry in manifest["snapshots"]:
        if entry["sha256"] == digest:
            return {**entry, "already_present": True}
    acquired_on = acquired_on or date.today().isoformat()
    name = f"eiopa-qa_{acquired_on}_{digest[:8]}.xlsx"
    target = raw_dir / name
    if source.resolve() != target.resolve():
        shutil.copy2(source, target)
    entry = {"file": name, "sha256": digest, "acquired_on": acquired_on,
             "size_bytes": target.stat().st_size, "original_name": source.name,
             "source_url": source_url}
    manifest["snapshots"].append(entry)
    manifest["snapshots"].sort(key=lambda e: (e["acquired_on"], e["file"]))
    with open(raw_dir / "manifest.json", "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
    return {**entry, "already_present": False}
