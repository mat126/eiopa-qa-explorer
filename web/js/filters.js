/* Filter state, matching and facet counts for the Explorer. */
(function (root) {
  "use strict";

  const SET_KEYS = ["family", "regulation", "topic", "subtopic", "pillar", "scope", "status", "applicability"];

  function emptyState() {
    const s = { q: "", sort: "relevance", page: 1, template: "", yearFrom: "", yearTo: "", month: "",
                primaryOnly: false, modified: false, review: false, officialTopic: "any", hideRejected: false };
    for (const k of SET_KEYS) s[k] = new Set();
    return s;
  }

  // Values of a record for each multi-select facet
  const FACET_VALUES = {
    family: (r) => r.regulation_families || [],
    regulation: (r) => r.regulation_ids || [],
    topic: (r, s) => (s.primaryOnly ? [r.primary_topic] : [r.primary_topic, ...(r.secondary_topics || [])]),
    subtopic: (r) => r.subtopics || [],
    pillar: (r) => [r.pillar || "Undefined"],
    scope: (r) => [r.scope || "none"],
    status: (r) => [r.status_detected],
    applicability: (r) => [r.applicability],
  };

  function year(r) { return r.answered_on ? parseInt(r.answered_on.slice(0, 4), 10) : null; }
  function month(r) { return r.answered_on ? parseInt(r.answered_on.slice(5, 7), 10) : null; }

  function normTemplateQuery(q) {
    return (q || "").toUpperCase().replace(/\s+/g, "").replace(/^SR\./, "S.").replace(/\.$/, "");
  }

  function templateCodes(r) {
    const all = [...(r.templates_official || []), ...(r.templates_detected || []), ...(r.template_variants || [])];
    return all.map((t) => t.replace(/^SR\./, "S."));
  }

  // Does the record pass every filter except `skip`?
  function passes(r, s, skip) {
    for (const k of SET_KEYS) {
      if (k === skip || !s[k].size) continue;
      const vals = FACET_VALUES[k](r, s);
      if (!vals.some((v) => s[k].has(v))) return false;
    }
    if (skip !== "template" && s.template) {
      const q = normTemplateQuery(s.template);
      if (!templateCodes(r).some((t) => t === q || t.startsWith(q + "."))) return false;
    }
    if (skip !== "year" && (s.yearFrom || s.yearTo)) {
      const y = year(r);
      if (y == null) return false;
      if (s.yearFrom && y < +s.yearFrom) return false;
      if (s.yearTo && y > +s.yearTo) return false;
    }
    if (skip !== "month" && s.month && month(r) !== +s.month) return false;
    if (s.modified && !((r.record_version || 1) > 1)) return false;
    if (s.review && !r.review_required) return false;
    if (s.officialTopic === "with" && !r.qa_topic) return false;
    if (s.officialTopic === "without" && r.qa_topic) return false;
    if (s.hideRejected && (r.status_detected === "rejected")) return false;
    return true;
  }

  // Facet counts on the records that match the search and every other filter
  function facetCounts(records, candidates, s) {
    const out = {};
    for (const k of SET_KEYS) {
      const c = new Map();
      for (const i of candidates) {
        const r = records[i];
        if (!passes(r, s, k)) continue;
        for (const v of new Set(FACET_VALUES[k](r, s))) c.set(v, (c.get(v) || 0) + 1);
      }
      out[k] = c;
    }
    return out;
  }

  function activeCount(s) {
    let n = 0;
    for (const k of SET_KEYS) n += s[k].size;
    if (s.template) n++;
    if (s.yearFrom || s.yearTo) n++;
    if (s.month) n++;
    for (const k of ["modified", "review", "hideRejected"]) if (s[k]) n++;
    if (s.officialTopic !== "any") n++;
    return n;
  }

  // ------------------------------------------------------------ URL hash <-> state
  function toParams(s) {
    const p = new URLSearchParams();
    if (s.q) p.set("q", s.q);
    if (s.sort !== "relevance") p.set("sort", s.sort);
    if (s.page > 1) p.set("page", s.page);
    for (const k of SET_KEYS) if (s[k].size) p.set(k, [...s[k]].join("|"));
    for (const k of ["template", "yearFrom", "yearTo", "month"]) if (s[k]) p.set(k, s[k]);
    for (const k of ["primaryOnly", "modified", "review", "hideRejected"]) if (s[k]) p.set(k, "1");
    if (s.officialTopic !== "any") p.set("officialTopic", s.officialTopic);
    return p.toString();
  }

  function fromParams(str) {
    const s = emptyState();
    const p = new URLSearchParams(str || "");
    s.q = p.get("q") || "";
    s.sort = p.get("sort") || "relevance";
    s.page = Math.max(1, parseInt(p.get("page") || "1", 10) || 1);
    for (const k of SET_KEYS) if (p.get(k)) s[k] = new Set(p.get(k).split("|").filter(Boolean));
    for (const k of ["template", "yearFrom", "yearTo", "month"]) s[k] = p.get(k) || "";
    for (const k of ["primaryOnly", "modified", "review", "hideRejected"]) s[k] = p.get(k) === "1";
    s.officialTopic = p.get("officialTopic") || "any";
    return s;
  }

  root.QAFilters = { SET_KEYS, emptyState, passes, facetCounts, activeCount, toParams, fromParams,
                     year, month, templateCodes, normTemplateQuery };
})(window);
