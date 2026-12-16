from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from colorama import Fore, Style

from lanctl.core.console import ok
from lanctl.core.plugins.manager import get_plugin_manager
from lanctl.core.plugins.package import build_package, verify_package
from lanctl.core.resources import bundled_path
from lanctl.shared.i18n import t


def register_plugin_command(commands: argparse._SubParsersAction) -> None:
    command = commands.add_parser(
        "plugin",
        aliases=["plugins", "addon", "addons"],
        help=t("LANCTL.UI.HELP.MANAGE_UNIFIED_LANCTL_LCP_PLUGINS"),
    )
    actions = command.add_subparsers(dest="plugin_action", metavar="ACCIÓN", required=True)
    actions.add_parser("list", help=t("LANCTL.UI.HELP.LIST_INSTALLED_PLUGINS")).set_defaults(
        plugin_handler=_list
    )
    actions.add_parser(
        "catalog", help=t("LANCTL.UI.HELP.SHOW_THE_BUNDLED_OFFICIAL_CATALOG")
    ).set_defaults(plugin_handler=_catalog)
    online = actions.add_parser("search", help="Busca plugins en GitHub por categoría o nombre")
    online.add_argument("query", nargs="*", help="Palabras del nombre del plugin")
    online.add_argument("--page", type=int, default=1, help=t("LANCTL.PLUGIN.HELP.PAGE"))
    online.add_argument("--limit", type=int, default=20, help=t("LANCTL.PLUGIN.HELP.LIMIT"))
    online.set_defaults(plugin_handler=_search)
    actions.add_parser("official", help="Enlaces de los seis plugins oficiales").set_defaults(
        plugin_handler=_official
    )
    github = actions.add_parser("import", help="Importa un LCP de una release estable de GitHub")
    github.add_argument("repository", help="autor/LANCTL.plugin-categoria.nombre o URL HTTPS")
    github.add_argument("--tag", help="Versión concreta; por defecto la última release estable")
    github.add_argument("--asset", help="Nombre exacto del archivo .lcp si hay varios")
    github.set_defaults(plugin_handler=_import_github)
    updates = actions.add_parser("updates", help="Consulta actualizaciones sin instalarlas")
    updates.add_argument("plugin_id", nargs="?", help="Omitir para consultar todos los instalados")
    updates.set_defaults(plugin_handler=_updates)
    source = actions.add_parser("source", help="Asocia un plugin instalado con su repositorio")
    source.add_argument("plugin_id", help=t("LANCTL.UI.HELP.STABLE_PLUGIN_IDENTIFIER"))
    source.add_argument("url", help="URL HTTPS de GitHub o autor/repositorio")
    source.set_defaults(plugin_handler=_source)
    actions.add_parser("metadata", help="Sincroniza y muestra plugins.json").set_defaults(
        plugin_handler=_metadata
    )
    info = actions.add_parser("info", help=t("LANCTL.UI.HELP.SHOW_MANIFEST_PERMISSIONS_AND_STATE"))
    info.add_argument("plugin_id", help=t("LANCTL.UI.HELP.STABLE_PLUGIN_IDENTIFIER"))
    info.set_defaults(plugin_handler=_info)
    install = actions.add_parser(
        "install", help=t("LANCTL.UI.HELP.VERIFY_AND_INSTALL_A_DISABLED_LCP_PACKAGE")
    )
    install.add_argument("file", help="Archivo .lcp o URL HTTPS de un repositorio GitHub")
    install.add_argument(
        "--ref", help="Rama, tag o commit de GitHub; por defecto la rama principal"
    )
    install.set_defaults(plugin_handler=_install)
    enable = actions.add_parser(
        "enable", help=t("LANCTL.UI.HELP.GRANT_PERMISSIONS_AND_ENABLE_A_PLUGIN")
    )
    enable.add_argument("plugin_id", help=t("LANCTL.UI.HELP.INSTALLED_PLUGIN_IDENTIFIER"))
    enable.add_argument(
        "--grant",
        nargs="*",
        default=None,
        metavar="PERMISO",
        help=t("LANCTL.UI.HELP.SPECIFIC_PERMISSIONS_TO_GRANT"),
    )
    enable.add_argument(
        "--grant-all", action="store_true", help=t("LANCTL.UI.HELP.GRANT_ALL_REQUESTED_PERMISSIONS")
    )
    enable.add_argument(
        "--trust",
        action="store_true",
        help=t("LANCTL.UI.HELP.AUTHORIZE_TRUSTED_CODE_WITHIN_THE_PROCESS"),
    )
    enable.set_defaults(plugin_handler=_enable)
    for name, handler, help_text in (
        ("disable", _disable, "Desactiva el complemento."),
        ("reload", _reload, "Recarga un complemento activo."),
        ("uninstall", _uninstall, "Desinstala el complemento."),
    ):
        item = actions.add_parser(name, help=help_text)
        item.add_argument("plugin_id", help=t("LANCTL.UI.HELP.INSTALLED_PLUGIN_IDENTIFIER"))
        item.set_defaults(plugin_handler=handler)
    verify = actions.add_parser("verify", help=t("LANCTL.UI.HELP.VERIFY_A_LCP_OR_INSTALLED_PLUGIN"))
    verify.add_argument(
        "target", help=t("LANCTL.UI.HELP.INSTALLED_IDENTIFIER_OR_PATH_TO_A_LCP_FILE")
    )
    verify.set_defaults(plugin_handler=_verify)
    permissions = actions.add_parser(
        "permissions", help=t("LANCTL.UI.HELP.SHOW_REQUESTED_AND_GRANTED_PERMISSIONS")
    )
    permissions.add_argument("plugin_id", help=t("LANCTL.UI.HELP.INSTALLED_PLUGIN_IDENTIFIER"))
    permissions.set_defaults(plugin_handler=_permissions)
    revoke = actions.add_parser(
        "revoke", help=t("LANCTL.UI.HELP.REVOKE_A_PLUGIN_S_PERMISSIONS_AND_TRUST")
    )
    revoke.add_argument("plugin_id", help=t("LANCTL.UI.HELP.INSTALLED_PLUGIN_IDENTIFIER"))
    revoke.add_argument(
        "permissions",
        nargs="*",
        metavar="PERMISO",
        help=t("LANCTL.UI.HELP.LEAVE_EMPTY_TO_REVOKE_ALL_PERMISSIONS"),
    )
    revoke.set_defaults(plugin_handler=_revoke)
    publisher = actions.add_parser(
        "publisher", help=t("LANCTL.UI.HELP.MANAGE_ED25519_FINGERPRINTS_OF_TRUSTED_LCP_PUBLISHERS")
    )
    publisher_actions = publisher.add_subparsers(
        dest="publisher_action", metavar="ACCIÓN", required=True
    )
    publisher_actions.add_parser(
        "list", help=t("LANCTL.UI.HELP.LIST_TRUSTED_PUBLISHERS")
    ).set_defaults(plugin_handler=_publisher_list)
    trust_publisher = publisher_actions.add_parser(
        "trust", help=t("LANCTL.UI.HELP.TRUST_THE_SIGNATURE_CONTAINED_IN_AN_LCP_PACKAGE")
    )
    trust_publisher.add_argument("file", help=t("LANCTL.UI.HELP.SIGNED_AND_VERIFIED_LCP_PACKAGE"))
    trust_publisher.add_argument(
        "--name", default="", help=t("LANCTL.UI.HELP.DESCRIPTIVE_PUBLISHER_NAME")
    )
    trust_publisher.set_defaults(plugin_handler=_publisher_trust)
    revoke_publisher = publisher_actions.add_parser(
        "revoke", help=t("LANCTL.UI.HELP.REVOKE_A_PUBLISHER_FINGERPRINT")
    )
    revoke_publisher.add_argument(
        "fingerprint", help=t("LANCTL.UI.HELP.FULL_ED25519_SHA_256_FINGERPRINT")
    )
    revoke_publisher.set_defaults(plugin_handler=_publisher_revoke)
    extensions = actions.add_parser(
        "extensions", help=t("LANCTL.UI.HELP.LIST_EXTENSIONS_FOR_CLI_AND_TUI")
    )
    extensions.add_argument("--type", help=t("LANCTL.UI.HELP.FILTER_BY_UNIFIED_EXTENSION_TYPE"))
    extensions.set_defaults(plugin_handler=_extensions)
    pack = actions.add_parser("pack", help=t("LANCTL.UI.HELP.BUILD_A_LCP_PACKAGE_FROM_A_DIRECTORY"))
    pack.add_argument("directory", help=t("LANCTL.UI.HELP.SOURCE_DIRECTORY_CONTAINING_PLUGIN_INFO"))
    pack.add_argument("output", help=t("LANCTL.UI.HELP.OUTPUT_LCP_FILE"))
    pack.add_argument(
        "--force",
        action="store_true",
        help=t("LANCTL.UI.HELP.OVERWRITE_THE_EXISTING_OUTPUT_PACKAGE"),
    )
    pack.add_argument(
        "--signing-key", help=t("LANCTL.UI.HELP.ED25519_PEM_PRIVATE_KEY_FOR_SIGNING_THE_LCP")
    )
    pack.set_defaults(plugin_handler=_pack)
    command.set_defaults(handler=lambda args: args.plugin_handler(args))


def _list(args) -> int:
    manager = get_plugin_manager()
    manager.refresh_authorizations()
    values = manager.list()
    print(
        f"{Style.BRIGHT}{Fore.CYAN}{'ID':<30} {'VERSION':<14} {'STATE':<14} TYPES{Style.RESET_ALL}"
    )
    print("-" * 90)
    for plugin in values:
        print(
            f"{plugin.manifest.plugin_id:<30} {plugin.manifest.version:<14} {plugin.state.value:<14} {','.join(plugin.manifest.capabilities)}"
        )
    if not values:
        print(t("LANCTL.UI.PROMPT.NO_PLUGINS_INSTALLED"))
    return 0


def _catalog(args) -> int:
    document = json.loads(bundled_path("bundled/plugin-catalog.json").read_text(encoding="utf-8"))
    print(json.dumps(document, ensure_ascii=False, indent=2))
    return 0


def _official(args) -> int:
    from lanctl.core.plugins.github import official_catalog

    print(json.dumps(official_catalog(), ensure_ascii=False, indent=2))
    return 0


def _search(args) -> int:
    from lanctl.core.plugins.github import search

    print(
        json.dumps(
            search(" ".join(args.query), page=args.page, limit=args.limit),
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def _import_github(args) -> int:
    from lanctl.core.plugins.github import download_release

    with download_release(args.repository, tag=args.tag, asset=args.asset) as path:
        return _install(argparse.Namespace(file=path, source_url=args.repository))


def _sources(manager):
    from lanctl.core.plugins.sources import PluginSources

    return PluginSources(manager.registry_path.with_name("plugins.json"))


def _source(args) -> int:
    manager = get_plugin_manager()
    plugin = manager.get(args.plugin_id)
    _sources(manager).record(plugin, source_url=args.url)
    return 0


def _metadata(args) -> int:
    manager = get_plugin_manager()
    entries = _sources(manager).sync(manager.list())
    print(json.dumps({"schemaVersion": 1, "plugins": entries}, ensure_ascii=False, indent=2))
    return 0


def _updates(args) -> int:
    from lanctl.core.plugins.github import check_update

    manager = get_plugin_manager()
    sources = _sources(manager).sync(manager.list())
    plugins = [manager.get(args.plugin_id)] if args.plugin_id else manager.list()
    results = []
    failed = False
    for plugin in plugins:
        plugin_id = plugin.manifest.plugin_id
        entry = sources.get(plugin_id)
        result = {"id": plugin_id, "installed": plugin.manifest.version, "status": "no_source"}
        if entry and entry.get("url"):
            try:
                options = {}
                if entry.get("sourceCommit"):
                    options = {
                        "source_commit": entry["sourceCommit"],
                        "source_ref": entry.get("sourceRef"),
                    }
                result.update(check_update(entry["url"], plugin.manifest.version, **options))
            except (OSError, ValueError) as exc:
                result.update(status="error", error=str(exc))
                failed = True
            _sources(manager).record_check(plugin_id, entry["url"], result)
        results.append(result)
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 1 if failed else 0


def _info(args) -> int:
    manager = get_plugin_manager()
    runtime = manager.runtime_status(args.plugin_id)
    plugin = manager.get(args.plugin_id)
    sources = _sources(manager)
    sources.record(plugin)
    data = asdict(plugin.manifest)
    data.update(
        {
            "state": plugin.state.value,
            "granted": sorted(plugin.granted),
            "trusted": plugin.trusted,
            "error": plugin.error,
            "signature": plugin.signature,
            "path": str(plugin.path),
            "source": sources.load().get(plugin.manifest.plugin_id),
            "runtimeStatus": runtime,
        }
    )
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


def _install(args) -> int:
    if "://" in str(args.file):
        from lanctl.core.plugins.repository_source import download_source

        with download_source(args.file, ref=getattr(args, "ref", None)) as (path, commit):
            return _install(
                argparse.Namespace(
                    file=path,
                    source_url=args.file,
                    source_commit=commit,
                    source_ref=getattr(args, "ref", None) or "HEAD",
                )
            )
    if getattr(args, "ref", None):
        raise ValueError("--ref requiere una URL de repositorio GitHub")
    inspected = verify_package(args.file)
    requested = inspected["manifest"].permissions
    print(t("LANCTL.UI.PROMPT.REQUESTED_PERMISSIONS_BEFORE_INSTALLATION"))
    print(" " + (", ".join(requested) if requested else t("LANCTL.UI.VALUE.NONE")))
    print(t("LANCTL.UI.DETAIL.SIGNATURE_VALUE", value0=f"{inspected['signature']}"))
    if getattr(args, "source_url", None):
        options = {"source_url": args.source_url}
        if getattr(args, "source_commit", None):
            options.update(source_commit=args.source_commit, source_ref=args.source_ref)
        plugin = get_plugin_manager().install(args.file, **options)
    else:
        plugin = get_plugin_manager().install(args.file)
    ok(
        t("LANCTL.UI.STATUS.PLUGIN_INSTALLED"),
        t(
            "LANCTL.UI.SUMMARY.VALUE_VALUE_DISABLED",
            value0=f"{plugin.manifest.plugin_id}",
            value1=f"{plugin.manifest.version}",
        ),
    )
    if plugin.manifest.runtime == "trusted":
        print(t("LANCTL.PLUGIN.TRUSTED.REQUIREMENTS"))
    else:
        print(t("LANCTL.UI.PROMPT.ENABLE_IT_WITH_LANCTL_PLUGIN_ENABLE_ID_GRANT_ALL"))
    return 0


def _enable(args) -> int:
    manager = get_plugin_manager()
    plugin = manager.get(args.plugin_id)
    grants = (
        set(plugin.manifest.permissions)
        if args.grant_all
        else (set(args.grant) if args.grant is not None else set(plugin.granted))
    )
    manager.enable(args.plugin_id, grant=grants, trusted=args.trust)
    ok(t("LANCTL.UI.STATUS.PLUGIN_ACTIVE"), args.plugin_id)
    return 0


def _disable(args) -> int:
    manager = get_plugin_manager()
    manager.disable(args.plugin_id)
    ok(t("LANCTL.UI.STATUS.PLUGIN_DISABLED"), args.plugin_id)
    _runtime_warnings(manager)
    return 0


def _reload(args) -> int:
    manager = get_plugin_manager()
    manager.reload(args.plugin_id)
    ok(t("LANCTL.UI.STATUS.PLUGIN_RELOADED"), args.plugin_id)
    _runtime_warnings(manager)
    return 0


def _uninstall(args) -> int:
    manager = get_plugin_manager()
    manager.uninstall(args.plugin_id)
    ok(t("LANCTL.UI.STATUS.PLUGIN_REMOVED"), args.plugin_id)
    return 0


def _verify(args) -> int:
    result = get_plugin_manager().verify(args.target)
    manifest = result["manifest"]
    ok(t("LANCTL.UI.STATUS.LCP_VALID"), f"{manifest.plugin_id} {manifest.version}")
    if result.get("checksum"):
        print(f" SHA-256 : {result['checksum']}")
    if result.get("signature"):
        print(t("LANCTL.UI.DETAIL.SIGNATURE_VALUE_B2E0957F", value0=f"{result['signature']}"))
    return 0


def _permissions(args) -> int:
    manager = get_plugin_manager()
    manager.refresh_authorizations()
    plugin = manager.get(args.plugin_id)
    granted = set(plugin.granted)
    for permission in plugin.manifest.permissions:
        print(f" {'O' if permission in granted else 'X'}  {permission}")
    return 0


def _revoke(args) -> int:
    permissions = set(args.permissions) if args.permissions else None
    manager = get_plugin_manager()
    manager.revoke(args.plugin_id, permissions)
    ok(t("LANCTL.UI.STATUS.PERMISSIONS_REVOKED"), args.plugin_id)
    _runtime_warnings(manager)
    return 0


def _publisher_list(args) -> int:
    print(json.dumps(get_plugin_manager().publishers.list(), ensure_ascii=False, indent=2))
    return 0


def _publisher_trust(args) -> int:
    entry = get_plugin_manager().publishers.trust_package(args.file, args.name)
    ok(t("LANCTL.UI.STATUS.TRUSTED_PUBLISHER"), entry["name"])
    print(t("LANCTL.UI.DETAIL.FINGERPRINT_VALUE", value0=f"{entry['fingerprint']}"))
    return 0


def _publisher_revoke(args) -> int:
    manager = get_plugin_manager()
    if not manager.publishers.revoke(args.fingerprint):
        raise ValueError("huella de editor no encontrada")
    ok(t("LANCTL.UI.STATUS.PUBLISHER_REVOKED"), args.fingerprint)
    _runtime_warnings(manager)
    return 0


def _runtime_warnings(manager) -> None:
    for plugin in manager.list():
        identifier = plugin.manifest.plugin_id
        state = manager.runtime_status(identifier)
        if state["restartRequired"]:
            print(t("LANCTL.PLUGIN.RUNTIME.RESTART_REQUIRED", plugin=identifier))
        if state["cleanupPending"] or state["cleanupError"]:
            print(t("LANCTL.PLUGIN.RUNTIME.CLEANUP_UNCONFIRMED", plugin=identifier))
    print(t("LANCTL.PLUGIN.RUNTIME.OWNER_LIMIT"))


def _extensions(args) -> int:
    values = get_plugin_manager().extensions.list(args.type)
    print(f"{'TYPE':<20} {'ID':<36} OWNER")
    print("-" * 90)
    for item in values:
        print(f"{item.extension_type:<20} {item.extension_id:<36} {item.owner}")
    return 0


def _pack(args) -> int:
    result = build_package(
        args.directory, args.output, overwrite=args.force, signing_key=args.signing_key
    )
    ok(t("LANCTL.UI.STATUS.LCP_CREATED"), result["path"])
    print(f" SHA-256 : {result['checksum']}")
    print(t("LANCTL.UI.DETAIL.SIGNATURE_VALUE_B2E0957F", value0=f"{result['signature']}"))
    return 0
