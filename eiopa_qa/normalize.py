"""Reading and normalisation of the EIOPA Excel export.

Normalisation changes only whitespace and invisible characters: the official text is
otherwise preserved character by character (checked by :mod:`eiopa_qa.validate`).
Fragments that look like HTML are XBRL examples written by EIOPA and are kept as text.
"""
from __future__ import annotations

import hashlib
import math
import re
import unicodedata
from datetime import date, datetime

import pandas as pd

from .ids import parse_question_id

TEXT_FIELDS = ("question", "background", "answer")

COLUMN_MAP = {
    "Question ID": "qa_id_source",
    "Submitted on": "submitted_on",
    "Answered on": "answered_on",
    "Regulation Reference": "regulation_reference",
    "QA Topic": "qa_topic",
    "Article": "article",
    "Template": "template",
    "Question": "question",
    "Background of the question": "background",
    "EIOPA Answer": "answer",
}

_SPACE_CHARS = dict.fromkeys(map(ord, "\u00a0\u2007\u202f\u2002\u2003\u2009\t\f\v"), " ")
_INVISIBLE = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff\u00ad"), None)


class SourceStructureError(ValueError):
    """The source file does not have the expected structure: the pipeline must stop."""


def is_missing(value) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    try:
        return bool(pd.isna(value)) and not isinstance(value, str)
    except (TypeError, ValueError):
        return False


def normalize_text(value) -> str:
    """Normalise whitespace and invisible characters; keep everything else unchanged."""
    if is_missing(value):
        return ""
    s = unicodedata.normalize("NFC", str(value))
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    s = s.translate(_SPACE_CHARS).translate(_INVISIBLE)
    s = re.sub(r"[ ]{2,}", " ", s)
    s = "\n".join(line.strip() for line in s.split("\n"))
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def comparable(value) -> str:
    """Text with every run of whitespace reduced to one space (used for hashes and checks)."""
    s = normalize_text(value)
    return " ".join(s.split())


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def to_iso_date(value) -> str | None:
    if is_missing(value) or value == "":
        return None
    if isinstance(value, (datetime, pd.Timestamp)):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    ts = pd.to_datetime(str(value).strip(), errors="coerce", dayfirst=False)
    return None if pd.isna(ts) else ts.date().isoformat()


def split_regulations(value: str, split_pattern: str) -> list[str]:
    """Split a multi-valued 'Regulation Reference' cell into atomic references."""
    s = normalize_text(value)
    if not s:
        return []
    return [p.strip() for p in re.split(split_pattern, s) if p.strip()]


def split_topics(value: str, known_topics) -> tuple[list[str], list[str]]:
    """Split a 'QA Topic' cell into known atomic topics.

    Topic names may contain commas, so the cell is consumed greedily with the longest
    known topic at each position. Returns (topics, unknown_fragments).
    """
    s = normalize_text(value)
    if not s:
        return [], []
    known = sorted(known_topics, key=len, reverse=True)
    topics, unknown = [], []
    rest = s
    while rest:
        for t in known:
            if rest == t or rest.startswith(t + ", "):
                topics.append(t)
                rest = rest[len(t):].lstrip(", ").strip()
                break
        else:
            head, _, tail = rest.partition(", ")
            unknown.append(head)
            rest = tail.strip()
    return list(dict.fromkeys(topics)), unknown


def parse_template_field(value, item_regex: str) -> tuple[list[str], list[str]]:
    """Parse the official 'Template' cell. Returns (codes, invalid_items)."""
    s = normalize_text(value)
    if not s:
        return [], []
    codes, invalid = [], []
    rx = re.compile(item_regex)
    for item in re.split(r"[,;]", s):
        item = item.strip().upper().replace(" ", "")
        if not item:
            continue
        if rx.match(item):
            codes.append(item)
        else:
            invalid.append(item)
    return list(dict.fromkeys(codes)), invalid


def parse_article_field(value) -> list[str]:
    """Parse the free-text 'Article' cell into a list of article references."""
    if is_missing(value):
        return []
    if isinstance(value, bool):
        return [str(value)]
    if isinstance(value, int):
        return [str(value)]
    if isinstance(value, float):
        return [str(int(value))] if value.is_integer() else [str(value)]
    s = normalize_text(value)
    s = re.sub(r"\s*(?:to|–|—)\s*", "-", s)
    parts = re.split(r"\s*(?:[,;]|\band\b)\s*", s)
    out = []
    for p in parts:
        p = re.sub(r"\s+", "", p.strip().strip("."))
        if p:
            out.append(p)
    return list(dict.fromkeys(out))


def article_text(value) -> str:
    """The 'Article' cell as text (Excel stores single numbers as numbers)."""
    if is_missing(value):
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return normalize_text(value)


def read_source(path, expected_columns: list[str]) -> tuple[pd.DataFrame, dict]:
    """Read the Excel export and check its structure.

    Raises :class:`SourceStructureError` if an expected column is missing.
    Returns the raw DataFrame (object dtype, untouched values) and a structure report.
    """
    df = pd.read_excel(path, dtype=object)
    cols = [str(c).strip() for c in df.columns]
    df.columns = cols
    missing = [c for c in expected_columns if c not in cols]
    extra = [c for c in cols if c not in expected_columns]
    report = {"rows": int(len(df)), "columns": cols, "missing_columns": missing,
              "extra_columns": extra}
    if missing:
        raise SourceStructureError(f"Missing columns in {path}: {missing}")
    return df, report


def normalize_records(df: pd.DataFrame, cfg) -> list[dict]:
    """Turn the raw DataFrame into a list of normalised record dicts (one per source row)."""
    split_pattern = cfg.regulations["split_pattern"]
    known_topics = list(cfg.topic_mapping["topics"])
    item_regex = cfg.extraction_rules["template_field_item"]
    records = []
    for row_number, row in enumerate(df.to_dict("records"), start=2):   # Excel row (header = 1)
        rec = {"source_row": row_number}
        rec.update(parse_question_id(row.get("Question ID")))
        rec["submitted_on"] = to_iso_date(row.get("Submitted on"))
        rec["answered_on"] = to_iso_date(row.get("Answered on"))
        rec["regulation_reference"] = normalize_text(row.get("Regulation Reference"))
        rec["regulations"] = split_regulations(row.get("Regulation Reference"), split_pattern)
        rec["qa_topic"] = normalize_text(row.get("QA Topic"))
        rec["qa_topics"], rec["qa_topics_unknown"] = split_topics(row.get("QA Topic"), known_topics)
        rec["article"] = article_text(row.get("Article"))
        rec["articles_official"] = parse_article_field(row.get("Article"))
        rec["template"] = normalize_text(row.get("Template"))
        rec["templates_official"], rec["templates_official_invalid"] = parse_template_field(
            row.get("Template"), item_regex)
        for col, name in (("Question", "question"), ("Background of the question", "background"),
                          ("EIOPA Answer", "answer")):
            rec[name] = normalize_text(row.get(col))
        rec["content_hash"] = sha256("\u241e".join(comparable(rec[f]) for f in TEXT_FIELDS))
        rec["metadata_hash"] = sha256("\u241e".join([
            rec["qa_id_raw"], rec["submitted_on"] or "", rec["answered_on"] or "",
            comparable(rec["regulation_reference"]), comparable(rec["qa_topic"]),
            comparable(rec["article"]), comparable(rec["template"])]))
        rec["source_hash"] = sha256(rec["content_hash"] + rec["metadata_hash"])
        records.append(rec)
    return records


def content_fingerprint(records: list[dict]) -> str:
    """Fingerprint of a whole snapshot: independent of the file bytes and of the row order."""
    return sha256("\n".join(sorted(r["source_hash"] for r in records)))
