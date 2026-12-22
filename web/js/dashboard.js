/* Dashboard: headline numbers, distributions, changes and classification quality. */
(function (root) {
  "use strict";
  const App = root.App;
  const { h, svg } = App;
  const { t, fmtNum, fmtPct, fmtDate } = root.I18N;

  function explorerLink(params) { return "#explorer?" + new URLSearchParams(params).toString(); }

  function kpi(label, value, note, link) {
    return h("div", { class: "kpi" },
      h("div", { class: "kpi-label", text: label }),
      h("div", { class: "kpi-value", text: value }),
      note ? h("div", { class: "kpi-note", text: note }) : null,
      link ? h("button", { class: "linklike", type: "button", onclick: () => App.go(link) }, t("kpi_open") + " →") : null);
  }

  function tableView(headers, rows) {
    return h("table", { class: "data-table" },
      h("thead", null, h("tr", null, headers.map((x, i) => h("th", { class: i ? "num" : null, text: x })))),
      h("tbody", null, rows.map((r) => h("tr", null, r.map((c, i) => h("td", { class: i ? "num" : null, text: c }))))));
  }

  // Panel with a chart and a table view toggle
  function chartPanel(title, chart, table) {
    let showingTable = false;
    const body = h("div", null, chart);
    const btn = h("button", { class: "tool", type: "button" }, t("show_table"));
    btn.addEventListener("click", () => {
      showingTable = !showingTable;
      body.replaceChildren(showingTable ? table : chart);
      btn.textContent = showingTable ? t("hide_table") : t("show_table");
    });
    return h("div", { class: "panel" }, h("div", { class: "chart-head" }, h("h2", { text: title }), btn), body);
  }

  // Horizontal bars, one series: no legend; clicking a bar opens the Explorer filtered
  function hbars(items, onPick) {
    const max = Math.max(1, ...items.map((x) => x.value));
    return h("div", { class: "hbars" }, items.map((it) =>
      h("button", {
        class: "hbar", type: "button", onclick: () => onPick(it),
        onmousemove: (e) => App.showTip(e, [it.label, `${fmtNum(it.value)} Q&A`]),
        onmouseleave: App.hideTip, "aria-label": `${it.label}: ${it.value}`,
      },
      h("span", { class: "hbar-label", text: it.label }),
      h("span", { class: "hbar-track" }, h("span", { class: "hbar-fill", style: `width:${(100 * it.value) / max}%` })),
      h("span", { class: "hbar-value", text: fmtNum(it.value) }))));
  }

  // Q&As per period (year, or month of one year): answer date vs 2019-migration date
  function periodRows(records, period, F) {
    const by = new Map();
    for (const r of records) {
      const k = period(r);
      if (k == null) continue;
      const e = by.get(k) || { key: k, ok: 0, mig: 0 };
      if (r.answer_date_reliable) e.ok++; else e.mig++;
      by.set(k, e);
    }
    return by;
  }

  // Stacked columns. rows: [{key, ok, mig}]; label(key) for the axis; tip(key) for the tooltip
  // title; link(key) for the Explorer.
  function colChart(rows, { label, tip, link, title, keyHeader, highlight }) {
    const main = document.getElementById("main");
    const W = Math.max(360, Math.min(1240, (main ? main.clientWidth : 720) - 88)), H = 250, L = 44, R = 8, T = 10, B = 26;
    const max = Math.max(1, ...rows.map((r) => r.ok + r.mig));
    // tick step 1, 2 or 5 x 10^k giving at most 5 intervals (never below 1 Q&A)
    const mag = Math.pow(10, Math.floor(Math.log10(max)));
    const tick = Math.max(1, [0.1, 0.2, 0.5, 1, 2, 5].map((x) => x * mag).find((x) => Math.ceil(max / x) <= 5));
    const top = Math.ceil(max / tick) * tick;
    const yScale = (v) => T + (H - T - B) * (1 - v / top);
    const band = (W - L - R) / rows.length;
    const bw = Math.min(34, band - 8);
    const s = svg("svg", { class: "colchart", viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img", "aria-label": title });
    for (let v = 0; v <= top + 1e-9; v += tick) {
      const y = yScale(v);
      s.appendChild(svg("line", { class: "gridline", x1: L, x2: W - R, y1: y, y2: y }));
      const lab = svg("text", { x: L - 6, y: y + 4, "text-anchor": "end" }); lab.textContent = fmtNum(Math.round(v));
      s.appendChild(lab);
    }
    const css = getComputedStyle(document.documentElement);
    const c1 = css.getPropertyValue("--series-1").trim(), c2 = css.getPropertyValue("--series-2").trim();
    rows.forEach((r, i) => {
      const x = L + i * band + (band - bw) / 2;
      const dim = highlight != null && r.key !== highlight;     // selected month stands out
      const g = svg("g", { class: "col" + (dim ? " dim" : "") });
      const segs = [[r.ok, c1], [r.mig, c2]];
      let base = 0;
      segs.forEach(([v, color], si) => {
        if (!v) return;
        const y0 = yScale(base), y1 = yScale(base + v);
        const isTop = segs.slice(si + 1).every(([w]) => !w);
        const hgt = Math.max(1, y0 - y1 - (base > 0 ? 2 : 0));       // 2px surface gap between segments
        const yTop = y0 - (base > 0 ? 2 : 0) - hgt;
        const rad = isTop ? Math.min(4, hgt, bw / 2) : 0;
        const d = `M${x},${yTop + hgt} V${yTop + rad} Q${x},${yTop} ${x + rad},${yTop} H${x + bw - rad} Q${x + bw},${yTop} ${x + bw},${yTop + rad} V${yTop + hgt} Z`;
        g.appendChild(svg("path", { d, fill: color }));
        base += v;
      });
      s.appendChild(g);
      const lab = svg("text", { x: x + bw / 2, y: H - 8, "text-anchor": "middle" });
      lab.textContent = label(r.key, rows.length);
      s.appendChild(lab);
      const hit = svg("rect", { class: "hit", x: L + i * band, y: T, width: band, height: H - T - B });
      hit.addEventListener("mousemove", (e) => App.showTip(e, [tip(r.key),
        `${t("series_reliable")}: ${fmtNum(r.ok)}`, `${t("series_migration")}: ${fmtNum(r.mig)}`]));
      hit.addEventListener("mouseleave", App.hideTip);
      hit.addEventListener("click", () => App.go(link(r.key)));
      s.appendChild(hit);
    });
    const legend = h("div", { class: "legend" },
      h("span", null, h("i", { style: `background:${c1}` }), t("series_reliable")),
      h("span", null, h("i", { style: `background:${c2}` }), t("series_migration")));
    const table = tableView([keyHeader, t("series_reliable"), t("series_migration")],
      rows.map((r) => [tip(r.key), fmtNum(r.ok), fmtNum(r.mig)]));
    return { chart: h("div", null, legend, s), table };
  }

  // Yearly columns, or the 12 months of the selected year
  // (with a year selected, `records` are filtered by year only: the chosen month is highlighted)
  function timePanel(records, sel, dateParams) {
    const F = root.QAFilters;
    const monthName = root.I18N.monthName;
    if (sel.year) {
      const by = periodRows(records, F.month, F);
      const rows = Array.from({ length: 12 }, (_, i) => by.get(i + 1) || { key: i + 1, ok: 0, mig: 0 });
      const title = t("chart_month", { year: sel.year });
      const c = colChart(rows, {
        title, keyHeader: t("col_month"), highlight: sel.month ? +sel.month : null,
        label: (m) => monthName(m, true), tip: (m) => `${monthName(m)} ${sel.year}`,
        link: (m) => explorerLink({ yearFrom: sel.year, yearTo: sel.year, month: m, sort: "newest" }),
      });
      return chartPanel(title, c.chart, c.table);
    }
    const by = periodRows(records, F.year, F);
    const years = [...by.keys()].sort();
    const rows = [];
    for (let y = years[0]; y <= years[years.length - 1]; y++) rows.push(by.get(y) || { key: y, ok: 0, mig: 0 });
    const title = sel.month ? t("chart_year_month", { month: monthName(+sel.month) }) : t("chart_year");
    const c = colChart(rows, {
      title, keyHeader: t("col_year"),
      label: (y, n) => (n > 10 ? String(y).slice(2) : String(y)), tip: (y) => String(y),
      link: (y) => explorerLink({ ...dateParams, yearFrom: y, yearTo: y, sort: "newest" }),
    });
    return chartPanel(title, c.chart, c.table);
  }

  // Same definitions as _counts() in eiopa_qa/pipeline.py
  function counts(records) {
    const n = (f) => records.reduce((a, r) => a + (f(r) ? 1 : 0), 0);
    return {
      records: records.length,
      solvency_ii: n((r) => r.solvency_ii),
      rejected: n((r) => r.status_detected === "rejected"),
      partially_rejected: n((r) => r.status_detected === "partially_rejected"),
      without_official_topic: n((r) => !r.qa_topic),
      without_official_topic_classified: n((r) => !r.qa_topic && r.primary_topic !== "other"),
      repealed_regulation: n((r) => r.applicability === "repealed" || r.applicability === "mixed"),
      review_required: n((r) => r.review_required),
    };
  }

  // Year and month of answer for the whole dashboard (kept in the address: #dashboard?year=&month=)
  function filterBar(sel, years) {
    const go = (next) => {
      const p = new URLSearchParams();
      if (next.year) p.set("year", next.year);
      if (next.month) p.set("month", next.month);
      const q = p.toString();
      App.go("#dashboard" + (q ? "?" + q : ""));
    };
    const ys = h("select", { "aria-label": t("dash_filter_year") }, h("option", { value: "", text: t("dash_filter_all_years") }),
      years.slice().reverse().map((y) => h("option", { value: y, selected: String(sel.year) === String(y), text: y })));
    ys.addEventListener("change", () => go({ ...sel, year: ys.value }));
    const ms = h("select", { "aria-label": t("dash_filter_month") }, h("option", { value: "", text: t("f_month_all") }),
      Array.from({ length: 12 }, (_, i) => i + 1).map((m) =>
        h("option", { value: m, selected: String(sel.month) === String(m), text: root.I18N.monthName(m) })));
    ms.addEventListener("change", () => go({ ...sel, month: ms.value }));
    return h("div", { class: "dash-filters panel" },
      h("label", null, h("span", { text: t("dash_filter_year") }), ys),
      h("label", null, h("span", { text: t("dash_filter_month") }), ms),
      sel.year || sel.month ? h("button", { class: "linklike", type: "button", onclick: () => go({}) }, t("clear")) : null,
      h("p", { class: "small muted", text: t("dash_filter_note") }));
  }

  function countBy(records, fn) {
    const c = new Map();
    for (const r of records) for (const v of [].concat(fn(r))) c.set(v, (c.get(v) || 0) + 1);
    return [...c.entries()].sort((a, b) => b[1] - a[1] || String(a[0]).localeCompare(String(b[0])));
  }

  App.registerView("dashboard", (sec, ctx) => {
    const F = root.QAFilters;
    const meta = App.data.meta;
    const p = new URLSearchParams((ctx && ctx.query) || "");
    const sel = { year: p.get("year") || "", month: p.get("month") || "" };
    const years = [...new Set(App.records.map(F.year).filter(Boolean))].sort();
    const recs = App.records.filter((r) =>
      (!sel.year || F.year(r) === +sel.year) && (!sel.month || F.month(r) === +sel.month));
    // Explorer links keep the dashboard's period
    const dateParams = {};
    if (sel.year) { dateParams.yearFrom = sel.year; dateParams.yearTo = sel.year; }
    if (sel.month) dateParams.month = sel.month;
    const link = (params) => explorerLink({ ...dateParams, ...params });
    const c = counts(recs);
    const head = [
      h("h1", { text: t("dash_title") }),
      h("p", { class: "lead", text: t("dash_lead", { date: fmtDate(meta.snapshot.acquired_on), latest: fmtDate(meta.latest_answer) }) }),
      filterBar(sel, years),
    ];

    if (!recs.length) {
      sec.replaceChildren(...head, h("p", { class: "muted", text: t("dash_filter_empty") }));
      return;
    }

    const kpis = h("div", { class: "kpis" },
      kpi(t("kpi_total"), fmtNum(c.records), null, link({})),
      kpi(t("kpi_sii"), fmtNum(c.solvency_ii), fmtPct(c.solvency_ii / c.records)),
      kpi(t("kpi_rejected"), fmtNum(c.rejected + c.partially_rejected),
          `${fmtNum(c.partially_rejected)} ${t("st_partially_rejected").toLowerCase()}`,
          link({ status: "rejected|partially_rejected" })),
      kpi(t("kpi_repealed"), fmtNum(c.repealed_regulation), null, link({ applicability: "repealed|mixed" })),
      kpi(t("kpi_notopic"), fmtNum(c.without_official_topic),
          t("kpi_notopic_note", { n: fmtNum(c.without_official_topic_classified) }),
          link({ officialTopic: "without" })),
      kpi(t("kpi_review"), fmtNum(c.review_required), t("kpi_review_note"), link({ review: "1" })));

    const fam = countBy(recs, (r) => r.regulation_families || ["Other"]).map(([k, v]) => ({ key: k, label: k, value: v }));
    const famTable = tableView([t("col_category"), t("col_count")], fam.map((x) => [x.label, fmtNum(x.value)]));
    const famPanel = chartPanel(t("chart_family"),
      hbars(fam, (it) => App.go(link({ family: it.key }))), famTable);

    const top = countBy(recs, (r) => r.primary_topic).map(([k, v]) => ({ key: k, label: App.macroLabel(k), value: v }));
    const topTable = tableView([t("col_category"), t("col_count")], top.map((x) => [x.label, fmtNum(x.value)]));
    const topPanel = chartPanel(t("chart_topic"),
      hbars(top, (it) => App.go(link({ topic: it.key, primaryOnly: "1" }))), topTable);

    const byYear = sel.year ? App.records.filter((r) => F.year(r) === +sel.year) : recs;
    const yearPanel = timePanel(byYear, sel, dateParams);

    const last = meta.history[meta.history.length - 1];
    const changesPanel = h("div", { class: "panel" }, h("h2", { text: t("changes_title") }),
      last && last.counts
        ? h("div", { class: "kpis" },
            kpi(t("mon_new"), fmtNum(last.counts.new)), kpi(t("mon_answer"), fmtNum(last.counts.answer_modified)),
            kpi(t("mon_meta"), fmtNum(last.counts.metadata_modified)), kpi(t("mon_removed"), fmtNum(last.counts.removed)))
        : h("p", { class: "muted", text: t("changes_first") }),
      h("button", { class: "linklike", type: "button", onclick: () => App.go("#monitor") }, t("nav_monitor") + " →"));

    const ev = meta.evaluation && meta.evaluation.heldout_official;
    const evalPanel = ev ? h("div", { class: "panel" }, h("h2", { text: t("eval_title") }),
      h("p", { class: "small", text: t("eval_text", { n: fmtNum(ev.overall.n), p: fmtPct(ev.overall.primary_accuracy),
                                                     a: fmtPct(ev.overall.any_accuracy) }) })) : null;

    sec.replaceChildren(
      ...head,
      kpis,
      h("div", { class: "grid grid-2" }, famPanel, topPanel),
      h("div", { class: "grid", style: "margin-top:16px" }, yearPanel),
      h("div", { class: "grid grid-2", style: "margin-top:16px" }, changesPanel, evalPanel));
  });
})(window);
