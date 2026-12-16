import pytest

from lanctl.core import config


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    root = tmp_path / "data"
    marker = root / "config/migration-v2.complete"
    marker.parent.mkdir(parents=True)
    marker.write_text("LANCTL-DATA-V2\n")
    monkeypatch.setenv("LANCTL_DATA_DIR", str(root))
    monkeypatch.delenv("LANCTL_SECRET_DIR", raising=False)
    monkeypatch.setattr(config, "CONFIG_PATH", root / "config/config.json")
    cfg = config.load_config()
    cfg.update(
        database=str(root / "devices.json"),
        groups=str(root / "groups.json"),
        physicalDatabase=str(root / "idf.db"),
        credentials=str(root / "credentials.vault"),
        monitorDatabase=str(root / "monitor.db"),
        monitorLock=str(root / "monitor.lock"),
        activeProject=None,
        projectWorkspace=None,
    )
    config.save_config(cfg)
    return cfg


def projects(workspace, tmp_path):
    from lanctl.core.projects.vlf import create_project

    paths = []
    for name in ("First", "Second"):
        paths.append(
            create_project(
                tmp_path / (name + ".vlf"),
                name=name,
                config=workspace,
                initialize_reserved=False,
            )["path"]
        )
    __import__(
        "lanctl.core.projects.workspace", fromlist=["activate_project_workspace"]
    ).activate_project_workspace(paths[0])
    return paths
