"""Evaluation of extraction and classification.

Two measures are available without manual labels:

* **held-out official topics**: records whose official QA Topic maps to a specific
  macro topic are classified again *without* the official topic; the prediction is
  compared with the official one. This measures the levels that matter for the Q&As
  without topic (regulation, templates, keywords). It is a development measure: the
  configuration was written while looking at this archive.
* **template agreement**: how often the templates of the official Template field are
  also found in the text.

The manual validation set (block 2) is evaluated with :func:`evaluate_labels`.
"""
from __future__ import annotations

from collections import defaultdict

import pandas as pd


def _norm_tmpl(code: str) -> str:
    parts = code.upper().split(".")
    if parts[0] in ("SR", "SE"):
        parts[0] = "S"
    return ".".join(parts[:3])


def heldout_official(records: list[dict], classifier, cfg, extractions: dict, refs_by_key: dict) -> dict:
    topic_map = cfg.topic_mapping["topics"]
    rows = []
    for r in records:
        official = {m for t in r.get("qa_topics", []) for m in topic_map.get(t, {}).get("macros", [])}
        official = {m for m in official if not cfg.is_generic(m)}
        if not official:
            continue
        pred = classifier.classify(r, extractions[r["record_key"]], refs_by_key[r["record_key"]],
                                   use_official=False)
        assigned = {pred["primary_topic"], *pred["secondary_topics"]}
        primary = pred["primary_topic"]
        rows.append({"family": (r.get("regulation_families") or ["Other"])[0],
                     # a sub-module of an official topic counts as correct (Market Risk for SCR)
                     "primary_ok": primary in official or cfg.parent(primary) in official,
                     "any_ok": bool(assigned & official),
                     "covered": pred["primary_topic"] != "other",
                     "review": pred["review_required"]})

    def summarize(rs):
        n = len(rs)
        if not n:
            return {"n": 0, "primary_accuracy": None, "any_accuracy": None, "coverage": None}
        return {"n": n,
                "primary_accuracy": round(sum(x["primary_ok"] for x in rs) / n, 3),
                "any_accuracy": round(sum(x["any_ok"] for x in rs) / n, 3),
                "coverage": round(sum(x["covered"] for x in rs) / n, 3),
                "review_rate": round(sum(x["review"] for x in rs) / n, 3)}

    by_family = defaultdict(list)
    for x in rows:
        by_family[x["family"]].append(x)
    return {
        "description": ("Records whose official QA Topic maps to a specific macro topic, classified "
                        "again without the official topic. 'Primary accuracy': the predicted primary "
                        "topic is one of the official macro topics or a sub-module of one (Market Risk for SCR); 'any-topic accuracy': at least one "
                        "assigned topic is; 'coverage': a topic other than 'Other' is assigned. "
                        "Development measure, not an independent test."),
        "overall": summarize(rows),
        "by_family": {f: summarize(v) for f, v in sorted(by_family.items(), key=lambda kv: -len(kv[1]))},
    }


def template_agreement(records: list[dict]) -> dict:
    with_field = [r for r in records if r.get("templates_official")]
    found_any = found_all = 0
    for r in with_field:
        off = {_norm_tmpl(t) for t in r["templates_official"] if t.count(".") >= 2}
        txt = {_norm_tmpl(t) for t in r.get("templates_detected", [])}
        if not off:
            continue
        found_any += bool(off & txt)
        found_all += off <= txt
    n_field3 = sum(1 for r in with_field if any(t.count(".") >= 2 for t in r["templates_official"]))
    text_only = sum(1 for r in records if r.get("templates_detected") and not r.get("templates_official"))
    return {
        "description": ("Share of records with a 3-level code in the official Template field whose "
                        "templates are also found in the text. It is an agreement measure, not a "
                        "precision/recall: the text may legitimately cite other templates."),
        "values": {
            "records_with_template_field": len(with_field),
            "records_with_3_level_code_in_field": n_field3,
            "at_least_one_official_template_in_text": round(found_any / n_field3, 3) if n_field3 else None,
            "all_official_templates_in_text": round(found_all / n_field3, 3) if n_field3 else None,
            "records_with_templates_only_in_text": text_only,
        },
    }


# --------------------------------------------------------------------------- manual labels
def _split(v) -> set[str]:
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return set()
    return {x.strip() for x in str(v).replace(",", ";").split(";") if x.strip()}


def evaluate_labels(records: list[dict], labels: pd.DataFrame, split: str | None = None) -> dict:
    """Compare the pipeline output with the manual labels of the validation sample.

    ``labels`` has the columns of ``build_validation_sample`` (record_key, split,
    primary_topic_true, topics_true, templates_true, status_true). Rows without any
    label are ignored. ``split`` restricts the evaluation to 'dev' or 'test'.
    """
    by_key = {r["record_key"]: r for r in records}
    lab = labels.copy()
    if split:
        lab = lab[lab["split"] == split]
    tp = fp = fn = 0
    prim_ok = prim_n = any_ok = st_ok = st_n = 0
    missing = []
    for _, row in lab.iterrows():
        r = by_key.get(row["record_key"])
        if r is None:
            missing.append(row["record_key"])
            continue
        tt = _split(row.get("templates_true"))
        if tt or str(row.get("templates_true", "")).strip() == "-":
            pred = {_norm_tmpl(t) for t in r.get("templates_detected", []) + r.get("templates_official", [])}
            gold = {_norm_tmpl(t) for t in tt if t != "-"}
            tp += len(pred & gold)
            fp += len(pred - gold)
            fn += len(gold - pred)
        pt = row.get("primary_topic_true")
        if isinstance(pt, str) and pt.strip():
            prim_n += 1
            topics = _split(row.get("topics_true")) | {pt.strip()}
            prim_ok += r["primary_topic"] == pt.strip()
            any_ok += r["primary_topic"] in topics
        stt = row.get("status_true")
        if isinstance(stt, str) and stt.strip():
            st_n += 1
            st_ok += r["status_detected"] == stt.strip()
    return {
        "split": split or "all",
        "templates": {"precision": round(tp / (tp + fp), 3) if tp + fp else None,
                      "recall": round(tp / (tp + fn), 3) if tp + fn else None, "tp": tp, "fp": fp, "fn": fn},
        "primary_topic": {"n": prim_n, "accuracy": round(prim_ok / prim_n, 3) if prim_n else None,
                          "primary_in_true_topics": round(any_ok / prim_n, 3) if prim_n else None},
        "status": {"n": st_n, "accuracy": round(st_ok / st_n, 3) if st_n else None},
        "missing_records": missing,
    }
