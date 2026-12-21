"""Evaluate the pipeline against the manually annotated validation sheet.

Run the pipeline first (data/processed/qa_records.json must exist). Then:

    python scripts/evaluate_validation.py --split dev
    python scripts/evaluate_validation.py --split test        # once, at the end of block 2
    python scripts/evaluate_validation.py --check-only        # only validate the sheet
    python scripts/evaluate_validation.py --split dev --agreement other_annotator.xlsx

Writes reports/validation_<split>.md and data/validation/errors_<split>.csv.
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from eiopa_qa.config import load_config  # noqa: E402
from eiopa_qa.evaluation import agreement, check_labels, evaluate_labels  # noqa: E402


def fmt(rate):
    if not rate or rate["value"] is None:
        return "-"
    lo, hi = rate["ci95"]
    return f"{rate['value']:.1%} ({rate['k']}/{rate['n']}; 95% CI {lo:.1%}-{hi:.1%})"


def report(res, agr, labels_file) -> str:
    L = [f"# Validation report - split `{res['split']}`", "",
         f"- Labels: `{labels_file}`; records evaluated: {res['records']}; generated {date.today().isoformat()}",
         "- Intervals are 95% Wilson intervals: with few records they are wide.", "",
         "| Measure | Value |", "|---|---|",
         f"| Templates precision | {fmt(res['templates']['precision'])} |",
         f"| Templates recall | {fmt(res['templates']['recall'])} |",
         f"| Cells precision | {fmt(res['cells']['precision'])} |",
         f"| Cells recall | {fmt(res['cells']['recall'])} |",
         f"| Primary topic accuracy | {fmt(res['primary_topic']['accuracy'])} |",
         f"| Primary topic, sub-module counted as parent | {fmt(res['primary_topic']['accuracy_with_parent'])} |",
         f"| Primary topic among the true topics | {fmt(res['primary_topic']['primary_in_true_topics'])} |",
         f"| Topics (multi-label) precision | {fmt(res['topics_multilabel']['precision'])} |",
         f"| Topics (multi-label) recall | {fmt(res['topics_multilabel']['recall'])} |",
         f"| Topics, exact set | {fmt(res['topics_multilabel']['exact_set'])} |",
         f"| Status accuracy | {fmt(res['status']['accuracy'])} |",
         f"| Applicability accuracy | {fmt(res['applicability']['accuracy'])} |", "",
         "## Review flag", "",
         f"Flagged: {res['review_flag']['flagged']}; flagged and wrong: {res['review_flag']['flagged_and_wrong']}; "
         f"wrong but not flagged: {res['review_flag']['wrong_and_not_flagged']}.", "",
         "## By regulation family", "", "| Family | n | Primary accuracy | Primary among true topics |", "|---|---|---|---|"]
    L += [f"| {k} | {v['n']} | {v['primary_accuracy']:.1%} | {v['primary_in_true_topics']:.1%} |" for k, v in res["by_family"].items()]
    L += ["", "## By classification method of the primary topic", "", "| Methods | n | Primary accuracy | Primary among true topics |", "|---|---|---|---|"]
    L += [f"| {k} | {v['n']} | {v['primary_accuracy']:.1%} | {v['primary_in_true_topics']:.1%} |" for k, v in res["by_method"].items()]
    L += ["", "## Confusion of the primary topic (true -> predicted)", "", "| True | Predicted | n |", "|---|---|---|"]
    L += [f"| {a} | {b} | {n} |" for a, b, n in res["confusion"]]
    if agr:
        L += ["", "## Agreement between annotators (primary topic)", "",
              f"n = {agr['n']}; raw agreement {fmt(agr['raw_agreement'])}; Cohen's kappa {agr['kappa']}", ""]
        L += [f"- {k}: {a} / {b}" for k, a, b in agr["disagreements"]]
    if res["missing_records"]:
        L += ["", f"Labels whose record is not in the processed data: {res['missing_records']}"]
    return "\n".join(L) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--repo-dir", default=str(REPO))
    p.add_argument("--labels", default=None, help="Default: data/validation/validation_sample.xlsx")
    p.add_argument("--split", choices=["dev", "test", "all"], default="dev")
    p.add_argument("--check-only", action="store_true")
    p.add_argument("--agreement", default=None, help="Second annotated sheet: agreement on the common records")
    a = p.parse_args(argv)
    repo = Path(a.repo_dir)
    cfg = load_config(repo / "config")
    labels_file = Path(a.labels) if a.labels else repo / "data" / "validation" / "validation_sample.xlsx"
    labels = pd.read_excel(labels_file, sheet_name="sample", dtype=object)
    problems = check_labels(labels, set(cfg.macros))
    if problems:
        print("Problems in the annotated sheet:\n  " + "\n  ".join(problems))
        return 1
    if a.check_only:
        print("The annotated sheet is valid.")
        return 0
    records = json.loads((repo / "data" / "processed" / "qa_records.json").read_text(encoding="utf-8"))
    parents = {m["id"]: m["parent"] for m in cfg.taxonomy["macro_topics"] if m.get("parent")}
    split = None if a.split == "all" else a.split
    res = evaluate_labels(records, labels, split=split, parents=parents)
    agr = None
    if a.agreement:
        other = pd.read_excel(a.agreement, sheet_name="sample", dtype=object)
        if split:
            other = other[other["split"] == split]
        agr = agreement(labels[labels["split"] == split] if split else labels, other)
    out = repo / "reports" / f"validation_{a.split}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report(res, agr, labels_file.name), encoding="utf-8")
    errors = [r for r in res["rows"] if r.get("primary_ok") is False or r.get("templates_ok") is False
              or r.get("status_ok") is False or r.get("applicability_ok") is False]
    err_path = repo / "data" / "validation" / f"errors_{a.split}.csv"
    pd.DataFrame(errors).to_csv(err_path, index=False, encoding="utf-8-sig")
    print(out.read_text(encoding="utf-8"))
    print(f"Report: {out}\nErrors to review: {err_path} ({len(errors)} records)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
