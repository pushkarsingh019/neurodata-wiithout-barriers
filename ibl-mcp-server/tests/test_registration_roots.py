from pathlib import Path

import pytest

from ibl_mcp.local_explorer import LocalIBLExplorer
from ibl_mcp.storage import MCPStorage, StorageConfig


def test_registration_is_limited_to_configured_and_download_folders(tmp_path: Path, monkeypatch):
    base = tmp_path / "datasets"
    sample = base / "example"
    sample.mkdir(parents=True)
    other = tmp_path / "other"
    other.mkdir()
    (base / "alias").symlink_to(other, target_is_directory=True)
    monkeypatch.setenv("IBL_MCP_DATA_ROOTS", str(base))
    config = StorageConfig(provider="ibl", root_dir=tmp_path / "storage")
    explorer = LocalIBLExplorer(MCPStorage(config))
    assert explorer._registered_directory(str(sample)) == sample.resolve()
    config.downloads_dir.mkdir(parents=True, exist_ok=True)
    assert explorer._registered_directory(str(config.downloads_dir)) == config.downloads_dir.resolve()
    with pytest.raises(ValueError, match="IBL_MCP_DATA_ROOTS"):
        explorer._registered_directory(str(other))
    with pytest.raises(ValueError, match="IBL_MCP_DATA_ROOTS"):
        explorer._registered_directory(str(base / "alias"))
