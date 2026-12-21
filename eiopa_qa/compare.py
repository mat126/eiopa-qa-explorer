"""Comparison between two snapshots and monitoring state.

Records are matched on ``record_key``; records left unmatched are then matched on
(numeric ID, question hash), so that a change of key (e.g. a new ID collision)
does not show up as one removed and one new Q&A.

Hashes are computed on normalised text (see :func:`eiopa_qa.normalize.comparable`):
formatting-only changes are not reported as modified answers.
"""
from __future__ import annotations

from .ids import question_hash

TEXT_KEYS = ("question", "background", "answer")
META_KEYS = ("qa_id_raw", "submitted_on", "answered_on", "regulation_reference", "qa_topic",
             "article", "template")


def _match(prev: list[dict], curr: list[dict]):
    prev_by_key = {r["record_key"]: r for r in prev}
    pairs, unmatched_curr = [], []
    for r in curr:
        p = prev_by_key.pop(r["record_key"], None)
        if p is not None:
            pairs.append((p, r))
        else:
            unmatched_curr.append(r)
    # second pass: same numeric ID and same question
    fallback = {}
    for p in prev_by_key.values():
        fallback.setdefault((p.get("qa_id"), question_hash(p["question"])), []).append(p)
    new = []
    for r in unmatched_curr:
        cands = fallback.get((r.get("qa_id"), question_hash(r["question"])))
        if cands:
            p = cands.pop(0)
            prev_by_key.pop(p["record_key"], None)
            pairs.append((p, r))
        else:
            new.append(r)
    removed = list(prev_by_key.values())
    return pairs, new, removed


def compare_snapshots(prev: list[dict], curr: list[dict]) -> dict:
    """Differences between two lists of processed records."""
    pairs, new, removed = _match(prev, curr)
    answer_modified, metadata_modified, rekeyed = [], [], []
    unchanged = 0
    for p, r in pairs:
        if p["record_key"] != r["record_key"]:
            rekeyed.append({"previous_key": p["record_key"], "record_key": r["record_key"]})
        text_changed = p["content_hash"] != r["content_hash"]
        meta_changed = p["metadata_hash"] != r["metadata_hash"]
        if text_changed:
            fields = [k for k in TEXT_KEYS if " ".join((p.get(k) or "").split()) != " ".join((r.get(k) or "").split())]
            answer_modified.append({"record_key": r["record_key"], "fields": fields,
                                    "previous": {k: p.get(k) for k in fields}})
        if meta_changed:
            changes = {k: [p.get(k), r.get(k)] for k in META_KEYS if p.get(k) != r.get(k)}
            metadata_modified.append({"record_key": r["record_key"], "fields": changes})
        if not text_changed and not meta_changed:
            unchanged += 1
    return {
        "new": [r["record_key"] for r in new],
        "removed": [{"record_key": p["record_key"], "qa_id_raw": p.get("qa_id_raw"),
                     "question": p.get("question"), "answer": p.get("answer"),
                     "regulation_reference": p.get("regulation_reference"),
                     "answered_on": p.get("answered_on")} for p in removed],
        "answer_modified": answer_modified,
        "metadata_modified": metadata_modified,
        "rekeyed": rekeyed,
        "unchanged": unchanged,
        "counts": {"previous": len(prev), "current": len(curr), "new": len(new),
                   "removed": len(removed), "answer_modified": len(answer_modified),
                   "metadata_modified": len(metadata_modified), "unchanged": unchanged},
    }


def update_state(state: dict, records: list[dict], changes: dict | None, snapshot_date: str) -> dict:
    """Update the monitoring state ({record_key: {...}}) after a run.

    ``state`` comes from the previous run (empty on the first one). Removed records
    stay in the state with ``removed_on``: history is never deleted.
    """
    state = {k: dict(v) for k, v in state.items()}
    if changes:
        for item in changes["rekeyed"]:
            if item["previous_key"] in state:
                state[item["record_key"]] = state.pop(item["previous_key"])
    modified_text = {c["record_key"] for c in (changes or {}).get("answer_modified", [])}
    modified_meta = {c["record_key"] for c in (changes or {}).get("metadata_modified", [])}
    new = set((changes or {}).get("new", []))
    for r in records:
        k = r["record_key"]
        s = state.get(k)
        if s is None:
            s = {"first_seen": snapshot_date, "last_modified": None, "record_version": 1,
                 "change_type": "new" if changes else "initial"}
        else:
            s.pop("removed_on", None)
            if k in modified_text or k in modified_meta:
                s["record_version"] = s.get("record_version", 1) + 1
                s["last_modified"] = snapshot_date
                s["change_type"] = "answer_modified" if k in modified_text else "metadata_modified"
            elif k in new:
                s["change_type"] = "new"
            else:
                s["change_type"] = "unchanged"
        s["last_seen"] = snapshot_date
        state[k] = s
    current = {r["record_key"] for r in records}
    for k, s in state.items():
        if k not in current and "removed_on" not in s:
            s["removed_on"] = snapshot_date
            s["change_type"] = "removed"
    return state
