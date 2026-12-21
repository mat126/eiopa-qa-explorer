/* Monitor: changes between snapshots and latest answers. */
(function (root) {
  "use strict";
  const App = root.App;
  const { h } = App;
  const { t, fmtNum, fmtDate } = root.I18N;

  // Word-level diff (LCS); for very long texts both versions are shown without markup
  function wordDiff(a, b) {
    const A = (a || "").split(/(\s+)/), B = (b || "").split(/(\s+)/);
    if (A.length * B.length > 4e6) return null;
    const n = A.length, m = B.length;
    const dp = Array.from({ length: n + 1 }, () => new Uint32Array(m + 1));
    for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--)
      dp[i][j] = A[i] === B[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
    const left = [], right = [];
    let i = 0, j = 0;
    while (i < n && j < m) {
      if (A[i] === B[j]) { left.push(A[i]); right.push(B[j]); i++; j++; }
      else if (dp[i + 1][j] >= dp[i][j + 1]) { left.push(h("del", null, A[i])); i++; }
      else { right.push(h("ins", null, B[j])); j++; }
    }
    while (i < n) left.push(h("del", null, A[i++]));
    while (j < m) right.push(h("ins", null, B[j++]));
    return [left, right];
  }

  function qaLink(key, label) {
    return h("a", { href: "#qa/" + encodeURIComponent(key), class: "code", text: label || key });
  }

  function section(title, items) {
    return h("div", { class: "panel" }, h("h2", null, title, h("span", { class: "muted", text: ` (${fmtNum(items.length)})` })),
      items.length ? h("div", { class: "change-list" }, items) : h("p", { class: "muted", text: t("mon_none") }));
  }

  function renderRun(run) {
    const ch = run.changes;
    const rec = (k) => App.byKey.get(k);
    const newItems = ch.new.map((k) => {
      const r = rec(k);
      return h("div", { class: "change" }, qaLink(k, r ? r.qa_id_raw : k), " · ", r ? fmtDate(r.answered_on) : "", " · ", r ? App.title(r) : "");
    });
    const ansItems = ch.answer_modified.map((c) => {
      const r = rec(c.record_key);
      const blocks = c.fields.map((f) => {
        const d = wordDiff(c.previous[f], r ? r[f] : "");
        return h("div", null, h("h3", { text: f }),
          h("div", { class: "diff" },
            h("div", null, h("div", { class: "small muted", text: t("mon_previous") }), h("p", { class: "qa-text" }, d ? d[0] : c.previous[f])),
            h("div", null, h("div", { class: "small muted", text: t("mon_current") }), h("p", { class: "qa-text" }, d ? d[1] : (r ? r[f] : "")))));
      });
      return h("details", { class: "change" }, h("summary", null, qaLink(c.record_key, r ? r.qa_id_raw : c.record_key), " · ", r ? App.title(r) : ""), blocks);
    });
    const metaItems = ch.metadata_modified.map((c) => h("div", { class: "change" }, qaLink(c.record_key),
      h("ul", { class: "small", style: "margin:4px 0 0;padding-left:18px" },
        Object.entries(c.fields).map(([f, [o, n]]) => h("li", null, h("strong", { text: f + ": " }), h("del", { text: o == null ? "∅" : String(o) }), " → ", h("ins", { text: n == null ? "∅" : String(n) }))))));
    const remItems = ch.removed.map((x) => h("details", { class: "change" },
      h("summary", null, h("span", { class: "code", text: x.qa_id_raw || x.record_key }), " · ", fmtDate(x.answered_on), " · ", x.regulation_reference || ""),
      h("h3", { text: t("question") }), h("p", { class: "qa-text", text: x.question || "" }),
      h("h3", { text: t("answer") }), h("p", { class: "qa-text", text: x.answer || "" })));
    return [
      h("div", { class: "kpis" },
        [["mon_new", ch.counts.new], ["mon_answer", ch.counts.answer_modified], ["mon_meta", ch.counts.metadata_modified],
         ["mon_removed", ch.counts.removed], ["mon_unchanged", ch.counts.unchanged]].map(([k, v]) =>
          h("div", { class: "kpi" }, h("div", { class: "kpi-label", text: t(k) }), h("div", { class: "kpi-value", text: fmtNum(v) })))),
      h("div", { class: "grid" }, section(t("mon_new"), newItems), section(t("mon_answer"), ansItems),
        section(t("mon_meta"), metaItems), section(t("mon_removed"), remItems)),
    ];
  }

  function latest() {
    const recs = App.records.filter((r) => r.answered_on && r.answer_date_reliable !== false)
      .sort((a, b) => b.answered_on.localeCompare(a.answered_on) || (b.qa_id || 0) - (a.qa_id || 0)).slice(0, 15);
    return h("div", { class: "panel", style: "margin-top:16px" }, h("h2", { text: t("mon_latest") }),
      h("div", { class: "change-list" }, recs.map((r) => h("div", { class: "change" },
        qaLink(r.record_key, r.qa_id_raw.split(" - ")[0]), " · ", fmtDate(r.answered_on), " · ",
        App.statusLabel(r.status_detected), " · ", App.title(r)))));
  }

  App.registerView("monitor", (sec) => {
    const runs = (App.data.meta.history || []).filter((r) => r.changes);
    const head = [h("h1", { text: t("mon_title") }), h("p", { class: "lead", text: t("mon_lead") })];
    if (!runs.length) {
      const first = (App.data.meta.history || [])[0];
      sec.replaceChildren(...head, h("p", { class: "notice", text: t("mon_only_one", { date: fmtDate(first ? first.acquired_on : App.data.meta.snapshot.acquired_on) }) }), latest());
      return;
    }
    const body = h("div");
    const sel = h("select", { "aria-label": t("mon_snapshot") }, runs.slice().reverse().map((r, i) =>
      h("option", { value: runs.length - 1 - i, text: `${fmtDate(r.acquired_on)} · ${r.changes.previous_snapshot || ""} → ${r.snapshot_file}` })));
    sel.addEventListener("change", () => body.replaceChildren(...renderRun(runs[+sel.value])));
    body.replaceChildren(...renderRun(runs[runs.length - 1]));
    sec.replaceChildren(...head, h("div", { style: "margin-bottom:12px" }, h("label", { class: "small" }, t("mon_snapshot") + " ", sel)), body, latest());
  });
})(window);
