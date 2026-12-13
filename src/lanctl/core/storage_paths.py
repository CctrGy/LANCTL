"""Identity and collision checks for writable application stores."""

from lanctl.core.errors import ErrorEvent, errors
from lanctl.core.paths import application_path
from lanctl.shared.i18n import t

CONFIG_STORES = (
    "database",
    "groups",
    "physicalDatabase",
    "monitorDatabase",
    "credentials",
    "accessConfig",
    "accessUsers",
    "monitorRuntime",
    "monitorIncidents",
    "monitorLock",
    "monitorProfiles",
    "monitorAssignments",
)


def same_storage_path(first, second):
    first, second = application_path(first), application_path(second)
    return first == second or (first.exists() and second.exists() and first.samefile(second))


def require_distinct_stores(stores, *, report=True):
    selected = []
    for name, value in stores.items():
        if value in (None, ""):
            continue
        path = application_path(value)
        try:
            information = path.stat()
        except (FileNotFoundError, NotADirectoryError):
            identity = None
        else:
            identity = (information.st_dev, information.st_ino) if information.st_ino else None
        selected.append((name, path, identity))
    for index, (first, path, identity) in enumerate(selected):
        for second, other, other_identity in selected[index + 1 :]:
            if path == other or (identity is not None and identity == other_identity):
                message = t("LANCTL.STORAGE.ERROR.PATH_COLLISION", first=first, second=second)
                event = (
                    errors.emit(
                        origin="LANCTL.Storage.Paths",
                        code="STORAGE.PATH.COLLISION",
                        level=43,
                        message=message,
                        details={"stores": [first, second]},
                        print_output=False,
                    )
                    if report
                    else ErrorEvent(
                        43,
                        "LANCTL.Storage.Paths",
                        "STORAGE.PATH.COLLISION",
                        message,
                        details={"stores": [first, second]},
                    )
                )
                raise ValueError(f"{event.message} [{event.error_id}]")


def protected_stores(config):
    from lanctl.core.config import CONFIG_PATH

    stores = {name: config.get(name) for name in CONFIG_STORES}
    stores.update(configuration=CONFIG_PATH, project=config.get("activeProject"))
    workspace = config.get("projectWorkspace")
    if isinstance(workspace, dict):
        stores["workspaceMetadata"] = workspace.get("metadata")
    return stores
