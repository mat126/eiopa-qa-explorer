/* Lexical search (BM25) - same logic as eiopa_qa/search.py, checked by
   tests/test_search_parity.py. BM25 follows rank_bm25.BM25Okapi, as in RAG QRT.
   Classic script (no modules) so that the page also works when opened from disk. */
(function (root) {
  "use strict";

  const TOKEN_RE = /(?:sr|se|s|e|fc|pfe|pf|pp|ep)\.[0-9]{2}\.[0-9]{2}(?:\.[0-9]{2}){0,2}|[rcz][0-9]{4}|[a-z0-9]+/g;
  const CODE_RE = /^(?:sr|se|s|e|fc|pfe|pf|pp|ep)\.[0-9]{2}\.[0-9]{2}/;
  const STOPWORDS = new Set((
    "a an the of for to in on at by with from as into onto over under about " +
    "and or nor but if then than so that this these those it its itself " +
    "is are be been being was were am do does did done has have had having " +
    "shall should must may might can could would will " +
    "which what where when how who whom whose why " +
    "such any each every both either other another same also only very s").split(" "));

  function fold(text) {
    return (text || "").normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase();
  }

  function tokenize(text) {
    const out = [];
    for (const m of fold(text).matchAll(TOKEN_RE)) {
      const t = m[0];
      if (STOPWORDS.has(t)) continue;
      out.push(t);
      if (CODE_RE.test(t) && t.split(".").length - 1 > 2) out.push(t.split(".").slice(0, 3).join("."));
    }
    return out;
  }

  function escapeRe(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }

  // Append the English equivalent of the Italian terms found in the query
  function expandQuery(query, synonyms) {
    let q = fold(query);
    const extra = [];
    const keys = Object.keys(synonyms || {}).sort((a, b) => b.length - a.length);
    for (const it of keys) {
      const re = new RegExp("(?<![a-z0-9])" + escapeRe(fold(it)) + "(?![a-z0-9])", "g");
      if (re.test(q)) {
        extra.push(synonyms[it]);
        q = q.replace(re, " ");
      }
    }
    return extra.length ? query + " " + extra.join(" ") : query;
  }

  function docText(rec) {
    const parts = [rec.qa_title_official || "", rec.question || "", rec.background || "",
                   rec.answer || "", (rec.templates_official || []).join(" ")];
    return parts.filter(Boolean).join("\n");
  }

  class BM25 {
    constructor(corpusTokens, { k1 = 1.5, b = 0.75, epsilon = 0.25 } = {}) {
      this.k1 = k1; this.b = b;
      this.N = corpusTokens.length;
      this.docLen = new Float64Array(this.N);
      this.postings = new Map();
      let total = 0;
      corpusTokens.forEach((toks, d) => {
        this.docLen[d] = toks.length; total += toks.length;
        const tf = new Map();
        for (const t of toks) tf.set(t, (tf.get(t) || 0) + 1);
        for (const [t, f] of tf) {
          if (!this.postings.has(t)) this.postings.set(t, []);
          this.postings.get(t).push([d, f]);
        }
      });
      this.avgdl = this.N ? total / this.N : 0;
      this.idf = new Map();
      let idfSum = 0; const negative = [];
      for (const [t, list] of this.postings) {
        const n = list.length;
        const idf = Math.log(this.N - n + 0.5) - Math.log(n + 0.5);
        this.idf.set(t, idf); idfSum += idf;
        if (idf < 0) negative.push(t);
      }
      const eps = this.idf.size ? epsilon * (idfSum / this.idf.size) : 0;
      for (const t of negative) this.idf.set(t, eps);
    }

    scores(queryTokens) {
      const s = new Float64Array(this.N);
      for (const q of queryTokens) {                // repeated tokens count, as in Python
        const list = this.postings.get(q);
        if (!list) continue;
        const idf = this.idf.get(q);
        for (const [d, f] of list) {
          const denom = f + this.k1 * (1 - this.b + (this.b * this.docLen[d]) / this.avgdl);
          s[d] += idf * ((f * (this.k1 + 1)) / denom);
        }
      }
      return s;
    }
  }

  // Indices of the best positive scores; ties broken by the lower index
  function rank(scores, n) {
    const idx = [];
    for (let i = 0; i < scores.length; i++) if (scores[i] > 0) idx.push(i);
    idx.sort((a, b) => scores[b] - scores[a] || a - b);
    return n == null ? idx : idx.slice(0, n);
  }

  // Search over records: returns {indices, scores, idMatch}
  class QASearch {
    constructor(records, settings, synonyms) {
      this.records = records;
      this.synonyms = synonyms || {};
      this.bm25 = new BM25(records.map((r) => tokenize(docText(r))), settings && settings.bm25);
      this.ids = new Map();             // identifier -> record indices
      records.forEach((r, i) => {
        const keys = [];
        if (r.qa_id != null) keys.push(String(r.qa_id));
        (r.qa_id_aliases || []).forEach((a) => keys.push(String(a)));
        (r.qa_id_secondary || []).forEach((s) => keys.push(s));
        keys.push(r.record_key);
        for (const k of new Set(keys)) {
          if (!this.ids.has(k)) this.ids.set(k, []);
          this.ids.get(k).push(i);
        }
      });
    }

    // "3681", "Q&A 3681", "DORA 301", "dora301", or a record key
    parseId(query) {
      const q = query.trim();
      let m = q.match(/^(?:q&a\s*|id\s*)?(\d{1,5})$/i);
      if (m) return String(parseInt(m[1], 10));
      m = q.match(/^(dora|ficod|priips|sfdr)\s*0*(\d{1,4})$/i);
      if (m) return m[1].toUpperCase() + parseInt(m[2], 10);
      if (this.ids.has(q)) return q;
      return null;
    }

    search(query) {
      const id = this.parseId(query);
      if (id && this.ids.has(id)) return { indices: this.ids.get(id).slice(), scores: null, idMatch: id };
      const tokens = tokenize(expandQuery(query, this.synonyms));
      const scores = this.bm25.scores(tokens);
      return { indices: rank(scores), scores, idMatch: null };
    }
  }

  const api = { fold, tokenize, expandQuery, docText, BM25, rank, QASearch, STOPWORDS };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.QASearchLib = api;
})(typeof window !== "undefined" ? window : globalThis);
