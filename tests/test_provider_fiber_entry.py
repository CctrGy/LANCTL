"""Provider fiber boundary: one real port, LANWIRE symbol and VLF persistence."""

from workspace_fixtures import workspace as workspace

from lanctl.apps.wire.topology import FIBER, build_new_idf_data
from lanctl.core.inventory_visibility import visible_in


def test_provider_profile_and_visibility():
    data = build_new_idf_data("external.fiber-entry")
    assert data["type"] == "external.fiber-entry"
    assert set(data["ports"]) == {"FIBER"}
    assert data["ports"]["FIBER"]["kind"] == FIBER
    assert data["ports"]["FIBER"]["connectorGender"] == "female"
    for launcher in ("lanwire", "lanrack", "lanip", "lanaccess", "lanmon"):
        assert visible_in(data, launcher, logical_ip="192.0.2.2") == (launcher == "lanwire")
