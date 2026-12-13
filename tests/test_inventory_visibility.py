"""P136 view filtering preserves shared inventory, IDs and relationships."""

import pytest
from workspace_fixtures import workspace as workspace

from lanctl.core.inventory_visibility import validate_management, visible_in


@pytest.mark.parametrize(
    "kind",
    ["tray", "device.tray", "rack.cable-comb", "rack.organizer", "rack.ventilation", "rack.pdu"],
)
def test_rack_only(kind):
    for launcher in ("lanwire", "lanip", "lanaccess", "lanmon"):
        assert not visible_in({"type": kind}, launcher)
    assert visible_in({"type": kind}, "lanrack")


def test_management_is_explicit_and_ip_changes_visibility():
    unknown = {"type": "device.switch"}
    assert visible_in(unknown, "lanip")
    unmanaged = {**unknown, "management": {"schemaVersion": 1, "managed": False}}
    assert not visible_in(unmanaged, "lanip")
    assert visible_in(unmanaged, "lanwire")
    assert visible_in(unmanaged, "lanip", logical_ip="192.0.2.2")
    assert not visible_in({"type": "rack.ups"}, "lanwire")
    assert visible_in({"type": "rack.ups", "ip": "192.0.2.3"}, "lanwire")
    assert visible_in({"type": "device.router"}, "lanip")
    with pytest.raises(ValueError):
        validate_management({"schemaVersion": 1, "managed": "false"})
