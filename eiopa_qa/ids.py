"""Parsing of the official 'Question ID' and construction of stable record keys.

The official Question ID is not unique and not always numeric:

* integers (``3681``);
* DORA, FICOD, PRIIPs and SFDR numbering in several formats
  (``3633 - DORA 301``, ``3506 - DORA287``, ``Dora 262 - 3419``, ``FICOD12 - 3001``);
* IDs followed by an official title (``1760 - Scope of the IDD in relation to ...``);
* the same number used by different Q&As (e.g. ``16`` for two different Guidelines).

Each record therefore gets an internal ``record_key``: the numeric ID when it is
unique in the snapshot, otherwise the ID followed by a short hash of the question.
"""
from __future__ import annotations

import hashlib
import math
import re
from collections import Counter, defaultdict

LABEL_RE = re.compile(r"^(DORA|FICOD|PRIIPS|SFDR)\s*(\d{1,4})$", re.IGNORECASE)
NUMBER_RE = re.compile(r"^\d{1,6}$")
PART_SPLIT_RE = re.compile(r"\s+-\s+|\s*&\s*")


def parse_question_id(raw) -> dict:
    """Split an official Question ID into its components.

    Returns a dict with:
      qa_id_raw       the value as text, as found in the source
      qa_id           main numeric ID (int) or None
      qa_id_aliases   other numeric IDs found in the same cell
      qa_id_secondary labelled IDs, normalised (e.g. 'DORA301')
      qa_title_official  title text that follows the ID, if any
    """
    out = {"qa_id_raw": "", "qa_id": None, "qa_id_aliases": [],
           "qa_id_secondary": [], "qa_title_official": None}
    if raw is None or (isinstance(raw, float) and math.isnan(raw)):
        return out
    if isinstance(raw, bool):
        raw = str(raw)
    if isinstance(raw, int):
        out["qa_id_raw"] = str(raw)
        out["qa_id"] = raw
        return out
    if isinstance(raw, float) and raw.is_integer():
        out["qa_id_raw"] = str(int(raw))
        out["qa_id"] = int(raw)
        return out

    text = str(raw).strip()
    out["qa_id_raw"] = text
    numbers, title_parts = [], []
    for part in PART_SPLIT_RE.split(text):
        part = part.strip()
        if not part:
            continue
        if NUMBER_RE.match(part):
            numbers.append(int(part))
            continue
        m = LABEL_RE.match(part)
        if m:
            out["qa_id_secondary"].append(f"{m.group(1).upper()}{int(m.group(2))}")
            continue
        title_parts.append(part)
    if numbers:
        out["qa_id"] = numbers[0]
        out["qa_id_aliases"] = numbers[1:]
    if title_parts:
        out["qa_title_official"] = " - ".join(title_parts)
    return out


def question_hash(question: str, n: int = 6) -> str:
    """Short, stable hash of the (normalised) question text."""
    norm = " ".join((question or "").split()).lower()
    return hashlib.sha1(norm.encode("utf-8")).hexdigest()[:n]


def base_key(parsed: dict) -> str:
    """Key before disambiguation: numeric ID, else the first labelled ID, else the raw text."""
    if parsed["qa_id"] is not None:
        return str(parsed["qa_id"])
    if parsed["qa_id_secondary"]:
        return parsed["qa_id_secondary"][0]
    return re.sub(r"\W+", "_", parsed["qa_id_raw"]).strip("_") or "NOID"


def assign_record_keys(records: list[dict]) -> None:
    """Add ``record_key``, ``id_collision`` and ``exact_duplicate`` to each record (in place).

    Records need ``qa_id``, ``qa_id_secondary``, ``qa_id_raw``, ``question`` and
    ``source_hash``. The order of the records is used only to number exact duplicates.
    """
    bases = [base_key(r) for r in records]
    counts = Counter(bases)
    hash_counts = Counter(r["source_hash"] for r in records)
    used: dict[str, int] = defaultdict(int)
    for rec, base in zip(records, bases):
        rec["id_collision"] = counts[base] > 1
        rec["exact_duplicate"] = hash_counts[rec["source_hash"]] > 1
        key = base if counts[base] == 1 else f"{base}-{question_hash(rec['question'])}"
        used[key] += 1
        if used[key] > 1:
            key = f"{key}-{used[key]}"
        rec["record_key"] = key


def build_id_index(records: list[dict]) -> dict[str, list[str]]:
    """Map every known identifier (numeric, alias, labelled) to the record keys that carry it."""
    index: dict[str, list[str]] = defaultdict(list)
    for r in records:
        ids = []
        if r.get("qa_id") is not None:
            ids.append(str(r["qa_id"]))
        ids += [str(a) for a in r.get("qa_id_aliases", [])]
        ids += list(r.get("qa_id_secondary", []))
        for i in dict.fromkeys(ids):
            index[i].append(r["record_key"])
    return dict(index)
