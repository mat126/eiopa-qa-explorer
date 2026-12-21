"""Build the stratified annotation sheet for the manual validation set (block 2).

Reads data/processed/qa_records.json (run the pipeline first) and writes
data/validation/validation_sample.xlsx. The seed makes the sample reproducible.

Example:
    python scripts/build_validation_sample.py --size 150 --seed 2026
"""
import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from eiopa_qa.config import load_config  # noqa: E402
from eiopa_qa.sampling import build_sample, write_sample  # noqa: E402


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--repo-dir", default=str(REPO))
    p.add_argument("--size", type=int, default=150)
    p.add_argument("--per-stratum", type=int, default=14)
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--out", default=None)
    a = p.parse_args(argv)
    repo = Path(a.repo_dir)
    records = json.loads((repo / "data" / "processed" / "qa_records.json").read_text(encoding="utf-8"))
    cfg = load_config(repo / "config")
    df = build_sample(records, size=a.size, per_stratum=a.per_stratum, seed=a.seed)
    out = a.out or repo / "data" / "validation" / "validation_sample.xlsx"
    if Path(out).exists():
        print(f"{out} already exists: not overwritten (it may contain annotations). Use --out.")
        return 1
    write_sample(df, out, list(cfg.macros))
    print(f"{len(df)} records ({(df['split'] == 'test').sum()} test) written to {out}")
    print(df["strata"].str.split("; ").explode().value_counts().to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
