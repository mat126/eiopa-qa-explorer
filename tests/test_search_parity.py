"""Parity of the lexical search between Python (eiopa_qa.search), rank_bm25 and the browser
(web/js/search.js, run with Node). Uses the full web data file when it exists."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from eiopa_qa.search import BM25, doc_text, expand_query, rank, tokenize

REPO = Path(__file__).resolve().parent.parent
WEB_DATA = REPO / "web" / "assets" / "data" / "qa_data.js"

QUERIES = [
    "look-through of collective investment undertakings",
    "S.06.02 CIC code",
    "S.23.01.04 R0200/C0010 reconciliation reserve",
    "riserve tecniche migliore stima",
    "risk margin cost of capital",
    "mass lapse shock year-end",
    "BV1243 LEI code None",
    "Taxonomy 2.8.0",
    "ICT third-party register of information",
    "contract boundaries unbundling",
    "mortalità longevità",
    "volatility adjustment VA",
]


def _records():
    if not WEB_DATA.exists():
        pytest.skip("web data not generated: run the pipeline first")
    text = WEB_DATA.read_text(encoding="utf-8")
    data = json.loads(text[text.index("window.QA_DATA = ") + 17:].rstrip().rstrip(";"))
    return data["records"], data["meta"]["query_synonyms_it"]


def test_tokenizer_basics():
    assert tokenize("S.06.02.01.01 and R0010 of the Funds") == ["s.06.02.01.01", "s.06.02", "r0010", "funds"]
    assert tokenize("Mortalità 𝑟isk") == ["mortalita", "risk"]
    assert expand_query("riserve tecniche e mortalità", {"riserve tecniche": "technical provisions",
                                                          "mortalità": "mortality"}).endswith("technical provisions mortality")


def test_python_bm25_equals_rank_bm25():
    rb = pytest.importorskip("rank_bm25")
    records, syn = _records()
    corpus = [tokenize(doc_text(r)) for r in records]
    ours = BM25(corpus)
    ref = rb.BM25Okapi(corpus)
    for q in QUERIES:
        toks = tokenize(expand_query(q, syn))
        a, b = ours.scores(toks), ref.get_scores(toks)
        assert max(abs(x - y) for x, y in zip(a, b)) < 1e-9, q


def test_python_equals_browser():
    if not shutil.which("node"):
        pytest.skip("node not available")
    records, syn = _records()
    corpus = [tokenize(doc_text(r)) for r in records]
    bm = BM25(corpus)
    expected = {q: rank(bm.scores(tokenize(expand_query(q, syn))), 20) for q in QUERIES}
    script = f"""
      const lib = require({json.dumps(str(REPO / 'web' / 'js' / 'search.js'))});
      const fs = require('fs');
      const text = fs.readFileSync({json.dumps(str(WEB_DATA))}, 'utf8');
      const data = JSON.parse(text.slice(text.indexOf('window.QA_DATA = ') + 17).trim().replace(/;$/, ''));
      const s = new lib.QASearch(data.records, data.meta.search, data.meta.query_synonyms_it);
      const out = {{}};
      for (const q of {json.dumps(QUERIES)}) out[q] = {{ idx: s.search(q).indices.slice(0, 20),
        tokens: lib.tokenize(lib.expandQuery(q, data.meta.query_synonyms_it)) }};
      process.stdout.write(JSON.stringify(out));
    """
    res = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True, timeout=120)
    got = json.loads(res.stdout)
    for q in QUERIES:
        assert got[q]["tokens"] == tokenize(expand_query(q, syn)), q
        assert got[q]["idx"] == expected[q], q
