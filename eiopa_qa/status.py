"""Derived status of a Q&A, applicability of the regulations it refers to and
reliability of the answer date.

None of these is official information: the Excel export has no status field.
Everything here is labelled as *detected* or *derived* in the outputs.
"""
from __future__ import annotations

import re
from datetime import date


class StatusDetector:
    def __init__(self, rules: dict):
        self.rejected = [re.compile(p, re.IGNORECASE) for p in rules["rejected"]]
        self.partial = [re.compile(p, re.IGNORECASE) for p in rules["partial"]]
        self.reasons = [(r["id"], re.compile(r["pattern"], re.IGNORECASE)) for r in rules["reasons"]]
        self.partial_after = re.compile(rules["partial_after"], re.IGNORECASE) if rules.get("partial_after") else None
        self.partial_window = int(rules.get("partial_after_window", 600))
        self.reason_labels = {r["id"]: r["label"] for r in rules["reasons"]}

    def detect(self, answer: str) -> dict:
        """Status of the answer: 'answered', 'rejected', 'partially_rejected' or 'no_answer'."""
        if not answer.strip():
            return {"status_detected": "no_answer", "rejection_reasons": [], "status_evidence": None,
                    "rejected_with_explanation": False}
        match = None
        for rx in self.rejected:
            match = rx.search(answer)
            if match:
                break
        if not match:
            return {"status_detected": "answered", "rejection_reasons": [], "status_evidence": None,
                    "rejected_with_explanation": False}
        n_rejections = sum(len(rx.findall(answer)) for rx in self.rejected)
        # 'first question rejected' + 'second question rejected' = the whole Q&A is rejected
        partial = n_rejections == 1 and any(rx.search(answer) for rx in self.partial)
        # 'rejected ... However, EIOPA confirms that ...': rejected, but explained anyway
        explained = bool(self.partial_after and self.partial_after.search(
            answer, match.end(), match.end() + self.partial_window))
        # The reason is looked for in the sentence of the rejection and in the next one
        window = answer[max(0, match.start() - 200): match.end() + 400]
        reasons = [rid for rid, rx in self.reasons if rx.search(window)]
        return {
            "status_detected": "partially_rejected" if partial else "rejected",
            "rejection_reasons": reasons or ["other"],
            "status_evidence": {"field": "answer", "start": match.start(), "end": match.end()},
            "rejected_with_explanation": explained and not partial,
        }


class RegulationResolver:
    """Map atomic 'Regulation Reference' values to the entries of regulations.json."""

    def __init__(self, regulations_cfg: dict):
        self.refs = regulations_cfg["references"]
        self._cache: dict[str, dict | None] = {}

    def resolve(self, name: str) -> dict | None:
        if name in self._cache:
            return self._cache[name]
        low = name.lower()
        found = None
        for ref in self.refs:
            m = ref["match"].lower()
            if (ref.get("exact") and low == m) or (not ref.get("exact") and m in low):
                found = ref
                break
        self._cache[name] = found
        return found

    def resolve_all(self, names: list[str]) -> tuple[list[dict], list[str]]:
        refs, unknown = [], []
        for n in names:
            r = self.resolve(n)
            if r is None:
                unknown.append(n)
            elif r not in refs:
                refs.append(r)
        return refs, unknown


def applicability(refs: list[dict]) -> str:
    """Overall applicability of a Q&A from the applicability of its regulations."""
    values = {r.get("applicability", "to_verify") for r in refs}
    if not values:
        return "to_verify"
    if values == {"in_force"}:
        return "in_force"
    if values == {"repealed"}:
        return "repealed"
    if "repealed" in values and "in_force" in values:
        return "mixed"
    if "repealed" in values:
        return "repealed"
    return "to_verify"


def answer_date_reliable(submitted_on: str | None, answered_on: str | None, rule: dict) -> bool:
    """False for answers that look like the 2019 bulk migration (see settings.json)."""
    if not answered_on:
        return False
    a = date.fromisoformat(answered_on)
    if not (date.fromisoformat(rule["answered_from"]) <= a <= date.fromisoformat(rule["answered_to"])):
        return True
    if not submitted_on:
        return False
    return date.fromisoformat(submitted_on) >= date.fromisoformat(rule["submitted_before"])
