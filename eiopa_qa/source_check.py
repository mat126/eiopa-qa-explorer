"""Check whether EIOPA has published a new export, without downloading it.

A HEAD request returns ``Last-Modified``, ``ETag`` and ``Content-Length`` (when the
server sends them). They are compared with the previous check, stored in
``data/raw/source_check.json``, and with the size of the latest snapshot.

The answer is only a hint: a regenerated file can change these headers without any new
Q&A. The pipeline decides on the content (see :mod:`eiopa_qa.acquire`).
"""
from __future__ import annotations

import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HEADERS = ("Last-Modified", "ETag", "Content-Length", "Content-Type")


def head(url: str, timeout: float = 30) -> dict:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "eiopa-qa-explorer"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:      # uses the system proxy settings
        return {h: resp.headers.get(h) for h in HEADERS} | {"status": resp.status, "final_url": resp.geturl()}


def compare(current: dict, previous: dict | None, latest_snapshot: dict | None) -> dict:
    """Verdict: 'changed', 'unchanged' or 'unknown', with the reasons."""
    reasons, same = [], []
    if previous:
        for h in ("ETag", "Last-Modified", "Content-Length"):
            if current.get(h) and previous.get(h):
                (same if current[h] == previous[h] else reasons).append(
                    f"{h}: {previous[h]} -> {current[h]}" if current[h] != previous[h] else h)
    if latest_snapshot and current.get("Content-Length"):
        if int(current["Content-Length"]) != int(latest_snapshot["size_bytes"]):
            reasons.append(f"size {current['Content-Length']} bytes, latest snapshot "
                           f"{latest_snapshot['size_bytes']} bytes")
        else:
            same.append("size equal to the latest snapshot")
    if reasons:
        verdict = "changed"
    elif same:
        verdict = "unchanged"
    else:
        verdict = "unknown"
    return {"verdict": verdict, "reasons": reasons, "same": same}


def check_source(url: str, raw_dir, save: bool = True, timeout: float = 30) -> dict:
    raw_dir = Path(raw_dir)
    state_path = raw_dir / "source_check.json"
    previous = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else None
    manifest_path = raw_dir / "manifest.json"
    snapshots = json.loads(manifest_path.read_text(encoding="utf-8"))["snapshots"] if manifest_path.exists() else []
    current = head(url, timeout)
    current["checked_at"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    result = compare(current, previous and previous.get("headers"), snapshots[-1] if snapshots else None)
    if save:
        raw_dir.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps({"headers": current, "verdict": result["verdict"]}, indent=2),
                              encoding="utf-8")
    return {"headers": current, **result}
