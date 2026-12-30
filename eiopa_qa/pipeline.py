"""End-to-end pipeline: snapshot -> normalisation -> status -> extraction ->
classification -> overrides -> checks -> comparison -> exports.

Usage from Python::

    from eiopa_qa.pipeline import run_pipeline
    summary = run_pipeline("eiopa-qa.xlsx", repo_dir=".")

or from the command line: ``python scripts/run_pipeline.py --source eiopa-qa.xlsx``.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from .acquire import snapshot_source
from .classify import Classifier
from .compare import compare_snapshots, update_state
from .config import load_config
from .evaluation import heldout_official, template_agreement
from .export import read_json, write_json, write_processed, write_report, write_web_data
from .news import write_news
from .extract import Extractor
from .ids import assign_record_keys, build_id_index
from .normalize import content_fingerprint, normalize_records, read_source
from .overrides import apply_overrides, load_overrides
from .status import RegulationResolver, StatusDetector, answer_date_reliable, applicability
from .validate import raise_if_failed, run_checks

DISCLAIMERS = [
    "This tool has been drafted using material downloaded from the EIOPA website "
    "(https://www.eiopa.europa.eu/).",
    "EIOPA does not endorse this publication and in no way is liable for copyright or other "
    "intellectual property rights infringements nor for any damages caused to third parties "
    "through this publication.",
    "EIOPA Q&As are not legally binding. Topics, references, status and applicability shown "
    "here are derived automatically and may be wrong: always check the official source.",
]


def process_records(raw_df, cfg, overrides_path=None) -> tuple[list[dict], dict]:
    """Everything that does not depend on previous runs. Returns (records, context)."""
    records = normalize_records(raw_df, cfg)
    assign_record_keys(records)

    resolver = RegulationResolver(cfg.regulations)
    detector = StatusDetector(cfg.status_rules)
    extractor = Extractor(cfg.extraction_rules, cfg.regulations["known_numbers"])
    classifier = Classifier(cfg)
    mig = cfg.settings["migration_2019"]

    extractions, refs_by_key = {}, {}
    for r in records:
        refs, unknown = resolver.resolve_all(r["regulations"])
        refs_by_key[r["record_key"]] = refs
        r["regulation_ids"] = [x["id"] for x in refs]
        r["regulation_families"] = list(dict.fromkeys(x["family"] for x in refs)) or ["Other"]
        r["regulations_unknown"] = unknown
        r["solvency_ii"] = any(x.get("solvency_ii") for x in refs)
        r["applicability"] = applicability(refs)
        r["replaced_by"] = [x["replaced_by"] for x in refs if x.get("replaced_by")]
        r["answer_date_reliable"] = answer_date_reliable(r["submitted_on"], r["answered_on"], mig)
        r.update(detector.detect(r["answer"]))

        ext = extractor.extract(r)
        extractions[r["record_key"]] = ext
        r.update(ext)
        r.update(classifier.classify(r, ext, refs))

    # cited Q&As -> record keys (self-citations removed)
    id_index = build_id_index(records)
    for r in records:
        rel = []
        labels = [lab for fam, lab in (("DORA", "DORA"), ("Financial Conglomerates", "FICOD"))
                  if fam in r["regulation_families"]]
        for cid in r["cited_qa_ids"]:
            cands = [cid]
            if cid.isdigit():
                # inside DORA/FICOD Q&As, 'Q&A 099' refers to the DORA/FICOD numbering
                cands = [f"{lab}{int(cid)}" for lab in labels] + [str(int(cid))]
            for c in cands:
                found = [k for k in id_index.get(c, []) if k != r["record_key"]]
                if found:
                    rel += found
                    break
        r["related_record_keys"] = list(dict.fromkeys(rel))

    overrides = load_overrides(overrides_path) if overrides_path else []
    ov_report = apply_overrides(records, overrides, set(cfg.macros)) if overrides else None
    ctx = {"classifier": classifier, "extractions": extractions, "refs_by_key": refs_by_key,
           "overrides": ov_report}
    return records, ctx


def _summary_tables(records: list[dict], cfg) -> dict:
    prim = Counter(r["primary_topic"] for r in records)
    rev = Counter(r["primary_topic"] for r in records if r["review_required"])
    meth = Counter(" + ".join(r["classification_method"]) or "(none)" for r in records)
    return {
        "by_primary_topic": [[cfg.macros[m]["label"], n, rev.get(m, 0)] for m, n in prim.most_common()],
        "by_method": [[m, n] for m, n in meth.most_common()],
    }


def _counts(records: list[dict]) -> dict:
    return {
        "records": len(records),
        "solvency_ii": sum(r["solvency_ii"] for r in records),
        "rejected": sum(r["status_detected"] == "rejected" for r in records),
        "partially_rejected": sum(r["status_detected"] == "partially_rejected" for r in records),
        "no_answer": sum(r["status_detected"] == "no_answer" for r in records),
        "without_official_topic": sum(not r["qa_topic"] for r in records),
        "without_official_topic_classified": sum(not r["qa_topic"] and r["primary_topic"] != "other"
                                                 for r in records),
        "repealed_regulation": sum(r["applicability"] in ("repealed", "mixed") for r in records),
        "answer_date_not_reliable": sum(not r["answer_date_reliable"] for r in records),
        "review_required": sum(r["review_required"] for r in records),
        "id_collisions": sum(r["id_collision"] for r in records),
        "exact_duplicates": sum(r["exact_duplicate"] for r in records),
        "with_templates_detected": sum(bool(r["templates_detected"]) for r in records),
        "with_cells_detected": sum(bool(r["cells_detected"]) for r in records),
        "with_cited_qas": sum(bool(r["cited_qa_ids"]) for r in records),
    }


def run_pipeline(source, repo_dir=".", *, config_dir=None, acquired_on=None, source_url=None,
                 overrides_path=None, web_data_path=None, evaluate=True) -> dict:
    """Run the whole pipeline on ``source`` (the EIOPA Excel export).

    All outputs are written under ``repo_dir``: ``data/raw`` (snapshot), ``data/processed``,
    ``data/history``, ``reports`` and the web data file. Nothing is written in
    ``data/processed`` or ``web/`` if a critical check fails.
    """
    repo = Path(repo_dir)
    cfg = load_config(config_dir or repo / "config")
    s = cfg.settings
    raw_dir, processed_dir = repo / "data" / "raw", repo / s["export"]["processed_dir"]
    history_dir, reports_dir = repo / s["export"]["history_dir"], repo / s["export"]["reports_dir"]
    web_data_path = Path(web_data_path) if web_data_path else repo / s["export"]["web_data_file"]
    overrides_path = overrides_path or repo / "data" / "overrides" / "overrides.json"

    def content_of(path):
        df, _ = read_source(path, s["source"]["expected_columns"])
        return content_fingerprint(normalize_records(df, cfg))

    snap = snapshot_source(source, raw_dir, acquired_on, source_url or s["source"]["download_url"],
                           content_sha256=content_of(source), content_of=content_of)
    raw_df, structure = read_source(raw_dir / snap["file"], s["source"]["expected_columns"])
    records, ctx = process_records(raw_df, cfg, overrides_path)

    checks = run_checks(raw_df, records)
    raise_if_failed(checks)

    # ------------------------------------------------------------ comparison and state
    runs = read_json(history_dir / "runs.json", [])
    prev_run = runs[-1] if runs else None
    prev_records = read_json(processed_dir / "qa_records.json", None)
    if prev_records is None and prev_run and (raw_dir / prev_run["snapshot_file"]).exists():
        # processed files are not versioned: rebuild the previous snapshot from its raw file
        prev_df, _ = read_source(raw_dir / prev_run["snapshot_file"], s["source"]["expected_columns"])
        prev_records = normalize_records(prev_df, cfg)
        assign_record_keys(prev_records)
    state = read_json(processed_dir / "state.json", {})
    same_snapshot = bool(prev_run and prev_run["snapshot_sha256"] == snap["sha256"])

    if same_snapshot:
        changes = read_json(history_dir / prev_run["changes_file"], None) if prev_run.get("changes_file") else None
    elif prev_records is not None:
        changes = compare_snapshots(prev_records, records)
        changes["previous_snapshot"] = prev_run["snapshot_file"] if prev_run else None
        changes["current_snapshot"] = snap["file"]
    else:
        changes = None
    if not same_snapshot:
        state = update_state(state, records, changes, snap["acquired_on"])

    classification_changes = None
    if prev_records is not None and all("primary_topic" in r for r in prev_records):
        prev_primary = {r["record_key"]: r.get("primary_topic") for r in prev_records}
        classification_changes = sum(1 for r in records if r["record_key"] in prev_primary
                                     and prev_primary[r["record_key"]] != r["primary_topic"])

    for r in records:
        st = state.get(r["record_key"], {})
        for k in ("first_seen", "last_seen", "last_modified", "record_version", "change_type"):
            r[k] = st.get(k)
        r["source_file"] = snap["file"]
        r["pipeline_version"] = s["pipeline_version"]
        r["classification_version"] = s["classification_version"]

    # ------------------------------------------------------------ evaluation
    evaluation = {}
    if evaluate:
        evaluation = {"heldout_official": heldout_official(records, ctx["classifier"], cfg,
                                                           ctx["extractions"], ctx["refs_by_key"]),
                      "template_agreement": template_agreement(records)}

    # ------------------------------------------------------------ exports
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    changes_file = None
    if not same_snapshot:
        if changes:
            changes_file = f"changes_{snap['acquired_on']}_{snap['sha256'][:8]}.json"
            write_json(history_dir / changes_file, changes)
        runs.append({"run_at": generated_at, "snapshot_file": snap["file"], "snapshot_sha256": snap["sha256"],
                     "acquired_on": snap["acquired_on"], "records": len(records),
                     "changes_file": changes_file, "counts": changes["counts"] if changes else None,
                     "versions": cfg.versions()})
        write_json(history_dir / "runs.json", runs)
        removed = [c for c in (changes or {}).get("removed", [])]
        if removed:
            archive = read_json(history_dir / "removed_records.json", [])
            archive += [{**x, "removed_on": snap["acquired_on"]} for x in removed]
            write_json(history_dir / "removed_records.json", archive)
    else:
        changes_file = prev_run.get("changes_file")

    paths = write_processed(records, processed_dir)
    write_json(processed_dir / "state.json", state)

    counts = _counts(records)
    tables = _summary_tables(records, cfg)
    summary = {"generated_at": generated_at, "snapshot": snap, "structure": structure,
               "versions": cfg.versions(), "checks": checks, "counts": counts,
               "changes": changes, "classification_changes": classification_changes,
               "overrides": ctx["overrides"], "evaluation": evaluation, **tables}
    write_json(processed_dir / "run_summary.json", {k: v for k, v in summary.items() if k != "changes"})

    history_for_web = []
    for run in runs:
        ch = read_json(history_dir / run["changes_file"], None) if run.get("changes_file") else None
        history_for_web.append({"acquired_on": run["acquired_on"], "snapshot_file": run["snapshot_file"],
                                "records": run["records"], "counts": run.get("counts"), "changes": ch})
    meta = {
        "generated_at": generated_at,
        "snapshot": {k: snap[k] for k in ("file", "sha256", "acquired_on")},
        "latest_answer": max((r["answered_on"] for r in records if r["answered_on"]), default=None),
        "versions": cfg.versions(),
        "source": {k: s["source"][k] for k in ("name", "download_url", "search_url", "page_url", "attribution")},
        "disclaimers": DISCLAIMERS,
        "counts": counts,
        "taxonomy": [{k: m.get(k) for k in ("id", "label", "label_it", "pillar", "generic")}
                     for m in cfg.taxonomy["macro_topics"]],
        "regulations": {x["id"]: {"short": x["short"], "family": x["family"],
                                  "applicability": x["applicability"], "replaced_by": x.get("replaced_by")}
                        for x in cfg.regulations["references"]},
        "rejection_reasons": {**{r["id"]: r["label"] for r in cfg.status_rules["reasons"]},
                              "other": "Other reason"},
        "query_synonyms_it": cfg.query_synonyms_it["synonyms"],
        "search": s["search"],
        "history": history_for_web,
        "evaluation": evaluation,
    }
    write_web_data(web_data_path, records, meta)
    write_news(web_data_path)
    report_name = f"update_report_{snap['acquired_on']}_{snap['sha256'][:8]}.md"
    report_path = write_report(reports_dir / report_name, summary)
    summary["outputs"] = {**paths, "web_data": str(web_data_path), "report": report_path}
    return summary
