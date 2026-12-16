"""Presentation definitions for settings sections."""


def settings_appearance_definitions(get_binding):
    return (
        (
            "GENERAL",
            "listColumns",
            get_binding("t")("LANCTL.UI.SCREEN.LIST_COLUMNS"),
            "--list-fields",
            "separadas por comas",
            get_binding("t")(
                "LANCTL.UI.SCREEN.DEFINE_THE_COLUMNS_SHOWN_IN_THE_REGULAR_LIST_AND_TUI_INVENTORY_RESPECTING_THEIR_ORDER"
            ),
        ),
        (
            "GENERAL",
            "startupInterface",
            get_binding("t")("LANCTL.UI.SCREEN.LANCTL_STARTUP_INTERFACE"),
            "--startup-interface",
            "cli | tui",
            get_binding("t")(
                "LANCTL.UI.SCREEN.PREFERRED_INTERFACE_WHEN_STARTING_LANCTL_WITHOUT_ARGUMENTS"
            ),
        ),
        (
            "APARIENCIA",
            "tuiTheme",
            get_binding("t")("LANCTL.TUI.THEME.LABEL"),
            "settings --set tui.theme",
            "cyan | green | magenta",
            get_binding("t")("LANCTL.TUI.THEME.DESCRIPTION"),
        ),
        (
            "APARIENCIA",
            "tuiPanelLayout",
            get_binding("t")("LANCTL.UI.SCREEN.CLI_POSITION"),
            "--tui-layout",
            "cli.top | cli.bottom",
            get_binding("t")(
                "LANCTL.UI.SCREEN.PLACE_THE_CLI_PROMPT_AND_OUTPUT_ABOVE_OR_BELOW_THE_LISTELEMENT_WINDOW"
            ),
        ),
        (
            "APARIENCIA",
            "tuiCliHeightPercent",
            get_binding("t")("LANCTL.UI.SCREEN.CLI_PROPORTION"),
            "--tui-cli-percent",
            "15-75 %",
            get_binding("t")(
                "LANCTL.UI.SCREEN.VERTICAL_PERCENTAGE_RESERVED_FOR_CLI_LISTELEMENT_ALWAYS_RETAINS_AT_LEAST_25_OF_ROWS"
            ),
        ),
        *tuple(
            (
                "COLUMNAS",
                f"tuiColumn.{name}",
                name,
                "--tui-column",
                "caracteres" if name in {"IP", "MAC"} else "peso %",
                (
                    get_binding("t")(
                        "LANCTL.UI.MESSAGE.FIXED_WIDTH_OF_VALUE_THIS_COLUMN_RETAINS_ALL_ITS_CHARACTERS",
                        value0=f"{name}",
                    )
                    if name in {"IP", "MAC"}
                    else get_binding("t")(
                        "LANCTL.UI.MESSAGE.RELATIVE_WEIGHT_OF_VALUE_LANCTL_APPLIES_ITS_MINIMUM_AND_MAXIMUM_BOUNDS_AUTOMATICALLY",
                        value0=f"{name}",
                    )
                ),
            )
            for name in get_binding("DEFAULT_COLUMN_SPECS")
        ),
    )


def settings_network_scan_definitions(get_t):
    return (
        (
            "RED",
            "range",
            get_t()("LANCTL.UI.TEXT.NETWORK_RANGE"),
            "-range",
            get_t()("LANCTL.UI.SCREEN.CIDR_OR_EMPTY"),
            get_t()(
                "LANCTL.UI.SCREEN.IPV4_NETWORK_LANCTL_WILL_ANALYZE_BY_DEFAULT_LEAVE_EMPTY_TO_DETECT_THE_NETWORK_FROM_THE_LOCAL_IN"
            ),
        ),
        (
            "RED",
            "dhcpRange",
            get_t()("LANCTL.UI.TEXT.DHCP_RANGE"),
            "--dhcp-range",
            "INICIO-FIN u off",
            get_t()(
                "LANCTL.UI.SCREEN.ADDRESS_BOUNDS_DYNAMICALLY_ASSIGNED_BY_THE_DHCP_SERVER_USED_TO_VISUALLY_SEPARATE_THE_INVENTORY"
            ),
        ),
        (
            "RED",
            "discovery",
            "Descubrimiento",
            "--discovery",
            "icmp | arp | hybrid",
            get_t()(
                "LANCTL.UI.SCREEN.BASE_DISCOVERY_METHOD_ICMP_CHECKS_RESPONSES_ARP_QUERIES_NEIGHBORS_AND_HYBRID_COMBINES_BOTH"
            ),
        ),
        (
            "ESCANEO",
            "scanProfile",
            get_t()("LANCTL.UI.TEXT.SCAN_PROFILE"),
            "--scan-profile",
            "fast | normal | accurate",
            get_t()(
                "LANCTL.UI.SCREEN.BALANCE_SPEED_AND_DEPTH_ACCURATE_PERFORMS_MORE_CHECKS_AND_MAY_TAKE_CONSIDERABLY_LONGER"
            ),
        ),
        (
            "ESCANEO",
            "scanOrder",
            get_t()("LANCTL.UI.TEXT.SCAN_ORDER"),
            "--scan-order",
            "ascending | descending | random",
            get_t()("LANCTL.UI.SCREEN.ORDER_IN_WHICH_RANGE_ADDRESSES_ARE_PROBED_DURING_DISCOVERY"),
        ),
        (
            "ESCANEO",
            "workers",
            "Workers",
            "--workers",
            "entero positivo",
            get_t()(
                "LANCTL.UI.SCREEN.MAXIMUM_CONCURRENT_OPERATIONS_HIGHER_VALUES_SPEED_UP_SCANNING_BUT_CONSUME_MORE_RESOURCES"
            ),
        ),
        (
            "ESCANEO",
            "timeout",
            "Timeout",
            "--timeout",
            "segundos",
            get_t()(
                "LANCTL.UI.SCREEN.MAXIMUM_TIMEOUT_PER_NETWORK_OPERATION_BEFORE_CONSIDERING_IT_UNANSWERED"
            ),
        ),
        (
            "ESCANEO",
            "maxHosts",
            get_t()("LANCTL.UI.SCREEN.MAXIMUM_HOSTS"),
            "--max-hosts",
            "entero positivo",
            get_t()(
                "LANCTL.UI.SCREEN.SAFETY_LIMIT_TO_PREVENT_ACCIDENTAL_SCANS_OF_EXCESSIVELY_LARGE_NETWORKS"
            ),
        ),
        (
            "ESCANEO",
            "progress",
            get_t()("LANCTL.UI.SCREEN.SHOW_PROGRESS"),
            "--progress",
            "on | off",
            get_t()("LANCTL.UI.SCREEN.SHOW_OR_HIDE_THE_PROGRESS_BAR_DURING_INTERACTIVE_SCANS"),
        ),
        (
            "ESCANEO",
            "serviceIdentification",
            get_t()("LANCTL.UI.TEXT.IDENTIFY_SERVICES"),
            "--service-identification",
            "on | off",
            get_t()(
                "LANCTL.UI.SCREEN.TRY_TO_RECOGNIZE_SERVICES_AND_PROTOCOLS_EXPOSED_BY_DISCOVERED_DEVICES"
            ),
        ),
        (
            "ESCANEO",
            "disconnectedRetention",
            get_t()("LANCTL.UI.SCREEN.DISCONNECTED_RETENTION"),
            "--disconnected-retention",
            "permanent | session | forget",
            get_t()(
                "LANCTL.UI.SCREEN.DECIDE_WHETHER_ABSENT_ELEMENTS_ARE_ALWAYS_RETAINED_RETAINED_ONLY_DURING_THE_SESSION_OR_FORGOTTE"
            ),
        ),
        (
            "ESCANEO",
            "disconnectedRetentionTarget",
            get_t()("LANCTL.UI.SCREEN.RETENTION_TARGET"),
            "--disconnected-target",
            "unconfirmed | all",
            get_t()(
                "LANCTL.UI.SCREEN.LIMIT_THE_RULE_TO_UNRECOGNIZED_CNF_X_ELEMENTS_OR_APPLY_IT_TO_ANY_DISCONNECTED_ELEMENT"
            ),
        ),
        (
            "ESCANEO",
            "disconnectedRetentionScope",
            get_t()("LANCTL.UI.SCREEN.RETENTION_RANGE"),
            "--disconnected-scope",
            "all | dhcp",
            get_t()(
                "LANCTL.UI.SCREEN.APPLY_THE_RULE_TO_THE_ENTIRE_NETWORK_OR_ONLY_ADDRESSES_WITHIN_THE_CONFIGURED_DHCP_RANGE"
            ),
        ),
    )


def settings_management_definitions(get_t):
    return (
        (
            "PROYECTOS",
            "projectsDirectory",
            get_t()("LANCTL.UI.TEXT.PROJECT_DIRECTORY"),
            "--projects-directory",
            "ruta | auto",
            get_t()(
                "LANCTL.UI.SCREEN.DEFAULT_FOLDER_FOR_VLF_PROJECTS_AUTO_USES_THE_CURRENT_USER_S_DOCUMENTS_LANCTL"
            ),
        ),
        (
            "PROYECTOS",
            "projectSaveMode",
            get_t()("LANCTL.UI.TEXT.SAVE_MODE"),
            "--save-mode",
            "SaveMode | list",
            get_t()(
                "LANCTL.UI.SCREEN.POLICY_DECIDING_WHEN_THE_ACTIVE_WORKSPACE_SYNCHRONIZES_WITH_ITS_VLF_PROJECT_FILE"
            ),
        ),
        (
            "PROYECTOS",
            "projectSaveIntervalMinutes",
            get_t()("LANCTL.UI.SCREEN.SAVE_INTERVAL"),
            "--save-interval",
            "minutos",
            get_t()("LANCTL.UI.SCREEN.MINUTES_BETWEEN_SAVES_WHEN_SAVEMODE_IS_AUTOMATIC_TIMETOSAVE"),
        ),
        (
            "AVANZADO",
            "cliPromptSaveOnCommandExit",
            get_t()("LANCTL.UI.SCREEN.ASK_TO_SAVE_PER_COMMAND"),
            "--cli-exit-save-prompt",
            "on | off",
            get_t()(
                "LANCTL.UI.SCREEN.ASK_WHETHER_TO_SAVE_AFTER_EACH_CMD_COMMAND_DISABLING_AVOIDS_BLOCKING_SCRIPTS_AND_SEQUENTIAL_COM"
            ),
        ),
        (
            "AVANZADO",
            "cliCommandChaining",
            get_t()("LANCTL.UI.SCREEN.CHAIN_CLI_COMMANDS"),
            "--cli-command-chaining",
            "on | off",
            get_t()(
                "LANCTL.UI.SCREEN.ALLOW_MULTIPLE_COMMANDS_ON_ONE_INTERACTIVE_CLI_LINE_SEPARATED_BY_SEMICOLONS"
            ),
        ),
        (
            "ALMACENAMIENTO",
            "database",
            get_t()("LANCTL.UI.SCREEN.ELEMENT_DATABASE"),
            "--database",
            "ruta",
            "Archivo JSON que conserva el inventario de dispositivos, identidades, estados y datos descubiertos.",
        ),
        (
            "ALMACENAMIENTO",
            "physicalDatabase",
            get_t()("LANCTL.UI.SCREEN.LANWIRE_PHYSICAL_DATABASE"),
            "--physical-database",
            "ruta SQLite",
            get_t()(
                "LANCTL.UI.SCREEN.PHYSICAL_PHYSICAL_IDF_DB_DATABASE_MANAGED_BY_LANWIRE_NEVER_MIXED_WITH_OR_OPENED_AS_A_JSON_INVEN"
            ),
        ),
        (
            "ALMACENAMIENTO",
            "groups",
            get_t()("LANCTL.UI.SCREEN.GROUP_DATABASE"),
            "--groups",
            "ruta",
            get_t()(
                "LANCTL.UI.SCREEN.FILE_CONTAINING_GROUPS_AND_THEIR_RELATIONSHIPS_WITH_INVENTORY_ELEMENTS"
            ),
        ),
        (
            "LOGS",
            "log",
            get_t()("LANCTL.UI.SCREEN.LOG_DIRECTORY"),
            "--log",
            "ruta",
            get_t()(
                "LANCTL.UI.SCREEN.DIRECTORY_WHERE_LANCTL_RECORDS_COMMANDS_SCANS_CHANGES_PLUGINS_RESULTS_AND_ERRORS"
            ),
        ),
        (
            "LOGS",
            "logCleanupEnabled",
            get_t()("LANCTL.UI.SCREEN.LOG_CLEANUP"),
            "--log-cleanup",
            "on | off",
            get_t()(
                "LANCTL.UI.SCREEN.ENABLE_AUTOMATIC_DELETION_OF_LOGS_OLDER_THAN_THE_CONFIGURED_RETENTION_PERIOD"
            ),
        ),
        (
            "LOGS",
            "logRetentionDays",
            get_t()("LANCTL.UI.SCREEN.LOG_RETENTION"),
            "--log-retention-days",
            get_t()("LANCTL.UI.SCREEN.DAYS"),
            get_t()(
                "LANCTL.UI.SCREEN.NUMBER_OF_DAYS_LOG_FILES_ARE_RETAINED_BEFORE_THEY_MAY_BE_DELETED"
            ),
        ),
        (
            "LOGS",
            "errorLogLevel",
            get_t()("LANCTL.UI.SCREEN.MINIMUM_ERROR_LEVEL"),
            "--error-log-level",
            "entero 1-59",
            get_t()(
                "LANCTL.UI.SCREEN.RECORD_EVENTS_AT_THIS_LEVEL_OR_ABOVE_USE_VALUES_BELOW_20_FOR_DETAILED_DIAGNOSTICS"
            ),
        ),
    )


def settings_remote_definitions(get_t):
    return (
        (
            "REMOTE ACCESS",
            "remoteAccessEnabled",
            "Acceso SSH remoto",
            "--remote-access",
            "on | off",
            get_t()(
                "LANCTL.UI.SCREEN.ENABLE_LANCTL_S_RESTRICTED_SSH_BACKEND_DOES_NOT_GRANT_AN_OPERATING_SYSTEM_SHELL"
            ),
        ),
        (
            "REMOTE ACCESS",
            "remoteAccessBind",
            "IP de enlace",
            "--remote-bind",
            "IPv4 local",
            get_t()("LANCTL.UI.SCREEN.LAN_INTERFACE_ADDRESS_WHERE_THE_REMOTE_SSH_SERVER_LISTENS"),
        ),
        (
            "REMOTE ACCESS",
            "remoteAccessCidr",
            get_t()("LANCTL.UI.SCREEN.ALLOWED_NETWORK"),
            "--remote-cidr",
            "CIDR",
            "Única red de origen autorizada para establecer conexiones con el backend.",
        ),
        (
            "REMOTE ACCESS",
            "remoteAccessPort",
            "Puerto SSH",
            "--remote-port",
            "1-65535",
            get_t()(
                "LANCTL.UI.SCREEN.RESTRICTED_SSH_SERVER_TCP_PORT_RECOMMENDED_VALUE_IS_2222_TO_AVOID_CONFLICTING_WITH_OPENSSH"
            ),
        ),
        (
            "REMOTE ACCESS",
            "remoteAccessPasswordAuthentication",
            get_t()("LANCTL.UI.SCREEN.PASSWORD_AUTHENTICATION"),
            "--remote-password-auth",
            "on | off",
            get_t()(
                "LANCTL.UI.SCREEN.ALLOW_PASSWORDS_IN_ADDITION_TO_PUBLIC_KEYS_KEEPING_THIS_DISABLED_IS_RECOMMENDED_FOR_SECURITY"
            ),
        ),
        (
            "REMOTE ACCESS",
            "remoteAccessBackend",
            get_t()("LANCTL.UI.SCREEN.PERSISTENT_BACKEND"),
            "--remote-backend",
            "service | user",
            get_t()(
                "LANCTL.UI.SCREEN.SERVICE_STAYS_ACTIVE_WITHOUT_OPENING_LANCTL_USER_ALLOWS_VISIBLE_WINDOWS_IN_THE_ADMINISTRATOR_S_"
            ),
        ),
        (
            "REMOTE ACCESS",
            "remoteAccessForcedView",
            get_t()("LANCTL.UI.SCREEN.DEFAULT_FORCED_VIEW"),
            "--remote-forced-view",
            get_t()("LANCTL.UI.SCREEN.OFF_TUI_MENU"),
            get_t()(
                "LANCTL.UI.SCREEN.VIEW_THE_REMOTE_ADMINISTRATOR_MAY_REQUEST_THROUGH_ROOT_FORCED_VIEW"
            ),
        ),
        (
            "REMOTE ACCESS",
            "remoteAccessUsers",
            get_t()("LANCTL.UI.SCREEN.REMOTE_USERS"),
            "",
            get_t()("LANCTL.UI.SCREEN.ENTER_MANAGE"),
            get_t()(
                "LANCTL.UI.SCREEN.OPEN_THE_SECURE_SSH_USER_LIST_CREATE_ACCOUNTS_CHANGE_PASSWORDS_ACCESS_LEVELS_ENABLE_OR_DELETE_U"
            ),
        ),
    )


def settings_keyboard_definitions(get_t):
    return (
        *(
            (
                "TECLADO",
                f"tuiKey.{action}",
                label,
                "--tui-key",
                "tecla disponible",
                description,
            )
            for action, label, description in (
                (
                    "help",
                    get_t()("LANCTL.UI.TEXT.HELP"),
                    get_t()("LANCTL.UI.SCREEN.SHORTCUT_OPENING_THE_HIERARCHICAL_TUI_HELP"),
                ),
                (
                    "info",
                    get_t()("LANCTL.COMMON.ACTION.INFO"),
                    get_t()("LANCTL.UI.SCREEN.SHORTCUT_OPENING_SELECTED_ELEMENT_INFORMATION"),
                ),
                ("ping", "Ping", get_t()("LANCTL.UI.SCREEN.SHORTCUT_PINGING_THE_SELECTED_ELEMENT")),
                (
                    "refresh",
                    get_t()("LANCTL.UI.TEXT.REFRESH"),
                    get_t()("LANCTL.UI.SCREEN.SHORTCUT_REDISCOVERING_NETWORK_ELEMENTS"),
                ),
                (
                    "plugins",
                    "Plugins",
                    get_t()("LANCTL.UI.SCREEN.SHORTCUT_OPENING_THE_PLUGIN_MANAGER"),
                ),
                (
                    "projects",
                    get_t()("LANCTL.UI.TEXT.PROJECTS"),
                    get_t()("LANCTL.UI.SCREEN.SHORTCUT_OPENING_THE_PROJECT_MANAGER"),
                ),
                (
                    "settings",
                    get_t()("LANCTL.UI.TEXT.SETTINGS_74A883A0"),
                    get_t()("LANCTL.UI.SCREEN.SHORTCUT_OPENING_THIS_SETTINGS_WINDOW"),
                ),
                (
                    "history",
                    get_t()("LANCTL.UI.TEXT.HISTORY"),
                    get_t()("LANCTL.UI.SCREEN.SHORTCUT_OPENING_COMMAND_HISTORY"),
                ),
                (
                    "search",
                    get_t()("LANCTL.INVENTORY.MANUAL.SEARCH"),
                    get_t()("LANCTL.UI.SCREEN.PREPARE_ELEMENT_SEARCH_OR_FILTERING"),
                ),
                (
                    "reload",
                    get_t()("LANCTL.COMMON.ACTION.RELOAD"),
                    get_t()(
                        "LANCTL.UI.SCREEN.RELOAD_THE_SAVED_INVENTORY_WITHOUT_SCANNING_THE_NETWORK"
                    ),
                ),
                (
                    "edit",
                    get_t()("LANCTL.UI.TEXT.EDIT_ELEMENT"),
                    get_t()("LANCTL.UI.SCREEN.PREPARE_EDITING_THE_SELECTED_ELEMENT"),
                ),
                (
                    "groups",
                    get_t()("LANCTL.UI.TEXT.MANAGE_GROUPS"),
                    get_t()("LANCTL.UI.SCREEN.PREPARE_INVENTORY_GROUP_MANAGEMENT"),
                ),
                (
                    "ports",
                    get_t()("LANCTL.UI.TEXT.PORTS"),
                    get_t()("LANCTL.UI.SCREEN.OPEN_SELECTED_ELEMENT_PORTS_DIRECTLY"),
                ),
                (
                    "open",
                    get_t()("LANCTL.UI.TEXT.OPEN_ACCESS"),
                    get_t()("LANCTL.UI.SCREEN.PREPARE_SSH_HTTP_OR_ANOTHER_PROTOCOL_CONNECTION"),
                ),
                (
                    "save",
                    get_t()("LANCTL.UI.TEXT.SAVE_PROJECT"),
                    get_t()("LANCTL.UI.SCREEN.MANUALLY_SAVE_THE_ACTIVE_PROJECT"),
                ),
                (
                    "differences",
                    get_t()("LANCTL.UI.TEXT.PENDING_CHANGES"),
                    get_t()(
                        "LANCTL.UI.SCREEN.INDICATE_WHETHER_THE_ACTIVE_PROJECT_HAS_UNSAVED_CHANGES"
                    ),
                ),
                (
                    "copyLine",
                    get_t()("LANCTL.UI.TEXT.COPY_LINE"),
                    get_t()("LANCTL.UI.SCREEN.COPY_THE_ENTIRE_SELECTED_ROW_AS_TAB_SEPARATED_TEXT"),
                ),
                (
                    "copyJson",
                    get_t()("LANCTL.UI.TEXT.COPY_JSON"),
                    get_t()("LANCTL.UI.SCREEN.COPY_THE_MAIN_SELECTION_FIELDS_AS_JSON"),
                ),
                (
                    "console",
                    get_t()("LANCTL.UI.TEXT.CONSOLE"),
                    get_t()("LANCTL.UI.SCREEN.CLEAR_OUTPUT_AND_RETURN_FOCUS_TO_THE_TUI_PROMPT"),
                ),
                (
                    "quit",
                    get_t()("LANCTL.UI.TEXT.SAFE_CLOSE"),
                    get_t()("LANCTL.UI.SCREEN.BEGIN_SAFE_LANIP_CLOSE"),
                ),
                (
                    "deviceHistory",
                    get_t()("LANCTL.UI.TEXT.DEVICE_HISTORY"),
                    get_t()("LANCTL.UI.SCREEN.OPEN_EVENTS_FOR_THE_SELECTED_ELEMENT"),
                ),
                (
                    "scanSelected",
                    get_t()("LANCTL.UI.TEXT.SCAN_DEVICE"),
                    get_t()(
                        "LANCTL.UI.SCREEN.PREPARE_AN_INDIVIDUAL_ANALYSIS_OF_THE_SELECTED_ELEMENT"
                    ),
                ),
                (
                    "filterActive",
                    get_t()("LANCTL.UI.TEXT.FILTER_ACTIVE"),
                    get_t()("LANCTL.UI.SCREEN.SHOW_ONLY_ACTIVE_ELEMENTS_FROM_THE_LAST_SCAN"),
                ),
                (
                    "filterDisconnected",
                    get_t()("LANCTL.UI.TEXT.FILTER_DISCONNECTED"),
                    get_t()("LANCTL.UI.SCREEN.SHOW_UNDETECTED_ELEMENTS_FROM_THE_LAST_SCAN"),
                ),
                (
                    "filterAll",
                    get_t()("LANCTL.UI.TEXT.SHOW_ALL"),
                    get_t()("LANCTL.UI.SCREEN.CLEAR_THE_CURRENT_INVENTORY_FILTER"),
                ),
                (
                    "ssh",
                    "SSH",
                    get_t()("LANCTL.UI.SCREEN.PREPARE_AN_SSH_CONNECTION_TO_THE_SELECTED_ELEMENT"),
                ),
                (
                    "terminal",
                    get_t()("LANCTL.UI.TEXT.DEVICE_TERMINAL"),
                    get_t()(
                        "LANCTL.UI.SCREEN.PREPARE_THE_CONFIGURED_TERMINAL_FOR_THE_SELECTED_ELEMENT"
                    ),
                ),
                (
                    "credentials",
                    get_t()("LANCTL.UI.TEXT.CREDENTIALS"),
                    get_t()(
                        "LANCTL.UI.SCREEN.PREPARE_CREDENTIAL_MANAGEMENT_FOR_THE_SELECTED_ELEMENT"
                    ),
                ),
                (
                    "wakeOnLan",
                    "Wake-on-LAN",
                    get_t()(
                        "LANCTL.UI.SCREEN.PREPARE_A_WAKE_ON_LAN_ACTION_FOR_THE_SELECTED_ELEMENT"
                    ),
                ),
                (
                    "copyIp",
                    get_t()("LANCTL.UI.TEXT.COPY_IP"),
                    get_t()("LANCTL.UI.SCREEN.COPY_ONLY_THE_SELECTED_IP_ADDRESS"),
                ),
                (
                    "copyMac",
                    get_t()("LANCTL.UI.TEXT.COPY_MAC"),
                    get_t()("LANCTL.UI.SCREEN.COPY_ONLY_THE_SELECTED_MAC_ADDRESS"),
                ),
                (
                    "projectStatus",
                    get_t()("LANCTL.UI.TEXT.PROJECT_STATUS"),
                    get_t()("LANCTL.UI.SCREEN.SHOW_ACTIVE_PROJECT_STATE_AND_POLICY"),
                ),
            )
        ),
    )


def settings_footer_definitions(get_binding):
    return (
        *(
            (
                "TECLADO",
                f"tuiFooter.{action}",
                get_binding("t")("LANCTL.UI.DETAIL.SHOW_VALUE", value0=f"{label}"),
                "--tui-footer-button",
                "on | off",
                get_binding("t")(
                    "LANCTL.UI.SCREEN.SHOW_OR_HIDE_THIS_HELP_BUTTON_ON_THE_LAST_TUI_LINE_ITS_ACTION_REMAINS_AVAILABLE"
                ),
            )
            for action, label in (
                ("help", get_binding("t")("LANCTL.UI.TEXT.HELP")),
                ("info", get_binding("t")("LANCTL.COMMON.ACTION.INFO")),
                ("ping", "Ping"),
                ("refresh", get_binding("t")("LANCTL.UI.TEXT.REFRESH")),
                ("plugins", "Plugins"),
                ("projects", get_binding("t")("LANCTL.UI.TEXT.PROJECTS")),
                ("settings", get_binding("t")("LANCTL.UI.TEXT.SETTINGS_74A883A0")),
                ("history", get_binding("t")("LANCTL.UI.TEXT.HISTORY")),
                ("search", get_binding("t")("LANCTL.INVENTORY.MANUAL.SEARCH")),
                ("reload", get_binding("t")("LANCTL.COMMON.ACTION.RELOAD")),
                ("edit", get_binding("t")("LANCTL.UI.TEXT.EDIT")),
                ("groups", get_binding("t")("LANCTL.UI.TEXT.GROUPS")),
                ("ports", get_binding("t")("LANCTL.UI.TEXT.PORTS")),
                ("open", get_binding("t")("LANCTL.UI.TEXT.OPEN_ACCESS")),
                ("save", get_binding("t")("LANCTL.UI.TEXT.SAVE")),
                ("differences", get_binding("t")("LANCTL.UI.TEXT.CHANGES")),
                ("copyLine", get_binding("t")("LANCTL.UI.TEXT.COPY_LINE")),
                ("copyJson", get_binding("t")("LANCTL.UI.TEXT.COPY_JSON")),
                ("console", get_binding("t")("LANCTL.UI.TEXT.CONSOLE")),
                ("quit", get_binding("t")("LANCTL.UI.TEXT.SAFE_CLOSE")),
                ("deviceHistory", get_binding("t")("LANCTL.UI.SCREEN.ELEMENT_HISTORY")),
                ("scanSelected", get_binding("t")("LANCTL.UI.TEXT.SCAN_DEVICE")),
                ("filterActive", get_binding("t")("LANCTL.UI.SCREEN.ACTIVE_ONLY")),
                ("filterDisconnected", "Desconectados"),
                ("filterAll", get_binding("t")("LANCTL.UI.TEXT.SHOW_ALL")),
                ("ssh", "SSH"),
                ("terminal", "Terminal"),
                ("credentials", get_binding("t")("LANCTL.UI.TEXT.CREDENTIALS")),
                ("wakeOnLan", "Wake-on-LAN"),
                ("copyIp", get_binding("t")("LANCTL.UI.TEXT.COPY_IP")),
                ("copyMac", get_binding("t")("LANCTL.UI.TEXT.COPY_MAC")),
                ("projectStatus", get_binding("t")("LANCTL.UI.SCREEN.PROJECT_STATE")),
                ("select", get_binding("t")("LANCTL.UI.TEXT.SELECT")),
                ("execute", get_binding("t")("LANCTL.UI.TEXT.EXECUTE")),
                ("exit", get_binding("t")("LANCTL.UI.TEXT.QUIT")),
            )
            if action in get_binding("FOOTER_ACTIONS")
        ),
    )


def settings_echo_definitions(get_t):
    return (
        *tuple(
            ("ESCANEO", key, get_t()(label), option, hint, get_t()(description))
            for key, label, option, hint, description in (
                (
                    "echoScan",
                    "LANCTL.ECHO.SETTINGS.ENABLED",
                    "--echo-scan",
                    "on | off",
                    "LANCTL.ECHO.HELP.ENABLED",
                ),
                (
                    "echoBroadcast",
                    "LANCTL.ECHO.SETTINGS.BROADCAST",
                    "--echo-broadcast",
                    "on | off",
                    "LANCTL.ECHO.HELP.BROADCAST",
                ),
                (
                    "echoPort",
                    "LANCTL.ECHO.SETTINGS.PORT",
                    "--echo-port",
                    "1-65535",
                    "LANCTL.ECHO.HELP.PORT",
                ),
                (
                    "echoTimeout",
                    "LANCTL.ECHO.SETTINGS.TIMEOUT",
                    "--echo-timeout",
                    "0.1-10",
                    "LANCTL.ECHO.HELP.TIMEOUT",
                ),
                (
                    "echoAttempts",
                    "LANCTL.ECHO.SETTINGS.ATTEMPTS",
                    "--echo-attempts",
                    "1-5",
                    "LANCTL.ECHO.HELP.ATTEMPTS",
                ),
            )
        ),
    )


def settings_fields(definitions, config, key_bindings, footer_buttons, get_binding):
    def text(key: str, fallback="") -> str:
        if key.startswith("tuiKey."):
            assigned = key_bindings[key.removeprefix("tuiKey.")]
            return assigned.replace("_", "+") if assigned else "None"
        if key == "tuiFooterButtons":
            return ",".join(footer_buttons)
        if key.startswith("tuiFooter."):
            return "on" if key.removeprefix("tuiFooter.") in footer_buttons else "off"
        if key.startswith("tuiColumn."):
            name = key.removeprefix("tuiColumn.")
            return str(
                config.get("tuiColumnWidths", get_binding("DEFAULT_COLUMN_SPECS")).get(name, "")
            )
        value = config.get(key, fallback)
        if isinstance(value, bool):
            return "on" if value else "off"
        if isinstance(value, list):
            return ",".join(str(item) for item in value)
        return "" if value is None else str(value)

    fields = []
    for section, key, label, option, hint, description in definitions:
        # En TECLADO la asignación y la visibilidad son dos columnas de una
        # misma acción, no dos variables visuales independientes.
        if key.startswith("tuiFooter."):
            action = key.removeprefix("tuiFooter.")
            fixed_keys = {"select": "↑/↓", "execute": "Enter", "exit": "Esc"}
            if action not in fixed_keys:
                continue
            visible = "ON" if action in footer_buttons else "OFF"
            fields.append(
                get_binding("SettingField")(
                    f"tuiFixed.{action}",
                    label.removeprefix("Mostrar "),
                    "--tui-footer-button",
                    fixed_keys[action],
                    fixed_keys[action],
                    "tecla fija",
                    section,
                    description,
                    visible=visible,
                    original_visible=visible,
                )
            )
            continue
        value = (
            get_binding("t")("LANCTL.UI.SCREEN.OPEN_LIST")
            if key == "remoteAccessUsers"
            else text(key)
        )
        visible = None
        if key.startswith("tuiKey."):
            action = key.removeprefix("tuiKey.")
            visible = "ON" if action in footer_buttons else "OFF"
        fields.append(
            get_binding("SettingField")(
                key,
                label,
                option,
                value,
                value,
                hint,
                section,
                description,
                visible=visible,
                original_visible=visible,
            )
        )
    return fields
