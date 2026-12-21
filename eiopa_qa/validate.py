"""Quality checks run before anything is exported.

Critical checks (record count, unique keys, preserved texts) stop the pipeline:
outputs are published only when they pass.
"""
from __future__ import annotations

import unicodedata

import pandas as pd

from .normalize import is_missing

SOURCE_TEXT_COLUMNS = {"question": "Question", "background": "Background of the question",
                       "answer": "EIOPA Answer"}


_INVISIBLE = set("\u200b\u200c\u200d\u2060\ufeff\u00ad")


def _visible(s) -> str:
    """Text without whitespace and invisible characters, for conservation checks.

    Independent from :func:`eiopa_qa.normalize.normalize_text`, so the check verifies
    that normalisation removed nothing but whitespace and invisible characters.
    """
    if is_missing(s):
        return ""
    s = unicodedata.normalize("NFC", str(s))
    return "".join(ch for ch in s if not ch.isspace() and ch not in _INVISIBLE)


class ValidationError(RuntimeError):
    pass


def run_checks(raw_df: pd.DataFrame, records: list[dict]) -> dict:
    checks = []

    def add(name, ok, detail, critical=True):
        checks.append({"check": name, "passed": bool(ok), "critical": critical, "detail": detail})

    add("record_count", len(raw_df) == len(records),
        f"{len(records)} processed records for {len(raw_df)} source rows")

    keys = [r["record_key"] for r in records]
    dup = len(keys) - len(set(keys))
    add("unique_record_keys", dup == 0, f"{dup} duplicated record keys")

    no_id = sum(1 for r in records if r["qa_id"] is None and not r["qa_id_secondary"])
    add("identifiers_present", no_id == 0, f"{no_id} records without any identifier")

    for field, col in SOURCE_TEXT_COLUMNS.items():
        raw_values = raw_df[col].tolist()
        bad = [r["record_key"] for r, raw in zip(records, raw_values)
               if _visible(raw) != _visible(r[field])]
        add(f"text_preserved_{field}", not bad,
            f"{len(bad)} records whose visible text differs from the source" + (f": {bad[:5]}" if bad else ""))

    bad_dates = sum(1 for r in records if not r["answered_on"] or not r["submitted_on"])
    add("dates_parsed", bad_dates == 0, f"{bad_dates} records with a missing or unreadable date",
        critical=False)

    unknown_regs = sorted({u for r in records for u in r.get("regulations_unknown", [])})
    add("regulations_known", not unknown_regs,
        f"{len(unknown_regs)} regulation references not in regulations.json" +
        (f": {unknown_regs[:5]}" if unknown_regs else ""), critical=False)

    unknown_topics = sorted({u for r in records for u in r.get("qa_topics_unknown", [])})
    add("topics_known", not unknown_topics,
        f"{len(unknown_topics)} QA Topic values not in topic_mapping.json" +
        (f": {unknown_topics[:5]}" if unknown_topics else ""), critical=False)

    invalid_tmpl = sorted({t for r in records for t in r.get("templates_official_invalid", [])})
    add("templates_field_parsed", not invalid_tmpl,
        f"{len(invalid_tmpl)} unreadable items in the Template field" +
        (f": {invalid_tmpl[:5]}" if invalid_tmpl else ""), critical=False)

    passed = all(c["passed"] for c in checks if c["critical"])
    return {"passed": passed, "checks": checks}


def raise_if_failed(result: dict) -> None:
    if not result["passed"]:
        failed = [f"{c['check']}: {c['detail']}" for c in result["checks"] if c["critical"] and not c["passed"]]
        raise ValidationError("Critical checks failed, nothing exported:\n  " + "\n  ".join(failed))
