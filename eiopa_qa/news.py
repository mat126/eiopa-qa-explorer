"""`novita.js`: latest Q&As in the format shared by the tools of the folder (docs/news_format.md)."""
from __future__ import annotations

import json
import re
from pathlib import Path

SOURCE, LABEL, MAX_ITEMS, MAX_TITLE = "eiopa_qa", "EIOPA QA", 30, 220


def _short(text: str | None) -> str:
    t = re.sub(r"\s+", " ", text or "").strip()
    return t if len(t) <= MAX_TITLE else t[:MAX_TITLE - 1].rsplit(" ", 1)[0] + "…"


def news(data: dict) -> dict:
    """Latest answers (rejected questions left out) and answers changed by EIOPA, newest first."""
    meta, records = data["meta"], {r["record_key"]: r for r in data["records"]}
    short = {k: v["short"] for k, v in meta["regulations"].items()}

    def item(r, date, kind):
        regs = [short.get(x, x) for x in r.get("regulation_ids") or []]
        return {"date": date, "type": kind, "kind": "Q&A", "ref": f"Q&A {r.get('qa_id_raw') or r['record_key']}",
                "about": ", ".join(regs) or r.get("regulation_reference") or "", "title": _short(r.get("question")),
                "topic": r.get("primary_topic"), "anchor": "#qa/" + r["record_key"], "url": meta["source"]["page_url"]}

    items = [item(r, r["answered_on"], "new") for r in records.values()
             if r.get("answered_on") and r.get("status_detected") == "answered"]
    for run in meta.get("history") or []:
        for c in (run.get("changes") or {}).get("answer_modified") or []:
            if c["record_key"] in records:
                items.append(item(records[c["record_key"]], run["acquired_on"], "modified"))
    items.sort(key=lambda i: (i["date"], i["anchor"]), reverse=True)
    return {"source": SOURCE, "label": LABEL, "version": 1, "updated": meta["snapshot"]["acquired_on"], "items": items[:MAX_ITEMS]}


def write_news(data_file) -> Path:
    """Reads the web data file just written and writes `novita.js` next to it."""
    data_file = Path(data_file)
    text = data_file.read_text(encoding="utf-8")
    data = json.loads(text[text.index("{"):].rstrip().rstrip(";"))
    # classic script, so that it also loads from file://; "</" escaped so that no text can close the tag
    body = json.dumps(news(data), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    out = data_file.with_name("novita.js")
    out.write_text(f'(window.NOVITA = window.NOVITA || {{}})["{SOURCE}"] = {body};\n', encoding="utf-8")
    return out
