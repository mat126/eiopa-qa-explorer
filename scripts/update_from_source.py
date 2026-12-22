"""Check EIOPA, download the Q&A export if it may have changed, and run the pipeline.

The same command is used by the scheduled GitHub workflow (.github/workflows/update.yml)
and can be run by hand.

Example:
    python scripts/update_from_source.py
    python scripts/update_from_source.py --force          # download even if the headers look unchanged
    python scripts/update_from_source.py --source data/incoming/eiopa-qa.xlsx   # file downloaded by hand

Exit code 0: done (new snapshot or nothing to do); 2: the pipeline stopped (structure or
checks); 3: the source could not be reached or downloaded; 4: the site refused the request
(HTTP 429/503 after the retries, or 403).

When the environment variable GITHUB_OUTPUT is set (GitHub Actions), the script writes
``new_snapshot=true|false`` and, for a new snapshot, ``snapshot=<file name>`` to it.
"""
import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from eiopa_qa.config import load_config  # noqa: E402
from eiopa_qa.normalize import SourceStructureError  # noqa: E402
from eiopa_qa.pipeline import run_pipeline  # noqa: E402
from eiopa_qa.source_check import SourceRefused, check_source, open_url  # noqa: E402
from eiopa_qa.validate import ValidationError  # noqa: E402


def skip_download(check: dict) -> bool:
    """Skip only when ETag or Last-Modified are unchanged.

    An equal size alone is not enough: a different file can have the same size.
    """
    return check["verdict"] == "unchanged" and any(
        s in ("ETag", "Last-Modified") for s in check["same"])


def download(url: str, target: Path, timeout: float = 120, **retry) -> Path:
    with open_url(url, timeout=timeout, **retry) as resp, open(target, "wb") as out:
        shutil.copyfileobj(resp, out)
    if target.stat().st_size == 0:
        raise OSError("empty download")
    return target


def write_outputs(values: dict) -> None:
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            for k, v in values.items():
                f.write(f"{k}={v}\n")


def _process(source: Path, repo: Path, a):
    """Run the pipeline; return its summary, or exit code 2 if it stopped."""
    try:
        return run_pipeline(source, repo, acquired_on=a.acquired_on, evaluate=not a.no_evaluation)
    except (SourceStructureError, ValidationError) as exc:
        print(f"STOPPED: {exc}", file=sys.stderr)
        return 2


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--repo-dir", default=str(REPO))
    p.add_argument("--url", default=None, help="Default: download_url in config/settings.json")
    p.add_argument("--force", action="store_true", help="Download even if the headers look unchanged")
    p.add_argument("--source", default=None, help="Use this file instead of downloading (no source check)")
    p.add_argument("--acquired-on", default=None, help="Acquisition date YYYY-MM-DD (default: today)")
    p.add_argument("--no-evaluation", action="store_true", help="Skip the held-out evaluation")
    a = p.parse_args(argv)
    repo = Path(a.repo_dir)
    url = a.url or load_config(repo / "config").settings["source"]["download_url"]

    if a.source:
        s = _process(Path(a.source), repo, a)
        if isinstance(s, int):
            return s
    else:
        try:
            check = check_source(url, repo / "data" / "raw", save=True)
        except SourceRefused as exc:
            print(f"Source check refused: {exc}", file=sys.stderr)
            return 4
        except Exception as exc:                   # network, proxy, other HTTP errors
            print(f"Source check failed: {exc}", file=sys.stderr)
            return 3
        print(f"Source check: {check['verdict']} {check['reasons'] or check['same']}")
        if skip_download(check) and not a.force:
            print("Headers unchanged: nothing to download.")
            write_outputs({"new_snapshot": "false"})
            return 0
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "eiopa-qa.xlsx"
            try:
                download(url, target)
            except SourceRefused as exc:
                print(f"Download refused: {exc}", file=sys.stderr)
                return 4
            except Exception as exc:
                print(f"Download failed: {exc}", file=sys.stderr)
                return 3
            s = _process(target, repo, a)
            if isinstance(s, int):
                return s

    snap = s["snapshot"]
    new = not snap.get("already_present")
    if new:
        print(f"New snapshot {snap['file']}: "
              + json.dumps(s["changes"]["counts"] if s["changes"] else s["counts"]))
        write_outputs({"new_snapshot": "true", "snapshot": snap["file"]})
    else:
        reason = "same Q&As in different bytes" if snap.get("same_content") else "file already in data/raw"
        print(f"No new snapshot ({reason}).")
        write_outputs({"new_snapshot": "false"})
    return 0


if __name__ == "__main__":
    sys.exit(main())
