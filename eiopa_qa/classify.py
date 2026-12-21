"""Multi-label thematic classification.

Evidence for each macro topic comes from several levels, each with a weight in
``settings.json``:

1. official QA Topic, through ``topic_mapping.json``;
2. regulation reference, through ``regulations.json``;
3. templates in the official Template field and in the text, through ``template_mapping.json``;
4. keyword dictionaries (``keywords_en.json``).

Weights are combined with a noisy-OR (``1 - prod(1 - w)``), so independent pieces of
evidence reinforce each other without exceeding 1. Generic topics (Reporting,
Disclosure, Other) are chosen as primary topic only when no specific topic has
enough evidence. Low scores are flagged with ``review_required`` instead of being
forced.
"""
from __future__ import annotations

import re
from collections import defaultdict

from .normalize import TEXT_FIELDS

_REGEX_META = re.compile(r"\\[dDwWsSbB]|[\\()\[\]{}?*+|^$.:,'-]|\d")


def _is_acronym(term: str) -> bool:
    """Acronyms (SCR, VA, CIUs?) are matched case-sensitively, other terms are not."""
    core = re.sub(r"s\?$", "", term)
    letters = _REGEX_META.sub("", core).replace(" ", "")
    return bool(letters) and letters.isupper()


def _compile_term(term: str):
    flags = 0 if _is_acronym(term) else re.IGNORECASE
    return re.compile(r"(?<![\w-])(?:" + term + r")(?![\w-])", flags)


class Classifier:
    def __init__(self, cfg):
        self.cfg = cfg
        self.w = cfg.settings["classification"]["weights"]
        self.secondary_min = cfg.settings["classification"]["secondary_min_score"]
        self.review_below = cfg.settings["classification"]["review_below"]
        self.topic_map = cfg.topic_mapping["topics"]
        tm = cfg.template_mapping
        self.template_map = tm["templates"]
        self.prefix_norm = tm.get("normalize_prefix", {})
        self.article_map = cfg.article_mapping["acts"]
        c = cfg.settings["classification"]
        self.precedence = [dict(r, rx=re.compile(r["pattern"], re.IGNORECASE)) for r in c.get("precedence", [])]
        self.generic_override_min = c.get("generic_override_min", 1.01)
        # keywords: macro -> list of (term, compiled, subtopic or None)
        self.keywords = {}
        for mid, kw in cfg.keywords["macros"].items():
            entries = [(t, _compile_term(t), None) for t in kw.get("terms", [])]
            for sub, terms in kw.get("subtopics", {}).items():
                entries += [(t, _compile_term(t), sub) for t in terms]
            self.keywords[mid] = entries

    # ------------------------------------------------------------------ helpers
    def template_entry(self, code: str):
        """Most specific mapping for a template code (S.26.01 -> S.26 -> prefix)."""
        parts = code.upper().split(".")
        prefix = self.prefix_norm.get(parts[0], parts[0])
        parts = [prefix] + parts[1:]
        for n in (3, 2, 1):
            if len(parts) >= n:
                key = ".".join(parts[:n])
                if key in self.template_map:
                    return key, self.template_map[key]
        return None, None

    def article_entry(self, act_id: str, article: str):
        """Mapping (macros, subtopics) of an article of a mapped act, or None."""
        spec = self.article_map.get(act_id)
        m = re.match(r"^(\d{1,3})([a-z]?)", article.lower())
        if not spec or not m:
            return None
        num, letter = int(m.group(1)), m.group(2)
        explicit = spec.get("explicit", {})
        for key in (f"{num}{letter}", str(num)):
            if key in explicit:
                return explicit[key]
        for lo, hi, macros, subs in spec.get("ranges", []):
            if lo <= num <= hi:
                return macros, subs
        return None

    def keyword_hits(self, rec: dict):
        """Matched terms per macro: {macro: {term: best field weight}} and subtopics per macro."""
        hits = defaultdict(dict)
        subs = defaultdict(set)
        field_weight = {"question": 1.0, "background": 0.5, "answer": 0.5}
        for field in TEXT_FIELDS:
            text = rec.get(field) or ""
            if not text:
                continue
            for mid, entries in self.keywords.items():
                for term, rx, sub in entries:
                    if rx.search(text):
                        hits[mid][term] = max(hits[mid].get(term, 0), field_weight[field])
                        if sub:
                            subs[mid].add(sub)
        return hits, subs

    # ------------------------------------------------------------------ main
    def classify(self, rec: dict, ext: dict, refs: list[dict], use_official: bool = True) -> dict:
        evidence = defaultdict(list)          # macro -> [(method, weight, detail)]
        subtopics = defaultdict(set)

        def add(mid, method, weight, detail, subs=()):
            evidence[mid].append((method, weight, detail))
            subtopics[mid].update(subs)

        if use_official:
            for topic in rec.get("qa_topics", []):
                m = self.topic_map.get(topic, {})
                for mid in m.get("macros", []):
                    w = self.w["official_topic_generic"] if self.cfg.is_generic(mid) else self.w["official_topic"]
                    add(mid, "official_topic", w, topic, m.get("subtopics", []))

        for ref in refs:
            for mid, w in ref.get("macros", {}).items():
                add(mid, "regulation", w, ref["id"])

        def add_templates(codes, method, weight):
            for code in codes:
                key, entry = self.template_entry(code)
                if not entry:
                    continue
                for i, mid in enumerate(entry["macros"]):
                    add(mid, method, weight * (0.8 ** i), code, entry.get("subtopics", []) if i == 0 else ())

        add_templates(rec.get("templates_official", []), "template_field", self.w["template_field"])
        q_tmpl = {e["value"] for e in ext["evidence"] if e["type"] == "template" and e["field"] == "question"}
        o_tmpl = {e["value"] for e in ext["evidence"] if e["type"] == "template" and e["field"] != "question"}
        add_templates(sorted(q_tmpl), "template_text", self.w["template_text_question"])
        add_templates(sorted(o_tmpl - q_tmpl), "template_text", self.w["template_text_other"])

        # articles: only when the record refers to exactly one mapped act
        mapped = [r["id"] for r in refs if r["id"] in self.article_map]
        if len(mapped) == 1:
            act = mapped[0]
            q_articles = [e["value"] for e in ext["evidence"] if e["type"] == "article" and e["field"] == "question"]
            for arts, method, weight in ((rec.get("articles_official", []), "article_field", self.w["article_field"]),
                                         (q_articles, "article_text", self.w["article_text_question"])):
                for art in arts:
                    entry = self.article_entry(act, art)
                    if not entry:
                        continue
                    macros, subs = entry
                    for i, mid in enumerate(macros):
                        add(mid, method, weight * (0.8 ** i), f"{act} Art. {art}", subs if i == 0 else ())

        if ext.get("validation_rules"):
            add("data_quality", "validation_rule", self.w["validation_rule_detected"],
                ", ".join(ext["validation_rules"][:5]), ["Validations"])
        if ext.get("taxonomy_versions"):
            add("taxonomy_xbrl", "taxonomy_version", self.w["taxonomy_version_detected"],
                ", ".join(ext["taxonomy_versions"][:5]))

        # rules of the annotation guide that decide the primary topic (settings.json -> precedence)
        qb = " ".join([rec.get("question") or "", rec.get("background") or ""])
        fired = None
        # rule 9: DORA, IDD, PRIIPs, PEPP, IORP, FICOD... keep their own topic
        other_framework = any(not r.get("solvency_ii") and r.get("macros") for r in refs)
        for rule in ([] if other_framework else self.precedence):
            m = rule["rx"].search(qb)
            if not m:
                continue
            if rule.get("needs_validation_rule") and not ext.get("validation_rules"):
                continue
            add(rule["macro"], rule["method"], rule["weight"], m.group(0))
            fired = fired or rule["macro"]

        hits, kw_subs = self.keyword_hits(rec)
        for mid, terms in hits.items():
            n_eff = sum(terms.values())
            w = min(self.w["keyword_max"], self.w["keyword_per_term"] * n_eff)
            add(mid, "keywords", w, ", ".join(sorted(terms)), kw_subs.get(mid, ()))

        # noisy-OR per macro; for each method only the strongest piece of evidence counts
        scores = {}
        for mid, evs in evidence.items():
            best = {}
            for method, w, _ in evs:
                best[method] = max(best.get(method, 0), w)
            p = 1.0
            for w in best.values():
                p *= (1 - w)
            scores[mid] = round(1 - p, 4)

        ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
        specific = [(m, s) for m, s in ranked if not self.cfg.is_generic(m)]
        weak_generic = False
        if fired:
            primary, pscore = fired, scores[fired]
        elif specific and specific[0][1] >= self.secondary_min:
            primary, pscore = specific[0]
        elif ranked:
            primary, pscore = ranked[0]
            # a generic topic supported only by the regulation says little: a specific topic with
            # some evidence is preferred, and the record is flagged for review
            if self.cfg.is_generic(primary) and {e[0] for e in evidence[primary]} <= {"regulation"}:
                weak_generic = True
                if specific and specific[0][1] >= self.generic_override_min:
                    primary, pscore = specific[0]
        else:
            primary, pscore = "other", 0.0
        # rule 6 of the annotation guide: a module of the SCR is preferred to the SCR as a whole
        if not fired:
            children = [(m, sc) for m, sc in ranked if self.cfg.parent(m) == primary and sc >= self.secondary_min]
            if children:
                primary, pscore = children[0]
        secondary = [m for m, s in ranked if m != primary and s >= self.secondary_min]

        # a sub-module (e.g. Market Risk) implies its parent (SCR)
        implied = []
        for mid in [primary] + secondary:
            par = self.cfg.parent(mid)
            if par and par != primary and par not in secondary and par not in implied:
                implied.append(par)
        secondary += implied
        assigned = [primary] + secondary
        subs = sorted({s for m in assigned for s in subtopics.get(m, ())})
        methods = sorted({ev[0] for ev in evidence.get(primary, [])})
        review = pscore < self.review_below or primary == "other" or weak_generic

        return {
            "primary_topic": primary,
            "secondary_topics": secondary,
            "subtopics": subs,
            "topic_scores": dict(ranked),
            "classification_method": methods,
            "classification_score": pscore,
            "classification_evidence": {m: [{"method": a, "weight": round(b, 3), "detail": c}
                                            for a, b, c in evs] for m, evs in evidence.items()},
            "implied_topics": implied,
            "keywords": sorted({t for terms in hits.values() for t in terms}),
            "review_required": review,
            "pillar": self.pillar(primary, refs),
        }

    def pillar(self, primary: str, refs: list[dict]) -> str:
        pillars = {r["pillar"] for r in refs if r.get("pillar")}
        if len(pillars) == 1:
            return pillars.pop()
        if len(pillars) > 1:
            real = pillars - {"Not applicable"}
            return real.pop() if len(real) == 1 else "Cross-pillar"
        return self.cfg.macros.get(primary, {}).get("pillar", "Undefined")
