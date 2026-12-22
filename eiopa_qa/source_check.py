"""Check whether EIOPA has published a new export, without downloading it.

A HEAD request returns ``Last-Modified``, ``ETag`` and ``Content-Length`` (when the
server sends them). They are compared with the previous check, stored in
``data/raw/source_check.json``, and with the size of the latest snapshot.

The answer is only a hint: a regenerated file can change these headers without any new
Q&A. The pipeline decides on the content (see :mod:`eiopa_qa.acquire`).
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

HEADERS = ("Last-Modified", "ETag", "Content-Length", "Content-Type")
USER_AGENT = "eiopa-qa-explorer (+https://github.com/mat126/eiopa-qa-explorer)"
RETRY_STATUS = (429, 503)          # "too many requests", "unavailable": the server asks to wait


class SourceRefused(Exception):
    """The server keeps answering 429/503 (or 403) after the retries."""


def _wait_seconds(retry_after, attempt: int, cap: float) -> float:
    """Seconds from a Retry-After header (seconds or HTTP date), else 30 s, 60 s, ..."""
    if retry_after:
        try:
            return min(float(retry_after), cap)
        except ValueError:
            try:
                delta = (parsedate_to_datetime(retry_after) - datetime.now(timezone.utc)).total_seconds()
                return min(max(delta, 0), cap)
            except (TypeError, ValueError):
                pass
    return min(30.0 * attempt, cap)


def open_url(url: str, method: str = "GET", timeout: float = 60, attempts: int = 3,
             max_wait: float = 120, sleep=time.sleep):
    """``urlopen`` that honours Retry-After on 429/503 and raises SourceRefused if they persist."""
    req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
    for attempt in range(1, attempts + 1):
        try:
            return urllib.request.urlopen(req, timeout=timeout)      # uses the system proxy settings
        except urllib.error.HTTPError as exc:
            if exc.code == 403:
                raise SourceRefused(f"HTTP 403 from {url}") from exc
            if exc.code not in RETRY_STATUS:
                raise
            if attempt == attempts:
                raise SourceRefused(f"HTTP {exc.code} from {url} after {attempts} attempts") from exc
            sleep(_wait_seconds(exc.headers.get("Retry-After"), attempt, max_wait))


def head(url: str, timeout: float = 30, **retry) -> dict:
    with open_url(url, method="HEAD", timeout=timeout, **retry) as resp:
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


def check_source(url: str, raw_dir, save: bool = True, timeout: float = 30, **retry) -> dict:
    raw_dir = Path(raw_dir)
    state_path = raw_dir / "source_check.json"
    previous = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else None
    manifest_path = raw_dir / "manifest.json"
    snapshots = json.loads(manifest_path.read_text(encoding="utf-8"))["snapshots"] if manifest_path.exists() else []
    current = head(url, timeout, **retry)
    current["checked_at"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    result = compare(current, previous and previous.get("headers"), snapshots[-1] if snapshots else None)
    if save:
        raw_dir.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps({"headers": current, "verdict": result["verdict"]}, indent=2),
                              encoding="utf-8")
    return {"headers": current, **result}
