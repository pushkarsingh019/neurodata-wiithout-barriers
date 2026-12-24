from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

from dandi_mcp.local_explorer import LocalDandisetExplorer
from dandi_mcp.storage import MCPStorage, StorageConfig


REPO_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_DANDISET = REPO_ROOT / "001097"


HAS_PYNWB = importlib.util.find_spec("pynwb") is not None


def _explorer(tmp_path: Path) -> LocalDandisetExplorer:
    storage = MCPStorage(StorageConfig(provider="dandi", root_dir=tmp_path / "storage"))
    return LocalDandisetExplorer(storage)


@pytest.fixture(autouse=True)
def local_data_roots(monkeypatch, tmp_path: Path):
    import os

    monkeypatch.setenv("DANDI_MCP_DATA_ROOTS", os.pathsep.join([str(tmp_path), str(SAMPLE_DANDISET)]))


def test_register_and_browse_local_dandiset(tmp_path: Path) -> None:
    explorer = _explorer(tmp_path)

    # Manifest indexing needs filenames and metadata, not external NWB downloads.
    dataset = tmp_path / "001097"
    for subject in ("sub-m541", "sub-m542"):
        directory = dataset / subject
        directory.mkdir(parents=True)
        (directory / f"{subject}_behavior.nwb").touch()
    (dataset / "dandiset.yaml").write_text("identifier: DANDI:001097\n")
    registered = explorer.register(path=str(dataset))
    summary = explorer.summarize(registered["dataset_key"])
    files = explorer.list_files(registered["dataset_key"], file_type="nwb")
    browse = explorer.browse(registered["dataset_key"])

    assert registered["dandiset_id"] == "001097"
    assert registered["nwb_file_count"] == 2
    assert summary["file_type_counts"]["nwb"] == 2
    assert files["count"] == 2
    assert {item["path"] for item in browse["children"]} >= {"dandiset.yaml", "sub-m541", "sub-m542"}


@pytest.mark.skipif(not SAMPLE_DANDISET.exists(), reason="sample Dandiset is not available")
@pytest.mark.skipif(not HAS_PYNWB, reason="pynwb is required for sample NWB inspection")
def test_inspect_index_and_report_sample_nwb(tmp_path: Path) -> None:
    explorer = _explorer(tmp_path)
    registered = explorer.register(path=str(SAMPLE_DANDISET))
    key = registered["dataset_key"]

    inspected = explorer.inspect_nwb(key, "sub-m541/sub-m541_behavior.nwb")
    indexed = explorer.index(key)
    inventory = explorer.signal_inventory(key)
    report = explorer.report(key)

    assert inspected["status"] == "ok"
    assert inspected["subject"]["subject_id"] == "m541"
    assert "ophys" in {module["name"] for module in inspected["processing"]}
    assert indexed["nwb_file_count"] == 2
    assert set(indexed["subjects"]) == {"m541", "m542"}
    assert inventory["count"] >= 1
    assert Path(report["report_path"]).exists()


@pytest.mark.skipif(not SAMPLE_DANDISET.exists(), reason="sample Dandiset is not available")
@pytest.mark.skipif(not HAS_PYNWB, reason="pynwb is required for sample NWB inspection")
def test_extract_trials_reports_not_found_for_sample_without_trials(tmp_path: Path) -> None:
    explorer = _explorer(tmp_path)
    registered = explorer.register(path=str(SAMPLE_DANDISET))

    result = explorer.extract_trials(
        registered["dataset_key"],
        "sub-m541/sub-m541_behavior.nwb",
        limit=5,
    )

    assert result["status"] == "not_found"
    assert result["trials"]["present"] is False
