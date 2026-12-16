"""Pure retention helpers retain identity without importing the state owner."""

import os
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize("first", ["canonical-only", "canonical", "legacy"])
def test_clean_imports_hints_pickle_and_single_session_state(tmp_path, first):
    script = r"""
import importlib, inspect, pickle, sys, typing
from pathlib import Path
import lanctl
assert Path(lanctl.__file__).name == '__init__.py'
old_name = 'lanctl.core.device_retention'
new_name = 'lanctl.apps.ip.domain.retention_policy'
assert old_name not in sys.modules and new_name not in sys.modules
first = sys.argv[1]
module = importlib.import_module(old_name if first == 'legacy' else new_name)
if first == 'canonical-only':
    assert old_name not in sys.modules
names = ('_matches', '_ip_in_range', '_identity', '_copy_device', '_sorted')
for name in names:
    function = getattr(module, name)
    assert typing.get_type_hints(function)
    assert function.__module__ == old_name
    assert function.__qualname__ == name
if first == 'canonical-only':
    assert old_name not in sys.modules  # hints must not accidentally load the shim
old = importlib.import_module(old_name)
new = importlib.import_module(new_name)
assert old.ipaddress is new.ipaddress
assert old.reserved_device_role is new.reserved_device_role
for name in names:
    assert getattr(old, name) is getattr(new, name)
    assert pickle.loads(pickle.dumps(getattr(new, name))) is getattr(old, name)
    assert inspect.signature(getattr(old, name)) == inspect.signature(getattr(new, name))
from lanctl.apps.ip.domain.models import Device
device = Device(ip='10.0.0.1', mac='', cnf='X')
old.clear_session_devices()
result = old.apply_retention('fixture.json', [device], [False], mode='session')
assert result.persistent == [] and len(result.visible) == 1
assert old.with_session_devices('fixture.json', [])[0].ip == device.ip
assert len(old.session_devices('fixture.json')) == 1
assert '_SESSION_DEVICES' not in new.__dict__
old.clear_session_devices()
assert old.session_devices('fixture.json') == []
"""
    env = dict(os.environ)
    src = str(Path(__file__).resolve().parents[1] / "src")
    env["PYTHONPATH"] = os.pathsep.join([src, env.get("PYTHONPATH", "")])
    subprocess.run(
        [sys.executable, "-c", script, first],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
        timeout=15,
    )


def test_pure_helpers_do_not_mutate_devices_and_keep_reservations():
    from lanctl.apps.ip.domain.models import Device
    from lanctl.apps.ip.domain.retention_policy import _copy_device, _ip_in_range, _matches, _sorted

    device = Device(ip="10.0.0.2", mac="", cnf="X")
    reserved = Device(ip="10.0.0.1", mac="", alias="GATEWAY")
    before = device.to_dict()
    assert _matches(device, "unconfirmed", "dhcp", "10.0.0.1-10.0.0.2")
    assert not _matches(reserved, "all", "all", None)
    assert not _ip_in_range("10.0.0.2", "invalid")
    assert _sorted([device, reserved]) == [reserved, device]
    assert _copy_device(device) is not device
    assert device.to_dict() == before
