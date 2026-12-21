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

import math
import re
from collections import Counter, defaultdict

import pandas as pd


def _norm_tmpl(code: str) -> str:
    """S.06.02.01.01 -> S.06.02; SR./SE. -> S.; FICOD templates are compared on 2 levels (FC.07)."""
    parts = code.upper().strip().split(".")
    if parts[0] in ("SR", "SE"):
        parts[0] = "S"
    return ".".join(parts[:2] if parts[0] == "FC" else parts[:3])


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

STATUS_VALUES = {"answered", "rejected", "partially_rejected", "no_answer"}
APPLICABILITY_VALUES = {"in_force", "repealed", "mixed", "to_verify"}
TEMPLATE_RE = re.compile(r"^(SR|SE|S|E|FC|PFE|PF|PP|EP)\.\d{2}(\.\d{2})?$")
CELL_RE = re.compile(r"^(?:(?P<t>[A-Z]{1,3}\.\d{2}\.\d{2})(?:\.\d{2}){0,2}\s+)?(?P<r>R\d{4})/(?P<c>C\d{4})$")


def _blank(v) -> bool:
    return v is None or (isinstance(v, float) and math.isnan(v)) or str(v).strip() == ""


def _split(v) -> set[str]:
    if _blank(v):
        return set()
    return {x.strip() for x in str(v).replace(",", ";").split(";") if x.strip()}


def wilson(k: int, n: int, z: float = 1.96):
    """95% Wilson interval for a proportion."""
    if not n:
        return None, None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(max(0.0, c - h), 3), round(min(1.0, c + h), 3)


def _rate(k, n):
    lo, hi = wilson(k, n)
    return {"value": round(k / n, 3) if n else None, "k": k, "n": n, "ci95": [lo, hi]}


def check_labels(labels: pd.DataFrame, macro_ids: set[str]) -> list[str]:
    """Problems in an annotated sheet (empty list = valid). Rows without any label are skipped."""
    problems = []
    for _, row in labels.iterrows():
        key = row.get("record_key")
        if all(_blank(row.get(c)) for c in ("primary_topic_true", "topics_true", "templates_true", "status_true")):
            continue
        pt = row.get("primary_topic_true")
        if _blank(pt):
            problems.append(f"{key}: primary_topic_true is empty")
        elif str(pt).strip() not in macro_ids:
            problems.append(f"{key}: unknown primary topic '{pt}'")
        for t in _split(row.get("topics_true")):
            if t not in macro_ids:
                problems.append(f"{key}: unknown topic '{t}' in topics_true")
        for t in _split(row.get("templates_true")) - {"-"}:
            if not TEMPLATE_RE.match(t.upper()):
                problems.append(f"{key}: template '{t}' is not a code like S.06.02")
        for c in _split(row.get("cells_true")) - {"-"}:
            if not CELL_RE.match(c.upper()):
                problems.append(f"{key}: cell '{c}' is not like 'S.26.01 R0600/C0020' or 'R0600/C0020'")
        st = row.get("status_true")
        if not _blank(st) and str(st).strip() not in STATUS_VALUES:
            problems.append(f"{key}: unknown status '{st}'")
        ap = row.get("applicability_true")
        if not _blank(ap) and str(ap).strip() not in APPLICABILITY_VALUES:
            problems.append(f"{key}: unknown applicability '{ap}'")
        if not _blank(row.get("split")) and row["split"] not in ("dev", "test"):
            problems.append(f"{key}: split must be dev or test")
    return problems


def _cells(values) -> set[tuple]:
    out = set()
    for v in values:
        m = CELL_RE.match(str(v).upper().strip())
        if m:
            t = m.group("t")
            out.add((re.sub(r"^S[RE]\.", "S.", t) if t else None, m.group("r"), m.group("c")))
    return out


def _cell_matches(pred: set, gold: set):
    """A predicted cell matches a gold one with the same row/column and a compatible template."""
    used, tp = set(), 0
    for g in gold:
        for p in pred:
            if p in used or p[1:] != g[1:]:
                continue
            if g[0] and p[0] and g[0] != p[0]:
                continue
            used.add(p)
            tp += 1
            break
    return tp, len(pred) - tp, len(gold) - tp


def evaluate_labels(records: list[dict], labels: pd.DataFrame, split: str | None = None,
                    parents: dict | None = None) -> dict:
    """Compare the pipeline output with the manual labels.

    ``labels`` has the columns written by :mod:`eiopa_qa.sampling`. Empty cells are not
    evaluated; '-' in templates_true / cells_true means "none". ``parents`` maps a macro
    topic to its parent (Market Risk -> SCR) for the hierarchical accuracy.
    """
    parents = parents or {}
    by_key = {r["record_key"]: r for r in records}
    lab = labels if split is None else labels[labels["split"] == split]
    t = Counter()
    rows, missing = [], []
    confusion = Counter()
    for _, row in lab.iterrows():
        r = by_key.get(row["record_key"])
        if r is None:
            missing.append(row["record_key"])
            continue
        res = {"record_key": row["record_key"], "family": (r.get("regulation_families") or ["Other"])[0],
               "method": " + ".join(r.get("classification_method") or []) or "(none)",
               "strata": row.get("strata")}
        gt = _split(row.get("templates_true"))
        if gt:
            gold = {_norm_tmpl(x) for x in gt - {"-"}}
            pred = {_norm_tmpl(x) for x in r.get("templates_detected", []) + r.get("templates_official", [])
                    if x.count(".") >= 2 or x.upper().startswith("FC.")}
            t["tmpl_tp"] += len(pred & gold); t["tmpl_fp"] += len(pred - gold); t["tmpl_fn"] += len(gold - pred)
            res["templates_ok"] = pred == gold
            res["templates_pred"], res["templates_gold"] = sorted(pred), sorted(gold)
        gc = _split(row.get("cells_true"))
        if gc:
            tp, fp, fn = _cell_matches(_cells(r.get("cells_detected", [])), _cells(gc - {"-"}))
            t["cell_tp"] += tp; t["cell_fp"] += fp; t["cell_fn"] += fn
        pt = row.get("primary_topic_true")
        if not _blank(pt):
            pt = str(pt).strip()
            gold_set = _split(row.get("topics_true")) | {pt}
            pred_p = r["primary_topic"]
            pred_set = {pred_p, *r.get("secondary_topics", [])}
            t["prim_n"] += 1
            t["prim_ok"] += pred_p == pt
            t["prim_h_ok"] += pred_p == pt or parents.get(pred_p) == pt
            t["prim_in_gold"] += pred_p in gold_set
            t["set_tp"] += len(pred_set & gold_set); t["set_fp"] += len(pred_set - gold_set)
            t["set_fn"] += len(gold_set - pred_set)
            t["set_exact"] += pred_set == gold_set
            t["review_n"] += r["review_required"]
            t["review_wrong"] += r["review_required"] and pred_p not in gold_set
            t["wrong_not_flagged"] += (not r["review_required"]) and pred_p not in gold_set
            if pred_p != pt:
                confusion[(pt, pred_p)] += 1
            res.update(primary_true=pt, primary_pred=pred_p, primary_ok=pred_p == pt,
                       primary_in_gold=pred_p in gold_set, topics_true=sorted(gold_set),
                       topics_pred=sorted(pred_set), score=r["classification_score"],
                       review=r["review_required"])
        st = row.get("status_true")
        if not _blank(st):
            t["st_n"] += 1
            t["st_ok"] += r["status_detected"] == str(st).strip()
            res["status_ok"] = r["status_detected"] == str(st).strip()
        ap = row.get("applicability_true")
        if not _blank(ap):
            t["ap_n"] += 1
            t["ap_ok"] += r["applicability"] == str(ap).strip()
            res["applicability_ok"] = r["applicability"] == str(ap).strip()
        rows.append(res)

    def pr(tp, fp, fn):
        return {"precision": _rate(tp, tp + fp), "recall": _rate(tp, tp + fn), "tp": tp, "fp": fp, "fn": fn}

    def by(field):
        g = {}
        for x in rows:
            if "primary_ok" not in x:
                continue
            d = g.setdefault(x[field], [0, 0, 0])
            d[0] += 1; d[1] += x["primary_ok"]; d[2] += x["primary_in_gold"]
        return {k: {"n": v[0], "primary_accuracy": round(v[1] / v[0], 3), "primary_in_true_topics": round(v[2] / v[0], 3)}
                for k, v in sorted(g.items(), key=lambda kv: -kv[1][0])}

    return {
        "split": split or "all",
        "records": len(rows),
        "templates": pr(t["tmpl_tp"], t["tmpl_fp"], t["tmpl_fn"]),
        "cells": pr(t["cell_tp"], t["cell_fp"], t["cell_fn"]),
        "primary_topic": {
            "accuracy": _rate(t["prim_ok"], t["prim_n"]),
            "accuracy_with_parent": _rate(t["prim_h_ok"], t["prim_n"]),
            "primary_in_true_topics": _rate(t["prim_in_gold"], t["prim_n"]),
        },
        "topics_multilabel": {**pr(t["set_tp"], t["set_fp"], t["set_fn"]),
                              "exact_set": _rate(t["set_exact"], t["prim_n"])},
        "review_flag": {"flagged": t["review_n"], "flagged_and_wrong": t["review_wrong"],
                        "wrong_and_not_flagged": t["wrong_not_flagged"]},
        "status": {"accuracy": _rate(t["st_ok"], t["st_n"])},
        "applicability": {"accuracy": _rate(t["ap_ok"], t["ap_n"])},
        "by_family": by("family"),
        "by_method": by("method"),
        "confusion": [[a, b, n] for (a, b), n in confusion.most_common()],
        "rows": rows,
        "missing_records": missing,
    }


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    """Cohen's kappa between two annotators on the same items."""
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return round((po - pe) / (1 - pe), 3) if pe < 1 else 1.0


def agreement(labels_a: pd.DataFrame, labels_b: pd.DataFrame) -> dict:
    """Agreement on the primary topic for the records labelled in both sheets."""
    a = {r["record_key"]: str(r["primary_topic_true"]).strip() for _, r in labels_a.iterrows()
         if not _blank(r.get("primary_topic_true"))}
    b = {r["record_key"]: str(r["primary_topic_true"]).strip() for _, r in labels_b.iterrows()
         if not _blank(r.get("primary_topic_true"))}
    common = sorted(set(a) & set(b))
    xa, xb = [a[k] for k in common], [b[k] for k in common]
    return {"n": len(common), "raw_agreement": _rate(sum(x == y for x, y in zip(xa, xb)), len(common)),
            "kappa": cohen_kappa(xa, xb),
            "disagreements": [[k, a[k], b[k]] for k in common if a[k] != b[k]]}
