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

  // Stacked columns by year: answer date vs 2019-migration date
  function yearChart(records) {
    const by = new Map();
    for (const r of records) {
      const y = root.QAFilters.year(r);
      if (y == null) continue;
      const e = by.get(y) || { year: y, ok: 0, mig: 0 };
      if (r.answer_date_reliable) e.ok++; else e.mig++;
      by.set(y, e);
    }
    const years = [...by.keys()].sort();
    const minY = years[0], maxY = years[years.length - 1];
    const rows = [];
    for (let y = minY; y <= maxY; y++) rows.push(by.get(y) || { year: y, ok: 0, mig: 0 });
    const main = document.getElementById("main");
    const W = Math.max(360, Math.min(1240, (main ? main.clientWidth : 720) - 88)), H = 250, L = 44, R = 8, T = 10, B = 26;
    const max = Math.max(1, ...rows.map((r) => r.ok + r.mig));
    // tick step 1, 2 or 5 x 10^k giving at most 5 intervals
    const mag = Math.pow(10, Math.floor(Math.log10(max)));
    const tick = [0.1, 0.2, 0.5, 1, 2, 5].map((x) => x * mag).find((x) => Math.ceil(max / x) <= 5);
    const top = Math.ceil(max / tick) * tick;
    const yScale = (v) => T + (H - T - B) * (1 - v / top);
    const band = (W - L - R) / rows.length;
    const bw = Math.min(34, band - 8);
    const s = svg("svg", { class: "colchart", viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img",
                           "aria-label": t("chart_year") });
    for (let v = 0; v <= top + 1e-9; v += tick) {
      const y = yScale(v);
      s.appendChild(svg("line", { class: "gridline", x1: L, x2: W - R, y1: y, y2: y }));
      const lab = svg("text", { x: L - 6, y: y + 4, "text-anchor": "end" }); lab.textContent = fmtNum(Math.round(v));
      s.appendChild(lab);
    }
    const css = getComputedStyle(document.documentElement);
    const c1 = css.getPropertyValue("--series-1").trim(), c2 = css.getPropertyValue("--series-2").trim();
    const surface = css.getPropertyValue("--surface-1").trim();
    rows.forEach((r, i) => {
      const x = L + i * band + (band - bw) / 2;
      const g = svg("g", { class: "col" });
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
        g.appendChild(svg("path", { d, fill: color, stroke: surface, "stroke-width": 0 }));
        base += v;
      });
      s.appendChild(g);
      const lab = svg("text", { x: x + bw / 2, y: H - 8, "text-anchor": "middle" });
      lab.textContent = rows.length > 10 ? String(r.year).slice(2) : r.year;
      s.appendChild(lab);
      const hit = svg("rect", { class: "hit", x: L + i * band, y: T, width: band, height: H - T - B });
      hit.addEventListener("mousemove", (e) => App.showTip(e, [String(r.year),
        `${t("series_reliable")}: ${fmtNum(r.ok)}`, `${t("series_migration")}: ${fmtNum(r.mig)}`]));
      hit.addEventListener("mouseleave", App.hideTip);
      hit.addEventListener("click", () => App.go(explorerLink({ yearFrom: r.year, yearTo: r.year, sort: "newest" })));
      s.appendChild(hit);
    });
    const legend = h("div", { class: "legend" },
      h("span", null, h("i", { style: `background:${c1}` }), t("series_reliable")),
      h("span", null, h("i", { style: `background:${c2}` }), t("series_migration")));
    const table = tableView([t("col_year"), t("series_reliable"), t("series_migration")],
      rows.map((r) => [String(r.year), fmtNum(r.ok), fmtNum(r.mig)]));
    return { chart: h("div", null, legend, s), table };
  }

  function countBy(records, fn) {
    const c = new Map();
    for (const r of records) for (const v of [].concat(fn(r))) c.set(v, (c.get(v) || 0) + 1);
    return [...c.entries()].sort((a, b) => b[1] - a[1] || String(a[0]).localeCompare(String(b[0])));
  }

  App.registerView("dashboard", (sec) => {
    const recs = App.records;
    const meta = App.data.meta;
    const c = meta.counts;

    const kpis = h("div", { class: "kpis" },
      kpi(t("kpi_total"), fmtNum(c.records), null, "#explorer"),
      kpi(t("kpi_sii"), fmtNum(c.solvency_ii), fmtPct(c.solvency_ii / c.records)),
      kpi(t("kpi_rejected"), fmtNum(c.rejected + c.partially_rejected),
          `${fmtNum(c.partially_rejected)} ${t("st_partially_rejected").toLowerCase()}`,
          explorerLink({ status: "rejected|partially_rejected" })),
      kpi(t("kpi_repealed"), fmtNum(c.repealed_regulation), null, explorerLink({ applicability: "repealed|mixed" })),
      kpi(t("kpi_notopic"), fmtNum(c.without_official_topic),
          t("kpi_notopic_note", { n: fmtNum(c.without_official_topic_classified) }),
          explorerLink({ officialTopic: "without" })),
      kpi(t("kpi_review"), fmtNum(c.review_required), t("kpi_review_note"), explorerLink({ review: "1" })));

    const fam = countBy(recs, (r) => r.regulation_families || ["Other"]).map(([k, v]) => ({ key: k, label: k, value: v }));
    const famTable = tableView([t("col_category"), t("col_count")], fam.map((x) => [x.label, fmtNum(x.value)]));
    const famPanel = chartPanel(t("chart_family"),
      hbars(fam, (it) => App.go(explorerLink({ family: it.key }))), famTable);

    const top = countBy(recs, (r) => r.primary_topic).map(([k, v]) => ({ key: k, label: App.macroLabel(k), value: v }));
    const topTable = tableView([t("col_category"), t("col_count")], top.map((x) => [x.label, fmtNum(x.value)]));
    const topPanel = chartPanel(t("chart_topic"),
      hbars(top, (it) => App.go(explorerLink({ topic: it.key, primaryOnly: "1" }))), topTable);

    const yc = yearChart(recs);
    const yearPanel = chartPanel(t("chart_year"), yc.chart, yc.table);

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
      h("h1", { text: t("dash_title") }),
      h("p", { class: "lead", text: t("dash_lead", { date: fmtDate(meta.snapshot.acquired_on), latest: fmtDate(meta.latest_answer) }) }),
      kpis,
      h("div", { class: "grid grid-2" }, famPanel, topPanel),
      h("div", { class: "grid", style: "margin-top:16px" }, yearPanel),
      h("div", { class: "grid grid-2", style: "margin-top:16px" }, changesPanel, evalPanel));
  });
})(window);
