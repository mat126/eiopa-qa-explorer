"""Check whether EIOPA has published a new Q&A export (HEAD request, nothing downloaded).

Example:
    python scripts/check_source.py

Exit code 0: probably new file (download it and run the pipeline);
1: probably unchanged; 2: cannot tell (the server sends no useful headers); 3: request failed.
"""
import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from eiopa_qa.config import load_config  # noqa: E402
from eiopa_qa.source_check import check_source  # noqa: E402

MESSAGES = {
    "changed": "The export looks different from the last check: download it and run the pipeline.",
    "unchanged": "The export looks unchanged.",
    "unknown": "Cannot tell: download the file and run the pipeline (it ignores identical content).",
}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--repo-dir", default=str(REPO))
    p.add_argument("--url", default=None, help="Default: download_url in config/settings.json")
    p.add_argument("--no-save", action="store_true", help="Do not record this check in data/raw/source_check.json")
    a = p.parse_args(argv)
    repo = Path(a.repo_dir)
    url = a.url or load_config(repo / "config").settings["source"]["download_url"]
    try:
        res = check_source(url, repo / "data" / "raw", save=not a.no_save)
    except Exception as exc:          # network, proxy, HTTP errors
        print(f"Request failed: {exc}", file=sys.stderr)
        return 3
    print(json.dumps(res, indent=2))
    print(MESSAGES[res["verdict"]])
    return {"changed": 0, "unchanged": 1, "unknown": 2}[res["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
