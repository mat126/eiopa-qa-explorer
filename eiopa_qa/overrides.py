"""Manual corrections that survive updates.

Overrides are stored in ``data/overrides/overrides.json`` as a list of entries:

.. code-block:: json

    {"record_key": "1106-ab12cd", "action": "add_topic", "value": "investments",
     "note": "why", "author": "MM", "date": "2026-12-21"}

``qa_id`` can be used instead of ``record_key`` when the ID is unique.

Actions: ``add_topic``, ``remove_topic``, ``set_primary``, ``add_subtopic``,
``remove_subtopic``, ``set_status``, ``set_applicability``, ``add_template``,
``remove_template``, ``confirm`` (marks the classification as reviewed) and ``flag``
(adds a note about a regulatory issue).
"""
from __future__ import annotations

import json
from pathlib import Path

ACTIONS = {"add_topic", "remove_topic", "set_primary", "add_subtopic", "remove_subtopic",
           "set_status", "set_applicability", "add_template", "remove_template", "confirm", "flag"}


def load_overrides(path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    entries = data["overrides"] if isinstance(data, dict) else data
    for e in entries:
        if e.get("action") not in ACTIONS:
            raise ValueError(f"Unknown override action: {e.get('action')!r} in {e}")
        if not (e.get("record_key") or e.get("qa_id") is not None):
            raise ValueError(f"Override without record_key or qa_id: {e}")
    return entries


def apply_overrides(records: list[dict], overrides: list[dict], macro_ids: set[str]) -> dict:
    """Apply the overrides in place. Returns a report with applied and unmatched entries."""
    by_key = {r["record_key"]: r for r in records}
    by_id = {}
    for r in records:
        if r.get("qa_id") is not None:
            by_id.setdefault(str(r["qa_id"]), []).append(r)
    report = {"applied": 0, "unmatched": [], "ambiguous": [], "invalid": []}

    for e in overrides:
        targets = []
        if e.get("record_key"):
            if e["record_key"] in by_key:
                targets = [by_key[e["record_key"]]]
        else:
            found = by_id.get(str(e["qa_id"]), [])
            if len(found) > 1:
                report["ambiguous"].append(e)
                continue
            targets = found
        if not targets:
            report["unmatched"].append(e)
            continue
        rec = targets[0]
        action, value = e["action"], e.get("value")
        if action in ("add_topic", "remove_topic", "set_primary") and value not in macro_ids:
            report["invalid"].append(e)
            continue

        if action == "add_topic" and value != rec["primary_topic"] and value not in rec["secondary_topics"]:
            rec["secondary_topics"].append(value)
        elif action == "remove_topic":
            if value in rec["secondary_topics"]:
                rec["secondary_topics"].remove(value)
            if rec["primary_topic"] == value:
                rec["primary_topic"] = rec["secondary_topics"].pop(0) if rec["secondary_topics"] else "other"
        elif action == "set_primary":
            if rec["primary_topic"] != value:
                old = rec["primary_topic"]
                if value in rec["secondary_topics"]:
                    rec["secondary_topics"].remove(value)
                rec["primary_topic"] = value
                if old != "other" and old not in rec["secondary_topics"]:
                    rec["secondary_topics"].insert(0, old)
        elif action == "add_subtopic" and value not in rec["subtopics"]:
            rec["subtopics"].append(value)
        elif action == "remove_subtopic" and value in rec["subtopics"]:
            rec["subtopics"].remove(value)
        elif action == "set_status":
            rec["status_detected"] = value
        elif action == "set_applicability":
            rec["applicability"] = value
        elif action == "add_template" and value not in rec["templates_detected"]:
            rec["templates_detected"].append(value)
        elif action == "remove_template":
            rec["templates_detected"] = [t for t in rec["templates_detected"] if t != value]
        elif action == "flag":
            rec.setdefault("review_notes", []).append(e.get("note") or value)

        if action != "flag":
            rec["review_required"] = False
        rec.setdefault("overrides_applied", []).append(
            {k: e.get(k) for k in ("action", "value", "note", "author", "date")})
        topic_action = action in ("add_topic", "remove_topic", "set_primary", "add_subtopic",
                                  "remove_subtopic", "confirm")
        if topic_action and "manual" not in rec["classification_method"]:
            rec["classification_method"] = rec["classification_method"] + ["manual"]
        report["applied"] += 1
    return report
