/* Application shell: data, helpers, routing, theme and language. */
(function (root) {
  "use strict";
  const { t } = root.I18N;

  // ------------------------------------------------------------ DOM helper (text only, never innerHTML)
  function h(tag, attrs, ...children) {
    const el = document.createElement(tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (v == null || v === false) continue;
        if (k === "class") el.className = v;
        else if (k === "text") el.textContent = v;
        else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
        else if (k === "dataset") Object.assign(el.dataset, v);
        else el.setAttribute(k, v === true ? "" : v);
      }
    }
    for (const c of children.flat(Infinity)) {
      if (c == null || c === false) continue;
      el.appendChild(c instanceof Node ? c : document.createTextNode(String(c)));
    }
    return el;
  }
  function svg(tag, attrs) {
    const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [k, v] of Object.entries(attrs || {})) if (v != null) el.setAttribute(k, v);
    return el;
  }

  // ------------------------------------------------------------ tooltip
  const tip = () => document.getElementById("tooltip");
  function showTip(evt, lines) {
    const el = tip();
    el.replaceChildren(...lines.map((l, i) => h("div", i === 0 ? { style: "font-weight:600" } : null, l)));
    el.hidden = false;
    const x = Math.min(evt.clientX + 14, window.innerWidth - el.offsetWidth - 8);
    const y = Math.min(evt.clientY + 14, window.innerHeight - el.offsetHeight - 8);
    el.style.left = x + "px";
    el.style.top = y + "px";
  }
  function hideTip() { tip().hidden = true; }

  // ------------------------------------------------------------ labels
  const App = { h, svg, showTip, hideTip, data: null, records: [], byKey: new Map(), search: null };

  App.macroLabel = (id) => {
    const m = App.macros.get(id);
    if (!m) return id;
    return root.I18N.getLang() === "it" && m.label_it ? m.label_it : m.label;
  };
  App.regLabel = (id) => (App.data.meta.regulations[id] || {}).short || id;
  App.statusLabel = (s) => t("st_" + s);
  App.applicabilityLabel = (a) => t("ap_" + a);
  App.scopeLabel = (s) => (s === "none" ? t("none") : t("sc_" + s));
  App.methodLabel = (m) => t("m_" + m);

  App.title = (r) => {
    if (r.qa_title_official) return r.qa_title_official;
    const q = (r.question || "").replace(/\s+/g, " ").trim();
    return q.length > 180 ? q.slice(0, 177).trimEnd() + "…" : q;
  };

  // ------------------------------------------------------------ routing
  const views = {};
  App.registerView = (name, render) => { views[name] = render; };
  App.go = (hash) => { if (location.hash !== hash) location.hash = hash; else route(); };

  function route() {
    if (!App.data) return;
    const raw = location.hash.replace(/^#/, "") || "dashboard";
    const [path, query] = raw.split("?");
    let [name, arg] = path.split("/");
    if (name === "qa") { arg = decodeURIComponent(arg || ""); }
    const view = name === "qa" ? "explorer" : (views[name] ? name : "dashboard");
    for (const v of Object.keys(views)) {
      const sec = document.getElementById("view-" + v);
      if (sec) sec.hidden = v !== view;
    }
    document.querySelectorAll(".tabs a").forEach((a) => {
      if (a.dataset.view === view) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
    views[view](document.getElementById("view-" + view), { query: query || "", qaKey: name === "qa" ? arg : null });
  }

  function applyStaticText() {
    document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
    document.getElementById("lang-toggle").textContent = root.I18N.getLang() === "it" ? "EN" : "IT";
    const meta = App.data && App.data.meta;
    if (meta) document.getElementById("foot-source").textContent = meta.source.attribution;
  }

  // ------------------------------------------------------------ theme
  function initTheme() {
    let theme = null;
    try { theme = localStorage.getItem("qa_theme"); } catch (e) { /* ignore */ }
    if (theme) document.documentElement.dataset.theme = theme;
    document.getElementById("theme-toggle").addEventListener("click", () => {
      const dark = document.documentElement.dataset.theme
        ? document.documentElement.dataset.theme === "dark"
        : window.matchMedia("(prefers-color-scheme: dark)").matches;
      const next = dark ? "light" : "dark";
      document.documentElement.dataset.theme = next;
      try { localStorage.setItem("qa_theme", next); } catch (e) { /* ignore */ }
      route();
    });
  }

  // Height of the sticky header (with the notice), used by the sticky Explorer filters
  function trackHeaderHeight() {
    const top = document.querySelector(".top");
    const set = () => {
      const sticky = getComputedStyle(top).position === "sticky";
      document.documentElement.style.setProperty("--header-h", (sticky ? top.offsetHeight : 0) + "px");
    };
    set();
    window.addEventListener("resize", set);
    if (window.ResizeObserver) new ResizeObserver(set).observe(top);
  }

  function init() {
    initTheme();
    trackHeaderHeight();
    document.getElementById("lang-toggle").addEventListener("click", () => {
      root.I18N.setLang(root.I18N.getLang() === "it" ? "en" : "it");
      applyStaticText();
      route();
    });
    root.I18N.setLang(root.I18N.getLang());
    const loading = document.getElementById("loading");
    if (!root.QA_DATA) {
      loading.textContent = t("no_data");
      return;
    }
    App.data = root.QA_DATA;
    App.records = App.data.records;
    App.records.forEach((r, i) => { r._i = i; App.byKey.set(r.record_key, r); });
    App.macros = new Map(App.data.meta.taxonomy.map((m) => [m.id, m]));
    App.search = new root.QASearchLib.QASearch(App.records, App.data.meta.search, App.data.meta.query_synonyms_it);
    loading.hidden = true;
    applyStaticText();
    window.addEventListener("hashchange", route);
    route();
  }

  // ------------------------------------------------------------ about
  App.registerView("about", (sec) => {
    const meta = App.data.meta;
    const v = meta.versions;
    sec.replaceChildren(h("div", { class: "about panel" },
      h("h1", { text: t("about_title") }),
      h("p", null, "EIOPA Q&A Explorer catalogues the Questions & Answers published by EIOPA. The official texts are shown as published; everything marked 'derived' (topics, references, status, applicability, Q&As cited) is produced automatically by deterministic rules that can be changed in the config/ folder of the repository."),
      h("h2", null, "Source"),
      h("ul", null,
        h("li", null, h("a", { href: meta.source.page_url, target: "_blank", rel: "noopener" }, "EIOPA Q&A on regulation")),
        h("li", null, h("a", { href: meta.source.search_url, target: "_blank", rel: "noopener" }, "EIOPA Q&A search")),
        h("li", null, `Snapshot: ${meta.snapshot.file} (acquired ${meta.snapshot.acquired_on}, sha256 ${meta.snapshot.sha256.slice(0, 12)}…)`)),
      h("p", null, meta.source.attribution),
      h("h2", null, "Disclaimers"),
      h("ul", null, meta.disclaimers.map((d) => h("li", null, d))),
      h("h2", null, "How the data are derived"),
      h("ul", null,
        h("li", null, "Status 'rejected' is detected from the wording of the answer; the export has no status field."),
        h("li", null, "Applicability comes from a configuration file: 'repealed' only for acts known to be replaced (ITS 2015/2450 by 2023/894, ITS 2015/2452 by 2023/895, preparatory guidelines); most guidelines are 'to verify'."),
        h("li", null, "Answers dated September-November 2019 for questions submitted before 2019 look like a bulk migration into the current Q&A tool: their date is flagged as not reliable."),
        h("li", null, "Topics combine the official topic, the regulation, the templates, the articles and keyword dictionaries; uncertain cases are flagged for review instead of being forced."),
        h("li", null, "Cells are recorded only when the text associates a row and a column explicitly: rows and columns found in the same Q&A are not combined.")),
      h("h2", null, "Versions"),
      h("p", { class: "small" }, Object.entries(v).map(([k, x]) => `${k} ${x}`).join(" · ")),
      h("p", { class: "small muted" }, `Generated at ${meta.generated_at}.`)));
  });

  root.App = App;
  document.addEventListener("DOMContentLoaded", init);
})(window);
