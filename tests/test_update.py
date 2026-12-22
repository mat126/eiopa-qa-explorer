"""scripts/update_from_source.py against a local HTTP server (no access to EIOPA needed)."""
import http.server
import importlib.util
import os
import shutil
import threading
import time
from functools import partial
from pathlib import Path

import openpyxl
import pytest

REPO = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("update_from_source", REPO / "scripts" / "update_from_source.py")
update = importlib.util.module_from_spec(spec)
spec.loader.exec_module(update)


@pytest.fixture
def site(tmp_path, fixture_path, monkeypatch):
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    monkeypatch.setenv("no_proxy", "127.0.0.1,localhost")
    root = tmp_path / "site"
    root.mkdir()
    shutil.copy(fixture_path, root / "eiopa-qa.xlsx")
    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}/eiopa-qa.xlsx", root / "eiopa-qa.xlsx"
    httpd.shutdown()


def _outputs(path):
    return dict(line.split("=", 1) for line in path.read_text().splitlines()) if path.exists() else {}


def _run(temp_repo, url, out, day, *extra):
    if out.exists():
        out.unlink()
    return update.main(["--repo-dir", str(temp_repo), "--url", url, "--acquired-on", day,
                        "--no-evaluation", *extra])


def test_update_cycle(site, temp_repo, tmp_path, monkeypatch):
    url, served = site
    out = tmp_path / "gh_output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))

    # 1. first run: no previous check, file downloaded, new snapshot
    assert _run(temp_repo, url, out, "2026-12-01") == 0
    assert _outputs(out)["new_snapshot"] == "true"
    assert len(list((temp_repo / "data/raw").glob("*.xlsx"))) == 1

    # 2. same headers: nothing downloaded, no pipeline run
    runs_before = (temp_repo / "data/history/runs.json").read_text()
    assert _run(temp_repo, url, out, "2026-12-02") == 0
    assert _outputs(out) == {"new_snapshot": "false"}
    assert (temp_repo / "data/history/runs.json").read_text() == runs_before

    # 3. forced: downloaded, but the file is already in data/raw
    assert _run(temp_repo, url, out, "2026-12-03", "--force") == 0
    assert _outputs(out)["new_snapshot"] == "false"

    # 4. regenerated export (new bytes and date, same Q&As): no new snapshot
    wb = openpyxl.load_workbook(served)
    wb.properties.creator = "regenerated"
    wb.save(served)
    later = time.time() + 120
    os.utime(served, (later, later))
    assert _run(temp_repo, url, out, "2026-12-04") == 0
    assert _outputs(out)["new_snapshot"] == "false"
    assert len(list((temp_repo / "data/raw").glob("*.xlsx"))) == 1

    # 5. a Q&A added: new snapshot
    wb = openpyxl.load_workbook(served)
    ws = wb.active
    row = [c.value for c in ws[2]]
    row[0] = 3999                      # integer, as in the EIOPA export
    row[7] = "A new question added for the test about S.02.01 R0010/C0010?"
    ws.append(row)
    wb.save(served)
    later += 120
    os.utime(served, (later, later))
    assert _run(temp_repo, url, out, "2026-12-05") == 0
    assert _outputs(out)["new_snapshot"] == "true"
    assert len(list((temp_repo / "data/raw").glob("*.xlsx"))) == 2


def test_skip_needs_etag_or_last_modified():
    assert update.skip_download({"verdict": "unchanged", "same": ["Last-Modified"]})
    assert not update.skip_download({"verdict": "unchanged", "same": ["size equal to the latest snapshot"]})
    assert not update.skip_download({"verdict": "changed", "same": ["ETag"]})


def test_unreachable_source(temp_repo, tmp_path, monkeypatch):
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    monkeypatch.setenv("no_proxy", "127.0.0.1,localhost")
    out = tmp_path / "gh_output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    assert _run(temp_repo, "http://127.0.0.1:9/eiopa-qa.xlsx", out, "2026-12-01") == 3
    assert not out.exists()


class _Flaky(http.server.BaseHTTPRequestHandler):
    """Answers 429 to the first ``refusals`` requests, then 200."""
    refusals = 0
    seen = 0

    def _answer(self, body=b""):
        type(self).seen += 1
        if type(self).seen <= type(self).refusals:
            self.send_response(429)
            self.send_header("Retry-After", "0")
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command == "GET":
            self.wfile.write(body)

    def do_HEAD(self):
        self._answer()

    def do_GET(self):
        self._answer(b"data")

    def log_message(self, *args):
        pass


@pytest.fixture
def flaky(monkeypatch):
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    monkeypatch.setenv("no_proxy", "127.0.0.1,localhost")
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Flaky)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}/eiopa-qa.xlsx"
    httpd.shutdown()


def test_retry_after_429(flaky):
    from eiopa_qa.source_check import SourceRefused, open_url
    waits = []
    _Flaky.refusals, _Flaky.seen = 2, 0
    with open_url(flaky, sleep=waits.append) as resp:              # 429, 429, then 200
        assert resp.status == 200
    assert waits == [0.0, 0.0]                                      # Retry-After: 0 honoured
    _Flaky.refusals, _Flaky.seen = 5, 0
    with pytest.raises(SourceRefused):
        open_url(flaky, sleep=waits.append)


def test_wait_without_retry_after():
    from eiopa_qa.source_check import _wait_seconds
    assert _wait_seconds(None, 1, 120) == 30
    assert _wait_seconds("600", 1, 120) == 120
    assert _wait_seconds("not a date", 2, 120) == 60


def test_refused_source_exit_code(flaky, temp_repo, tmp_path, monkeypatch):
    out = tmp_path / "gh_output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    monkeypatch.setattr("time.sleep", lambda s: None)
    _Flaky.refusals, _Flaky.seen = 10, 0
    assert _run(temp_repo, flaky, out, "2026-12-01") == 4
    assert not out.exists()


def test_local_source_file(temp_repo, fixture_path, tmp_path, monkeypatch):
    out = tmp_path / "gh_output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    args = ["--repo-dir", str(temp_repo), "--source", str(fixture_path), "--no-evaluation"]
    assert update.main(args + ["--acquired-on", "2026-12-01"]) == 0
    assert _outputs(out)["new_snapshot"] == "true"
    assert not (temp_repo / "data/raw/source_check.json").exists()   # no request to the site
    out.unlink()
    assert update.main(args + ["--acquired-on", "2026-12-02"]) == 0
    assert _outputs(out)["new_snapshot"] == "false"
