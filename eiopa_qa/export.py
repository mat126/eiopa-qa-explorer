"""Outputs: processed dataset (JSON, Parquet, Excel), web data file and update report."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

LIST_SEP = "; "

# Order of the columns in the Excel and Parquet exports
EXPORT_COLUMNS = [
    "record_key", "qa_id_raw", "qa_id", "qa_id_aliases", "qa_id_secondary", "qa_title_official",
    "id_collision", "exact_duplicate", "source_row",
    "submitted_on", "answered_on", "answer_date_reliable",
    "regulation_reference", "regulations", "regulation_ids", "regulation_families", "solvency_ii",
    "applicability", "qa_topic", "qa_topics", "article", "articles_official", "template", "templates_official",
    "question", "background", "answer",
    "status_detected", "rejection_reasons", "rejected_with_explanation",
    "primary_topic", "secondary_topics", "subtopics", "pillar", "scope", "frequency",
    "classification_method", "classification_score", "review_required",
    "templates_detected", "template_variants", "rows_detected", "columns_detected", "dimensions_detected",
    "cells_detected", "template_codes", "articles_detected", "regulations_detected",
    "cited_qa_ids", "related_record_keys", "taxonomy_versions", "validation_rules", "keywords",
    "first_seen", "last_seen", "last_modified", "record_version", "change_type",
    "source_file", "source_hash", "content_hash", "metadata_hash",
    "pipeline_version", "classification_version",
]

JSON_COLUMNS = ["topic_scores", "classification_evidence", "evidence", "status_evidence",
                "overrides_applied", "review_notes"]


def write_json(path, obj) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)


def read_json(path, default=None):
    path = Path(path)
    if not path.exists():
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def records_frame(records: list[dict], for_excel: bool = False) -> pd.DataFrame:
    rows = []
    for r in records:
        row = {}
        for c in EXPORT_COLUMNS:
            v = r.get(c)
            if for_excel and isinstance(v, list):
                v = LIST_SEP.join(str(x) for x in v)
            row[c] = v
        if not for_excel:
            for c in JSON_COLUMNS:
                row[c] = json.dumps(r.get(c), ensure_ascii=False) if r.get(c) is not None else None
        rows.append(row)
    return pd.DataFrame(rows)


def write_processed(records: list[dict], processed_dir) -> dict:
    processed_dir = Path(processed_dir)
    processed_dir.mkdir(parents=True, exist_ok=True)
    paths = {"json": processed_dir / "qa_records.json",
             "parquet": processed_dir / "qa_records.parquet",
             "excel": processed_dir / "qa_records.xlsx"}
    write_json(paths["json"], records)
    records_frame(records).to_parquet(paths["parquet"], index=False)
    df = records_frame(records, for_excel=True)
    with pd.ExcelWriter(paths["excel"], engine="openpyxl") as xw:
        df.to_excel(xw, index=False, sheet_name="qa")
        ws = xw.sheets["qa"]
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
    return {k: str(v) for k, v in paths.items()}


# --------------------------------------------------------------------------- web
WEB_FIELDS = [
    "record_key", "qa_id_raw", "qa_id", "qa_id_aliases", "qa_id_secondary", "qa_title_official",
    "id_collision", "submitted_on", "answered_on", "answer_date_reliable",
    "regulation_reference", "regulation_ids", "regulation_families", "solvency_ii", "applicability",
    "qa_topic", "qa_topics", "article", "template", "templates_official",
    "question", "background", "answer", "status_detected", "rejection_reasons", "rejected_with_explanation",
    "primary_topic", "secondary_topics", "subtopics", "pillar", "scope", "frequency",
    "classification_method", "classification_score", "review_required",
    "templates_detected", "template_variants", "rows_detected", "columns_detected",
    "cells_detected", "template_codes", "articles_detected", "regulations_detected",
    "cited_qa_ids", "related_record_keys", "taxonomy_versions", "validation_rules",
    "first_seen", "last_seen", "last_modified", "record_version", "change_type",
    "overrides_applied", "review_notes",
]
FIELD_CODES = {"question": "q", "background": "b", "answer": "a"}


def web_record(r: dict) -> dict:
    out = {k: r.get(k) for k in WEB_FIELDS if r.get(k) not in (None, [], "")}
    # compact evidence: [type, value, field, start, end]
    out["evidence"] = [[e["type"], e["value"], FIELD_CODES[e["field"]], e["start"], e["end"]]
                       for e in r.get("evidence", []) if e["type"] not in ("row", "column", "dimension")]
    if r.get("status_evidence"):
        e = r["status_evidence"]
        out["status_evidence"] = [FIELD_CODES[e["field"]], e["start"], e["end"]]
    return out


def write_web_data(path, records: list[dict], meta: dict) -> str:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"meta": meta, "records": [web_record(r) for r in records]}
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    # Inside a <script>, '</' must not appear literally (XBRL examples contain '</xbrli:...>')
    text = text.replace("</", "<\\/")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("/* Generated by eiopa_qa.export.write_web_data - do not edit. */\n")
        fh.write("window.QA_DATA = ")
        fh.write(text)
        fh.write(";\n")
    return str(path)


# --------------------------------------------------------------------------- report
def _table(rows, headers) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def write_report(path, summary: dict) -> str:
    s = summary
    parts = [f"# EIOPA Q&A Explorer - update report\n",
             f"- Snapshot: `{s['snapshot']['file']}` (acquired {s['snapshot']['acquired_on']}, "
             f"sha256 `{s['snapshot']['sha256'][:12]}...`)",
             f"- Pipeline version: {s['versions']['pipeline']}, classification version: "
             f"{s['versions']['classification']}",
             f"- Generated at: {s['generated_at']}\n",
             "## Checks\n",
             _table([[c["check"], "yes" if c["critical"] else "no", "PASS" if c["passed"] else "FAIL", c["detail"]]
                     for c in s["checks"]["checks"]], ["Check", "Critical", "Result", "Detail"]),
             "\n## Archive\n",
             _table([[k, v] for k, v in s["counts"].items()], ["Indicator", "Value"]),
             "\n## Changes since the previous snapshot\n"]
    ch = s.get("changes")
    if ch:
        parts.append(_table([[k, v] for k, v in ch["counts"].items()], ["Change", "Records"]))
    else:
        parts.append("First run: no previous snapshot.")
    if s.get("classification_changes") is not None:
        parts.append(f"\nRecords whose primary topic changed since the previous run: "
                     f"{s['classification_changes']}")
    parts.append("\n## Primary topic\n")
    parts.append(_table(s["by_primary_topic"], ["Macro topic", "Records", "Review required"]))
    parts.append("\n## Classification methods behind the primary topic\n")
    parts.append(_table(s["by_method"], ["Methods", "Records"]))
    ev = s.get("evaluation", {})
    if ev:
        parts.append("\n## Evaluation on official topics (held out)\n")
        parts.append(ev["heldout_official"]["description"] + "\n")
        parts.append(_table([[k, v] for k, v in ev["heldout_official"]["overall"].items()], ["Metric", "Value"]))
        parts.append("\nBy regulation family:\n")
        parts.append(_table([[f, d["n"], d["primary_accuracy"], d["any_accuracy"], d["coverage"]]
                             for f, d in ev["heldout_official"]["by_family"].items()],
                            ["Family", "n", "Primary accuracy", "Any-topic accuracy", "Coverage"]))
        parts.append("\n## Template extraction agreement with the official Template field\n")
        parts.append(ev["template_agreement"]["description"] + "\n")
        parts.append(_table([[k, v] for k, v in ev["template_agreement"]["values"].items()], ["Metric", "Value"]))
    ov = s.get("overrides")
    if ov:
        parts.append(f"\n## Overrides\n\nApplied: {ov['applied']}, unmatched: {len(ov['unmatched'])}, "
                     f"ambiguous: {len(ov['ambiguous'])}, invalid: {len(ov['invalid'])}")
    text = "\n".join(parts) + "\n"
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return str(path)
