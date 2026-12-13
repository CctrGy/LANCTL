"""A successful process is insufficient when the archive ships stale binaries."""

from types import SimpleNamespace

import pytest
from portable_smoke import main


def test_portable_smoke_rejects_stale_binary_even_when_it_succeeds(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "portable_smoke.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(returncode=0, stdout="LANCTL 0.3.4", stderr=""),
    )
    with pytest.raises(RuntimeError, match="version mismatch"):
        main(tmp_path, "0.3.5-beta.1")


def test_portable_smoke_checks_all_launchers_with_isolated_data(tmp_path, monkeypatch):
    calls = []

    def run(command, **kwargs):
        calls.append((command, kwargs))
        return SimpleNamespace(returncode=0, stdout="LANCTL 0.3.5-beta.1", stderr="")

    monkeypatch.setenv("LANCTL_SECRET_DIR", "existing-secret-directory")
    monkeypatch.setenv("LANCTL_SERVICE_MODE", "1")
    monkeypatch.setattr("portable_smoke.subprocess.run", run)
    assert main(tmp_path, "0.3.5-beta.1") == 0
    assert len(calls) == 12
    for _command, options in calls:
        environment = options["env"]
        assert environment["LANCTL_SECRET_DIR"] != "existing-secret-directory"
        assert environment["LANCTL_DATA_DIR"] != str(tmp_path)
        assert "LANCTL_SERVICE_MODE" not in environment
        assert environment["LANCTL_DATA_SCOPE"] == "user"
