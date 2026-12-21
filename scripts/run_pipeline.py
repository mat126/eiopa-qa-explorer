"""Run the pipeline on an EIOPA Q&A Excel export.

Example:
    python scripts/run_pipeline.py --source eiopa-qa.xlsx
    python scripts/run_pipeline.py --source eiopa-qa.xlsx --acquired-on 2026-12-21
"""
import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from eiopa_qa.normalize import SourceStructureError  # noqa: E402
from eiopa_qa.pipeline import run_pipeline  # noqa: E402
from eiopa_qa.validate import ValidationError  # noqa: E402


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--source", required=True, help="Path of the eiopa-qa.xlsx file downloaded from EIOPA")
    p.add_argument("--repo-dir", default=str(REPO), help="Repository root (default: this repository)")
    p.add_argument("--acquired-on", default=None, help="Acquisition date YYYY-MM-DD (default: today)")
    p.add_argument("--overrides", default=None, help="Overrides file (default: data/overrides/overrides.json)")
    p.add_argument("--no-evaluation", action="store_true", help="Skip the held-out evaluation")
    a = p.parse_args(argv)
    try:
        s = run_pipeline(a.source, a.repo_dir, acquired_on=a.acquired_on, overrides_path=a.overrides,
                         evaluate=not a.no_evaluation)
    except (SourceStructureError, ValidationError) as exc:
        print(f"STOPPED: {exc}", file=sys.stderr)
        return 2
    if s["snapshot"].get("same_content"):
        print("The file differs from the latest snapshot only in its bytes: same Q&As, no new snapshot.")
    elif s["snapshot"].get("already_present"):
        print("This file is already in data/raw: no new snapshot.")
    print(json.dumps({"snapshot": s["snapshot"]["file"], "counts": s["counts"],
                      "changes": s["changes"]["counts"] if s["changes"] else None,
                      "checks_passed": s["checks"]["passed"], "outputs": s["outputs"]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
