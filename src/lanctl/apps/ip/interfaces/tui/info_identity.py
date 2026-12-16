"""Identity presentation and editable fields for the information modal."""


def info_identity_fields(device, observation, match, shown, get_binding):
    identity = [
        get_binding("t")(
            "LANCTL.UI.DETAIL.STATE_VALUE_8CDCFAEE",
            value0=f"{('ACTIVO' if observation.get('reachable') else 'NO DETECTADO')}",
        ),
        f"  ID estable: {shown(device.device_id)}",
        get_binding("t")("LANCTL.UI.SUMMARY.REGISTERED_IP_VALUE", value0=f"{shown(device.ip)}"),
        get_binding("t")("LANCTL.UI.SUMMARY.REGISTERED_MAC_VALUE", value0=f"{shown(device.mac)}"),
        get_binding("t")(
            "LANCTL.UI.SUMMARY.OBSERVED_MAC_VALUE",
            value0=f"{shown(observation.get('observed_mac'))}",
        ),
        get_binding("t")(
            "LANCTL.UI.DETAIL.MATCH_VALUE",
            value0=f"{('Si' if match is True else 'NO' if match is False else '-')}",
        ),
    ]
    identity_fields = [
        get_binding("SettingField")(
            "cnf",
            "CNF",
            "-cnf",
            device.cnf,
            device.cnf,
            "O, X, -, S o F",
            get_binding("t")("LANCTL.UI.TEXT.IDENTITY"),
            get_binding("t")("LANCTL.UI.SCREEN.ELEMENT_RECOGNITION_STATE"),
            ("O", "X", "-", "S", "F"),
        ),
        get_binding("SettingField")(
            "alias",
            "ALIAS",
            "-alias",
            device.alias,
            device.alias,
            get_binding("t")("LANCTL.UI.SCREEN.UNIQUE_TEXT"),
            get_binding("t")("LANCTL.UI.TEXT.IDENTITY"),
            get_binding("t")("LANCTL.UI.SCREEN.SHORT_USER_ASSIGNED_ALIAS"),
        ),
        get_binding("SettingField")(
            "name",
            "NAME",
            "-name",
            device.name,
            device.name,
            "texto",
            get_binding("t")("LANCTL.UI.TEXT.IDENTITY"),
            get_binding("t")("LANCTL.UI.SCREEN.HUMAN_READABLE_ELEMENT_NAME"),
        ),
        get_binding("SettingField")(
            "description",
            "DESCRIPTION",
            "-description",
            device.description,
            device.description,
            get_binding("t")("LANCTL.UI.SCREEN.MAXIMUM_42"),
            get_binding("t")("LANCTL.UI.TEXT.IDENTITY"),
            get_binding("t")("LANCTL.UI.SCREEN.SHORT_ELEMENT_DESCRIPTION"),
        ),
        get_binding("SettingField")(
            "idf",
            "IDF",
            "-idf",
            getattr(device, "idf", ""),
            getattr(device, "idf", ""),
            "AB-12 a ABCDE-12345",
            get_binding("t")("LANCTL.UI.TEXT.IDENTITY"),
            get_binding("t")(
                "LANCTL.UI.SCREEN.MANUAL_UNIQUE_PHYSICAL_IDENTIFIER_CONCEPTUALLY_SHARED_WITH_LANWIRE"
            ),
        ),
        get_binding("SettingField")(
            "group",
            "AÑADIR GRUPO",
            "-group",
            "",
            "",
            "nombre de grupo",
            get_binding("t")("LANCTL.UI.VIEW.CLASSIFICATION"),
            get_binding("t")(
                "LANCTL.UI.SCREEN.ADD_THE_ELEMENT_TO_A_GROUP_EXISTING_GROUPS_ARE_SHOWN_BELOW"
            ),
        ),
        get_binding("SettingField")(
            "ip",
            "IP",
            "-ip",
            device.ip,
            device.ip,
            get_binding("t")("LANCTL.UI.SCREEN.UNIQUE_IPV4"),
            get_binding("t")("LANCTL.UI.TEXT.NETWORK"),
            get_binding("t")("LANCTL.UI.SCREEN.IPV4_ADDRESS_REGISTERED_FOR_THIS_ELEMENT"),
        ),
        get_binding("SettingField")(
            "protocol",
            get_binding("t")("LANCTL.UI.STATUS.PROTOCOL"),
            "-protocol",
            "",
            "",
            "ssh o del ssh",
            "Accesos",
            get_binding("t")("LANCTL.UI.SCREEN.ENABLE_A_PROTOCOL_ENTER_DEL_NAME_TO_DISABLE_IT"),
        ),
    ]
    return identity, identity_fields
