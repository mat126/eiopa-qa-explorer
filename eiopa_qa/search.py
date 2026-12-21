"""Lexical search (BM25), identical to ``web/js/search.js``.

The browser runs the search; this module exists so that the ranking can be
reproduced and tested in Python (parity test in ``tests/test_search_parity.py``).
BM25 follows ``rank_bm25.BM25Okapi``, as in RAG QRT.
"""
from __future__ import annotations

import math
import re
import unicodedata

TOKEN_RE = re.compile(r"(?:sr|se|s|e|fc|pfe|pf|pp|ep)\.[0-9]{2}\.[0-9]{2}(?:\.[0-9]{2}){0,2}|[rcz][0-9]{4}|[a-z0-9]+")
CODE_RE = re.compile(r"^(?:sr|se|s|e|fc|pfe|pf|pp|ep)\.[0-9]{2}\.[0-9]{2}")

STOPWORDS = set("""
a an the of for to in on at by with from as into onto over under about
and or nor but if then than so that this these those it its itself
is are be been being was were am do does did done has have had having
shall should must may might can could would will
which what where when how who whom whose why
such any each every both either other another same also only very s
""".split())


def fold(text: str) -> str:
    """Lowercase, compatibility decomposition, accents removed (same as the JS version)."""
    s = unicodedata.normalize("NFKD", text or "")
    s = "".join(ch for ch in s if not unicodedata.category(ch).startswith("M"))
    return s.lower()


def tokenize(text: str) -> list[str]:
    out = []
    for t in TOKEN_RE.findall(fold(text)):
        if t in STOPWORDS:
            continue
        out.append(t)
        if CODE_RE.match(t) and t.count(".") > 2:
            out.append(".".join(t.split(".")[:3]))       # s.06.02.01 also counts as s.06.02
    return out


def expand_query(query: str, synonyms: dict[str, str]) -> str:
    """Append the English equivalent of the Italian terms found in the query."""
    q = fold(query)
    extra = []
    for it in sorted(synonyms, key=len, reverse=True):
        pattern = r"(?<![a-z0-9])" + re.escape(fold(it)) + r"(?![a-z0-9])"
        if re.search(pattern, q):
            extra.append(synonyms[it])
            q = re.sub(pattern, " ", q)
    return query if not extra else query + " " + " ".join(extra)


def doc_text(rec: dict) -> str:
    """Text indexed for a record."""
    parts = [rec.get("qa_title_official") or "", rec.get("question") or "",
             rec.get("background") or "", rec.get("answer") or "",
             " ".join(rec.get("templates_official") or [])]
    return "\n".join(p for p in parts if p)


class BM25:
    """BM25 Okapi with the same IDF floor as rank_bm25."""

    def __init__(self, corpus_tokens: list[list[str]], k1=1.5, b=0.75, epsilon=0.25):
        self.k1, self.b = k1, b
        self.N = len(corpus_tokens)
        self.doc_len = [len(d) for d in corpus_tokens]
        self.avgdl = sum(self.doc_len) / self.N if self.N else 0
        self.postings: dict[str, list[tuple[int, int]]] = {}
        for d, toks in enumerate(corpus_tokens):
            tf = {}
            for t in toks:
                tf[t] = tf.get(t, 0) + 1
            for t, f in tf.items():
                self.postings.setdefault(t, []).append((d, f))
        self.idf = {}
        idf_sum, negative = 0.0, []
        for t, plist in self.postings.items():
            n = len(plist)
            idf = math.log(self.N - n + 0.5) - math.log(n + 0.5)
            self.idf[t] = idf
            idf_sum += idf
            if idf < 0:
                negative.append(t)
        eps = epsilon * (idf_sum / len(self.idf)) if self.idf else 0
        for t in negative:
            self.idf[t] = eps

    def scores(self, query_tokens: list[str]) -> list[float]:
        s = [0.0] * self.N
        for q in query_tokens:
            plist = self.postings.get(q)
            if not plist:
                continue
            idf = self.idf[q]
            for d, f in plist:
                denom = f + self.k1 * (1 - self.b + self.b * self.doc_len[d] / self.avgdl)
                s[d] += idf * (f * (self.k1 + 1)) / denom
        return s


def rank(scores: list[float], n: int = 20) -> list[int]:
    """Indices of the best positive scores; ties broken by the lower index (as in JS)."""
    idx = [i for i, v in enumerate(scores) if v > 0]
    idx.sort(key=lambda i: (-scores[i], i))
    return idx[:n]
