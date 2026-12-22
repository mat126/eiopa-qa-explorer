/* Interface strings in English and Italian. Q&A texts are always shown as published (English). */
(function (root) {
  "use strict";
  const S = {
    en: {
      tagline: "Unofficial catalogue of the EIOPA Q&As on regulation", theme: "Theme",
      loading: "Loading the archive…",
      nav_dashboard: "Dashboard", nav_explorer: "Explorer", nav_monitor: "Monitor", nav_about: "About",
      foot_unofficial: "Unofficial tool: not endorsed by EIOPA. Q&As are not legally binding.",
      no_data: "Data file not found: run the pipeline (python scripts/run_pipeline.py --source eiopa-qa.xlsx).",
      dash_title: "EIOPA Q&A archive",
      dash_lead: "Snapshot of {date}, latest answer {latest}. Topics, status and applicability are derived automatically and may be wrong: each card shows how they were assigned.",
      kpi_total: "Q&As in the archive", kpi_sii: "Solvency II", kpi_rejected: "Rejected (detected)",
      kpi_repealed: "On repealed regulation", kpi_notopic: "Without official topic",
      kpi_notopic_note: "{n} classified automatically", kpi_review: "To be reviewed",
      kpi_review_note: "uncertain classification", kpi_open: "Open in Explorer",
      chart_family: "Q&As by regulation family", chart_topic: "Q&As by primary topic (derived)",
      chart_year: "Q&As by year of answer", series_reliable: "Answer date", series_migration: "Date of the 2019 migration (not the real answer date)",
      show_table: "Table", hide_table: "Chart", col_category: "Category", col_count: "Q&As", col_year: "Year",
      changes_title: "Changes since the previous snapshot", changes_first: "First snapshot: changes will be shown from the next update.",
      eval_title: "Quality of the automatic classification",
      eval_text: "Measured on the {n} Q&As with a specific official topic, classified again without it: the primary topic matches the official one in {p} of cases, at least one assigned topic matches in {a}. It is a development measure, not an independent test.",
      search_ph: "Search text, Q&A ID (3681, DORA 301), template (S.06.02) or cell (R0010)…",
      sort_relevance: "Relevance", sort_newest: "Newest answer", sort_oldest: "Oldest answer", sort_id: "Question ID",
      results: "{n} Q&As", results_id: "Question ID {id}", clear: "Clear all", export_csv: "Export CSV",
      filters: "Filters", f_family: "Regulation family", f_regulation: "Regulation", f_topic: "Topic (primary or secondary)",
      f_primary: "Primary topic only", f_subtopic: "Subtopic", f_template: "Template", f_template_ph: "e.g. S.06.02",
      f_pillar: "Pillar", f_scope: "Scope", f_status: "Status (detected)", f_applicability: "Applicability (derived)",
      f_year: "Year of answer", f_from: "from", f_to: "to", f_flags: "Other",
      f_month: "Month of answer", f_month_all: "Any month",
      dash_filter_year: "Year of answer", dash_filter_month: "Month of answer", dash_filter_all_years: "All years",
      dash_filter_note: "Filters apply to the figures and charts (answer date). Changes and classification quality refer to the whole archive.",
      dash_filter_empty: "No Q&A answered in this period.",
      chart_month: "Q&As by month of answer, {year}", chart_year_month: "Q&As by year of answer, {month} only", col_month: "Month",
      notice_auto_label: "Automatic classification.",
      notice_auto: "Topics, status and applicability are assigned by rules, not by EIOPA, and may be wrong. Always check the original Q&A.",
      f_modified: "Modified since the first snapshot", f_review: "Classification to be reviewed",
      f_official_topic: "With official topic", f_no_official_topic: "Without official topic", f_hide_rejected: "Hide rejected Q&As",
      no_results: "No Q&A matches the search and the filters.",
      prev: "Previous", next: "Next", page: "Page {p} of {n}",
      official_data: "Official data (EIOPA export)", derived_data: "Derived automatically - not official",
      question: "Question", background: "Background of the question", answer: "EIOPA answer",
      k_id: "Question ID", k_submitted: "Submitted on", k_answered: "Answered on", k_regulation: "Regulation reference",
      k_topic: "QA Topic", k_article: "Article", k_template: "Template", k_title: "Official title",
      k_primary: "Primary topic", k_secondary: "Secondary topics", k_subtopics: "Subtopics", k_method: "Method and score",
      k_pillar: "Pillar", k_scope: "Scope", k_frequency: "Frequency", k_status: "Status", k_reasons: "Reason of rejection",
      k_applicability: "Applicability", k_templates: "Templates in the text", k_cells: "Cells", k_codes: "Template codes",
      k_articles: "Articles in the text", k_regs: "Regulations in the text", k_rules: "Validation rules",
      k_taxonomy: "Taxonomy versions", k_cited: "Q&As cited", k_monitor: "Monitoring", k_family: "Regulation family",
      date_unreliable: "date of the 2019 migration, not the real answer date",
      replaced_by: "replaced by {x}", none: "-", source_link: "Check on the official EIOPA search page",
      copy_id: "Copy ID", copied: "Copied", first_seen: "first seen {d}", last_modified: "modified {d}", version: "version {v}",
      st_answered: "Answered", st_rejected: "Rejected", st_partially_rejected: "Partially rejected", st_no_answer: "No answer",
      ap_in_force: "In force", ap_repealed: "Repealed", ap_mixed: "In force and repealed", ap_to_verify: "To verify",
      sc_group: "Group", sc_individual: "Individual", sc_both: "Individual and group",
      badge_review: "to review", badge_explained: "with explanation", badge_modified: "modified", badge_collision: "ID shared with another Q&A",
      mon_title: "Monitor", mon_lead: "Changes between two snapshots of the EIOPA export. History is never deleted: removed Q&As stay in the archive of the repository.",
      mon_only_one: "Only one snapshot is available ({date}). Download a new Excel file from EIOPA and run the pipeline to see the changes.",
      mon_snapshot: "Update", mon_new: "New Q&As", mon_answer: "Modified texts", mon_meta: "Modified metadata",
      mon_removed: "No longer in the export", mon_unchanged: "Unchanged", mon_latest: "Latest answers in the archive",
      mon_previous: "Previous text", mon_current: "Current text", mon_none: "None.",
      about_title: "About",
      m_official_topic: "official topic", m_regulation: "regulation", m_template_field: "Template field",
      m_template_text: "templates in the text", m_keywords: "keywords", m_article_field: "Article field",
      m_article_text: "articles in the question", m_validation_rule: "validation rules", m_taxonomy_version: "taxonomy version",
      m_manual: "manual correction", show_evidence: "evidence",
      m_validation_question: "validation question", m_xbrl_question: "XBRL question",
      m_reporting_mechanics: "reporting mechanics", m_group_question: "group question",
    },
    it: {
      tagline: "Catalogo non ufficiale delle Q&A EIOPA sulla regolamentazione", theme: "Tema",
      loading: "Caricamento dell'archivio…",
      nav_dashboard: "Dashboard", nav_explorer: "Explorer", nav_monitor: "Monitor", nav_about: "Informazioni",
      foot_unofficial: "Strumento non ufficiale, non approvato da EIOPA. Le Q&A non sono giuridicamente vincolanti.",
      no_data: "File dei dati non trovato: esegui la pipeline (python scripts/run_pipeline.py --source eiopa-qa.xlsx).",
      dash_title: "Archivio delle Q&A EIOPA",
      dash_lead: "Snapshot del {date}, ultima risposta del {latest}. Argomenti, stato e applicabilità sono ricavati automaticamente e possono essere errati: ogni scheda mostra come sono stati assegnati.",
      kpi_total: "Q&A nell'archivio", kpi_sii: "Solvency II", kpi_rejected: "Respinte (rilevate)",
      kpi_repealed: "Su normativa abrogata", kpi_notopic: "Senza topic ufficiale",
      kpi_notopic_note: "{n} classificate in automatico", kpi_review: "Da verificare",
      kpi_review_note: "classificazione incerta", kpi_open: "Apri nell'Explorer",
      chart_family: "Q&A per famiglia normativa", chart_topic: "Q&A per argomento principale (derivato)",
      chart_year: "Q&A per anno di risposta", series_reliable: "Data di risposta", series_migration: "Data della migrazione 2019 (non è la vera data di risposta)",
      show_table: "Tabella", hide_table: "Grafico", col_category: "Categoria", col_count: "Q&A", col_year: "Anno",
      changes_title: "Variazioni rispetto allo snapshot precedente", changes_first: "Primo snapshot: le variazioni saranno mostrate dal prossimo aggiornamento.",
      eval_title: "Qualità della classificazione automatica",
      eval_text: "Misurata sulle {n} Q&A con un topic ufficiale specifico, riclassificate senza usarlo: l'argomento principale coincide con quello ufficiale nel {p} dei casi, almeno un argomento assegnato coincide nel {a}. È una misura di sviluppo, non un test indipendente.",
      search_ph: "Cerca nel testo, per ID (3681, DORA 301), template (S.06.02) o cella (R0010)…",
      sort_relevance: "Pertinenza", sort_newest: "Risposta più recente", sort_oldest: "Risposta meno recente", sort_id: "Question ID",
      results: "{n} Q&A", results_id: "Question ID {id}", clear: "Azzera", export_csv: "Esporta CSV",
      filters: "Filtri", f_family: "Famiglia normativa", f_regulation: "Riferimento normativo", f_topic: "Argomento (principale o secondario)",
      f_primary: "Solo argomento principale", f_subtopic: "Sottoargomento", f_template: "Template", f_template_ph: "es. S.06.02",
      f_pillar: "Pilastro", f_scope: "Ambito", f_status: "Stato (rilevato)", f_applicability: "Applicabilità (derivata)",
      f_year: "Anno di risposta", f_from: "da", f_to: "a", f_flags: "Altro",
      f_month: "Mese di risposta", f_month_all: "Tutti i mesi",
      dash_filter_year: "Anno di risposta", dash_filter_month: "Mese di risposta", dash_filter_all_years: "Tutti gli anni",
      dash_filter_note: "I filtri valgono per numeri e grafici (data di risposta). Variazioni e qualità della classificazione si riferiscono all'intero archivio.",
      dash_filter_empty: "Nessuna Q&A con risposta in questo periodo.",
      chart_month: "Q&A per mese di risposta, {year}", chart_year_month: "Q&A per anno di risposta, solo {month}", col_month: "Mese",
      notice_auto_label: "Classificazione automatica.",
      notice_auto: "Argomenti, stato e applicabilità sono assegnati da regole, non da EIOPA, e possono essere errati. Verifica sempre la Q&A originale.",
      f_modified: "Modificate dal primo snapshot", f_review: "Classificazione da verificare",
      f_official_topic: "Con topic ufficiale", f_no_official_topic: "Senza topic ufficiale", f_hide_rejected: "Nascondi le Q&A respinte",
      no_results: "Nessuna Q&A corrisponde alla ricerca e ai filtri.",
      prev: "Precedente", next: "Successiva", page: "Pagina {p} di {n}",
      official_data: "Dati ufficiali (export EIOPA)", derived_data: "Ricavato automaticamente - non ufficiale",
      question: "Domanda", background: "Contesto della domanda", answer: "Risposta EIOPA",
      k_id: "Question ID", k_submitted: "Presentata il", k_answered: "Risposta del", k_regulation: "Riferimento normativo",
      k_topic: "QA Topic", k_article: "Articolo", k_template: "Template", k_title: "Titolo ufficiale",
      k_primary: "Argomento principale", k_secondary: "Argomenti secondari", k_subtopics: "Sottoargomenti", k_method: "Metodo e punteggio",
      k_pillar: "Pilastro", k_scope: "Ambito", k_frequency: "Frequenza", k_status: "Stato", k_reasons: "Motivo del rifiuto",
      k_applicability: "Applicabilità", k_templates: "Template nel testo", k_cells: "Celle", k_codes: "Codici di template",
      k_articles: "Articoli nel testo", k_regs: "Regolamenti nel testo", k_rules: "Regole di validazione",
      k_taxonomy: "Versioni della tassonomia", k_cited: "Q&A citate", k_monitor: "Monitoraggio", k_family: "Famiglia normativa",
      date_unreliable: "data della migrazione 2019, non la vera data di risposta",
      replaced_by: "sostituito da {x}", none: "-", source_link: "Verifica sul motore di ricerca ufficiale EIOPA",
      copy_id: "Copia ID", copied: "Copiato", first_seen: "prima rilevazione {d}", last_modified: "modificata il {d}", version: "versione {v}",
      st_answered: "Con risposta", st_rejected: "Respinta", st_partially_rejected: "Respinta in parte", st_no_answer: "Senza risposta",
      ap_in_force: "In vigore", ap_repealed: "Abrogata", ap_mixed: "In vigore e abrogata", ap_to_verify: "Da verificare",
      sc_group: "Gruppo", sc_individual: "Individuale", sc_both: "Individuale e gruppo",
      badge_review: "da verificare", badge_explained: "con spiegazione", badge_modified: "modificata", badge_collision: "ID condiviso con un'altra Q&A",
      mon_title: "Monitor", mon_lead: "Variazioni tra due snapshot dell'export EIOPA. Lo storico non viene mai cancellato: le Q&A rimosse restano nell'archivio del repository.",
      mon_only_one: "È disponibile un solo snapshot ({date}). Scarica un nuovo Excel da EIOPA ed esegui la pipeline per vedere le variazioni.",
      mon_snapshot: "Aggiornamento", mon_new: "Nuove Q&A", mon_answer: "Testi modificati", mon_meta: "Metadati modificati",
      mon_removed: "Non più presenti nell'export", mon_unchanged: "Invariate", mon_latest: "Ultime risposte nell'archivio",
      mon_previous: "Testo precedente", mon_current: "Testo attuale", mon_none: "Nessuna.",
      about_title: "Informazioni",
      m_official_topic: "topic ufficiale", m_regulation: "riferimento normativo", m_template_field: "campo Template",
      m_template_text: "template nel testo", m_keywords: "parole chiave", m_article_field: "campo Article",
      m_article_text: "articoli nella domanda", m_validation_rule: "regole di validazione", m_taxonomy_version: "versione della tassonomia",
      m_manual: "correzione manuale", show_evidence: "evidenze",
      m_validation_question: "domanda su validazioni", m_xbrl_question: "domanda su XBRL",
      m_reporting_mechanics: "meccanica del reporting", m_group_question: "domanda di gruppo",
    },
  };
  let lang = "en";
  const browserLang = (navigator.language || "").slice(0, 2) === "it" ? "it" : "en";
  try { lang = localStorage.getItem("qa_lang") || browserLang; } catch (e) { lang = browserLang; }
  if (!S[lang]) lang = "en";

  function t(key, params) {
    let s = (S[lang] && S[lang][key]) || S.en[key] || key;
    if (params) for (const k of Object.keys(params)) s = s.split("{" + k + "}").join(params[k]);
    return s;
  }
  function setLang(l) {
    lang = S[l] ? l : "en";
    try { localStorage.setItem("qa_lang", lang); } catch (e) { /* ignore */ }
    document.documentElement.lang = lang;
  }
  function getLang() { return lang; }
  function fmtDate(iso) {
    if (!iso) return "-";
    const [y, m, d] = iso.split("-");
    return lang === "it" ? `${d}/${m}/${y}` : iso;
  }
  // Month name from the browser (1-12), e.g. "March" / "marzo", or "Mar" / "mar" with short=true
  function monthName(m, short) {
    return new Date(2000, m - 1, 1).toLocaleString(lang === "it" ? "it-IT" : "en-GB", { month: short ? "short" : "long" });
  }
  function fmtNum(n) { return Number(n).toLocaleString(lang === "it" ? "it-IT" : "en-GB"); }
  function fmtPct(x) { return x == null ? "-" : (x * 100).toFixed(1).replace(".", lang === "it" ? "," : ".") + "%"; }

  root.I18N = { t, setLang, getLang, fmtDate, fmtNum, fmtPct, monthName };
})(window);
