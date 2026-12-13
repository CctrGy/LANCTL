"""Physical project isolation and VLF persistence through real shared APIs."""

import json
from pathlib import Path

import pytest
from workspace_fixtures import projects
from workspace_fixtures import workspace as workspace

from lanctl.core import config
from lanctl.core.projects.workspace import activate_project_workspace


@pytest.mark.parametrize(
    "envelope",
    [
        {},
        {"schemaVersion": 2},
        {"schemaVersion": True},
        {"schemaVersion": 1, "inventory": None},
        {"schemaVersion": 1, "inventory": {"format": "OTHER"}},
    ],
)
def test_physical_archive_rejects_invalid_schema(envelope):
    from lanctl.core.projects.physical import decode_archive

    with pytest.raises(ValueError):
        decode_archive(json.dumps(envelope).encode())


@pytest.mark.parametrize("already_open", [False, True])
def test_missing_project_physical_inventory_is_not_recreated(workspace, tmp_path, already_open):

    from lanctl.apps.wire.idf.database import IDFDatabaseManager

    first, _ = projects(workspace, tmp_path)
    path = Path(config.load_config()["physicalDatabase"])
    manager = IDFDatabaseManager(path) if already_open else None
    path.unlink()
    with pytest.raises(FileNotFoundError, match="inventario físico"):
        manager.create("PC") if manager else IDFDatabaseManager(path)
    assert not path.exists()
    # Recovery remains explicit; an old VLF without physical data is valid.
    activate_project_workspace(first, refresh=True, discard_changes=True)
    assert IDFDatabaseManager(path).all() == []
