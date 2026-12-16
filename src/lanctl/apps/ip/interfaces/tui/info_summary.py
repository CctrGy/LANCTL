"""Presentation summaries for the information modal."""


def info_summary_pages(device, element, observation, identification, shown, get_binding):
    classification = [
        get_binding("t")("LANCTL.UI.DETAIL.ALIAS_VALUE", value0=f"{shown(device.alias)}"),
        get_binding("t")(
            "LANCTL.UI.MESSAGE.DETECTED_ALIAS_VALUE", value0=f"{shown(device.default_alias)}"
        ),
        get_binding("t")("LANCTL.UI.DETAIL.NAME_VALUE_7ED60808", value0=f"{shown(device.name)}"),
        get_binding("t")(
            "LANCTL.UI.MESSAGE.DETECTED_HOSTNAME_VALUE",
            value0=f"{shown(observation.get('hostname') or device.default_name)}",
        ),
        get_binding("t")(
            "LANCTL.UI.DETAIL.DESCRIPTION_VALUE", value0=f"{shown(device.description)}"
        ),
        get_binding("t")(
            "LANCTL.UI.DETAIL.MANUFACTURER_VALUE",
            value0=f"{shown(element.get('manufacturer') or device.manufacturer)}",
        ),
        get_binding("t")(
            "LANCTL.UI.MESSAGE.PROBABLE_TYPE_VALUE",
            value0=f"{shown(identification.get('device_type'))}",
        ),
        get_binding("t")(
            "LANCTL.UI.DETAIL.CONFIDENCE_VALUE",
            value0=f"{shown(identification.get('confidence'))}",
        ),
        get_binding("t")(
            "LANCTL.UI.DETAIL.EVIDENCE_VALUE",
            value0=f"{shown('; '.join(identification.get('evidence', [])))}",
        ),
        get_binding("t")(
            "LANCTL.UI.DETAIL.GROUPS_VALUE_B8E12681",
            value0=f"{shown(', '.join(device.groups))}",
        ),
    ]
    network = [
        get_binding("t")(
            "LANCTL.UI.DETAIL.LATENCY_VALUE_MS",
            value0=f"{shown(observation.get('latency_ms'))}",
        ),
        f"  TTL: {shown(observation.get('ttl'))}",
        get_binding("t")(
            "LANCTL.UI.MESSAGE.DETECTED_BY_VALUE",
            value0=f"{shown('+'.join(device.discovery_methods) or device.last_discovery)}",
        ),
        get_binding("t")(
            "LANCTL.UI.MESSAGE.LAST_DETECTION_VALUE", value0=f"{shown(device.last_discovery)}"
        ),
        get_binding("t")("LANCTL.UI.MESSAGE.LAST_SEEN_VALUE", value0=f"{shown(device.last_seen)}"),
    ]
    access = [
        get_binding("t")(
            "LANCTL.UI.DETAIL.PROTOCOLS_VALUE", value0=f"{shown(', '.join(device.protocols))}"
        ),
        get_binding("t")(
            "LANCTL.UI.MESSAGE.REFERENCED_CREDENTIALS_VALUE",
            value0=f"{shown(', '.join((f'{key}={value}' for key, value in device.credentials.items())))}",
        ),
        get_binding("t")(
            "LANCTL.UI.MESSAGE.PROTOCOL_OPTIONS_VALUE",
            value0=f"{shown(get_binding('json').dumps(device.protocol_options, ensure_ascii=False, sort_keys=True))}",
        ),
    ]
    return classification, network, access
