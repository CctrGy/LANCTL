"""Build integration fixtures from the actual distributed plugin packages."""

from lanctl.core.plugins.package import install_package
from lanctl.core.resources import bundled_path


def bundled_source(plugin_id, directory):
    _, source, _ = install_package(bundled_path(f"bundled/{plugin_id}.lcp"), directory)
    # A fixture must be unsigned or signed with its own ephemeral test key.
    for name in ("signature", "public-key.pem"):
        (source / "meta" / name).unlink(missing_ok=True)
    return source
