/* Explorer: search, combinable filters, sortable and paginated results, Q&A cards. */
(function (root) {
  "use strict";
  const App = root.App;
  const { h } = App;
  const F = root.QAFilters;
  const { t, fmtNum, fmtDate } = root.I18N;
  const PAGE = 20;

  let state = F.emptyState();
  let openKeys = new Set();
  let dom = null;              // persistent nodes of the view
  let lastHashQuery = null;
  let builtLang = null;

  // ------------------------------------------------------------ results
  function computeResults() {
    const recs = App.records;
    let candidates, scores = null, idMatch = null;
    const q = state.q.trim();
    if (q) {
      const res = App.search.search(q);
      candidates = res.indices; scores = res.scores; idMatch = res.idMatch;
    } else {
      candidates = recs.map((r, i) => i);
    }
    const filtered = candidates.filter((i) => F.passes(recs[i], state, null));
    const sort = q && state.sort === "relevance" ? "relevance" : (state.sort === "relevance" ? "newest" : state.sort);
    const cmpDate = (a, b) => (recs[b].answered_on || "").localeCompare(recs[a].answered_on || "") || (recs[b].qa_id || 0) - (recs[a].qa_id || 0);
    if (sort === "newest") filtered.sort(cmpDate);
    else if (sort === "oldest") filtered.sort((a, b) => -cmpDate(a, b));
    else if (sort === "id") filtered.sort((a, b) => (recs[a].qa_id || 0) - (recs[b].qa_id || 0) || recs[a].record_key.localeCompare(recs[b].record_key));
    return { candidates, filtered, scores, idMatch };
  }

  // ------------------------------------------------------------ facets
  const FACETS = [
    { key: "family", label: "f_family", lab: (v) => v },
    { key: "regulation", label: "f_regulation", lab: (v) => App.regLabel(v) },
    { key: "topic", label: "f_topic", lab: (v) => App.macroLabel(v), extra: true },
    { key: "subtopic", label: "f_subtopic", lab: (v) => v },
    { key: "pillar", label: "f_pillar", lab: (v) => v },
    { key: "scope", label: "f_scope", lab: (v) => App.scopeLabel(v) },
    { key: "status", label: "f_status", lab: (v) => App.statusLabel(v), open: true },
    { key: "applicability", label: "f_applicability", lab: (v) => App.applicabilityLabel(v) },
  ];
  const openFacets = new Set(["family", "topic", "status"]);

  function facetBlock(f, counts) {
    const c = counts[f.key];
    const values = new Set([...c.keys(), ...state[f.key]]);
    const opts = [...values].sort((a, b) => (c.get(b) || 0) - (c.get(a) || 0) || String(f.lab(a)).localeCompare(String(f.lab(b))));
    const det = h("details", { class: "facet", open: openFacets.has(f.key) || state[f.key].size > 0 },
      h("summary", null, h("span", null, t(f.label),
        state[f.key].size ? h("span", { class: "count-active", text: ` (${state[f.key].size})` }) : null)));
    det.addEventListener("toggle", () => { if (det.open) openFacets.add(f.key); else openFacets.delete(f.key); });
    if (f.extra) {
      const cb = h("input", { type: "checkbox", checked: state.primaryOnly });
      cb.addEventListener("change", () => { state.primaryOnly = cb.checked; update(true); });
      det.appendChild(h("label", { class: "toggle small" }, cb, t("f_primary")));
    }
    const box = h("div", { class: "facet-options" });
    for (const v of opts) {
      const n = c.get(v) || 0;
      const cb = h("input", { type: "checkbox", checked: state[f.key].has(v) });
      cb.addEventListener("change", () => {
        if (cb.checked) state[f.key].add(v); else state[f.key].delete(v);
        update(true);
      });
      box.appendChild(h("label", { class: "facet-option" + (n ? "" : " zero") }, cb,
        h("span", { text: f.lab(v) }), h("span", { class: "n", text: fmtNum(n) })));
    }
    det.appendChild(box);
    return det;
  }

  function otherFilters(years, templates) {
    const tpl = h("input", { type: "text", value: state.template, placeholder: t("f_template_ph"), list: "tpl-list",
                             "aria-label": t("f_template") });
    tpl.addEventListener("change", () => { state.template = tpl.value.trim(); update(true); });
    const dl = h("datalist", { id: "tpl-list" }, templates.map((x) => h("option", { value: x })));

    const yearSel = (key, label) => {
      const s = h("select", { "aria-label": label }, h("option", { value: "", text: label }),
        years.map((y) => h("option", { value: y, selected: String(state[key]) === String(y), text: y })));
      s.addEventListener("change", () => { state[key] = s.value; update(true); });
      return s;
    };
    const monthSel = h("select", { "aria-label": t("f_month"), class: "month-select" },
      h("option", { value: "", text: t("f_month_all") }),
      Array.from({ length: 12 }, (_, i) => i + 1).map((m) =>
        h("option", { value: m, selected: String(state.month) === String(m), text: root.I18N.monthName(m) })));
    monthSel.addEventListener("change", () => { state.month = monthSel.value; update(true); });
    const toggle = (key, label) => {
      const cb = h("input", { type: "checkbox", checked: state[key] });
      cb.addEventListener("change", () => { state[key] = cb.checked; update(true); });
      return h("label", { class: "toggle" }, cb, label);
    };
    const official = h("select", { "aria-label": "official topic" },
      [["any", "—"], ["with", t("f_official_topic")], ["without", t("f_no_official_topic")]].map(([v, l]) =>
        h("option", { value: v, selected: state.officialTopic === v, text: l })));
    official.addEventListener("change", () => { state.officialTopic = official.value; update(true); });

    return [
      h("div", { class: "facet" }, h("h3", { text: t("f_template") }), tpl, dl),
      h("div", { class: "facet" }, h("h3", { text: t("f_year") }),
        h("div", { class: "range" }, yearSel("yearFrom", t("f_from")), yearSel("yearTo", t("f_to"))), monthSel),
      h("div", { class: "facet" }, h("h3", { text: t("f_flags") }), official,
        toggle("hideRejected", t("f_hide_rejected")), toggle("review", t("f_review")), toggle("modified", t("f_modified"))),
    ];
  }

  // ------------------------------------------------------------ text with highlighted references
  const FIELD_CODE = { question: "q", background: "b", answer: "a" };

  function highlightedText(r, field, terms) {
    const text = r[field] || "";
    const spans = [];
    for (const [type, value, f, s, e] of r.evidence || []) {
      if (f === FIELD_CODE[field]) spans.push({ s, e, type, value, prio: 2 });
    }
    if (r.status_evidence && r.status_evidence[0] === FIELD_CODE[field]) {
      spans.push({ s: r.status_evidence[1], e: r.status_evidence[2], type: "status", value: "", prio: 3 });
    }
    for (const re of terms) {
      re.lastIndex = 0;
      let m;
      while ((m = re.exec(text)) && spans.length < 2000) {
        spans.push({ s: m.index, e: m.index + m[0].length, type: "match", prio: 1 });
        if (m[0].length === 0) re.lastIndex++;
      }
    }
    spans.sort((a, b) => a.s - b.s || b.prio - a.prio || b.e - a.e);
    const out = [];
    let pos = 0;
    for (const sp of spans) {
      if (sp.s < pos) continue;
      if (sp.s > pos) out.push(text.slice(pos, sp.s));
      const piece = text.slice(sp.s, sp.e);
      if (sp.type === "match") out.push(h("mark", null, piece));
      else if (sp.type === "status") out.push(h("mark", { title: t("k_status") }, piece));
      else if (sp.type === "qa") {
        const targets = (App.search.ids.get(sp.value) || []).map((i) => App.records[i]).filter((x) => x.record_key !== r.record_key);
        out.push(targets.length
          ? h("a", { class: "ref ref-qa", href: "#qa/" + encodeURIComponent(targets[0].record_key), title: "Q&A " + sp.value }, piece)
          : h("span", { class: "ref", title: "Q&A " + sp.value }, piece));
      } else out.push(h("span", { class: "ref", title: `${sp.type}: ${sp.value}` }, piece));
      pos = sp.e;
    }
    if (pos < text.length) out.push(text.slice(pos));
    return h("p", { class: "qa-text" }, out);
  }

  function queryTerms() {
    const q = state.q.trim();
    if (!q || App.search.parseId(q)) return [];
    const words = q.split(/[^\p{L}\p{N}.]+/u).map((w) => w.replace(/^\.+|\.+$/g, "")).filter((w) => w.length >= 3 &&
      !root.QASearchLib.STOPWORDS.has(w.toLowerCase()));
    return [...new Set(words)].slice(0, 8).map((w) =>
      new RegExp("(?<![\\p{L}\\p{N}])" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "(?![\\p{L}\\p{N}])", "giu"));
  }

  // ------------------------------------------------------------ card
  function badges(r) {
    const out = [];
    if (r.status_detected === "rejected") out.push(h("span", { class: "badge rejected", title: t("f_status") },
      "✕ " + t("st_rejected") + (r.rejected_with_explanation ? " · " + t("badge_explained") : "")));
    if (r.status_detected === "partially_rejected") out.push(h("span", { class: "badge partial" }, "◐ " + t("st_partially_rejected")));
    if (r.status_detected === "no_answer") out.push(h("span", { class: "badge noanswer" }, "○ " + t("st_no_answer")));
    if (r.applicability === "repealed" || r.applicability === "mixed")
      out.push(h("span", { class: "badge repealed", title: t("f_applicability") }, "⚠ " + t("ap_" + r.applicability)));
    if (r.review_required) out.push(h("span", { class: "badge review" }, "? " + t("badge_review")));
    if ((r.record_version || 1) > 1) out.push(h("span", { class: "badge modified" }, "↻ " + t("badge_modified")));
    return out;
  }

  function topicChips(r) {
    return [h("span", { class: "topic-chip", text: App.macroLabel(r.primary_topic) }),
            ...(r.secondary_topics || []).map((m) => h("span", { class: "topic-chip secondary", text: App.macroLabel(m) }))];
  }

  function kv(rows) {
    return h("dl", { class: "kv" }, rows.filter((x) => x).map(([k, v]) => [h("dt", { text: k }), h("dd", null, v == null || v === "" ? t("none") : v)]));
  }

  const list = (xs, cls) => (xs && xs.length ? xs.map((x, i) => [i ? ", " : "", h("span", { class: cls || null, text: x })]) : t("none"));

  function cardBody(r, terms) {
    const unreliable = r.answer_date_reliable === false;
    const official = h("div", { class: "block-official" }, h("div", { class: "block-label", text: t("official_data") }),
      kv([
        [t("k_id"), h("span", { class: "code", text: r.qa_id_raw })],
        r.qa_title_official ? [t("k_title"), r.qa_title_official] : null,
        [t("k_submitted"), fmtDate(r.submitted_on)],
        [t("k_answered"), [fmtDate(r.answered_on), unreliable ? h("span", { class: "warn-inline small", text: " ⚠ " + t("date_unreliable") }) : null]],
        [t("k_regulation"), r.regulation_reference],
        [t("k_topic"), r.qa_topic],
        [t("k_article"), r.article],
        [t("k_template"), r.template ? h("span", { class: "code", text: r.template }) : ""],
      ]));

    const texts = h("div", { class: "text-section" },
      h("h3", { text: t("question") }), highlightedText(r, "question", terms),
      r.background ? [h("h3", { text: t("background"), style: "margin-top:12px" }), highlightedText(r, "background", terms)] : null,
      h("h3", { text: t("answer"), style: "margin-top:12px" }),
      r.answer ? highlightedText(r, "answer", terms) : h("p", { class: "muted", text: t("st_no_answer") }));

    const meta = App.data.meta;
    const regs = (r.regulation_ids || []).map((id) => {
      const x = meta.regulations[id] || {};
      return `${x.short || id}: ${App.applicabilityLabel(x.applicability || "to_verify")}` +
        (x.replaced_by ? ` (${t("replaced_by", { x: x.replaced_by })})` : "");
    });
    const methods = (r.classification_method || []).map(App.methodLabel).join(", ") || t("none");
    const cited = (r.related_record_keys || []).map((k) => {
      const x = App.byKey.get(k);
      return h("a", { href: "#qa/" + encodeURIComponent(k), text: x ? x.qa_id_raw.split(" - ")[0] : k, style: "margin-right:8px" });
    });
    const history = changeHistory(r);
    const derived = h("div", { class: "block-derived" }, h("div", { class: "block-label", text: t("derived_data") }),
      kv([
        [t("k_primary"), h("span", { class: "topic-chip", text: App.macroLabel(r.primary_topic) })],
        [t("k_secondary"), (r.secondary_topics || []).length ? (r.secondary_topics || []).map((m) => h("span", { class: "topic-chip secondary", text: App.macroLabel(m) })) : t("none")],
        [t("k_subtopics"), (r.subtopics || []).join(", ")],
        [t("k_method"), `${methods} · ${(r.classification_score || 0).toFixed(2)}` + (r.review_required ? ` · ${t("badge_review")}` : "")],
        [t("k_family"), (r.regulation_families || []).join(", ")],
        [t("k_applicability"), [App.applicabilityLabel(r.applicability), regs.length ? h("div", { class: "small muted", text: regs.join(" · ") }) : null]],
        [t("k_status"), App.statusLabel(r.status_detected) + (r.rejected_with_explanation ? " (" + t("badge_explained") + ")" : "") + ((r.rejection_reasons || []).length
          ? " · " + r.rejection_reasons.map((x) => meta.rejection_reasons[x] || x).join(", ") : "")],
        [t("k_pillar"), r.pillar],
        [t("k_scope"), r.scope ? App.scopeLabel(r.scope) : ""],
        [t("k_frequency"), (r.frequency || []).join(", ")],
        [t("k_templates"), list(r.templates_detected, "code")],
        [t("k_cells"), list(r.cells_detected, "code")],
        (r.template_codes || []).length ? [t("k_codes"), list(r.template_codes, "code")] : null,
        [t("k_articles"), list(r.articles_detected)],
        [t("k_regs"), list(r.regulations_detected)],
        (r.validation_rules || []).length ? [t("k_rules"), list(r.validation_rules, "code")] : null,
        (r.taxonomy_versions || []).length ? [t("k_taxonomy"), list(r.taxonomy_versions)] : null,
        [t("k_cited"), cited.length ? cited : t("none")],
        [t("k_monitor"), [t("first_seen", { d: fmtDate(r.first_seen) }),
          r.last_modified ? " · " + t("last_modified", { d: fmtDate(r.last_modified) }) : "",
          " · " + t("version", { v: r.record_version || 1 }), history]],
      ]));

    const copyBtn = h("button", { class: "btn", type: "button" }, t("copy_id"));
    copyBtn.addEventListener("click", () => {
      const id = r.qa_id_raw.split(" - ")[0];
      (navigator.clipboard ? navigator.clipboard.writeText(id) : Promise.reject()).then(
        () => { copyBtn.textContent = t("copied"); }, () => { copyBtn.textContent = id; });
    });
    const src = h("div", { class: "chips" },
      h("a", { class: "btn", href: meta.source.search_url, target: "_blank", rel: "noopener" }, t("source_link") + " ↗"), copyBtn,
      h("a", { class: "btn", href: "#qa/" + encodeURIComponent(r.record_key) }, "#"));
    return h("div", { class: "card-body" }, official, texts, derived, src);
  }

  function changeHistory(r) {
    const items = [];
    for (const run of App.data.meta.history || []) {
      const ch = run.changes;
      if (!ch) continue;
      if (ch.new.includes(r.record_key)) items.push(`${fmtDate(run.acquired_on)}: ${t("mon_new")}`);
      const a = ch.answer_modified.find((x) => x.record_key === r.record_key);
      if (a) items.push(`${fmtDate(run.acquired_on)}: ${t("mon_answer")} (${a.fields.join(", ")})`);
      const m = ch.metadata_modified.find((x) => x.record_key === r.record_key);
      if (m) items.push(`${fmtDate(run.acquired_on)}: ${t("mon_meta")} (${Object.keys(m.fields).join(", ")})`);
    }
    return items.length ? h("ul", { class: "small", style: "margin:4px 0 0;padding-left:18px" }, items.map((x) => h("li", { text: x }))) : null;
  }

  function card(r, terms, forceOpen) {
    const isOpen = forceOpen || openKeys.has(r.record_key);
    const head = h("button", { class: "card-head", type: "button", "aria-expanded": isOpen ? "true" : "false" },
      h("div", { class: "card-top" },
        h("span", { class: "qa-id", text: r.qa_id_raw.length > 40 ? r.qa_id_raw.split(" - ")[0] : r.qa_id_raw }),
        h("span", { text: fmtDate(r.answered_on) + (r.answer_date_reliable === false ? " ⚠" : "") }),
        h("span", { text: (r.regulation_ids || []).map(App.regLabel).join(" · ") }),
        badges(r)),
      h("div", { class: "card-title", text: App.title(r) }),
      h("div", { class: "card-meta" }, topicChips(r),
        (r.templates_official && r.templates_official.length ? r.templates_official : r.templates_detected || []).slice(0, 6)
          .map((x) => h("span", { class: "code", text: " " + x }))));
    const box = h("article", { class: "card" }, head, isOpen ? cardBody(r, terms) : null);
    head.addEventListener("click", () => {
      if (openKeys.has(r.record_key)) openKeys.delete(r.record_key); else openKeys.add(r.record_key);
      box.replaceWith(card(r, terms, false));
    });
    return box;
  }

  // ------------------------------------------------------------ CSV export
  function exportCsv(indices) {
    const cols = ["record_key", "qa_id_raw", "answered_on", "regulation_reference", "qa_topic", "template",
                  "primary_topic", "secondary_topics", "status_detected", "applicability", "templates_detected",
                  "cells_detected", "question", "background", "answer"];
    const esc = (v) => {
      const s = Array.isArray(v) ? v.join("; ") : (v == null ? "" : String(v));
      return /[",\n\r;]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
    };
    const lines = [cols.join(",")];
    for (const i of indices) lines.push(cols.map((c) => esc(App.records[i][c])).join(","));
    lines.push(""); lines.push(esc(App.data.meta.source.attribution));
    const blob = new Blob(["\ufeff" + lines.join("\r\n")], { type: "text/csv;charset=utf-8" });
    const a = h("a", { href: URL.createObjectURL(blob), download: `eiopa-qa-selection-${new Date().toISOString().slice(0, 10)}.csv` });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  }

  // ------------------------------------------------------------ render
  function syncHash() {
    const p = F.toParams(state);
    const target = "#explorer" + (p ? "?" + p : "");
    lastHashQuery = p;
    if (location.hash !== target) history.replaceState(null, "", target);
  }

  function update(resetPage, qaKey) {
    if (resetPage) state.page = 1;
    const res = computeResults();
    const counts = F.facetCounts(App.records, res.candidates, state);
    const years = [...new Set(App.records.map(F.year).filter(Boolean))].sort();
    const templates = [...new Set(App.records.flatMap((r) => r.templates_detected || []))].sort();

    dom.filters.replaceChildren(
      h("h2", null, t("filters"), F.activeCount(state) ? h("button", { class: "linklike", type: "button", onclick: () => {
        const q = state.q; state = F.emptyState(); state.q = q; update(true);
      } }, t("clear")) : null),
      ...FACETS.map((f) => facetBlock(f, counts)),
      ...otherFilters(years, templates));

    const terms = queryTerms();
    const total = res.filtered.length;
    const pages = Math.max(1, Math.ceil(total / PAGE));
    state.page = Math.min(state.page, pages);
    const slice = res.filtered.slice((state.page - 1) * PAGE, state.page * PAGE);

    const activeChips = [];
    for (const f of FACETS) for (const v of state[f.key]) {
      activeChips.push(h("span", { class: "chip" }, f.lab(v),
        h("button", { type: "button", "aria-label": "remove", onclick: () => { state[f.key].delete(v); update(true); } }, "×")));
    }
    if (state.template) activeChips.push(h("span", { class: "chip" }, state.template,
      h("button", { type: "button", onclick: () => { state.template = ""; update(true); } }, "×")));

    let focus = null;
    if (qaKey) {
      focus = App.byKey.get(qaKey);
    }
    dom.resultbar.replaceChildren(
      h("span", null, res.idMatch ? t("results_id", { id: res.idMatch }) + " · " : "", h("strong", { text: t("results", { n: fmtNum(total) }) })),
      h("div", { class: "chips" }, activeChips),
      h("button", { class: "btn", type: "button", disabled: total ? null : true, onclick: () => exportCsv(res.filtered) }, t("export_csv")));

    const items = [];
    if (focus) items.push(card(focus, terms, true));
    for (const i of slice) if (!focus || App.records[i] !== focus) items.push(card(App.records[i], terms, false));
    dom.results.replaceChildren(...(items.length ? items : [h("div", { class: "empty panel", text: t("no_results") })]));

    const pager = h("div", { class: "pager" });
    if (pages > 1) {
      const go = (p) => { state.page = p; update(false); window.scrollTo({ top: 0 }); };
      pager.append(
        h("button", { class: "btn", type: "button", disabled: state.page <= 1 ? true : null, onclick: () => go(state.page - 1) }, "‹ " + t("prev")),
        h("span", { text: t("page", { p: state.page, n: pages }) }),
        h("button", { class: "btn", type: "button", disabled: state.page >= pages ? true : null, onclick: () => go(state.page + 1) }, t("next") + " ›"));
    }
    dom.pager.replaceChildren(pager);
    if (!qaKey) syncHash();
  }

  function build(sec) {
    const input = h("input", { type: "search", value: state.q, placeholder: t("search_ph"), "aria-label": t("search_ph") });
    let timer = null;
    input.addEventListener("input", () => {
      clearTimeout(timer);
      timer = setTimeout(() => { state.q = input.value; update(true); }, 220);
    });
    input.addEventListener("keydown", (e) => { if (e.key === "Enter") { clearTimeout(timer); state.q = input.value; update(true); } });
    const sort = h("select", { "aria-label": "sort" },
      [["relevance", t("sort_relevance")], ["newest", t("sort_newest")], ["oldest", t("sort_oldest")], ["id", t("sort_id")]]
        .map(([v, l]) => h("option", { value: v, selected: state.sort === v, text: l })));
    sort.addEventListener("change", () => { state.sort = sort.value; update(true); });
    dom = { input, sort, filters: h("aside", { class: "filters panel", "aria-label": t("filters") }),
            resultbar: h("div", { class: "resultbar" }), results: h("div", { class: "results" }), pager: h("div") };
    sec.replaceChildren(h("div", { class: "explorer" }, dom.filters,
      h("div", null, h("div", { class: "searchbar" }, input, sort), dom.resultbar, dom.results, dom.pager)));
  }

  App.registerView("explorer", (sec, { query, qaKey }) => {
    if (qaKey) {
      build(sec);
      update(false, qaKey);
      window.scrollTo({ top: 0 });
      return;
    }
    if (query !== lastHashQuery || !dom || !sec.contains(dom.results) || builtLang !== root.I18N.getLang()) {
      state = F.fromParams(query);
      build(sec);
      builtLang = root.I18N.getLang();
    }
    update(false);
  });
})(window);
