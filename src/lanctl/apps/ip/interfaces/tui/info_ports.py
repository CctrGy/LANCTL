"""Keyboard navigation for the information modal ports tab."""


def handle_info_ports(self, modal, key):
    if key in ("ESC", "F2"):
        self.modal = None
    elif key == "LEFT":
        modal.change_tab(-1)
    elif key == "RIGHT":
        modal.change_tab(1)
    elif key == "UP":
        modal.scroll -= 1
    elif key == "DOWN":
        modal.scroll += 1
    elif key == "PGUP":
        modal.scroll -= 10
    elif key == "PGDN":
        modal.scroll += 10
    return


def info_ports_page(observation, shown, get_t):
    open_ports = observation.get("open_ports", []) or []
    ports = [
        get_t()(
            "LANCTL.UI.MESSAGE.OPEN_PORTS_VALUE",
            value0=f"{len(observation.get('open_ports', []))}",
        ),
        get_t()(
            "LANCTL.UI.MESSAGE.EXAMINED_PORTS_VALUE",
            value0=f"{shown(observation.get('scanned_ports'))}",
        ),
        get_t()(
            "LANCTL.UI.MESSAGE.ANALYSIS_DURATION_VALUE_S",
            value0=f"{shown(observation.get('duration'))}",
        ),
    ]
    if open_ports:
        ports.extend(["", "  PUERTO  SERVICIO       PRODUCTO / BANNER"])
        for item in open_ports:
            if isinstance(item, dict):
                port = shown(item.get("port"))
                service = shown(item.get("service"))
                product = shown(item.get("product") or item.get("banner"))
            else:
                port, service, product = (
                    shown(item),
                    "-",
                    "-",
                )
            ports.append(f"  {port:<7} {service:<14} {product}")
    else:
        ports.extend(["", get_t()("LANCTL.UI.SCREEN.NO_OPEN_PORTS_DETECTED")])
    return ports
