"""Switch creation controls describe real ports and enforce tray-only equipment."""

import pytest
from workspace_fixtures import workspace as workspace

from lanctl.apps.wire.topology import FIBER, build_new_idf_data, switch_creation_profiles
from lanctl.core.physical_placement import direct_mount_allowed


@pytest.mark.parametrize("profile", switch_creation_profiles(), ids=lambda p: p["kind"])
def test_switch_profiles_have_real_unique_ports(profile):
    data = build_new_idf_data(profile["kind"])
    assert data["type"] == "device.switch"
    assert len(data["ports"]) == profile["rj45"] + profile["sfp"]
    assert sum(port["kind"] == FIBER for port in data["ports"].values()) == profile["sfp"]
    assert all(p["connectorGender"] == "female" for p in data["ports"].values())
    assert direct_mount_allowed(data) is profile["rackmount"]


def test_visual_rackmount_flag_cannot_override_desktop_identity():
    for kind in (
        "router.gateway",
        "router.otg",
        "switch.5ports",
        "switch.6ports",
        "switch.5rj45.6sfp",
        "switch.8rj45.4sfp",
        "switch.4sfp",
    ):
        data = build_new_idf_data(kind)
        data["rackAppearance"] = {
            "schemaVersion": 1,
            "kind": "switch",
            "rj45": 24,
            "sfp": 0,
            "units": 1,
            "rackmount": True,
        }
        assert not direct_mount_allowed(data)


def test_selection_matrix_exact_and_legacy_profiles_retained():
    profiles = switch_creation_profiles()
    assert {(p["rj45"], p["sfp"]) for p in profiles} == (
        {(c, 0) for c in (5, 8, 16, 24, 48)}
        | {(c, f) for c in (5, 8, 16, 24, 48) for f in (2, 4, 6)}
        | {(0, f) for f in (4, 8, 12, 16, 24, 48)}
        | {(26, 2)}
    )
    assert len(profiles) == 27
    for kind, expected in (
        ("switch.6ports", 6),
        ("switch.12ports", 12),
        ("switch.48rj45.8sfp", 56),
    ):
        assert len(build_new_idf_data(kind)["ports"]) == expected


@pytest.mark.parametrize("count", range(1, 7))
def test_server_port_counts(count):
    data = build_new_idf_data(f"server.{count}ports")
    assert data["type"] == "device.server"
    assert set(data["ports"]) == {f"LAN{n}" for n in range(1, count + 1)}
