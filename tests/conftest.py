import shutil
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from eiopa_qa.config import load_config  # noqa: E402
from eiopa_qa.normalize import read_source  # noqa: E402
from eiopa_qa.pipeline import process_records  # noqa: E402

FIXTURE = REPO / "tests" / "fixtures" / "sample_eiopa_qa.xlsx"


@pytest.fixture(scope="session")
def cfg():
    return load_config(REPO / "config")


@pytest.fixture(scope="session")
def fixture_path():
    return FIXTURE


@pytest.fixture(scope="session")
def sample(cfg):
    """Records of the fixture file processed by the pipeline (no previous run)."""
    df, _ = read_source(FIXTURE, cfg.settings["source"]["expected_columns"])
    records, ctx = process_records(df, cfg)
    return df, records, ctx


@pytest.fixture
def by_raw_id(sample):
    _, records, _ = sample

    def get(raw_id):
        found = [r for r in records if r["qa_id_raw"] == raw_id]
        assert found, f"{raw_id} not in fixture"
        return found
    return get


@pytest.fixture
def temp_repo(tmp_path):
    """A copy of the repository configuration in a temporary folder, for end-to-end runs."""
    shutil.copytree(REPO / "config", tmp_path / "config")
    (tmp_path / "data" / "overrides").mkdir(parents=True)
    return tmp_path
