"""Deterministic extraction of technical references from the Q&A texts.

Extraction runs separately on the question, the background and the answer. Every
reference keeps its evidence (field, start and end offsets in the normalised text),
so the user can go back to the passage it comes from.

Rows and columns found in the same Q&A are *not* combined into cells: a cell is
recorded only when the text associates a row and a column explicitly
(``R0010/C0020``, ``C0070/R0200``, ``S.04.05 R0020 C0020``).
"""
from __future__ import annotations

import re

from .normalize import TEXT_FIELDS


RANGE_AFTER = re.compile(r"\s*(?:-|–|to)\s*[RC]\d{4}", re.IGNORECASE)
RANGE_BEFORE = re.compile(r"(?:[RC]\d{4}\s*(?:-|–)|\bto)\s*$", re.IGNORECASE)


def _norm_article(s: str) -> str:
    return re.sub(r"\s+", "", s)


def _norm_template(prefix: str, *levels) -> str:
    return ".".join([prefix.upper()] + [lv for lv in levels if lv])


class Extractor:
    def __init__(self, rules: dict, known_regulation_numbers: list[str]):
        flags = re.IGNORECASE
        self.rules = rules
        self.re_template = re.compile(rules["template"], flags)
        self.re_row = re.compile(rules["row"], flags)
        self.re_col = re.compile(rules["column"], flags)
        self.re_dim = re.compile(rules["dimension"], flags)
        self.re_pair = re.compile(rules["cell_pair"], flags)
        self.re_qualified = re.compile(rules["template_qualified_code"], flags)
        self.window = int(rules.get("cell_template_window", 80))
        self.re_article = re.compile(rules["article"], flags)
        self.re_article_cont = re.compile(rules["article_list_continuation"], flags)
        self.re_regulation = re.compile(rules["regulation_number"], flags)
        self.re_known_regs = re.compile(
            r"(?<![\d/])(" + "|".join(re.escape(n) for n in known_regulation_numbers) + r")(?![\d/])")
        self.re_qa = re.compile(rules["qa_citation"], flags)
        self.re_qa_bare = re.compile(rules["qa_citation_bare"], flags)
        self.re_taxonomy = re.compile(rules["taxonomy_version"], flags)
        self.re_validation = re.compile(rules["validation_rule"])
        self.re_group = re.compile(rules["scope_group"], flags)
        self.re_individual = re.compile(rules["scope_individual"], flags)
        self.group_templates = set(rules["group_templates"])
        self.re_quarterly = re.compile(rules["frequency_quarterly"], flags)
        self.re_annual = re.compile(rules["frequency_annual"], flags)

    # ------------------------------------------------------------------ templates
    def templates(self, text: str, field: str):
        """Templates in a text: list of (base_code, full_code, evidence)."""
        out = []
        for m in self.re_template.finditer(text):
            base = _norm_template(m.group(1), m.group(2), m.group(3))
            full = _norm_template(m.group(1), m.group(2), m.group(3), m.group(4), m.group(5))
            out.append((base, full, {"type": "template", "value": base, "field": field,
                                     "start": m.start(), "end": m.end()}))
        return out

    # ------------------------------------------------------------------ cells
    def cells(self, text: str, field: str, templates_in_field):
        """Explicit cells and template-qualified codes.

        Returns (cells, qualified_codes, evidence). A cell is 'R0010/C0020', prefixed by
        the template when the template is written right before it
        ('S.26.01 R0600/C0020') or within ``cell_template_window`` characters.
        """
        cells, qualified, evidence = [], [], []
        taken = []

        def nearest_template(pos):
            best = None
            for base, _full, ev in templates_in_field:
                if ev["end"] <= pos and pos - ev["end"] <= self.window:
                    best = base
            return best

        for m in self.re_qualified.finditer(text):
            tmpl = m.group(1).upper()
            base = ".".join(tmpl.split(".")[:3])
            codes = [c.upper() for c in (m.group(2), m.group(3)) if c]
            rows = [c for c in codes if c.startswith("R")]
            cols = [c for c in codes if c.startswith("C")]
            taken.append((m.start(), m.end()))
            if rows and cols:
                value = f"{base} {rows[0]}/{cols[0]}"
                cells.append(value)
                evidence.append({"type": "cell", "value": value, "field": field,
                                 "start": m.start(), "end": m.end()})
            else:
                for c in codes:
                    value = f"{base} {c}"
                    qualified.append(value)
                    evidence.append({"type": "template_code", "value": value, "field": field,
                                     "start": m.start(), "end": m.end()})

        for m in self.re_pair.finditer(text):
            if any(s <= m.start() < e for s, e in taken):
                continue
            # 'C0010/R0010-R0120', 'C0010-C0020/R0370', 'R0010/C0010 to R0340/C0030' are ranges, not cells
            if RANGE_AFTER.match(text, m.end()) or RANGE_BEFORE.search(text[max(0, m.start() - 12):m.start()]):
                continue
            row = (m.group(1) or m.group(4)).upper()
            col = (m.group(2) or m.group(3)).upper()
            tmpl = nearest_template(m.start())
            value = f"{tmpl} {row}/{col}" if tmpl else f"{row}/{col}"
            cells.append(value)
            evidence.append({"type": "cell", "value": value, "field": field,
                             "start": m.start(), "end": m.end()})
        return cells, qualified, evidence

    # ------------------------------------------------------------------ articles
    def articles(self, text: str, field: str):
        out = []
        for m in self.re_article.finditer(text):
            values = [_norm_article(m.group(1))]
            end = m.end()
            # "Articles 83 and 84", "Articles 209 to 215"
            while True:
                c = self.re_article_cont.match(text[end:])
                if not c:
                    break
                sep = c.group(0)[: c.group(0).find(c.group(1))]
                v = _norm_article(c.group(1))
                if re.search(r"\bto\b|-|–", sep):
                    values[-1] = f"{values[-1]}-{v}"
                else:
                    values.append(v)
                end += c.end()
            for v in values:
                out.append((v, {"type": "article", "value": v, "field": field,
                                "start": m.start(), "end": end}))
        return out

    # ------------------------------------------------------------------ regulations
    def regulations(self, text: str, field: str):
        out, spans = [], []
        for m in self.re_regulation.finditer(text):
            v = m.group(1)
            spans.append((m.start(1), m.end(1)))
            out.append((v, {"type": "regulation", "value": v, "field": field,
                            "start": m.start(), "end": m.end()}))
        for m in self.re_known_regs.finditer(text):
            if any(s <= m.start() < e for s, e in spans):
                continue
            v = m.group(1)
            out.append((v, {"type": "regulation", "value": v, "field": field,
                            "start": m.start(), "end": m.end()}))
        return out

    # ------------------------------------------------------------------ cited Q&As
    def cited_qas(self, text: str, field: str):
        out = []
        for m in self.re_qa.finditer(text):
            ids = [re.sub(r"\s+", "", m.group(1)).upper()]
            if m.group(2):
                ids += re.findall(r"\d{3,4}", m.group(2))
            for i in ids:
                i = re.sub(r"^(DORA|FICOD)0*(\d)", r"\1\2", i)
                out.append((i, {"type": "qa", "value": i, "field": field,
                                "start": m.start(), "end": m.end()}))
        for m in self.re_qa_bare.finditer(text):
            out.append((m.group(1), {"type": "qa", "value": m.group(1), "field": field,
                                     "start": m.start(1), "end": m.end(1)}))
        return out

    # ------------------------------------------------------------------ all
    def extract(self, rec: dict) -> dict:
        res = {k: [] for k in ("templates_detected", "template_variants", "rows_detected",
                               "columns_detected", "dimensions_detected", "cells_detected",
                               "template_codes", "articles_detected", "regulations_detected",
                               "cited_qa_ids", "taxonomy_versions", "validation_rules")}
        evidence = []
        templates_by_field = {}
        for field in TEXT_FIELDS:
            text = rec.get(field) or ""
            if not text:
                templates_by_field[field] = []
                continue
            tmpls = self.templates(text, field)
            templates_by_field[field] = tmpls
            for base, full, ev in tmpls:
                res["templates_detected"].append(base)
                if full != base:
                    res["template_variants"].append(full)
                evidence.append(ev)

            for rx, key, typ in ((self.re_row, "rows_detected", "row"),
                                 (self.re_col, "columns_detected", "column"),
                                 (self.re_dim, "dimensions_detected", "dimension")):
                for m in rx.finditer(text):
                    res[key].append(m.group(0).upper())
                    evidence.append({"type": typ, "value": m.group(0).upper(), "field": field,
                                     "start": m.start(), "end": m.end()})

            cells, qualified, ev = self.cells(text, field, tmpls)
            res["cells_detected"] += cells
            res["template_codes"] += qualified
            evidence += ev

            for v, e in self.articles(text, field):
                res["articles_detected"].append(v)
                evidence.append(e)
            for v, e in self.regulations(text, field):
                res["regulations_detected"].append(v)
                evidence.append(e)
            for v, e in self.cited_qas(text, field):
                res["cited_qa_ids"].append(v)
                evidence.append(e)
            for m in self.re_taxonomy.finditer(text):
                v = m.group(1) or m.group(2)
                res["taxonomy_versions"].append(v)
                evidence.append({"type": "taxonomy", "value": v, "field": field,
                                 "start": m.start(), "end": m.end()})
            for m in self.re_validation.finditer(text):
                v = re.sub(r"^(BV|TV|EV|PV)[\s-]+", r"\1", m.group(1).upper())
                res["validation_rules"].append(v)
                evidence.append({"type": "validation_rule", "value": v, "field": field,
                                 "start": m.start(), "end": m.end()})

        for k in res:
            res[k] = list(dict.fromkeys(res[k]))
        res["evidence"] = evidence
        res["scope"] = self.scope(rec, res["templates_detected"])
        res["frequency"] = self.frequency(rec)
        return res

    def scope(self, rec: dict, templates: list[str]) -> str | None:
        text = " ".join([rec.get("question") or "", rec.get("background") or ""])
        families = {".".join(t.split(".")[:2]) for t in templates + rec.get("templates_official", [])}
        group = bool(self.re_group.search(text)) or bool(families & self.group_templates)
        individual = bool(self.re_individual.search(text))
        if group and individual:
            return "both"
        if group:
            return "group"
        if individual:
            return "individual"
        return None

    def frequency(self, rec: dict) -> list[str]:
        text = " ".join([rec.get("question") or "", rec.get("background") or ""])
        out = []
        if self.re_quarterly.search(text):
            out.append("quarterly")
        if self.re_annual.search(text):
            out.append("annual")
        return out
