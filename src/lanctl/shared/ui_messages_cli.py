"""Reviewed bilingual help messages for advanced commands and shared services."""

CLI_MESSAGES = {
    "LANCTL.DEEP_SCAN.ERROR.ARGUMENTS": (
        "Invalid deep-scan arguments. Check --help.",
        "Argumentos de deep-scan no válidos. Consulta --help.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.SCOPE": (
        "Invalid or excessive discovery scope. Check --network, --switch and --max-hosts.",
        "Alcance de descubrimiento no válido o excesivo. Revisa --network, --switch y --max-hosts.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.INTERFACES": (
        "Cannot read the local IPv4 interface inventory. Specify --network or check the adapters.",
        "No se puede leer el inventario de interfaces IPv4 locales. Indica --network o revisa los adaptadores.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.CONFIGURATION": (
        "Cannot initialize the discovery configuration or inventory.",
        "No se puede inicializar la configuración o el inventario del descubrimiento.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.NETWORK": (
        "Discovery failed on this network; the remaining networks will continue.",
        "Ha fallado el descubrimiento en esta red; se continuará con las demás.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.CREDENTIAL": (
        "Cannot use the SSH credential bound to this switch. Check LANACCESS and the inventory.",
        "No se puede usar la credencial SSH vinculada a este switch. Revisa LANACCESS y el inventario.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.DEPENDENCY": (
        "SSH collection dependency unavailable. Check the Netmiko installation.",
        "Dependencia de consultas SSH no disponible. Revisa la instalación de Netmiko.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.CONNECTION": (
        "Cannot open or close the switch SSH session. Check connectivity, authentication and known_hosts.",
        "No se puede abrir o cerrar la sesión SSH del switch. Revisa conectividad, autenticación y known_hosts.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.TABLE": (
        "Cannot read or parse a switch table; coverage is incomplete.",
        "No se puede leer o interpretar una tabla del switch; la cobertura está incompleta.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.NEIGHBOR": (
        "A neighbor advertisement lacks an identity or port; physical adjacency remains unresolved.",
        "Un anuncio de vecino carece de identidad o puerto; la adyacencia física queda sin resolver.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.COVERAGE": (
        "No managed switches selected. The report only includes host discovery.",
        "No se han seleccionado switches gestionables. El informe solo incluye descubrimiento de hosts.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.OUTPUT": (
        "Cannot save the discovery report. Check the output path and permissions.",
        "No se puede guardar el informe de descubrimiento. Revisa la ruta de salida y los permisos.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.UNEXPECTED": (
        "Unexpected deep-scan failure. Consult the diagnostic identifier.",
        "Fallo inesperado de deep-scan. Consulta el identificador de diagnóstico.",
    ),
    "LANCTL.DEEP_SCAN.ERROR.CANCELLED": (
        "Deep discovery cancelled by the user.",
        "Descubrimiento profundo cancelado por el usuario.",
    ),
    "LANCTL.DEEP_SCAN.HELP": (
        "L2/L3 discovery and physical topology by evidence; --deep-scan --help",
        "Descubrimiento L2/L3 y mapa físico por evidencia; --deep-scan --help",
    ),
    "LANCTL.DEEP_SCAN.DESCRIPTION": (
        "L2/L3 discovery and physical topology by evidence using read-only SSH queries.",
        "Descubrimiento L2/L3 y topología física por evidencia mediante consultas SSH de lectura.",
    ),
    "LANCTL.DEEP_SCAN.NETWORK": (
        "Authorized scope; repeatable. Default: local interface networks.",
        "Alcance autorizado; repetible. Por defecto: redes de interfaces locales.",
    ),
    "LANCTL.DEEP_SCAN.SWITCH": (
        "Managed switch with a bound SSH credential; repeatable. Drivers: {drivers}",
        "Switch gestionable con credencial SSH vinculada; repetible. Drivers: {drivers}",
    ),
    "LANCTL.DEEP_SCAN.OUTPUT": (
        "Save the JSON report and topology.",
        "Guardar el informe JSON y la topología.",
    ),
    "LANCTL.DEEP_SCAN.TIMEOUT": (
        "Seconds per SSH connection/query; host probes use at most one second.",
        "Segundos por conexión/consulta SSH; las sondas a hosts usan como máximo un segundo.",
    ),
    "LANCTL.DEEP_SCAN.WORKERS": (
        "Concurrent host probes (1-128).",
        "Sondas concurrentes a hosts (1-128).",
    ),
    "LANCTL.DEEP_SCAN.MAX_HOSTS": (
        "Maximum total hosts in the authorized scope.",
        "Máximo total de hosts en el alcance autorizado.",
    ),
    "LANCTL.DEEP_SCAN.LIMIT_ADJACENCY": (
        "LLDP/CDP advertises adjacency; it does not verify cables, panels, outlets or locations.",
        "LLDP/CDP anuncia adyacencias; no verifica cableado, paneles, rosetas ni ubicación.",
    ),
    "LANCTL.DEEP_SCAN.LIMIT_MAC": (
        "Learned MAC addresses may be behind trunks, LAGs, phones, APs or unmanaged switches.",
        "Las MAC pueden estar detrás de trunks, LAG, teléfonos, AP o switches no gestionables.",
    ),
    "LANCTL.DEEP_SCAN.LIMIT_ROUTES": (
        "Routes and ARP provide L3 context; subnets outside the scope are not probed.",
        "Rutas y ARP son contexto L3; no se exploran subredes fuera del alcance.",
    ),
    "LANCTL.SHORTCUT.HELP": (
        "Preview or create a desktop shortcut.",
        "Previsualizar o crear un acceso directo.",
    ),
    "LANCTL.SHORTCUT.LAUNCHER": ("Application to launch.", "Aplicación que se abrirá."),
    "LANCTL.SHORTCUT.MODE": ("Explicit interface mode.", "Modo de interfaz explícito."),
    "LANCTL.SHORTCUT.NAME": (
        "Shortcut name (without extension).",
        "Nombre del acceso (sin extensión).",
    ),
    "LANCTL.SHORTCUT.DISTRIBUTION": (
        "Executable directory; required when running from sources.",
        "Carpeta de ejecutables; obligatoria al ejecutar desde fuentes.",
    ),
    "LANCTL.SHORTCUT.DESTINATION": (
        "Shortcut folder; defaults to the executable directory.",
        "Carpeta del acceso; por defecto, la de ejecutables.",
    ),
    "LANCTL.SHORTCUT.WORKING": (
        "Working directory; does not select a project.",
        "Directorio de trabajo; no selecciona un proyecto.",
    ),
    "LANCTL.SHORTCUT.ICON": ("Optional icon file.", "Archivo de icono opcional."),
    "LANCTL.SHORTCUT.CREATE": (
        "Create after showing the plan; never replace existing files.",
        "Crear tras mostrar el plan; nunca sustituir archivos existentes.",
    ),
    "LANCTL.SHORTCUT.CREATED": (
        "Shortcut created: {path}. On Linux, your desktop may require allowing launch.",
        "Acceso creado: {path}. En Linux, tu escritorio puede requerir permitir su ejecución.",
    ),
    "LANCTL.SHORTCUT.PREVIEW": (
        "Preview only. Repeat with --create to create this shortcut.",
        "Solo vista previa. Repite con --create para crear este acceso.",
    ),
    "LANCTL.SHORTCUT.FAILED": (
        "Could not create the shortcut. Check the original diagnostic, paths and permissions.",
        "No se pudo crear el acceso. Revisa el diagnóstico original, las rutas y los permisos.",
    ),
    "LANCTL.UI.HELP.LOCAL_COORDINATION_BETWEEN_LAUNCHERS": (
        "Local coordination between launchers.",
        "Coordinación local entre launchers.",
    ),
    "LANCTL.UI.HELP.EXACT_ID_OF_THE_INTERFACE_TO_UPDATE": (
        "Exact ID of the interface to update.",
        "ID exacto de la interfaz que se actualizará.",
    ),
    "LANCTL.UI.HELP.EVENT_CURSOR_SEQ": ("Event cursor (seq).", "Cursor de eventos (seq)."),
    "LANCTL.UI.HELP.MAXIMUM_NUMBER_OF_EVENTS_1_1000": (
        "Maximum number of events, 1-1000.",
        "Máximo de eventos, 1-1000.",
    ),
    "LANCTL.UI.HELP.FOLLOW_LIVE_EVENTS_CTRL_C_STOPS": (
        "Follow live events; Ctrl+C stops.",
        "Sigue eventos en vivo; Ctrl+C termina.",
    ),
    "LANCTL.UI.HELP.ASK_ON_CLOSE_IF_THERE_ARE_PENDING_CHANGES": (
        "Ask on close if there are pending changes.",
        "Pregunta al cerrar si hay cambios pendientes.",
    ),
    "LANCTL.UI.HELP.SAVE_WHEN_LANCTL_CLOSES": (
        "Save when LANCTL closes.",
        "Guarda al cerrar LANCTL.",
    ),
    "LANCTL.UI.HELP.SAVE_AFTER_EACH_LAN_SCAN": (
        "Save after each LAN scan.",
        "Guarda después de cada escaneo LAN.",
    ),
    "LANCTL.UI.HELP.SAVE_PERIODICALLY_AT_THE_CONFIGURED_INTERVAL": (
        "Save periodically at the configured interval.",
        "Guarda periódicamente según el intervalo configurado.",
    ),
    "LANCTL.UI.HELP.SAVE_AFTER_EACH_CONFIRMED_CHANGE": (
        "Save after each confirmed change.",
        "Guarda después de cualquier cambio confirmado.",
    ),
    "LANCTL.UI.HELP.ARGUMENTS_MANAGED_BY_THE_PLUGIN": (
        "Arguments managed by the plugin.",
        "Argumentos gestionados por el complemento.",
    ),
    "LANCTL.UI.HELP.OPEN_AN_ELEMENT_S_TERMINAL_ACCORDING_TO_ITS_PROTOCOL": (
        "Open an element's terminal according to its protocol.",
        "Abre la terminal propia de un elemento según su protocolo.",
    ),
    "LANCTL.UI.HELP.ELEMENT_IP_MAC_OR_ALIAS": (
        "Element IP, MAC or alias.",
        "IP, MAC o alias del elemento.",
    ),
    "LANCTL.UI.HELP.PROTOCOL_WHEN_MULTIPLE_TERMINALS_ARE_AVAILABLE": (
        "Protocol when multiple terminals are available.",
        "Protocolo si hay varias terminales.",
    ),
    "LANCTL.UI.HELP.USE_THE_NATIVE_SSH_CLIENT_WITHOUT_LANCTL_S_COLOR_LAYER": (
        "Use the native SSH client without LANCTL's color layer.",
        "Usa el cliente SSH nativo sin la capa de color de LANCTL.",
    ),
    "LANCTL.UI.HELP.ELEMENT_JSON_FILE": ("Element JSON file.", "Archivo JSON de elementos."),
    "LANCTL.UI.HELP.QUERY_THE_CATALOG_BY_IDENTIFIER_0EXXXXXXXX": (
        "Query the catalog by identifier 0eXXXXXXXX.",
        "Consulta el catálogo por identificador 0eXXXXXXXX.",
    ),
    "LANCTL.UI.HELP.STABLE_ERROR_IDENTIFIER": (
        "Stable error identifier.",
        "Identificador estable del error.",
    ),
    "LANCTL.UI.HELP.OUTPUT_THE_RESULT_AS_JSON": (
        "Output the result as JSON.",
        "Emite el resultado como JSON.",
    ),
    "LANCTL.UI.HELP.OPEN_SSH_OR_RUN_A_READ_ONLY_SHOW_QUERY": (
        "Open SSH or run a read-only show query.",
        "Abre SSH o ejecuta una consulta show de solo lectura.",
    ),
    "LANCTL.UI.HELP.IP_MAC_OR_ALIAS": ("IP, MAC or alias.", "IP, MAC o alias."),
    "LANCTL.UI.HELP.SSH_OPERATION": ("SSH operation.", "Operación SSH."),
    "LANCTL.UI.HELP.FINGERPRINT_OR_REMOTE_COMMAND_DEPENDING_ON_THE_OPERATION": (
        "Fingerprint or remote command, depending on the operation.",
        "Huella o comando remoto, según la operación.",
    ),
    "LANCTL.UI.HELP.CANDIDATE_IP_FOR_PROBE_FINGERPRINT_WITHOUT_CHANGING_THE_DATABASE": (
        "Candidate IP for probe/fingerprint, without changing the database.",
        "IP candidata para probe/fingerprint, sin modificar la base de datos.",
    ),
    "LANCTL.UI.HELP.MANAGE_UNIFIED_LANCTL_LCP_PLUGINS": (
        "Manage unified LANCTL .lcp plugins.",
        "Gestiona complementos unificados LANCTL .lcp.",
    ),
    "LANCTL.UI.HELP.SHOW_MANIFEST_PERMISSIONS_AND_STATE": (
        "Show manifest, permissions and state.",
        "Muestra manifiesto, permisos y estado.",
    ),
    "LANCTL.UI.HELP.STABLE_PLUGIN_IDENTIFIER": (
        "Stable plugin identifier.",
        "Identificador estable del complemento.",
    ),
    "LANCTL.UI.HELP.VERIFY_AND_INSTALL_A_DISABLED_LCP_PACKAGE": (
        "Verify and install a disabled .lcp package.",
        "Verifica e instala un paquete .lcp desactivado.",
    ),
    "LANCTL.UI.HELP.PACKAGE_FILE_WITH_THE_LCP_EXTENSION": (
        "Package file with the .lcp extension.",
        "Archivo de paquete con extensión .lcp.",
    ),
    "LANCTL.UI.HELP.GRANT_PERMISSIONS_AND_ENABLE_A_PLUGIN": (
        "Grant permissions and enable a plugin.",
        "Concede permisos y activa un complemento.",
    ),
    "LANCTL.UI.HELP.INSTALLED_PLUGIN_IDENTIFIER": (
        "Installed plugin identifier.",
        "Identificador del complemento instalado.",
    ),
    "LANCTL.UI.HELP.SPECIFIC_PERMISSIONS_TO_GRANT": (
        "Specific permissions to grant.",
        "Permisos concretos que se conceden.",
    ),
    "LANCTL.UI.HELP.GRANT_ALL_REQUESTED_PERMISSIONS": (
        "Grant all requested permissions.",
        "Concede todos los permisos solicitados.",
    ),
    "LANCTL.UI.HELP.AUTHORIZE_TRUSTED_CODE_WITHIN_THE_PROCESS": (
        "Authorize trusted code within the process.",
        "Autoriza código trusted dentro del proceso.",
    ),
    "LANCTL.UI.HELP.VERIFY_A_LCP_OR_INSTALLED_PLUGIN": (
        "Verify a .lcp or installed plugin.",
        "Verifica un .lcp o plugin instalado.",
    ),
    "LANCTL.UI.HELP.INSTALLED_IDENTIFIER_OR_PATH_TO_A_LCP_FILE": (
        "Installed identifier or path to a .lcp file.",
        "Identificador instalado o ruta de un archivo .lcp.",
    ),
    "LANCTL.UI.HELP.SHOW_REQUESTED_AND_GRANTED_PERMISSIONS": (
        "Show requested and granted permissions.",
        "Muestra permisos solicitados y concedidos.",
    ),
    "LANCTL.UI.HELP.REVOKE_A_PLUGIN_S_PERMISSIONS_AND_TRUST": (
        "Revoke a plugin's permissions and trust.",
        "Revoca permisos y confianza de un complemento.",
    ),
    "LANCTL.UI.HELP.LEAVE_EMPTY_TO_REVOKE_ALL_PERMISSIONS": (
        "Leave empty to revoke all permissions.",
        "Vacío revoca todos los permisos.",
    ),
    "LANCTL.UI.HELP.MANAGE_ED25519_FINGERPRINTS_OF_TRUSTED_LCP_PUBLISHERS": (
        "Manage Ed25519 fingerprints of trusted LCP publishers.",
        "Gestiona huellas Ed25519 de editores LCP confiables.",
    ),
    "LANCTL.UI.HELP.TRUST_THE_SIGNATURE_CONTAINED_IN_AN_LCP_PACKAGE": (
        "Trust the signature contained in an LCP package.",
        "Confía en la firma que contiene un paquete LCP.",
    ),
    "LANCTL.UI.HELP.SIGNED_AND_VERIFIED_LCP_PACKAGE": (
        "Signed and verified .lcp package.",
        "Paquete .lcp firmado y verificado.",
    ),
    "LANCTL.UI.HELP.DESCRIPTIVE_PUBLISHER_NAME": (
        "Descriptive publisher name.",
        "Nombre descriptivo del editor.",
    ),
    "LANCTL.UI.HELP.REVOKE_A_PUBLISHER_FINGERPRINT": (
        "Revoke a publisher fingerprint.",
        "Revoca una huella de editor.",
    ),
    "LANCTL.UI.HELP.FULL_ED25519_SHA_256_FINGERPRINT": (
        "Full Ed25519 SHA-256 fingerprint.",
        "Huella SHA-256 Ed25519 completa.",
    ),
    "LANCTL.UI.HELP.LIST_EXTENSIONS_FOR_CLI_TUI_AND_THE_FUTURE_GUI": (
        "List extensions for CLI, TUI and the future GUI.",
        "Lista extensiones para CLI, TUI y futura GUI.",
    ),
    "LANCTL.UI.HELP.FILTER_BY_UNIFIED_EXTENSION_TYPE": (
        "Filter by unified extension type.",
        "Filtra por tipo de extensión unificada.",
    ),
    "LANCTL.UI.HELP.BUILD_A_LCP_PACKAGE_FROM_A_DIRECTORY": (
        "Build a .lcp package from a directory.",
        "Construye un paquete .lcp desde un directorio.",
    ),
    "LANCTL.UI.HELP.SOURCE_DIRECTORY_CONTAINING_PLUGIN_INFO": (
        "Source directory containing plugin.info.",
        "Directorio fuente que contiene plugin.info.",
    ),
    "LANCTL.UI.HELP.OUTPUT_LCP_FILE": ("Output .lcp file.", "Archivo .lcp de salida."),
    "LANCTL.UI.HELP.OVERWRITE_THE_EXISTING_OUTPUT_PACKAGE": (
        "Overwrite the existing output package.",
        "Sobrescribe el paquete de salida existente.",
    ),
    "LANCTL.UI.HELP.ED25519_PEM_PRIVATE_KEY_FOR_SIGNING_THE_LCP": (
        "Ed25519 PEM private key for signing the LCP.",
        "Clave privada Ed25519 PEM para firmar el LCP.",
    ),
    "LANCTL.UI.HELP.LIST_INSTALLED_PLUGINS": (
        "List installed plugins.",
        "Lista complementos instalados.",
    ),
    "LANCTL.UI.HELP.SHOW_THE_BUNDLED_OFFICIAL_CATALOG": (
        "Show the bundled official catalog.",
        "Muestra el catálogo oficial incluido.",
    ),
    "LANCTL.UI.HELP.LIST_TRUSTED_PUBLISHERS": (
        "List trusted publishers.",
        "Lista editores confiables.",
    ),
    "LANCTL.UI.HELP.EDIT_ONE_OR_MORE_FIELDS_OF_AN_ELEMENT_IDENTIFIED_BY_IP_MAC_OR_ALIAS": (
        "Edit one or more fields of an element identified by IP, MAC or alias.",
        "Edita uno o varios campos de un elemento identificado por IP, MAC o alias.",
    ),
    "LANCTL.UI.HELP.FIELD_OR_ACTION_TO_EDIT": (
        "Field or action to edit.",
        "Campo o acción que se quiere editar.",
    ),
    "LANCTL.UI.HELP.NEW_VALUE": ("New value.", "Nuevo valor."),
    "LANCTL.UI.HELP.ADD_A_NEW_ELEMENT_USING_ITS_MAC_ADDRESS": (
        "Add a new element using its MAC address.",
        "Añade un elemento nuevo utilizando su dirección MAC.",
    ),
    "LANCTL.UI.HELP.ASSIGN_NAME_TO_THE_SPECIFIED_ELEMENT": (
        "Assign NAME to the specified element.",
        "Asigna NAME al elemento indicado.",
    ),
    "LANCTL.UI.HELP.ASSIGN_AN_IPV4_ADDRESS": (
        "Assign an IPv4 address.",
        "Asigna una dirección IPv4.",
    ),
    "LANCTL.UI.HELP.ASSIGN_ALIAS_TO_THE_SPECIFIED_ELEMENT": (
        "Assign ALIAS to the specified element.",
        "Asigna ALIAS al elemento indicado.",
    ),
    "LANCTL.UI.HELP.ASSIGN_DESCRIPTION_TO_THE_SPECIFIED_ELEMENT": (
        "Assign DESCRIPTION to the specified element.",
        "Asigna DESCRIPTION al elemento indicado.",
    ),
    "LANCTL.UI.HELP.ASSIGN_THE_CNF_STATE": ("Assign the CNF state.", "Asigna el estado CNF."),
    "LANCTL.UI.HELP.ASSIGN_A_UNIQUE_IDF_2_5_LETTERS_AND_2_5_DIGITS": (
        "Assign a unique IDF (2-5 letters and 2-5 digits).",
        "Asigna un IDF único (2-5 letras y 2-5 dígitos).",
    ),
    "LANCTL.UI.HELP.ADD_THE_ELEMENT_TO_THE_GROUP": (
        "Add the element to the group.",
        "Añade el elemento al grupo.",
    ),
    "LANCTL.UI.HELP.ENABLE_A_PROTOCOL": ("Enable a protocol.", "Activa un protocolo."),
    "LANCTL.UI.HELP.COMPLETELY_DELETE_THE_SPECIFIED_ELEMENT": (
        "Completely delete the specified element.",
        "Elimina completamente el elemento indicado.",
    ),
    "LANCTL.UI.HELP.GROUP_JSON_FILE": ("Group JSON file.", "Archivo JSON de grupos."),
    "LANCTL.UI.HELP.DELETE_WITHOUT_REQUESTING_CONFIRMATION": (
        "Delete without requesting confirmation.",
        "Elimina sin solicitar confirmación.",
    ),
    "LANCTL.UI.HELP.INTERACTIVE_PROGRAM_AND_PROJECT_EDITOR_ORGANIZED_BY_CATEGORY": (
        "Interactive program and project editor organized by category.",
        "Editor interactivo por categorías de programa y proyecto.",
    ),
    "LANCTL.UI.HELP.LIST_COMMON_AND_CLI_PREFERENCES_BY_CATEGORY_WITH_VALUES_AND_EDITABILITY": (
        "List common and CLI preferences by category, with values and editability.",
        "Lista preferencias comunes y CLI por categorías, con valor y estado editable.",
    ),
    "LANCTL.UI.HELP.QUERY_A_SETTING_BY_PATH_FOR_EXAMPLE_IP_WORKERS": (
        "Query a setting by path, for example ip.workers.",
        "Consulta un ajuste por su ruta, por ejemplo ip.workers.",
    ),
    "LANCTL.UI.HELP.CHANGE_A_COMMON_OR_CLI_PREFERENCE_LISTS_AND_BOOLEANS_USE_JSON": (
        "Change a common or CLI preference; lists and booleans use JSON.",
        "Modifica una preferencia común o CLI; listas y booleanos usan JSON.",
    ),
    "LANCTL.UI.HELP.CONFIGURATION_SCOPE_DEFAULT_PROGRAM": (
        "Configuration scope (default: program).",
        "Ámbito de configuración (predeterminado: program).",
    ),
    "LANCTL.UI.HELP.FILTER_THE_CATALOG_BY_CATEGORY_FOR_EXAMPLE_NETWORK_OR_MONITOR": (
        "Filter the catalog by category, for example network or monitor.",
        "Filtra el catálogo por categoría, por ejemplo network o monitor.",
    ),
    "LANCTL.UI.HELP.QUERY_OR_CHANGE_LANCTL_S_PERSISTENT_CONFIGURATION": (
        "Query or change LANCTL's persistent configuration.",
        "Consulta o modifica la configuración persistente de LANCTL.",
    ),
    "LANCTL.UI.HELP.PREFERRED_INTERFACE_WHEN_OPENING_LANCTL_WITHOUT_ARGUMENTS": (
        "Preferred interface when opening any LANCTL launcher without arguments.",
        "Interfaz preferida al abrir cualquier launcher de LANCTL sin argumentos.",
    ),
    "LANCTL.UI.HELP.CLOSE_THE_MAIN_GUI_WHEN_THE_REQUESTED_LAUNCHER_IS_AVAILABLE": (
        "Close the main GUI when the requested launcher is available.",
        "Cierra la GUI principal cuando el launcher solicitado esté disponible.",
    ),
    "LANCTL.UI.HELP.DEFAULT_LAN_RANGE_FOR_EXAMPLE_192_168_1_1_24": (
        "Default LAN range, for example 192.168.1.1/24.",
        "Rango LAN predeterminado, por ejemplo 192.168.1.1/24.",
    ),
    "LANCTL.UI.HELP.COLUMNS_DISPLAYED_BY_LIST_SEPARATED_BY_SPACES_OR_COMMAS": (
        "Columns displayed by list, separated by spaces or commas.",
        "Columnas mostradas por list, separadas por espacios o comas.",
    ),
    "LANCTL.UI.HELP.MANUAL_DHCP_RANGE_USE_OFF_TO_LEAVE_IT_UNCONFIGURED": (
        "Manual DHCP range. Use 'off' to leave it unconfigured.",
        "Rango DHCP manual. Usa 'off' para dejarlo sin configurar.",
    ),
    "LANCTL.UI.HELP.PATH_TO_THE_ENCRYPTED_CREDENTIAL_STORE": (
        "Path to the encrypted credential store.",
        "Ruta del almacén de credenciales cifradas.",
    ),
    "LANCTL.UI.HELP.DEFAULT_METHOD_USED_BY_LIST": (
        "Default method used by list.",
        "Método predeterminado utilizado por list.",
    ),
    "LANCTL.UI.HELP.DEFAULT_LIST_PROFILE_FAST_NORMAL_OR_ACCURATE": (
        "Default list profile: fast, normal or accurate.",
        "Perfil predeterminado de list: fast, normal o accurate.",
    ),
    "LANCTL.UI.HELP.ENABLE_OR_DISABLE_INTERACTIVE_PROGRESS": (
        "Enable or disable interactive progress.",
        "Activa o desactiva el progreso interactivo.",
    ),
    "LANCTL.UI.HELP.ENABLE_OR_DISABLE_SERVICE_RECOGNITION_IN_SCAN": (
        "Enable or disable service recognition in scan.",
        "Activa o desactiva el reconocimiento de servicios en scan.",
    ),
    "LANCTL.UI.HELP.DISCONNECTED_DEVICE_PERSISTENCE_PERMANENT_SESSION_OR_FORGET": (
        "Disconnected device persistence: permanent, session or forget.",
        "Persistencia de desconectados: permanent, session o forget.",
    ),
    "LANCTL.UI.HELP.APPLY_RETENTION_ONLY_TO_CNF_X_UNCONFIRMED_OR_TO_ALL_ALL": (
        "Apply retention only to CNF=X (unconfirmed) or to all (all).",
        "Aplica la retención solo a CNF=X (unconfirmed) o a todos (all).",
    ),
    "LANCTL.UI.HELP.APPLY_THE_RULE_TO_THE_ENTIRE_LAN_ALL_OR_ONLY_THE_DHCP_RANGE_DHCP": (
        "Apply the rule to the entire LAN (all) or only the DHCP range (dhcp).",
        "Aplica la regla a toda la LAN (all) o solo al rango DHCP (dhcp).",
    ),
    "LANCTL.UI.HELP.DEFAULT_SCAN_CONCURRENCY": (
        "Default scan concurrency.",
        "Concurrencia predeterminada de los escaneos.",
    ),
    "LANCTL.UI.HELP.DEFAULT_TIMEOUT_PER_NETWORK_OPERATION": (
        "Default timeout per network operation.",
        "Timeout predeterminado por operación de red.",
    ),
    "LANCTL.UI.HELP.DEFAULT_PROBE_ORDER_ASCENDING_DESCENDING_OR_RANDOM": (
        "Default probe order: ascending, descending or random.",
        "Orden predeterminado de sondeo: ascending, descending o random.",
    ),
    "LANCTL.UI.HELP.MAXIMUM_HOSTS_AUTHORIZED_PER_SCAN": (
        "Maximum hosts authorized per scan.",
        "Máximo de hosts autorizado por escaneo.",
    ),
    "LANCTL.UI.HELP.PATH_TO_THE_ELEMENT_INVENTORY": (
        "Path to the element inventory.",
        "Ruta del inventario de elementos.",
    ),
    "LANCTL.UI.HELP.PATH_TO_THE_PHYSICAL_SQLITE_DATABASE_MANAGED_EXCLUSIVELY_BY_LANWIRE": (
        "Path to the physical SQLite database managed exclusively by LANWIRE.",
        "Ruta de la base física SQLite administrada exclusivamente por LANWIRE.",
    ),
    "LANCTL.UI.HELP.PATH_TO_THE_GROUP_DATABASE": (
        "Path to the group database.",
        "Ruta de la base de grupos.",
    ),
    "LANCTL.UI.HELP.LOG_DIRECTORY": ("Log directory.", "Directorio de registros."),
    "LANCTL.UI.HELP.MINIMUM_ERROREVENT_LEVEL_WRITTEN_TO_THE_LOG_1_INCLUDES_DETAILED_DIAGNOSTICS": (
        "Minimum ErrorEvent level written to the log (1 includes detailed diagnostics).",
        "Nivel mínimo de ErrorEvent escrito en el log (1 incluye diagnóstico detallado).",
    ),
    "LANCTL.UI.HELP.DEFAULT_FOLDER_FOR_RELATIVE_VLF_PROJECT_NAMES": (
        "Default folder for relative VLF project names.",
        "Carpeta predeterminada para nombres de proyecto VLF relativos.",
    ),
    "LANCTL.UI.HELP.VLF_SAVE_POLICY_USE_LIST_TO_QUERY_BUILT_IN_AND_PLUGIN_PROVIDED_OPTIONS": (
        "VLF save policy. Use 'list' to query built-in and plugin-provided options.",
        "Política de guardado VLF. Usa 'list' para consultar las opciones integradas y las aportadas por plugins.",
    ),
    "LANCTL.UI.HELP.INTERVAL_FOR_AUTOMATIC_TIMETOSAVE_IN_MINUTES_MINIMUM_0_1": (
        "Interval for automatic.timeToSave in minutes (minimum 0.1).",
        "Intervalo de automatic.timeToSave en minutos (mínimo 0.1).",
    ),
    "LANCTL.UI.HELP.ASK_WHETHER_TO_SAVE_AFTER_EACH_INDIVIDUAL_CONSOLE_COMMAND": (
        "Ask whether to save after each individual console command.",
        "Consulta si se guarda al terminar cada comando individual de consola.",
    ),
    "LANCTL.UI.HELP.ALLOW_COMMAND_CHAINING_WITH_IN_THE_INTERACTIVE_CLI": (
        "Allow command chaining with ; in the interactive CLI.",
        "Permite encadenar órdenes con ; dentro de la CLI interactiva.",
    ),
    "LANCTL.UI.HELP.ENABLE_OR_DISABLE_AUTOMATIC_CLEANUP_OF_OLD_LOGS": (
        "Enable or disable automatic cleanup of old logs.",
        "Activa o desactiva la limpieza automática de logs antiguos.",
    ),
    "LANCTL.UI.HELP.NUMBER_OF_DAYS_TO_RETAIN_LOG_FILES": (
        "Number of days to retain log files.",
        "Días durante los que se conservan los archivos de log.",
    ),
    "LANCTL.UI.HELP.ENABLE_RESTRICTED_SSH_ACCESS": (
        "Enable restricted SSH access.",
        "Activa el acceso SSH restringido.",
    ),
    "LANCTL.UI.HELP.LOCAL_IPV4_ADDRESS_FOR_SSH_LISTENING": (
        "Local IPv4 address for SSH listening.",
        "IPv4 local de escucha SSH.",
    ),
    "LANCTL.UI.HELP.AUTHORIZED_SOURCE_NETWORK": (
        "Authorized source network.",
        "Red de origen autorizada.",
    ),
    "LANCTL.UI.HELP.REMOTE_SSH_SERVER_PORT": (
        "Remote SSH server port.",
        "Puerto del servidor SSH remoto.",
    ),
    "LANCTL.UI.HELP.ALLOW_OR_BLOCK_SSH_PASSWORD_AUTHENTICATION": (
        "Allow or block SSH password authentication.",
        "Permite o bloquea autenticación SSH mediante contraseña.",
    ),
    "LANCTL.UI.HELP.RUN_THE_BACKEND_AS_A_PERSISTENT_SERVICE_OR_USER_PROCESS": (
        "Run the backend as a persistent service or user process.",
        "Ejecuta el backend como servicio persistente o proceso de usuario.",
    ),
    "LANCTL.UI.HELP.DEFAULT_VIEW_FOR_ROOT_FORCED_VIEW": (
        "Default view for root forced-view.",
        "Vista predeterminada para root forced-view.",
    ),
    "LANCTL.UI.HELP.ASSIGN_A_KEY_TO_A_TUI_ACTION_MAY_BE_REPEATED": (
        "Assign a key to a TUI action. May be repeated.",
        "Asigna una tecla a una acción del TUI. Puede repetirse.",
    ),
    "LANCTL.UI.HELP.PLACE_THE_CLI_AT_THE_TOP_CLI_TOP_OR_BOTTOM_CLI_BOTTOM": (
        "Place the CLI at the top (cli.top) or bottom (cli.bottom).",
        "Coloca el CLI arriba (cli.top) o abajo (cli.bottom).",
    ),
    "LANCTL.UI.HELP.VERTICAL_PERCENTAGE_RESERVED_FOR_CLI_LISTELEMENT_RETAINS_AT_LEAST_25": (
        "Vertical percentage reserved for CLI; ListElement retains at least 25%%.",
        "Porcentaje vertical reservado al CLI; ListElement conserva al menos 25%%.",
    ),
    "LANCTL.UI.HELP.COLUMN_WEIGHT_GROUP_15_IP_15CH_AND_MAC_17CH_ARE_FIXED": (
        "Column weight (GROUP=15%%); IP=15ch and MAC=17ch are fixed.",
        "Peso de columna (GROUP=15%%); IP=15ch y MAC=17ch son fijas.",
    ),
    "LANCTL.UI.HELP.VISIBLE_BOTTOM_BAR_ACTIONS_COMMA_SEPARATED_USE_ALL_FOR_ALL_ACTIONS": (
        "Visible bottom-bar actions, comma-separated; use all for all actions.",
        "Acciones visibles en la barra inferior, separadas por comas; usa all para todas.",
    ),
    "LANCTL.UI.HELP.SHOW_OR_HIDE_A_SPECIFIC_BOTTOM_BAR_ACTION_MAY_BE_REPEATED": (
        "Show or hide a specific bottom-bar action. May be repeated.",
        "Muestra u oculta una acción concreta de la barra inferior. Puede repetirse.",
    ),
    "LANCTL.UI.HELP.SEARCH_DEVICES_BY_ALIAS_NAME_IP_OR_MAC": (
        "Search devices by alias, name, IP or MAC.",
        "Busca dispositivos por alias, nombre, IP o MAC.",
    ),
    "LANCTL.UI.HELP.EXACT_ALIAS_NAME_IP_OR_MAC": (
        "Exact alias, name, IP or MAC.",
        "Alias, nombre, IP o MAC exactos.",
    ),
    "LANCTL.UI.HELP.RETURN_THE_COMPLETE_RECORD_AS_JSON_FOR_SCRIPTS": (
        "Return the complete record as JSON for scripts.",
        "Devuelve el registro completo como JSON para scripts.",
    ),
    "LANCTL.UI.HELP.CREATE_EDIT_AND_QUERY_ELEMENT_GROUPS": (
        "Create, edit and query element groups.",
        "Crea, edita y consulta grupos de elementos.",
    ),
    "LANCTL.UI.HELP.GROUP_NAME": ("Group name.", "Nombre del grupo."),
    "LANCTL.UI.HELP.CREATE_THE_GROUP": ("Create the group.", "Crea el grupo."),
    "LANCTL.UI.HELP.DELETE_THE_GROUP": ("Delete the group.", "Elimina el grupo."),
    "LANCTL.UI.HELP.RENAME_THE_GROUP": ("Rename the group.", "Renombra el grupo."),
    "LANCTL.UI.HELP.EDIT_ITS_DESCRIPTION": ("Edit its description.", "Edita su descripción."),
    "LANCTL.UI.HELP.ADD_IP_MAC_OR_ALIAS": ("Add IP, MAC or alias.", "Añade IP, MAC o alias."),
    "LANCTL.UI.HELP.REMOVE_IP_MAC_OR_ALIAS": (
        "Remove IP, MAC or alias.",
        "Retira IP, MAC o alias.",
    ),
    "LANCTL.UI.HELP.LIST_ELEMENTS_BELONGING_TO_THE_GROUP": (
        "List elements belonging to the group.",
        "Lista los elementos que pertenecen al grupo.",
    ),
    "LANCTL.UI.HELP.CONFIGURE_SECURE_LAN_REMOTE_ACCESS_THROUGH_SSH_AND_HTTPS": (
        "Configure secure LAN remote access through SSH and HTTPS.",
        "Configura acceso remoto LAN seguro por SSH y HTTPS.",
    ),
    "LANCTL.UI.HELP.INIT_STATUS_ENABLE_DISABLE_CONFIGURE_USER_ROLE_SESSION_WEB_OR_CERTIFICATE": (
        "init, status, enable, disable, configure, user, role, session, web or certificate.",
        "init, status, enable, disable, configure, user, role, session, web o certificate.",
    ),
    "LANCTL.UI.HELP.SEPARATE_USER_CREDENTIALS_FROM_THE_PERSISTENT_SERVICE_CREDENTIALS": (
        "Separate user credentials from the persistent service credentials.",
        "Separa credenciales del usuario y del servicio permanente.",
    ),
    "LANCTL.UI.HELP.SEPARATE_REMOTE_CONFIGURATION": (
        "Separate remote configuration.",
        "Configuración remota separada.",
    ),
    "LANCTL.UI.HELP.REMOTE_USER_STORE": ("Remote user store.", "Almacén de usuarios remotos."),
    "LANCTL.UI.HELP.CREATE_UPDATE_AND_INSPECT_LANCTL_VLF_PROJECTS": (
        "Create, update and inspect LANCTL .vlf projects.",
        "Crea, actualiza e inspecciona proyectos LANCTL .vlf.",
    ),
    "LANCTL.UI.HELP.SHOW_THE_ACTIVE_PROJECT": (
        "Show the active project.",
        "Muestra el proyecto activo.",
    ),
    "LANCTL.UI.HELP.RETURN_JSON": ("Return JSON.", "Devuelve JSON."),
    "LANCTL.UI.HELP.CREATE_AN_EMPTY_VLF_PROJECT_BY_DEFAULT": (
        "Create an empty VLF project by default.",
        "Crea un proyecto VLF vacío por defecto.",
    ),
    "LANCTL.UI.HELP.OUTPUT_FILE_VLF_IS_APPENDED_IF_MISSING": (
        "Output file; .vlf is appended if missing.",
        "Archivo de salida; se añade .vlf si falta.",
    ),
    "LANCTL.UI.HELP.HUMAN_READABLE_PROJECT_NAME": (
        "Human-readable project name.",
        "Nombre humano del proyecto.",
    ),
    "LANCTL.UI.HELP.GENERAL_DESCRIPTION": ("General description.", "Descripción general."),
    "LANCTL.UI.HELP.PROJECT_AUTHOR": ("Project author.", "Autor del proyecto."),
    "LANCTL.UI.HELP.HUMAN_READABLE_LAN_NAME": (
        "Human-readable LAN name.",
        "Nombre humano de la LAN.",
    ),
    "LANCTL.UI.HELP.PHYSICAL_LOCATION": ("Physical location.", "Ubicación física."),
    "LANCTL.UI.HELP.COMPANY_OR_ORGANIZATION": (
        "Company or organization.",
        "Empresa u organización.",
    ),
    "LANCTL.UI.HELP.PERSON_RESPONSIBLE_FOR_THE_LAN": (
        "Person responsible for the LAN.",
        "Responsable de la LAN.",
    ),
    "LANCTL.UI.HELP.CREATE_THE_PROJECT_BY_EXPLICITLY_COPYING_THE_ACTIVE_INVENTORY_AND_GROUPS": (
        "Create the project by explicitly copying the active inventory and groups.",
        "Crea el proyecto copiando explícitamente el inventario y grupos activos.",
    ),
    "LANCTL.UI.HELP.OVERWRITE_AN_EXISTING_VLF": (
        "Overwrite an existing VLF.",
        "Sobrescribe un VLF existente.",
    ),
    "LANCTL.UI.HELP.UPDATE_ACTIVE_DATA_WHILE_PRESERVING_SUPPLEMENTARY_INFORMATION": (
        "Update active data while preserving supplementary information.",
        "Actualiza datos activos conservando información complementaria.",
    ),
    "LANCTL.UI.HELP.EXISTING_VLF_PROJECT": ("Existing VLF project.", "Proyecto VLF existente."),
    "LANCTL.UI.HELP.MANUALLY_SAVE_THE_ACTIVE_VLF_PROJECT": (
        "Manually save the active VLF project.",
        "Guarda manualmente el proyecto VLF activo.",
    ),
    "LANCTL.UI.HELP.COPY_A_HISTORICAL_IDF_DATABASE_INTO_THE_ACTIVE_EMPTY_PHYSICAL_PROJECT": (
        "Copy a historical IDF database into the active empty physical project.",
        "Copia una base IDF histórica al proyecto físico vacío activo.",
    ),
    "LANCTL.UI.HELP.SOURCE_IDF_DB_DATABASE_PRESERVED_UNCHANGED": (
        "Source IDF .db database; preserved unchanged.",
        "Base IDF .db de origen; se conserva intacta.",
    ),
    "LANCTL.UI.HELP.SHOW_PROJECT_METADATA": (
        "Show project metadata.",
        "Muestra los metadatos del proyecto.",
    ),
    "LANCTL.UI.HELP.VLF_PROJECT": ("VLF project.", "Proyecto VLF."),
    "LANCTL.UI.HELP.CHECK_HASHES_STRUCTURE_AND_SQLITE": (
        "Check hashes, structure and SQLite.",
        "Comprueba hashes, estructura y SQLite.",
    ),
    "LANCTL.UI.HELP.SELECT_THE_VLF_PROJECT_THAT_RECEIVES_THE_AUDIT": (
        "Select the VLF project that receives the audit.",
        "Selecciona el proyecto VLF que recibirá la auditoría.",
    ),
    "LANCTL.UI.HELP.LIST_INTERNAL_CONTENTS_WITHOUT_EXTRACTING_THEM": (
        "List internal contents without extracting them.",
        "Lista el contenido interno sin extraerlo.",
    ),
    "LANCTL.UI.HELP.QUERY_OR_CONFIGURE_AN_ELEMENT_S_PROTOCOL": (
        "Query or configure an element's protocol.",
        "Consulta o configura un protocolo de un elemento.",
    ),
    "LANCTL.UI.HELP.QUERY_OR_CHANGE_THE_PROTOCOL": (
        "Query or change the protocol.",
        "Consulta o modifica el protocolo.",
    ),
    "LANCTL.UI.HELP.PROTOCOL_TO_CONFIGURE": (
        "Protocol to configure.",
        "Protocolo que se configura.",
    ),
    "LANCTL.UI.HELP.REMOTE_PORT": ("Remote port.", "Puerto remoto."),
    "LANCTL.UI.HELP.DEVICE_DRIVER": ("Device driver.", "Controlador del dispositivo."),
    "LANCTL.UI.HELP.ALLOWED_HOST_KEY_ALGORITHM_MAY_BE_REPEATED": (
        "Allowed host-key algorithm; may be repeated.",
        "Algoritmo de clave de host permitido; se puede repetir.",
    ),
    "LANCTL.UI.HELP.KEY_EXCHANGE_ALGORITHM_MAY_BE_REPEATED": (
        "Key-exchange algorithm; may be repeated.",
        "Algoritmo de intercambio de claves; se puede repetir.",
    ),
    "LANCTL.UI.HELP.REUSABLE_SSH_PROFILE": ("Reusable SSH profile.", "Perfil SSH reutilizable."),
    "LANCTL.UI.HELP.OPEN_LANWIRE_OR_RUN_ONE_OF_ITS_COMMANDS_ON_THE_SHARED_PHYSICAL_DATABASE": (
        "Open LANWIRE or run one of its commands on the shared physical database.",
        "Abre LANWIRE o ejecuta uno de sus comandos sobre la base física compartida.",
    ),
    "LANCTL.UI.HELP.OPEN_LANWIRE_IN_A_SEPARATE_CONSOLE_EVEN_WHEN_ARGUMENTS_ARE_PROVIDED": (
        "Open LANWIRE in a separate console even when arguments are provided.",
        "Abre LANWIRE en una consola independiente incluso si se indican argumentos.",
    ),
    "LANCTL.UI.HELP.SHOW_THE_COMMON_LANWIRE_VERSION_AND_EXIT": (
        "Show the common LANWIRE version and exit.",
        "Muestra la versión común de LANWIRE y termina.",
    ),
    "LANCTL.UI.HELP.SELECT_AN_ALTERNATIVE_PHYSICAL_IDF_DATABASE": (
        "Select an alternative physical IDF database.",
        "Selecciona una base física IDF alternativa.",
    ),
    "LANCTL.UI.HELP.OPEN_THE_LANWIRE_TUI": (
        "Open the LANWIRE TUI.",
        "Abre la interfaz TUI de LANWIRE.",
    ),
    "LANCTL.UI.HELP.ARGUMENTS_FORWARDED_TO_LANWIRE_FOR_EXAMPLE_LIST": (
        "Arguments forwarded to LANWIRE, for example: list.",
        "Argumentos enviados a LANWIRE, por ejemplo: list.",
    ),
    "LANCTL.UI.HELP.ROUTER_TR_064_PORT": ("Router TR-064 port.", "Puerto TR-064 del router."),
    "LANCTL.UI.HELP.MAXIMUM_TIMEOUT_IN_SECONDS": (
        "Maximum timeout in seconds.",
        "Tiempo máximo de espera en segundos.",
    ),
    "LANCTL.UI.HELP.QUERY_AND_CONFIGURE_THE_GATEWAY_THROUGH_TR_064": (
        "Query and configure the gateway through TR-064.",
        "Consulta y configura el gateway mediante TR-064.",
    ),
    "LANCTL.UI.HELP.DOWNLOAD_RELEVANT_LAN_AND_DHCP_SETTINGS_FOR_CONFIGURATION": (
        "Download relevant LAN and DHCP settings for configuration.",
        "Descarga las opciones LAN y DHCP interesantes para configuración.",
    ),
    "LANCTL.UI.HELP.LEGACY_ALIAS_FOR_GATEWAY_DOWNLOADSETTINGS": (
        "Legacy alias for “GATEWAY downloadSettings”.",
        "Alias heredado de «GATEWAY downloadSettings».",
    ),
    "LANCTL.UI.HELP.ROUTER_IP_MAC_OR_ALIAS": (
        "Router IP, MAC or alias.",
        "IP, MAC o alias del router.",
    ),
    "LANCTL.UI.HELP.CHECK_ONCE_WHETHER_AN_ELEMENT_RESPONDS_TO_PING_OR_ARP": (
        "Check once whether an element responds to PING or ARP.",
        "Comprueba puntualmente si un elemento responde por PING o ARP.",
    ),
    "LANCTL.UI.HELP.DIAGNOSE_A_SINGLE_ELEMENT_WITHOUT_CHANGING_THE_DATABASE_PING_TESTS_ICMP_ARP_PERFORMS_AN_ACTIVE_": (
        "Diagnose a single element without changing the database. PING tests ICMP; ARP performs an active LAN query; AUTO combines both methods.",
        "Diagnostica un único elemento sin modificar la base de datos. PING prueba ICMP; ARP realiza una consulta activa en la LAN; AUTO combina ambos métodos.",
    ),
    "LANCTL.UI.HELP.IP_MAC_ALIAS_OR_REGISTERED_NAME": (
        "IP, MAC, alias or registered name.",
        "IP, MAC, alias o nombre registrado.",
    ),
    "LANCTL.UI.HELP.LOOKUP_METHOD_AUTO_PING_OR_ARP_DEFAULT_AUTO": (
        "Lookup method: auto, ping or arp (default: auto).",
        "Buscador utilizado: auto, ping o arp (por defecto: auto).",
    ),
    "LANCTL.UI.HELP.USE_ONLY_ONE_ICMP_REQUEST": (
        "Use only one ICMP request.",
        "Usa únicamente una solicitud ICMP.",
    ),
    "LANCTL.UI.HELP.USE_ONLY_ONE_ACTIVE_ARP_REQUEST": (
        "Use only one active ARP request.",
        "Usa únicamente una solicitud ARP activa.",
    ),
    "LANCTL.UI.HELP.MAXIMUM_TIMEOUT_PER_CHECK_IN_SECONDS": (
        "Maximum timeout per check, in seconds.",
        "Tiempo máximo de cada comprobación, en segundos.",
    ),
    "LANCTL.UI.HELP.RETURN_DIAGNOSTICS_AS_JSON": (
        "Return diagnostics as JSON.",
        "Devuelve el diagnóstico como JSON.",
    ),
    "LANCTL.UI.HELP.ASSIGN_AN_ELEMENT_S_CNF_STATE_BY_IP_MAC_OR_ALIAS": (
        "Assign an element's CNF state by IP, MAC or alias.",
        "Asigna el estado CNF de un elemento por IP, MAC o alias.",
    ),
    "LANCTL.UI.HELP.O_OK_X_UNKNOWN_UNRECOGNIZED_S_MARKED_OR_F_FIXED_WITHOUT_A_VALUE_RELEASE_F_AND_RESTORE_O": (
        "O (OK), X (UNKNOWN), - (UNRECOGNIZED), S (MARKED) or F (FIXED). Without a value, release F and restore O.",
        "O (OK), X (UNKNOWN), - (UNRECOGNIZED), S (MARKED) o F (FIXED). Sin valor libera F y restaura O.",
    ),
    "LANCTL.UI.HELP.QUERY_STRUCTURED_EVENTS_FROM_THE_ACTIVE_VLF_PROJECT": (
        "Query structured events from the active VLF project.",
        "Consulta eventos estructurados del proyecto VLF activo.",
    ),
    "LANCTL.UI.HELP.DEVICEID_ALIAS_NAME_MAC_CURRENT_OR_HISTORICAL_IP": (
        "DeviceId, alias, name, MAC, current or historical IP.",
        "DeviceId, alias, nombre, MAC, IP actual o histórica.",
    ),
    "LANCTL.UI.HELP.INCLUDE_GENERAL_EVENTS_FROM_THE_ENTIRE_LAN": (
        "Include general events from the entire LAN.",
        "Incluye eventos generales de toda la LAN.",
    ),
    "LANCTL.UI.HELP.IN_THE_INTERACTIVE_CLI_SHOW_SESSION_COMMANDS": (
        "In the interactive CLI, show session commands.",
        "En CLI interactiva muestra los comandos de la sesión.",
    ),
    "LANCTL.UI.HELP.LIMIT_THE_QUERY_TO_THE_CURRENT_LOCAL_DAY": (
        "Limit the query to the current local day.",
        "Limita la consulta al día local actual.",
    ),
    "LANCTL.UI.HELP.START_DATE_YYYY_MM_DD": ("Start date YYYY-MM-DD.", "Fecha inicial YYYY-MM-DD."),
    "LANCTL.UI.HELP.END_DATE_YYYY_MM_DD": ("End date YYYY-MM-DD.", "Fecha final YYYY-MM-DD."),
    "LANCTL.UI.HELP.CANONICAL_TYPE_MAY_BE_REPEATED": (
        "Canonical type; may be repeated.",
        "Tipo canónico; se puede repetir.",
    ),
    "LANCTL.UI.HELP.FILTER_BY_SOURCE": ("Filter by source.", "Filtra por origen."),
    "LANCTL.UI.HELP.FILTER_BY_RESULT": ("Filter by result.", "Filtra por resultado."),
    "LANCTL.UI.HELP.SHOW_ERRORS_ONLY": ("Show errors only.", "Muestra únicamente errores."),
    "LANCTL.UI.HELP.SEARCH_SAFE_TEXT": ("Search safe text.", "Busca texto seguro."),
    "LANCTL.UI.HELP.MAXIMUM_NUMBER_OF_EVENTS_1_10000": (
        "Maximum number of events (1..10000).",
        "Máximo de eventos (1..10000).",
    ),
    "LANCTL.UI.HELP.DESCENDING_ORDER": ("Descending order.", "Orden descendente."),
    "LANCTL.UI.HELP.OUTPUT_FORMAT": ("Output format.", "Formato de salida."),
    "LANCTL.UI.HELP.PLAN_FILTERED_REMAPPED_AND_CLASSIFIED_CISCO_COMMANDS": (
        "Plan filtered, remapped and classified Cisco commands.",
        "Planifica comandos Cisco filtrados, remapeados y clasificados.",
    ),
    "LANCTL.UI.HELP.SWITCH_IP_MAC_OR_ALIAS": (
        "Switch IP, MAC or alias.",
        "IP, MAC o alias del switch.",
    ),
    "LANCTL.UI.HELP.CISCO_PROFILE_THAT_REMAPS_PORTS": (
        "Cisco profile that remaps ports.",
        "Perfil Cisco que remapea los puertos.",
    ),
    "LANCTL.UI.HELP.JSON_FILE_CONTAINING_CISCO_PROFILES": (
        "JSON file containing Cisco profiles.",
        "Archivo JSON que contiene los perfiles Cisco.",
    ),
    "LANCTL.UI.HELP.SHOW_THE_PLAN_ONLY": ("Show the plan only.", "Solo muestra el plan."),
    "LANCTL.UI.HELP.CONFIRM_CHANGES_WITHOUT_ASKING": (
        "Confirm changes without asking.",
        "Confirma cambios sin preguntar.",
    ),
    "LANCTL.UI.HELP.MANAGED_CISCO_ACTION_TO_PLAN": (
        "Managed Cisco action to plan.",
        "Acción Cisco gestionada que se quiere planificar.",
    ),
    "LANCTL.UI.HELP.OPEN_AN_ELEMENT_WITH_A_PROTOCOL_APPROPRIATE_CLIENT": (
        "Open an element with a protocol-appropriate client.",
        "Abre un elemento con un cliente acorde al protocolo.",
    ),
    "LANCTL.UI.HELP.PROTOCOL_OR_AUTOMATIC_DETECTION": (
        "Protocol or automatic detection.",
        "Protocolo o detección automática.",
    ),
    "LANCTL.UI.HELP.ALTERNATIVE_PORT": ("Alternative port.", "Puerto alternativo."),
    "LANCTL.UI.HELP.HTTP_FTP_RTSP_PATH_OR_SMB_RESOURCE": (
        "HTTP/FTP/RTSP path or SMB resource.",
        "Ruta HTTP/FTP/RTSP o recurso SMB.",
    ),
    "LANCTL.UI.HELP.RADMIN_CONNECTION_MODE": (
        "Radmin connection mode.",
        "Modo de conexión Radmin.",
    ),
    "LANCTL.UI.HELP.INTERMEDIATE_RADMIN_SERVER_HOST_PORT": (
        "Intermediate Radmin server HOST:PORT.",
        "Servidor Radmin intermedio HOST:PUERTO.",
    ),
    "LANCTL.UI.HELP.OPEN_FULL_SCREEN_CONTROL_OR_VIEW": (
        "Open full-screen control or view.",
        "Abre control o vista a pantalla completa.",
    ),
    "LANCTL.UI.HELP.RADMIN_COLOR_DEPTH_1_2_4_8_16_OR_24_BITS": (
        "Radmin color depth (1, 2, 4, 8, 16 or 24 bits).",
        "Profundidad de color de Radmin (1, 2, 4, 8, 16 o 24 bits).",
    ),
    "LANCTL.UI.HELP.MAXIMUM_SCREEN_UPDATES_PER_SECOND_1_120": (
        "Maximum screen updates per second (1-120).",
        "Máximo de actualizaciones de pantalla por segundo (1-120).",
    ),
    "LANCTL.UI.HELP.RADMIN_RPB_PHONEBOOK_PATH": (
        "Radmin .rpb phonebook path.",
        "Ruta de phonebook Radmin .rpb.",
    ),
    "LANCTL.UI.HELP.ENTRY_IDENTIFIER_WITHIN_THE_RADMIN_PHONEBOOK": (
        "Entry identifier within the Radmin phonebook.",
        "Identificador de entrada dentro del phonebook de Radmin.",
    ),
    "LANCTL.UI.HELP.SHOW_THE_TARGET_WITHOUT_OPENING_IT": (
        "Show the target without opening it.",
        "Muestra el destino sin abrirlo.",
    ),
    "LANCTL.UI.HELP.GENERATE_A_REPRODUCIBLE_WALKTHROUGH_WITHOUT_DEPENDING_ON_A_REAL_NETWORK": (
        "Generate a reproducible walkthrough without depending on a real network.",
        "Genera un recorrido reproducible sin depender de una red real.",
    ),
    "LANCTL.UI.HELP.CREATE_INVENTORY_VLF_PROJECT_EVIDENCE_MONITORING_AND_A_DEMONSTRATION_REPORT_ISOLATED_FROM_USER_": (
        "Create inventory, VLF project, evidence, monitoring and a demonstration report isolated from user data.",
        "Crea inventario, proyecto VLF, evidencias, monitorización y un informe de demostración aislados de los datos del usuario.",
    ),
    "LANCTL.UI.HELP.DIRECTORY_FOR_THE_PROJECT_AND_REPORT": (
        "Directory for the project and report.",
        "Directorio donde se guardará el proyecto y el informe.",
    ),
    "LANCTL.UI.HELP.REPLACE_A_PREVIOUS_DEMO": (
        "Replace a previous demo.",
        "Reemplaza una demo anterior.",
    ),
    "LANCTL.UI.HELP.EXPORTED_REPORT_FORMAT": (
        "Exported report format.",
        "Formato del informe exportado.",
    ),
    "LANCTL.UI.HELP.REPRODUCIBLE_PRESENTATION_WALKTHROUGH": (
        "Reproducible presentation walkthrough",
        "Recorrido reproducible para presentación",
    ),
    "LANCTL.UI.HELP.INSPECT_A_SINGLE_LAN_ELEMENT_IN_DEPTH": (
        "Inspect a single LAN element in depth.",
        "Inspecciona en profundidad un único elemento de la LAN.",
    ),
    "LANCTL.UI.HELP.RESOLVE_AN_ELEMENT_BY_IP_MAC_OR_ALIAS_AND_CHECK_IDENTITY_AVAILABILITY_AND_TCP_PORTS_DOES_NOT_MO": (
        "Resolve an element by IP, MAC or alias and check identity, availability and TCP ports. Does not modify the device.",
        "Resuelve un elemento por IP, MAC o alias y comprueba identidad, disponibilidad y puertos TCP. No modifica el dispositivo.",
    ),
    "LANCTL.UI.HELP.IP_MAC_OR_ALIAS_REGISTERED_IN_LANCTL": (
        "IP, MAC or alias registered in LANCTL.",
        "IP, MAC o alias registrado en LANCTL.",
    ),
    "LANCTL.UI.HELP.PORTS_OR_RANGES_22_80_443_8000_8100_DEFAULT_COMMON": (
        "Ports or ranges: 22,80,443,8000-8100 (default: common).",
        "Puertos o rangos: 22,80,443,8000-8100 (por defecto: common).",
    ),
    "LANCTL.UI.HELP.EXPLICITLY_AUTHORIZE_A_TCP_1_65535_SCAN": (
        "Explicitly authorize a TCP 1-65535 scan.",
        "Autoriza explícitamente el escaneo TCP 1-65535.",
    ),
    "LANCTL.UI.HELP.MAXIMUM_TIMEOUT_PER_CONNECTION_IN_SECONDS": (
        "Maximum timeout per connection, in seconds.",
        "Tiempo máximo por conexión, en segundos.",
    ),
    "LANCTL.UI.HELP.MAXIMUM_NUMBER_OF_CONCURRENT_CONNECTIONS": (
        "Maximum number of concurrent connections.",
        "Número máximo de conexiones simultáneas.",
    ),
    "LANCTL.UI.HELP.READ_PASSIVE_BANNERS_DO_NOT_SEND_PROTOCOL_SPECIFIC_PROBES": (
        "Read passive banners; do not send protocol-specific probes.",
        "Lee banners pasivos; no envía sondas específicas de protocolo.",
    ),
    "LANCTL.UI.HELP.RECOGNIZE_SERVICES_AND_INFER_DEVICE_TYPE_FROM_EVIDENCE": (
        "Recognize services and infer device type from evidence.",
        "Reconoce servicios y deduce el tipo de dispositivo con evidencias.",
    ),
    "LANCTL.UI.HELP.JSON_OUTPUT": ("JSON output.", "Salida JSON."),
    "LANCTL.UI.HELP.ASSOCIATE_ENCRYPTED_CREDENTIALS_WITH_AN_ELEMENT_AND_PROTOCOL": (
        "Associate encrypted credentials with an element and protocol.",
        "Asocia credenciales cifradas a un elemento y protocolo.",
    ),
    "LANCTL.UI.HELP.CREDENTIAL_OPERATION": (
        "Credential operation.",
        "Operación sobre la credencial.",
    ),
    "LANCTL.UI.HELP.PROTOCOL_FOR_EXAMPLE_TR_064": (
        "Protocol, for example tr-064.",
        "Protocolo, por ejemplo tr-064.",
    ),
    "LANCTL.UI.HELP.REMOTE_USERNAME": ("Remote username.", "Nombre de usuario remoto."),
    "LANCTL.UI.HELP.SCAN_ACTIVE_HOSTS_WITHOUT_READING_OR_SAVING_ANY_INVENTORY": (
        "Scan active hosts without reading or saving any inventory.",
        "Escanea activos sin leer ni guardar ningún inventario.",
    ),
    "LANCTL.UI.HELP.PERFORM_ACTUAL_DISCOVERY_IN_AN_ISOLATED_IN_MEMORY_SESSION_DOES_NOT_OPEN_MODIFY_OR_SAVE_PROJECTS": (
        "Perform actual discovery in an isolated in-memory session. Does not open, modify or save projects or device databases.",
        "Ejecuta el descubrimiento real en una sesión aislada en memoria. No abre, modifica ni guarda proyectos o bases de dispositivos.",
    ),
    "LANCTL.UI.HELP.CIDR_RANGE_TO_EXPLORE_ONLY_DURING_THIS_EXECUTION": (
        "CIDR range to explore only during this execution.",
        "Rango CIDR que se explorará solo durante esta ejecución.",
    ),
    "LANCTL.UI.HELP.RESOLVE_NAMES_WITHOUT_STORING_THEM": (
        "Resolve names without storing them.",
        "Resuelve nombres sin almacenarlos.",
    ),
    "LANCTL.UI.HELP.OPTIONAL_TCP_PORTS_FOR_EXAMPLE_22_80_443": (
        "Optional TCP ports, for example 22,80,443.",
        "Puertos TCP opcionales, por ejemplo 22,80,443.",
    ),
    "LANCTL.UI.HELP.RETURN_THE_SESSION_AS_JSON": (
        "Return the session as JSON.",
        "Devuelve la sesión como JSON.",
    ),
    "LANCTL.UI.HELP.CONCURRENT_PROBES": ("Concurrent probes.", "Sondeos simultáneos."),
    "LANCTL.UI.HELP.BASE_TIMEOUT_PER_PROBE_IN_SECONDS": (
        "Base timeout per probe, in seconds.",
        "Tiempo máximo base por sondeo, en segundos.",
    ),
    "LANCTL.UI.HELP.DEFENSIVE_LIMIT_ON_AUTHORIZED_ADDRESSES": (
        "Defensive limit on authorized addresses.",
        "Límite defensivo de direcciones autorizadas.",
    ),
    "LANCTL.UI.HELP.ADDRESS_EXPLORATION_ORDER": (
        "Address exploration order.",
        "Orden de exploración de las direcciones.",
    ),
    "LANCTL.UI.HELP.RESOLVE_AN_ALIAS_IP_OR_MAC_TO_DEVICE_DATA": (
        "Resolve an alias, IP or MAC to device data.",
        "Resuelve un alias, una IP o una MAC a los datos del dispositivo.",
    ),
    "LANCTL.UI.HELP.DEVICE_ALIAS_IP_OR_MAC": (
        "Device alias, IP or MAC.",
        "Alias, IP o MAC del dispositivo.",
    ),
    "LANCTL.UI.HELP.RETURNED_FIELD_DEFAULT_IP": (
        "Returned field (default: ip).",
        "Dato devuelto (por defecto: ip).",
    ),
    "LANCTL.UI.HELP.RETURN_THE_COMPLETE_RECORD_AS_JSON": (
        "Return the complete record as JSON.",
        "Devuelve el registro completo como JSON.",
    ),
    "LANCTL.UI.HELP.WAKE_DEVICES_THROUGH_WAKE_ON_LAN_AND_RUN_SAFE_SEQUENCES": (
        "Wake devices through Wake-on-LAN and run safe sequences.",
        "Enciende equipos mediante Wake-on-LAN y ejecuta secuencias seguras.",
    ),
    "LANCTL.UI.HELP.NAME_WAKEUP_STATUS_SHUTDOWN_RESTART_SLEEP_HIBERNATE_CONFIGURE_OR_SEQUENCE": (
        "NAME [wakeup|status|shutdown|restart|sleep|hibernate|configure] or sequence ...",
        "NAME [wakeup|status|shutdown|restart|sleep|hibernate|configure] o sequence ...",
    ),
    "LANCTL.UI.HELP.DIAGNOSE_AND_EXPORT_DATA": (
        "Diagnose and export data.",
        "Diagnostica y exporta datos.",
    ),
    "LANCTL.UI.HELP.VALIDATE_CONFIGURED_STORES": (
        "Validate configured stores.",
        "Valida los almacenes configurados.",
    ),
    "LANCTL.UI.HELP.EXPORT_DATA_WITH_VERIFIABLE_HASHES": (
        "Export data with verifiable hashes.",
        "Exporta datos con hashes verificables.",
    ),
    "LANCTL.UI.HELP.VERIFY_AN_EXPORT_WITHOUT_IMPORTING_IT": (
        "Verify an export without importing it.",
        "Verifica una exportación sin importarla.",
    ),
    "LANCTL.UI.HELP.IMPORT_VERIFIED_DATA": ("Import verified data.", "Importa datos verificados."),
    "LANCTL.UI.HELP.RESTORE_A_VALIDATED_STORE_BACKUP": (
        "Restore a validated store backup.",
        "Restaura un backup validado del almacén.",
    ),
    "LANCTL.UI.HELP.STORE_TO_RESTORE": ("Store to restore.", "Almacén que se restaura."),
    "LANCTL.UI.HELP.CONFIRM_DATA_REPLACEMENT": (
        "Confirm data replacement.",
        "Confirma la sustitución de datos.",
    ),
    "LANCTL.UI.HELP.OUTPUT_DIAGNOSTICS_AS_JSON": (
        "Output diagnostics as JSON.",
        "Emite el diagnóstico como JSON.",
    ),
    "LANCTL.UI.HELP.CONFIGURE_CHECK_OR_OPEN_RADMIN_VIEWER": (
        "Configure, check or open Radmin Viewer.",
        "Configura, comprueba o abre Radmin Viewer.",
    ),
    "LANCTL.UI.HELP.PER_DEVICE_PATH_USE_AUTO_FOR_AUTOMATIC_DETECTION": (
        "Per-device path; use 'auto' for automatic detection.",
        "Ruta por dispositivo; usa 'auto' para detección automática.",
    ),
    "LANCTL.UI.HELP.INTERMEDIATE_SERVER_HOST_PORT": (
        "Intermediate server HOST:PORT.",
        "Servidor intermedio HOST:PUERTO.",
    ),
    "LANCTL.UI.HELP.RADMIN_MANAGED_RPB_PHONEBOOK": (
        "Radmin-managed .rpb phonebook.",
        "Phonebook .rpb administrado por Radmin.",
    ),
    "LANCTL.UI.HELP.DISCOVER_AND_OPEN_WINDOWS_SMB_RESOURCES": (
        "Discover and open Windows SMB resources.",
        "Descubre y abre recursos SMB de Windows.",
    ),
    "LANCTL.UI.HELP.SERVER_DEVICE_NO_ACTION_DEFAULTS_TO_INFO": (
        "Server/device (no action defaults to info).",
        "Servidor/dispositivo (sin acción equivale a info).",
    ),
    "LANCTL.UI.HELP.SCAN_INFO_SHARES_OPEN_PRINTERS_WORKGROUPS_CONNECT_DISCONNECT_STATUS_OR_PRINTER": (
        "scan, info, shares, open, printers, workgroups, connect, disconnect, status or printer.",
        "scan, info, shares, open, printers, workgroups, connect, disconnect, status o printer.",
    ),
    "LANCTL.UI.HELP.SHARED_FOLDER_OR_PRINTER": (
        "Shared folder or printer.",
        "Carpeta o impresora compartida.",
    ),
    "LANCTL.UI.HELP.PRINTER_ACTION": ("Printer action.", "Acción sobre la impresora."),
    "LANCTL.UI.HELP.EXAMINE_THE_ENTIRE_LANCTL_INVENTORY": (
        "Examine the entire LANCTL inventory.",
        "Examina todo el inventario LANCTL.",
    ),
    "LANCTL.UI.HELP.LIMIT_THE_SCAN_TO_A_LANCTL_GROUP": (
        "Limit the scan to a LANCTL group.",
        "Limita el escaneo a un grupo LANCTL.",
    ),
    "LANCTL.UI.HELP.TCP_PROBE_TIMEOUT": ("TCP probe timeout.", "Tiempo máximo del probe TCP."),
    "LANCTL.UI.HELP.MAXIMUM_NUMBER_OF_CONCURRENT_PROBES": (
        "Maximum number of concurrent probes.",
        "Número máximo de probes concurrentes.",
    ),
    "LANCTL.UI.HELP.DO_NOT_LOAD_ASSOCIATED_CREDENTIALS": (
        "Do not load associated credentials.",
        "No carga credenciales asociadas.",
    ),
    "LANCTL.UI.HELP.INCLUDE_ADMINISTRATIVE_AND_SPECIAL_RESOURCES": (
        "Include administrative and special resources.",
        "Incluye recursos administrativos y especiales.",
    ),
    "LANCTL.UI.HELP.SHOW_THE_PLAN_WITHOUT_AUTHENTICATING_OPENING_OR_CHANGING_ANYTHING": (
        "Show the plan without authenticating, opening or changing anything.",
        "Muestra el plan sin autenticar, abrir ni mutar.",
    ),
    "LANCTL.UI.HELP.CONFIRM_A_PRINTER_CONNECTION": (
        "Confirm a printer connection.",
        "Confirma una conexión de impresora.",
    ),
    "LANCTL.UI.HELP.OUTPUT_STRUCTURED_JSON": (
        "Output structured JSON.",
        "Emite JSON estructurado.",
    ),
    "LANCTL.UI.HELP.INVENTORY_JSON_FILE": ("Inventory JSON file.", "Archivo JSON del inventario."),
    "LANCTL.UI.HELP.DPAPI_CREDENTIAL_STORE": (
        "DPAPI credential store.",
        "Almacén DPAPI de credenciales.",
    ),
    "LANCTL.UI.HELP.PLUGIN_OBSERVATIONS_DIRECTORY": (
        "Plugin observations directory.",
        "Directorio de observaciones de plugins.",
    ),
    "LANCTL.UI.HELP.MANAGE_SIMULATED_LANS_WITHOUT_REAL_TRAFFIC": (
        "Manage simulated LANs without real traffic.",
        "Gestiona redes LAN simuladas sin tráfico real.",
    ),
    "LANCTL.UI.HELP.GENERATE_A_REPRODUCIBLE_SCENARIO": (
        "Generate a reproducible scenario.",
        "Genera un escenario reproducible.",
    ),
    "LANCTL.UI.HELP.SCENARIO_NAME": ("Scenario name.", "Nombre del escenario."),
    "LANCTL.UI.HELP.VIRTUAL_IPV4_NETWORK": ("Virtual IPv4 network.", "Red IPv4 virtual."),
    "LANCTL.UI.HELP.DEVICE_PROFILE": ("Device profile.", "Perfil de dispositivos."),
    "LANCTL.UI.HELP.NUMBER_OF_DEVICES": ("Number of devices.", "Cantidad de dispositivos."),
    "LANCTL.UI.HELP.REPRODUCIBLE_SEED": ("Reproducible seed.", "Semilla reproducible."),
    "LANCTL.UI.HELP.ACTIVE_PERCENTAGE": ("Active percentage.", "Porcentaje activo."),
    "LANCTL.UI.HELP.DHCP_PERCENTAGE": ("DHCP percentage.", "Porcentaje DHCP."),
    "LANCTL.UI.HELP.SCENARIO_EVOLUTION": ("Scenario evolution.", "Evolución del escenario."),
    "LANCTL.UI.HELP.EXPLICITLY_ACTIVATE_A_VIRTUAL_SCENARIO": (
        "Explicitly activate a virtual scenario.",
        "Activa explícitamente un escenario virtual.",
    ),
    "LANCTL.UI.HELP.VALIDATE_A_SCENARIO": ("Validate a scenario.", "Valida un escenario."),
    "LANCTL.UI.HELP.EXPORT_A_SCENARIO": ("Export a scenario.", "Exporta un escenario."),
    "LANCTL.UI.HELP.DESTINATION_FILE_STDOUT_IF_OMITTED": (
        "Destination file; stdout if omitted.",
        "Archivo de destino; stdout si se omite.",
    ),
    "LANCTL.UI.HELP.IMPORT_A_JSON_SCENARIO": (
        "Import a JSON scenario.",
        "Importa un escenario JSON.",
    ),
    "LANCTL.UI.HELP.JSON_FILE": ("JSON file.", "Archivo JSON."),
    "LANCTL.UI.HELP.MANUALLY_CREATE_A_VIRTUAL_NETWORK": (
        "Manually create a virtual network.",
        "Crea manualmente una red virtual.",
    ),
    "LANCTL.UI.HELP.CREATE_AN_EMPTY_SCENARIO": (
        "Create an empty scenario.",
        "Crea un escenario vacío.",
    ),
    "LANCTL.UI.HELP.VIRTUAL_CIDR": ("Virtual CIDR.", "CIDR virtual."),
    "LANCTL.UI.HELP.EDIT_SIMULATED_DEVICES": (
        "Edit simulated devices.",
        "Edita dispositivos simulados.",
    ),
    "LANCTL.UI.HELP.ADD_A_DEVICE": ("Add a device.", "Añade un dispositivo."),
    "LANCTL.UI.HELP.SCENARIO": ("Scenario.", "Escenario."),
    "LANCTL.UI.HELP.SIMULATED_IPV4": ("Simulated IPv4.", "IPv4 simulada."),
    "LANCTL.UI.HELP.SIMULATED_MAC": ("Simulated MAC.", "MAC simulada."),
    "LANCTL.UI.HELP.ALIAS": ("Alias.", "Alias."),
    "LANCTL.UI.HELP.NAME": ("Name.", "Nombre."),
    "LANCTL.UI.HELP.CREATE_IT_INACTIVE": ("Create it inactive.", "Lo crea inactivo."),
    "LANCTL.UI.HELP.DELETE_A_DEVICE": ("Delete a device.", "Elimina un dispositivo."),
    "LANCTL.UI.HELP.ID_IP_MAC_OR_ALIAS": ("ID, IP, MAC or alias.", "ID, IP, MAC o alias."),
    "LANCTL.UI.HELP.ADVANCE_THE_CLOCK_AND_APPLY_PENDING_EVENTS": (
        "Advance the clock and apply pending events.",
        "Avanza el reloj y aplica eventos pendientes.",
    ),
    "LANCTL.UI.HELP.VIRTUAL_SECONDS": ("Virtual seconds.", "Segundos virtuales."),
    "LANCTL.UI.HELP.QUERY_RECURRING_ELEMENTS_KNOWN_TO_LANCTL": (
        "Query recurring elements known to LANCTL.",
        "Consulta los elementos recurrentes conocidos por LANCTL.",
    ),
    "LANCTL.UI.HELP.SHOW_RECURRING_IDENTITIES_BY_MAC_DOES_NOT_INCLUDE_IP_BECAUSE_IT_CAN_CHANGE_ON_EACH_LAN": (
        "Show recurring identities by MAC. Does not include IP because it can change on each LAN.",
        "Muestra identidades recurrentes por MAC. No incluye IP porque puede cambiar en cada LAN.",
    ),
    "LANCTL.UI.HELP.LIST_ALL_RECURRING_ELEMENTS_WITHOUT_THEIR_IPS": (
        "List all recurring elements without their IPs.",
        "Lista todos los elementos recurrentes sin sus IP.",
    ),
    "LANCTL.UI.HELP.OUTPUT_FORMAT_DEFAULT_TABLE": (
        "Output format (default: table).",
        "Formato de salida (por defecto: table).",
    ),
    "LANCTL.UI.HELP.SAVE_OUTPUT_TO_A_FILE": (
        "Save output to a file.",
        "Guarda la salida en un archivo.",
    ),
    "LANCTL.UI.HELP.SCAN_THE_LAN_AND_SHOW_ACTIVE_AND_HISTORICAL_DEVICES": (
        "Scan the LAN and show active and historical devices.",
        "Escanea la LAN y muestra dispositivos activos e históricos.",
    ),
    "LANCTL.UI.HELP.PERFORM_A_BASIC_IP_MAC_SCAN_UPDATE_THE_DATABASE_BY_MAC_AND_ALSO_SHOW_UNDETECTED_DEVICES": (
        "Perform a basic IP/MAC scan, update the database by MAC and also show undetected devices.",
        "Realiza un escaneo básico de IP/MAC, actualiza la base de datos por MAC y muestra también los equipos no detectados.",
    ),
    "LANCTL.UI.HELP.CIDR_NETWORK_DETECTS_THE_LAN_AS_24_BY_DEFAULT": (
        "CIDR network. Detects the LAN as /24 by default.",
        "Red CIDR. Por defecto detecta la LAN como /24.",
    ),
    "LANCTL.UI.HELP.LOCAL_IPV4_SOURCE_OR_INTERFACE_ID_USES_ITS_ACTUAL_MASK_ICMP_ARP_ONLY_WITHOUT_DNS_OR_EXTERNAL_DI": (
        "Local IPv4 source or interface ID; uses its actual mask. ICMP/ARP only, without DNS or external discovery.",
        "Origen IPv4 local o ID de interfaz; usa su máscara real. Solo ICMP/ARP, sin DNS ni descubridores externos.",
    ),
    "LANCTL.UI.HELP.LIST_RECURRING_ELEMENTS_WITHOUT_SCANNING_THE_LAN_OR_SHOWING_IP": (
        "List recurring elements without scanning the LAN or showing IP.",
        "Lista los elementos recurrentes sin escanear la LAN ni mostrar IP.",
    ),
    "LANCTL.UI.HELP.COMPOSABLE_QUERY_FOR_EXAMPLE_ACTIVE_AND_GROUP_IOT_AND_VENDOR_AMAZON": (
        'Composable query, for example: "active and group=IOT and vendor~Amazon".',
        'Consulta combinable, por ejemplo: "active and group=IOT and vendor~Amazon".',
    ),
    "LANCTL.UI.HELP.CONCURRENT_CHECKS": ("Concurrent checks.", "Comprobaciones simultáneas."),
    "LANCTL.UI.HELP.BASE_TIMEOUT_IN_SECONDS_PER_OPERATION_AND_HOST_THE_PROFILE_MAY_ADJUST_IT": (
        "Base timeout in seconds per operation and host; the profile may adjust it.",
        "Timeout base en segundos por operación y host; el perfil puede ajustarlo.",
    ),
    "LANCTL.UI.HELP.IP_PROBE_ORDER_ASCENDING_DESCENDING_OR_RANDOM": (
        "IP probe order: ascending, descending or random.",
        "Orden de sondeo de IP: ascending, descending o random.",
    ),
    "LANCTL.UI.HELP.INCLUDE_ACTIVE_HOSTS_EVEN_IF_THEIR_MAC_IS_NOT_YET_KNOWN": (
        "Include active hosts even if their MAC is not yet known.",
        "Incluye hosts activos aunque todavía no tengan MAC.",
    ),
    "LANCTL.UI.HELP.RESOLVE_AND_SAVE_DNS_NAMES_OF_DETECTED_ELEMENTS": (
        "Resolve and save DNS names of detected elements.",
        "Resuelve y guarda nombres DNS de los elementos detectados.",
    ),
    "LANCTL.UI.HELP.MAXIMUM_HOSTS_ALLOWED_IN_A_SCAN": (
        "Maximum hosts allowed in a scan.",
        "Máximo de hosts permitido en un escaneo.",
    ),
    "LANCTL.UI.HELP.METHOD_ICMP_ACTIVE_ARP_OR_HYBRID_DEFAULT_FROM_SETTINGS": (
        "Method: icmp, active arp or hybrid (default from settings).",
        "Método: icmp, arp activo o hybrid (por defecto según settings).",
    ),
    "LANCTL.UI.HELP.COMPLETE_SCAN_PROFILE_FAST_NORMAL_OR_ACCURATE": (
        "Complete scan profile: fast, normal or accurate.",
        "Perfil completo de escaneo: fast, normal o accurate.",
    ),
    "LANCTL.UI.HELP.FAST_ARP_SCAN": ("Fast ARP scan.", "Escaneo ARP rápido."),
    "LANCTL.UI.HELP.BALANCED_HYBRID_SCAN": (
        "Balanced hybrid scan.",
        "Escaneo híbrido equilibrado.",
    ),
    "LANCTL.UI.HELP.DEEP_SCAN_USING_MULTIPLE_METHODS": (
        "Deep scan using multiple methods.",
        "Escaneo profundo con varios métodos.",
    ),
    "LANCTL.UI.HELP.SHOW_INTERACTIVE_PROGRESS": (
        "Show interactive progress.",
        "Muestra el progreso interactivo.",
    ),
    "LANCTL.UI.HELP.HIDE_PROGRESS": ("Hide progress.", "Oculta el progreso."),
    "LANCTL.UI.HELP.ADD_A_COLUMN_WITH_ICMP_ARP_LOCAL_BASIC_OR_CACHE": (
        "Add a column with ICMP, ARP, LOCAL, BASIC or CACHE.",
        "Añade una columna con ICMP, ARP, LOCAL, BASIC o CACHE.",
    ),
    "LANCTL.UI.HELP.IMPORT_CACHED_ARP_NEIGHBORS_AS_UNVERIFIED_CACHE_THEY_DO_NOT_COUNT_AS_ACTIVE": (
        "Import cached ARP neighbors as unverified CACHE; they do not count as active.",
        "Importa vecinos ARP en caché como CACHE no verificada; no cuentan como activos.",
    ),
    "LANCTL.UI.HELP.ADD_HISTORICAL_METHODS_AND_LAST_SEEN_DATE": (
        "Add historical methods and last-seen date.",
        "Añade los métodos históricos y la fecha de última detección.",
    ),
    "LANCTL.UI.HELP.SHOW_ONLY_DEVICES_ACTIVE_IN_THE_CURRENT_SCAN": (
        "Show only devices active in the current scan.",
        "Muestra solo los dispositivos activos en el escaneo actual.",
    ),
    "LANCTL.UI.HELP.SHOW_ONLY_DEVICES_NOT_CURRENTLY_DETECTED": (
        "Show only devices not currently detected.",
        "Muestra solo los dispositivos no detectados actualmente.",
    ),
    "LANCTL.UI.HELP.COMPACT_VIEW_IP_ALIAS_AND_DESCRIPTION": (
        "Compact view: IP, alias and description.",
        "Vista reducida: IP, alias y descripción.",
    ),
    "LANCTL.UI.HELP.FILTER_BY_CNF_STATE_O_X_S_OR_F": (
        "Filter by CNF state: O, X, -, S or F.",
        "Filtra por estado CNF: O, X, -, S o F.",
    ),
    "LANCTL.UI.HELP.SHOW_ONLY_ELEMENTS_IN_A_GROUP": (
        "Show only elements in a group.",
        "Muestra solo los elementos de un grupo.",
    ),
    "LANCTL.UI.HELP.SHOW_ONLY_IPS_WITHIN_THE_CONFIGURED_DHCP_RANGE": (
        "Show only IPs within the configured DHCP range.",
        "Muestra solo IP incluidas en el rango DHCP configurado.",
    ),
}

CLI_LOCATIONS = {
    "LANCTL.UI.HELP.OPEN_AN_ELEMENT_S_TERMINAL_ACCORDING_TO_ITS_PROTOCOL": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ELEMENT_IP_MAC_OR_ALIAS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PROTOCOL_WHEN_MULTIPLE_TERMINALS_ARE_AVAILABLE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.USE_THE_NATIVE_SSH_CLIENT_WITHOUT_LANCTL_S_COLOR_LAYER": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ELEMENT_JSON_FILE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.QUERY_THE_CATALOG_BY_IDENTIFIER_0EXXXXXXXX": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.STABLE_ERROR_IDENTIFIER": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OUTPUT_THE_RESULT_AS_JSON": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OPEN_SSH_OR_RUN_A_READ_ONLY_SHOW_QUERY": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.IP_MAC_OR_ALIAS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SSH_OPERATION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.FINGERPRINT_OR_REMOTE_COMMAND_DEPENDING_ON_THE_OPERATION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CANDIDATE_IP_FOR_PROBE_FINGERPRINT_WITHOUT_CHANGING_THE_DATABASE": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.MANAGE_UNIFIED_LANCTL_LCP_PLUGINS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_MANIFEST_PERMISSIONS_AND_STATE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.STABLE_PLUGIN_IDENTIFIER": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.VERIFY_AND_INSTALL_A_DISABLED_LCP_PACKAGE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PACKAGE_FILE_WITH_THE_LCP_EXTENSION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.GRANT_PERMISSIONS_AND_ENABLE_A_PLUGIN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.INSTALLED_PLUGIN_IDENTIFIER": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SPECIFIC_PERMISSIONS_TO_GRANT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.GRANT_ALL_REQUESTED_PERMISSIONS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.AUTHORIZE_TRUSTED_CODE_WITHIN_THE_PROCESS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.VERIFY_A_LCP_OR_INSTALLED_PLUGIN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.INSTALLED_IDENTIFIER_OR_PATH_TO_A_LCP_FILE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_REQUESTED_AND_GRANTED_PERMISSIONS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.REVOKE_A_PLUGIN_S_PERMISSIONS_AND_TRUST": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LEAVE_EMPTY_TO_REVOKE_ALL_PERMISSIONS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MANAGE_ED25519_FINGERPRINTS_OF_TRUSTED_LCP_PUBLISHERS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.TRUST_THE_SIGNATURE_CONTAINED_IN_AN_LCP_PACKAGE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SIGNED_AND_VERIFIED_LCP_PACKAGE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DESCRIPTIVE_PUBLISHER_NAME": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.REVOKE_A_PUBLISHER_FINGERPRINT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.FULL_ED25519_SHA_256_FINGERPRINT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LIST_EXTENSIONS_FOR_CLI_TUI_AND_THE_FUTURE_GUI": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.FILTER_BY_UNIFIED_EXTENSION_TYPE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.BUILD_A_LCP_PACKAGE_FROM_A_DIRECTORY": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SOURCE_DIRECTORY_CONTAINING_PLUGIN_INFO": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OUTPUT_LCP_FILE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OVERWRITE_THE_EXISTING_OUTPUT_PACKAGE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ED25519_PEM_PRIVATE_KEY_FOR_SIGNING_THE_LCP": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LIST_INSTALLED_PLUGINS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_THE_BUNDLED_OFFICIAL_CATALOG": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LIST_TRUSTED_PUBLISHERS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.EDIT_ONE_OR_MORE_FIELDS_OF_AN_ELEMENT_IDENTIFIED_BY_IP_MAC_OR_ALIAS": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.FIELD_OR_ACTION_TO_EDIT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.NEW_VALUE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ADD_A_NEW_ELEMENT_USING_ITS_MAC_ADDRESS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ASSIGN_NAME_TO_THE_SPECIFIED_ELEMENT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ASSIGN_AN_IPV4_ADDRESS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ASSIGN_ALIAS_TO_THE_SPECIFIED_ELEMENT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ASSIGN_DESCRIPTION_TO_THE_SPECIFIED_ELEMENT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ASSIGN_THE_CNF_STATE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ASSIGN_A_UNIQUE_IDF_2_5_LETTERS_AND_2_5_DIGITS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ADD_THE_ELEMENT_TO_THE_GROUP": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ENABLE_A_PROTOCOL": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.COMPLETELY_DELETE_THE_SPECIFIED_ELEMENT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.GROUP_JSON_FILE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DELETE_WITHOUT_REQUESTING_CONFIRMATION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.INTERACTIVE_PROGRAM_AND_PROJECT_EDITOR_ORGANIZED_BY_CATEGORY": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LIST_COMMON_AND_CLI_PREFERENCES_BY_CATEGORY_WITH_VALUES_AND_EDITABILITY": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.QUERY_A_SETTING_BY_PATH_FOR_EXAMPLE_IP_WORKERS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CHANGE_A_COMMON_OR_CLI_PREFERENCE_LISTS_AND_BOOLEANS_USE_JSON": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.CONFIGURATION_SCOPE_DEFAULT_PROGRAM": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.FILTER_THE_CATALOG_BY_CATEGORY_FOR_EXAMPLE_NETWORK_OR_MONITOR": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.QUERY_OR_CHANGE_LANCTL_S_PERSISTENT_CONFIGURATION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PREFERRED_INTERFACE_WHEN_OPENING_LANCTL_WITHOUT_ARGUMENTS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CLOSE_THE_MAIN_GUI_WHEN_THE_REQUESTED_LAUNCHER_IS_AVAILABLE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DEFAULT_LAN_RANGE_FOR_EXAMPLE_192_168_1_1_24": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.COLUMNS_DISPLAYED_BY_LIST_SEPARATED_BY_SPACES_OR_COMMAS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MANUAL_DHCP_RANGE_USE_OFF_TO_LEAVE_IT_UNCONFIGURED": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PATH_TO_THE_ENCRYPTED_CREDENTIAL_STORE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DEFAULT_METHOD_USED_BY_LIST": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DEFAULT_LIST_PROFILE_FAST_NORMAL_OR_ACCURATE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ENABLE_OR_DISABLE_INTERACTIVE_PROGRESS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ENABLE_OR_DISABLE_SERVICE_RECOGNITION_IN_SCAN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DISCONNECTED_DEVICE_PERSISTENCE_PERMANENT_SESSION_OR_FORGET": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.APPLY_RETENTION_ONLY_TO_CNF_X_UNCONFIRMED_OR_TO_ALL_ALL": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.APPLY_THE_RULE_TO_THE_ENTIRE_LAN_ALL_OR_ONLY_THE_DHCP_RANGE_DHCP": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.DEFAULT_SCAN_CONCURRENCY": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DEFAULT_TIMEOUT_PER_NETWORK_OPERATION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DEFAULT_PROBE_ORDER_ASCENDING_DESCENDING_OR_RANDOM": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MAXIMUM_HOSTS_AUTHORIZED_PER_SCAN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PATH_TO_THE_ELEMENT_INVENTORY": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PATH_TO_THE_PHYSICAL_SQLITE_DATABASE_MANAGED_EXCLUSIVELY_BY_LANWIRE": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.PATH_TO_THE_GROUP_DATABASE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LOG_DIRECTORY": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MINIMUM_ERROREVENT_LEVEL_WRITTEN_TO_THE_LOG_1_INCLUDES_DETAILED_DIAGNOSTICS": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.DEFAULT_FOLDER_FOR_RELATIVE_VLF_PROJECT_NAMES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.VLF_SAVE_POLICY_USE_LIST_TO_QUERY_BUILT_IN_AND_PLUGIN_PROVIDED_OPTIONS": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.INTERVAL_FOR_AUTOMATIC_TIMETOSAVE_IN_MINUTES_MINIMUM_0_1": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ASK_WHETHER_TO_SAVE_AFTER_EACH_INDIVIDUAL_CONSOLE_COMMAND": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ALLOW_COMMAND_CHAINING_WITH_IN_THE_INTERACTIVE_CLI": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ENABLE_OR_DISABLE_AUTOMATIC_CLEANUP_OF_OLD_LOGS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.NUMBER_OF_DAYS_TO_RETAIN_LOG_FILES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ENABLE_RESTRICTED_SSH_ACCESS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LOCAL_IPV4_ADDRESS_FOR_SSH_LISTENING": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.AUTHORIZED_SOURCE_NETWORK": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.REMOTE_SSH_SERVER_PORT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ALLOW_OR_BLOCK_SSH_PASSWORD_AUTHENTICATION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RUN_THE_BACKEND_AS_A_PERSISTENT_SERVICE_OR_USER_PROCESS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DEFAULT_VIEW_FOR_ROOT_FORCED_VIEW": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ASSIGN_A_KEY_TO_A_TUI_ACTION_MAY_BE_REPEATED": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PLACE_THE_CLI_AT_THE_TOP_CLI_TOP_OR_BOTTOM_CLI_BOTTOM": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.VERTICAL_PERCENTAGE_RESERVED_FOR_CLI_LISTELEMENT_RETAINS_AT_LEAST_25": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.COLUMN_WEIGHT_GROUP_15_IP_15CH_AND_MAC_17CH_ARE_FIXED": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.VISIBLE_BOTTOM_BAR_ACTIONS_COMMA_SEPARATED_USE_ALL_FOR_ALL_ACTIONS": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.SHOW_OR_HIDE_A_SPECIFIC_BOTTOM_BAR_ACTION_MAY_BE_REPEATED": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SEARCH_DEVICES_BY_ALIAS_NAME_IP_OR_MAC": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.EXACT_ALIAS_NAME_IP_OR_MAC": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RETURN_THE_COMPLETE_RECORD_AS_JSON_FOR_SCRIPTS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CREATE_EDIT_AND_QUERY_ELEMENT_GROUPS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.GROUP_NAME": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CREATE_THE_GROUP": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DELETE_THE_GROUP": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RENAME_THE_GROUP": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.EDIT_ITS_DESCRIPTION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ADD_IP_MAC_OR_ALIAS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.REMOVE_IP_MAC_OR_ALIAS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LIST_ELEMENTS_BELONGING_TO_THE_GROUP": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CONFIGURE_SECURE_LAN_REMOTE_ACCESS_THROUGH_SSH_AND_HTTPS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.INIT_STATUS_ENABLE_DISABLE_CONFIGURE_USER_ROLE_SESSION_WEB_OR_CERTIFICATE": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.SEPARATE_USER_CREDENTIALS_FROM_THE_PERSISTENT_SERVICE_CREDENTIALS": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.SEPARATE_REMOTE_CONFIGURATION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.REMOTE_USER_STORE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CREATE_UPDATE_AND_INSPECT_LANCTL_VLF_PROJECTS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_THE_ACTIVE_PROJECT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RETURN_JSON": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CREATE_AN_EMPTY_VLF_PROJECT_BY_DEFAULT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OUTPUT_FILE_VLF_IS_APPENDED_IF_MISSING": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.HUMAN_READABLE_PROJECT_NAME": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.GENERAL_DESCRIPTION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PROJECT_AUTHOR": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.HUMAN_READABLE_LAN_NAME": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PHYSICAL_LOCATION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.COMPANY_OR_ORGANIZATION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PERSON_RESPONSIBLE_FOR_THE_LAN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CREATE_THE_PROJECT_BY_EXPLICITLY_COPYING_THE_ACTIVE_INVENTORY_AND_GROUPS": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.OVERWRITE_AN_EXISTING_VLF": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.UPDATE_ACTIVE_DATA_WHILE_PRESERVING_SUPPLEMENTARY_INFORMATION": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.EXISTING_VLF_PROJECT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MANUALLY_SAVE_THE_ACTIVE_VLF_PROJECT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.COPY_A_HISTORICAL_IDF_DATABASE_INTO_THE_ACTIVE_EMPTY_PHYSICAL_PROJECT": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.SOURCE_IDF_DB_DATABASE_PRESERVED_UNCHANGED": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_PROJECT_METADATA": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.VLF_PROJECT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CHECK_HASHES_STRUCTURE_AND_SQLITE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SELECT_THE_VLF_PROJECT_THAT_RECEIVES_THE_AUDIT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LIST_INTERNAL_CONTENTS_WITHOUT_EXTRACTING_THEM": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.QUERY_OR_CONFIGURE_AN_ELEMENT_S_PROTOCOL": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.QUERY_OR_CHANGE_THE_PROTOCOL": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PROTOCOL_TO_CONFIGURE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.REMOTE_PORT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DEVICE_DRIVER": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ALLOWED_HOST_KEY_ALGORITHM_MAY_BE_REPEATED": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.KEY_EXCHANGE_ALGORITHM_MAY_BE_REPEATED": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.REUSABLE_SSH_PROFILE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OPEN_LANWIRE_OR_RUN_ONE_OF_ITS_COMMANDS_ON_THE_SHARED_PHYSICAL_DATABASE": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.OPEN_LANWIRE_IN_A_SEPARATE_CONSOLE_EVEN_WHEN_ARGUMENTS_ARE_PROVIDED": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.SHOW_THE_COMMON_LANWIRE_VERSION_AND_EXIT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SELECT_AN_ALTERNATIVE_PHYSICAL_IDF_DATABASE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OPEN_THE_LANWIRE_TUI": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ARGUMENTS_FORWARDED_TO_LANWIRE_FOR_EXAMPLE_LIST": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ROUTER_TR_064_PORT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MAXIMUM_TIMEOUT_IN_SECONDS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.QUERY_AND_CONFIGURE_THE_GATEWAY_THROUGH_TR_064": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DOWNLOAD_RELEVANT_LAN_AND_DHCP_SETTINGS_FOR_CONFIGURATION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LEGACY_ALIAS_FOR_GATEWAY_DOWNLOADSETTINGS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ROUTER_IP_MAC_OR_ALIAS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CHECK_ONCE_WHETHER_AN_ELEMENT_RESPONDS_TO_PING_OR_ARP": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DIAGNOSE_A_SINGLE_ELEMENT_WITHOUT_CHANGING_THE_DATABASE_PING_TESTS_ICMP_ARP_PERFORMS_AN_ACTIVE_": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.IP_MAC_ALIAS_OR_REGISTERED_NAME": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LOOKUP_METHOD_AUTO_PING_OR_ARP_DEFAULT_AUTO": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.USE_ONLY_ONE_ICMP_REQUEST": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.USE_ONLY_ONE_ACTIVE_ARP_REQUEST": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MAXIMUM_TIMEOUT_PER_CHECK_IN_SECONDS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RETURN_DIAGNOSTICS_AS_JSON": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ASSIGN_AN_ELEMENT_S_CNF_STATE_BY_IP_MAC_OR_ALIAS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.O_OK_X_UNKNOWN_UNRECOGNIZED_S_MARKED_OR_F_FIXED_WITHOUT_A_VALUE_RELEASE_F_AND_RESTORE_O": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.QUERY_STRUCTURED_EVENTS_FROM_THE_ACTIVE_VLF_PROJECT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DEVICEID_ALIAS_NAME_MAC_CURRENT_OR_HISTORICAL_IP": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.INCLUDE_GENERAL_EVENTS_FROM_THE_ENTIRE_LAN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.IN_THE_INTERACTIVE_CLI_SHOW_SESSION_COMMANDS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LIMIT_THE_QUERY_TO_THE_CURRENT_LOCAL_DAY": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.START_DATE_YYYY_MM_DD": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.END_DATE_YYYY_MM_DD": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CANONICAL_TYPE_MAY_BE_REPEATED": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.FILTER_BY_SOURCE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.FILTER_BY_RESULT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_ERRORS_ONLY": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SEARCH_SAFE_TEXT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MAXIMUM_NUMBER_OF_EVENTS_1_10000": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DESCENDING_ORDER": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OUTPUT_FORMAT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PLAN_FILTERED_REMAPPED_AND_CLASSIFIED_CISCO_COMMANDS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SWITCH_IP_MAC_OR_ALIAS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CISCO_PROFILE_THAT_REMAPS_PORTS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.JSON_FILE_CONTAINING_CISCO_PROFILES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_THE_PLAN_ONLY": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CONFIRM_CHANGES_WITHOUT_ASKING": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MANAGED_CISCO_ACTION_TO_PLAN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OPEN_AN_ELEMENT_WITH_A_PROTOCOL_APPROPRIATE_CLIENT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PROTOCOL_OR_AUTOMATIC_DETECTION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ALTERNATIVE_PORT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.HTTP_FTP_RTSP_PATH_OR_SMB_RESOURCE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RADMIN_CONNECTION_MODE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.INTERMEDIATE_RADMIN_SERVER_HOST_PORT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OPEN_FULL_SCREEN_CONTROL_OR_VIEW": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RADMIN_COLOR_DEPTH_1_2_4_8_16_OR_24_BITS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MAXIMUM_SCREEN_UPDATES_PER_SECOND_1_120": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RADMIN_RPB_PHONEBOOK_PATH": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ENTRY_IDENTIFIER_WITHIN_THE_RADMIN_PHONEBOOK": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_THE_TARGET_WITHOUT_OPENING_IT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.GENERATE_A_REPRODUCIBLE_WALKTHROUGH_WITHOUT_DEPENDING_ON_A_REAL_NETWORK": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.CREATE_INVENTORY_VLF_PROJECT_EVIDENCE_MONITORING_AND_A_DEMONSTRATION_REPORT_ISOLATED_FROM_USER_": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.DIRECTORY_FOR_THE_PROJECT_AND_REPORT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.REPLACE_A_PREVIOUS_DEMO": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.EXPORTED_REPORT_FORMAT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.REPRODUCIBLE_PRESENTATION_WALKTHROUGH": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.INSPECT_A_SINGLE_LAN_ELEMENT_IN_DEPTH": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RESOLVE_AN_ELEMENT_BY_IP_MAC_OR_ALIAS_AND_CHECK_IDENTITY_AVAILABILITY_AND_TCP_PORTS_DOES_NOT_MO": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.IP_MAC_OR_ALIAS_REGISTERED_IN_LANCTL": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PORTS_OR_RANGES_22_80_443_8000_8100_DEFAULT_COMMON": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.EXPLICITLY_AUTHORIZE_A_TCP_1_65535_SCAN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MAXIMUM_TIMEOUT_PER_CONNECTION_IN_SECONDS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MAXIMUM_NUMBER_OF_CONCURRENT_CONNECTIONS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.READ_PASSIVE_BANNERS_DO_NOT_SEND_PROTOCOL_SPECIFIC_PROBES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RECOGNIZE_SERVICES_AND_INFER_DEVICE_TYPE_FROM_EVIDENCE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.JSON_OUTPUT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ASSOCIATE_ENCRYPTED_CREDENTIALS_WITH_AN_ELEMENT_AND_PROTOCOL": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CREDENTIAL_OPERATION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PROTOCOL_FOR_EXAMPLE_TR_064": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.REMOTE_USERNAME": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SCAN_ACTIVE_HOSTS_WITHOUT_READING_OR_SAVING_ANY_INVENTORY": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PERFORM_ACTUAL_DISCOVERY_IN_AN_ISOLATED_IN_MEMORY_SESSION_DOES_NOT_OPEN_MODIFY_OR_SAVE_PROJECTS": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.CIDR_RANGE_TO_EXPLORE_ONLY_DURING_THIS_EXECUTION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RESOLVE_NAMES_WITHOUT_STORING_THEM": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OPTIONAL_TCP_PORTS_FOR_EXAMPLE_22_80_443": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RETURN_THE_SESSION_AS_JSON": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CONCURRENT_PROBES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.BASE_TIMEOUT_PER_PROBE_IN_SECONDS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DEFENSIVE_LIMIT_ON_AUTHORIZED_ADDRESSES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ADDRESS_EXPLORATION_ORDER": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RESOLVE_AN_ALIAS_IP_OR_MAC_TO_DEVICE_DATA": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DEVICE_ALIAS_IP_OR_MAC": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RETURNED_FIELD_DEFAULT_IP": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RETURN_THE_COMPLETE_RECORD_AS_JSON": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.WAKE_DEVICES_THROUGH_WAKE_ON_LAN_AND_RUN_SAFE_SEQUENCES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.NAME_WAKEUP_STATUS_SHUTDOWN_RESTART_SLEEP_HIBERNATE_CONFIGURE_OR_SEQUENCE": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.DIAGNOSE_AND_EXPORT_DATA": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.VALIDATE_CONFIGURED_STORES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.EXPORT_DATA_WITH_VERIFIABLE_HASHES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.VERIFY_AN_EXPORT_WITHOUT_IMPORTING_IT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.IMPORT_VERIFIED_DATA": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RESTORE_A_VALIDATED_STORE_BACKUP": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.STORE_TO_RESTORE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CONFIRM_DATA_REPLACEMENT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OUTPUT_DIAGNOSTICS_AS_JSON": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CONFIGURE_CHECK_OR_OPEN_RADMIN_VIEWER": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PER_DEVICE_PATH_USE_AUTO_FOR_AUTOMATIC_DETECTION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.INTERMEDIATE_SERVER_HOST_PORT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RADMIN_MANAGED_RPB_PHONEBOOK": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DISCOVER_AND_OPEN_WINDOWS_SMB_RESOURCES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SERVER_DEVICE_NO_ACTION_DEFAULTS_TO_INFO": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SCAN_INFO_SHARES_OPEN_PRINTERS_WORKGROUPS_CONNECT_DISCONNECT_STATUS_OR_PRINTER": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.SHARED_FOLDER_OR_PRINTER": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PRINTER_ACTION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.EXAMINE_THE_ENTIRE_LANCTL_INVENTORY": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LIMIT_THE_SCAN_TO_A_LANCTL_GROUP": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.TCP_PROBE_TIMEOUT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MAXIMUM_NUMBER_OF_CONCURRENT_PROBES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DO_NOT_LOAD_ASSOCIATED_CREDENTIALS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.INCLUDE_ADMINISTRATIVE_AND_SPECIAL_RESOURCES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_THE_PLAN_WITHOUT_AUTHENTICATING_OPENING_OR_CHANGING_ANYTHING": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.CONFIRM_A_PRINTER_CONNECTION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OUTPUT_STRUCTURED_JSON": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.INVENTORY_JSON_FILE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DPAPI_CREDENTIAL_STORE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PLUGIN_OBSERVATIONS_DIRECTORY": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MANAGE_SIMULATED_LANS_WITHOUT_REAL_TRAFFIC": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.GENERATE_A_REPRODUCIBLE_SCENARIO": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SCENARIO_NAME": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.VIRTUAL_IPV4_NETWORK": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DEVICE_PROFILE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.NUMBER_OF_DEVICES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.REPRODUCIBLE_SEED": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ACTIVE_PERCENTAGE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DHCP_PERCENTAGE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SCENARIO_EVOLUTION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.EXPLICITLY_ACTIVATE_A_VIRTUAL_SCENARIO": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.VALIDATE_A_SCENARIO": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.EXPORT_A_SCENARIO": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DESTINATION_FILE_STDOUT_IF_OMITTED": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.IMPORT_A_JSON_SCENARIO": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.JSON_FILE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MANUALLY_CREATE_A_VIRTUAL_NETWORK": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CREATE_AN_EMPTY_SCENARIO": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.VIRTUAL_CIDR": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.EDIT_SIMULATED_DEVICES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ADD_A_DEVICE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SCENARIO": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SIMULATED_IPV4": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SIMULATED_MAC": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ALIAS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.NAME": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.CREATE_IT_INACTIVE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DELETE_A_DEVICE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ID_IP_MAC_OR_ALIAS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ADVANCE_THE_CLOCK_AND_APPLY_PENDING_EVENTS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.VIRTUAL_SECONDS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.QUERY_RECURRING_ELEMENTS_KNOWN_TO_LANCTL": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_RECURRING_IDENTITIES_BY_MAC_DOES_NOT_INCLUDE_IP_BECAUSE_IT_CAN_CHANGE_ON_EACH_LAN": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.LIST_ALL_RECURRING_ELEMENTS_WITHOUT_THEIR_IPS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.OUTPUT_FORMAT_DEFAULT_TABLE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SAVE_OUTPUT_TO_A_FILE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SCAN_THE_LAN_AND_SHOW_ACTIVE_AND_HISTORICAL_DEVICES": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.PERFORM_A_BASIC_IP_MAC_SCAN_UPDATE_THE_DATABASE_BY_MAC_AND_ALSO_SHOW_UNDETECTED_DEVICES": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.CIDR_NETWORK_DETECTS_THE_LAN_AS_24_BY_DEFAULT": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.LOCAL_IPV4_SOURCE_OR_INTERFACE_ID_USES_ITS_ACTUAL_MASK_ICMP_ARP_ONLY_WITHOUT_DNS_OR_EXTERNAL_DI": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.LIST_RECURRING_ELEMENTS_WITHOUT_SCANNING_THE_LAN_OR_SHOWING_IP": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.COMPOSABLE_QUERY_FOR_EXAMPLE_ACTIVE_AND_GROUP_IOT_AND_VENDOR_AMAZON": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.CONCURRENT_CHECKS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.BASE_TIMEOUT_IN_SECONDS_PER_OPERATION_AND_HOST_THE_PROFILE_MAY_ADJUST_IT": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.IP_PROBE_ORDER_ASCENDING_DESCENDING_OR_RANDOM": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.INCLUDE_ACTIVE_HOSTS_EVEN_IF_THEIR_MAC_IS_NOT_YET_KNOWN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.RESOLVE_AND_SAVE_DNS_NAMES_OF_DETECTED_ELEMENTS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.MAXIMUM_HOSTS_ALLOWED_IN_A_SCAN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.METHOD_ICMP_ACTIVE_ARP_OR_HYBRID_DEFAULT_FROM_SETTINGS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.COMPLETE_SCAN_PROFILE_FAST_NORMAL_OR_ACCURATE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.FAST_ARP_SCAN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.BALANCED_HYBRID_SCAN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.DEEP_SCAN_USING_MULTIPLE_METHODS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_INTERACTIVE_PROGRESS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.HIDE_PROGRESS": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.ADD_A_COLUMN_WITH_ICMP_ARP_LOCAL_BASIC_OR_CACHE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.IMPORT_CACHED_ARP_NEIGHBORS_AS_UNVERIFIED_CACHE_THEY_DO_NOT_COUNT_AS_ACTIVE": (
        "LANIP",
        "CLI",
    ),
    "LANCTL.UI.HELP.ADD_HISTORICAL_METHODS_AND_LAST_SEEN_DATE": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_ONLY_DEVICES_ACTIVE_IN_THE_CURRENT_SCAN": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_ONLY_DEVICES_NOT_CURRENTLY_DETECTED": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.COMPACT_VIEW_IP_ALIAS_AND_DESCRIPTION": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.FILTER_BY_CNF_STATE_O_X_S_OR_F": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_ONLY_ELEMENTS_IN_A_GROUP": ("LANIP", "CLI"),
    "LANCTL.UI.HELP.SHOW_ONLY_IPS_WITHIN_THE_CONFIGURED_DHCP_RANGE": ("LANIP", "CLI"),
}
