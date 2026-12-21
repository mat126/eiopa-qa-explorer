"""Content-level deduplication of snapshots and HEAD check of the source (local test server)."""
import http.server
import json
import shutil
import threading
from functools import partial

import openpyxl
import pytest

from eiopa_qa.pipeline import run_pipeline
from eiopa_qa.source_check import check_source, compare


def _regenerated_copy(src, dst):
    """Same Q&As, different bytes (as when EIOPA regenerates the export)."""
    wb = openpyxl.load_workbook(src)
    wb.properties.creator = "regenerated"
    wb.properties.title = "another export"
    wb.save(dst)


def test_same_content_does_not_create_a_snapshot(temp_repo, fixture_path, tmp_path):
    run_pipeline(fixture_path, temp_repo, acquired_on="2026-12-01")
    copy = tmp_path / "regenerated.xlsx"
    _regenerated_copy(fixture_path, copy)
    s = run_pipeline(copy, temp_repo, acquired_on="2026-12-08")
    assert s["snapshot"]["same_content"] is True
    assert len(list((temp_repo / "data/raw").glob("*.xlsx"))) == 1
    runs = json.loads((temp_repo / "data/history/runs.json").read_text(encoding="utf-8"))
    assert len(runs) == 1


def test_fingerprint_added_to_old_manifest_entries(temp_repo, fixture_path, tmp_path):
    run_pipeline(fixture_path, temp_repo, acquired_on="2026-12-01")
    manifest_path = temp_repo / "data/raw/manifest.json"
    m = json.loads(manifest_path.read_text())
    m["snapshots"][0].pop("content_sha256")            # as in manifests written by 0.1.0
    manifest_path.write_text(json.dumps(m))
    copy = tmp_path / "regenerated.xlsx"
    _regenerated_copy(fixture_path, copy)
    s = run_pipeline(copy, temp_repo, acquired_on="2026-12-08")
    assert s["snapshot"]["same_content"] is True
    assert "content_sha256" in json.loads(manifest_path.read_text())["snapshots"][0]


def test_compare_verdicts():
    snap = {"size_bytes": 100}
    assert compare({"Content-Length": "100"}, None, snap)["verdict"] == "unchanged"
    assert compare({"Content-Length": "120"}, None, snap)["verdict"] == "changed"
    assert compare({"ETag": '"b"', "Content-Length": "100"}, {"ETag": '"a"', "Content-Length": "100"}, snap)["verdict"] == "changed"
    assert compare({}, None, None)["verdict"] == "unknown"


@pytest.fixture
def server(tmp_path, fixture_path):
    root = tmp_path / "site"
    root.mkdir()
    shutil.copy(fixture_path, root / "eiopa-qa.xlsx")
    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}/eiopa-qa.xlsx", root
    httpd.shutdown()


def test_check_source_against_a_local_server(server, temp_repo, fixture_path, monkeypatch):
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    monkeypatch.setenv("no_proxy", "127.0.0.1,localhost")
    url, root = server
    run_pipeline(fixture_path, temp_repo, acquired_on="2026-12-01")
    first = check_source(url, temp_repo / "data/raw")
    assert first["headers"]["Last-Modified"] and first["verdict"] == "unchanged"   # same size as the snapshot
    (root / "eiopa-qa.xlsx").write_bytes(b"x" * 10)
    second = check_source(url, temp_repo / "data/raw")
    assert second["verdict"] == "changed"
    saved = json.loads((temp_repo / "data/raw/source_check.json").read_text())
    assert saved["verdict"] == "changed"
