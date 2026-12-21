"""Loading of the JSON configuration files in ``config/``.

All business rules (taxonomy, mappings, regular expressions, weights) live in the
configuration files, so they can be changed without touching the Python code.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"

CONFIG_FILES = {
    "settings": "settings.json",
    "taxonomy": "taxonomy.json",
    "regulations": "regulations.json",
    "topic_mapping": "topic_mapping.json",
    "template_mapping": "template_mapping.json",
    "status_rules": "status_rules.json",
    "keywords": "keywords_en.json",
    "query_synonyms_it": "query_synonyms_it.json",
    "extraction_rules": "extraction_rules.json",
    "article_mapping": "article_mapping.json",
}


@dataclass
class Config:
    """All configuration files, loaded as dictionaries."""

    config_dir: Path
    settings: dict
    taxonomy: dict
    regulations: dict
    topic_mapping: dict
    template_mapping: dict
    status_rules: dict
    keywords: dict
    query_synonyms_it: dict
    extraction_rules: dict
    article_mapping: dict
    _macros: dict = field(default_factory=dict, repr=False)

    @property
    def macros(self) -> dict:
        """Macro topics indexed by id."""
        if not self._macros:
            self._macros = {m["id"]: m for m in self.taxonomy["macro_topics"]}
        return self._macros

    def parent(self, macro_id: str) -> str | None:
        return self.macros.get(macro_id, {}).get("parent")

    def is_generic(self, macro_id: str) -> bool:
        return bool(self.macros.get(macro_id, {}).get("generic"))

    def versions(self) -> dict:
        """Version of each configuration file (for traceability in the outputs)."""
        out = {"pipeline": self.settings["pipeline_version"],
               "classification": self.settings["classification_version"]}
        for name in CONFIG_FILES:
            d = getattr(self, name)
            if isinstance(d, dict) and "version" in d:
                out[name] = d["version"]
        return out

    def check(self) -> list[str]:
        """Consistency checks between configuration files. Returns a list of problems."""
        problems = []
        known = set(self.macros)
        for topic, m in self.topic_mapping["topics"].items():
            if topic != " ".join(topic.split()):
                problems.append(f"topic_mapping: '{topic}' has repeated or surrounding spaces")
            for mid in m.get("macros", []):
                if mid not in known:
                    problems.append(f"topic_mapping: '{topic}' -> unknown macro '{mid}'")
        for code, m in self.template_mapping["templates"].items():
            for mid in m.get("macros", []):
                if mid not in known:
                    problems.append(f"template_mapping: '{code}' -> unknown macro '{mid}'")
        families = set(self.regulations["families"])
        for ref in self.regulations["references"]:
            if ref["family"] not in families:
                problems.append(f"regulations: '{ref['id']}' has unknown family '{ref['family']}'")
            for mid in ref.get("macros", {}):
                if mid not in known:
                    problems.append(f"regulations: '{ref['id']}' -> unknown macro '{mid}'")
        for m in self.taxonomy["macro_topics"]:
            if m.get("parent") and m["parent"] not in known:
                problems.append(f"taxonomy: '{m['id']}' has unknown parent '{m['parent']}'")
        ref_ids = {r["id"] for r in self.regulations["references"]}
        for act, spec in self.article_mapping["acts"].items():
            if act not in ref_ids:
                problems.append(f"article_mapping: unknown regulation id '{act}'")
            entries = [e[2] for e in spec.get("ranges", [])] + [e[0] for e in spec.get("explicit", {}).values()]
            for macros in entries:
                for mid in macros:
                    if mid not in known:
                        problems.append(f"article_mapping: '{act}' -> unknown macro '{mid}'")
        for mid in self.keywords["macros"]:
            if mid not in known:
                problems.append(f"keywords: unknown macro '{mid}'")
        for mid, kw in self.keywords["macros"].items():
            allowed = set(self.macros.get(mid, {}).get("subtopics", []))
            for sub in kw.get("subtopics", {}):
                if sub not in allowed:
                    problems.append(f"keywords: subtopic '{sub}' not declared for '{mid}' in taxonomy")
        for name, pattern in self.extraction_rules.items():
            if isinstance(pattern, str) and name not in ("version", "note"):
                try:
                    re.compile(pattern)
                except re.error as exc:
                    problems.append(f"extraction_rules: '{name}' is not a valid regex ({exc})")
        return problems


def load_config(config_dir: str | Path | None = None) -> Config:
    """Load every configuration file from ``config_dir`` (default: the repository ``config/``)."""
    config_dir = Path(config_dir) if config_dir else DEFAULT_CONFIG_DIR
    data = {}
    for name, filename in CONFIG_FILES.items():
        path = config_dir / filename
        with open(path, encoding="utf-8") as fh:
            data[name] = json.load(fh)
    cfg = Config(config_dir=config_dir, **data)
    problems = cfg.check()
    if problems:
        raise ValueError("Inconsistent configuration:\n  " + "\n  ".join(problems))
    return cfg
