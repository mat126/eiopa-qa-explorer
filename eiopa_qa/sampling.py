"""Stratified sample for the manual validation set (block 2).

The sample covers the cases listed in PROJECT_CONTEXT.md section 14.2. One third of
it is marked ``test``: it must not be used to tune the configuration.
Predictions are not written in the annotation sheet, to avoid anchoring the annotator.
Annotation rules: docs/annotation_guide.md.
"""
from __future__ import annotations

import random
from pathlib import Path

import pandas as pd

STRATA = {
    "complete_metadata": lambda r: bool(r["qa_topic"] and r["templates_official"] and r["articles_official"]),
    "no_official_topic": lambda r: not r["qa_topic"],
    "multiple_templates": lambda r: len(set(r["templates_detected"]) | set(r["templates_official"])) > 1,
    "cells": lambda r: bool(r["cells_detected"]),
    "multiple_topics": lambda r: len(r["qa_topics"]) > 1 or len(r["secondary_topics"]) > 1,
    "repealed_regulation": lambda r: r["applicability"] in ("repealed", "mixed"),
    "rejected": lambda r: r["status_detected"] in ("rejected", "partially_rejected"),
    "irregular_id": lambda r: r["id_collision"] or not r["qa_id_raw"].isdigit(),
    "ambiguous": lambda r: r["review_required"],
}

ANNOTATION_COLUMNS = ["primary_topic_true", "topics_true", "templates_true", "cells_true",
                      "status_true", "applicability_true", "annotator", "notes"]


def build_sample(records: list[dict], size: int = 150, per_stratum: int = 14, test_share: float = 1 / 3,
                 seed: int = 2026) -> pd.DataFrame:
    rng = random.Random(seed)
    chosen: dict[str, set[str]] = {}
    keys_by_stratum = {name: sorted(r["record_key"] for r in records if f(r)) for name, f in STRATA.items()}
    for name, keys in keys_by_stratum.items():
        pool = [k for k in keys if k not in chosen]
        for k in rng.sample(pool, min(per_stratum, len(pool))):
            chosen.setdefault(k, set()).add(name)
    rest = sorted(r["record_key"] for r in records if r["record_key"] not in chosen)
    for k in rng.sample(rest, max(0, min(size - len(chosen), len(rest)))):
        chosen[k] = {"random"}
    by_key = {r["record_key"]: r for r in records}
    for k in chosen:                          # all strata each record belongs to
        chosen[k] |= {n for n, f in STRATA.items() if f(by_key[k])}

    keys = sorted(chosen)
    rng.shuffle(keys)
    n_test = round(len(keys) * test_share)
    rows = []
    for i, k in enumerate(keys):
        r = by_key[k]
        rows.append({"record_key": k, "split": "test" if i < n_test else "dev",
                     "strata": "; ".join(sorted(chosen[k])), "qa_id_raw": r["qa_id_raw"],
                     "answered_on": r["answered_on"], "regulation_reference": r["regulation_reference"],
                     "qa_topic_official": r["qa_topic"], "template_official": r["template"],
                     "article_official": r["article"], "question": r["question"],
                     "background": r["background"], "answer": r["answer"],
                     **{c: None for c in ANNOTATION_COLUMNS}})
    return pd.DataFrame(rows).sort_values(["split", "record_key"]).reset_index(drop=True)


def write_sample(df: pd.DataFrame, path, macro_ids: list[str]) -> str:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    guide = pd.DataFrame({
        "column": ANNOTATION_COLUMNS,
        "how to fill": [
            "One macro topic id (see sheet 'macro_topics')",
            "All correct macro topic ids, separated by ';' (include the primary one)",
            "All templates the Q&A is about, 3-level codes separated by ';' (S.06.02). '-' if none",
            "Explicit cells, e.g. 'S.26.01 R0600/C0020', separated by ';'",
            "answered / rejected / partially_rejected / no_answer",
            "in_force / repealed / mixed / to_verify",
            "Initials of the annotator",
            "Free text",
        ]})
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        df.to_excel(xw, index=False, sheet_name="sample")
        guide.to_excel(xw, index=False, sheet_name="guide")
        pd.DataFrame({"macro_topic_id": macro_ids}).to_excel(xw, index=False, sheet_name="macro_topics")
        xw.sheets["sample"].freeze_panes = "C2"
    return str(path)
