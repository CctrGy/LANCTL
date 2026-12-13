"""P127: manual devices can join groups before their MAC is discovered."""

from workspace_fixtures import workspace as workspace

from lanctl.core.database import DeviceDatabase
from lanctl.core.group_database import GroupDatabase


def test_stable_membership_add_remove_delete_and_legacy(workspace):
    db = DeviceDatabase(workspace["database"])
    first = db.add_manual_device(alias="First")
    second = db.add_manual_device(alias="Second")
    groups = GroupDatabase(workspace["groups"], db)
    groups.create("ROOM")
    groups.add("ROOM", first.device_id)
    group = next(g for g in groups.load() if g.name == "ROOM")
    assert group.member_ids == [first.device_id] and group.members == []
    assert "ROOM" in db.resolve(first.device_id).groups
    assert "ROOM" not in db.resolve(second.device_id).groups
    groups.edit_device_fields(second.device_id, [("group", "ROOM")])
    groups.remove("ROOM", first.device_id)
    assert next(g for g in groups.load() if g.name == "ROOM").member_ids == [second.device_id]
    groups.delete_device(second.device_id)
    assert next(g for g in groups.load() if g.name == "ROOM").member_ids == []
    known = db.add_manual_device(mac="02:00:00:00:00:01", alias="Known")
    groups.add("ROOM", known.device_id)
    group = next(g for g in groups.load() if g.name == "ROOM")
    assert group.members == [known.mac] and group.member_ids == []
