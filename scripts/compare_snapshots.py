"""Compare two EIOPA Excel exports directly, without touching the repository outputs.

Example:
    python scripts/compare_snapshots.py old.xlsx new.xlsx --out changes.json
"""
import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from eiopa_qa.compare import compare_snapshots  # noqa: E402
from eiopa_qa.config import load_config  # noqa: E402
from eiopa_qa.ids import assign_record_keys  # noqa: E402
from eiopa_qa.normalize import normalize_records, read_source  # noqa: E402


def load(path, cfg):
    df, _ = read_source(path, cfg.settings["source"]["expected_columns"])
    recs = normalize_records(df, cfg)
    assign_record_keys(recs)
    return recs


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("old")
    p.add_argument("new")
    p.add_argument("--config-dir", default=str(REPO / "config"))
    p.add_argument("--out", default=None, help="Write the full list of changes to this JSON file")
    a = p.parse_args(argv)
    cfg = load_config(a.config_dir)
    changes = compare_snapshots(load(a.old, cfg), load(a.new, cfg))
    print(json.dumps(changes["counts"], indent=2))
    if a.out:
        Path(a.out).write_text(json.dumps(changes, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Changes written to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
