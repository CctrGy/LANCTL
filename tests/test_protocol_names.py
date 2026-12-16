"""Shared lexical contract and historical imports, without user vaults/network."""

import hashlib
import inspect
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import get_type_hints

import pytest

from lanctl.shared.protocol_names import normalize_protocol


@pytest.mark.parametrize(
    "value,expected",
    [
        (" SSH ", "ssh"),
        ("SSH_V2", "ssh-v2"),
        (" HTTP+SSH.2 ", "http+ssh.2"),
        ("a", "a"),
        ("a" * 32, "a" * 32),
        ("\u212a", "k"),
        ("\u017fsh", "ssh"),
    ],
)
def test_normalization_contract(value, expected):
    assert normalize_protocol(value) == expected


@pytest.mark.parametrize("value", ["", "1ssh", "a" * 33, "ñ", "a/b", "ssh:bad", "a\nb", "a b"])
def test_invalid_name_preserves_error(value):
    with pytest.raises(ValueError) as caught:
        normalize_protocol(value)
    assert str(caught.value) == f"protocolo no válido: {value}"


@pytest.mark.parametrize("value", [None, 1, True, [], b"ssh"])
def test_nonstring_behavior_is_preserved(value):
    with pytest.raises(AttributeError):
        normalize_protocol(value)


@pytest.mark.parametrize("order", ["canonical-only", "legacy-first", "canonical-first"])
def test_clean_imports_hints_identity_pickle_and_no_reverse_dependency(tmp_path, order):
    source = Path(__file__).resolve().parents[1] / "src"
    code = r"""
import importlib,inspect,json,pickle,sys,typing
from pathlib import Path
import lanctl
assert Path(lanctl.__file__).resolve()==Path(sys.argv[1]).resolve()/'lanctl/__init__.py'
canonical='lanctl.shared.protocol_names'
legacy='lanctl.apps.ip.domain.models.device'
assert canonical not in sys.modules and legacy not in sys.modules
order=sys.argv[2]
if order=='legacy-first':
    old=importlib.import_module(legacy)
new=importlib.import_module(canonical)
fn=new.normalize_protocol
if order=='canonical-only':
    assert not any(name=='lanctl.apps' or name.startswith('lanctl.apps.') for name in sys.modules)
assert typing.get_type_hints(fn)=={'value':str,'return':str}
assert fn.__annotations__=={'value':'str','return':'str'}
assert fn.__module__==legacy and fn.__qualname__=='normalize_protocol'
assert str(inspect.signature(fn))=="(value: 'str') -> 'str'"
# Pickling is permitted to import the historical module, after clean-only checks.
assert pickle.loads(pickle.dumps(fn)) is fn
old=importlib.import_module(legacy)
aggregate=importlib.import_module('lanctl.apps.ip.domain.models')
assert old.normalize_protocol is aggregate.normalize_protocol is fn
assert fn(' SSH_V2 ')=='ssh-v2'
print(json.dumps({'order':order,'identity':True}))
"""
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([str(source), env.get("PYTHONPATH", "")])
    result = subprocess.run(
        [sys.executable, "-c", code, str(source), order],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert json.loads(result.stdout) == {"order": order, "identity": True}


def test_metadata_and_traceback_use_actual_canonical_code():
    assert get_type_hints(normalize_protocol) == {"value": str, "return": str}
    assert (
        inspect.getsourcefile(normalize_protocol)
        .replace("\\", "/")
        .endswith("shared/protocol_names.py")
    )
    with pytest.raises(ValueError) as caught:
        normalize_protocol("bad:protocol")
    frame = caught.value.__traceback__
    while frame.tb_next:
        frame = frame.tb_next
    assert frame.tb_frame.f_code.co_filename.replace("\\", "/").endswith("shared/protocol_names.py")
    assert frame.tb_frame.f_code.co_name == "normalize_protocol"


def test_legacy_identifier_hash_is_not_silently_normalized():
    from lanctl.core.credentials import CredentialStore

    values = ["ssh", "SSH", " SSH ", "ssh_v2"]
    ids = [CredentialStore.identifier("fixture-device", p) for p in values]
    assert ids == [
        "cred_" + hashlib.sha256(f"fixture-device:{p}".encode()).hexdigest()[:24] for p in values
    ]
    assert len(set(ids)) == 4


def test_device_protocol_fields_keep_shared_contract():
    from lanctl.apps.ip.domain.models import Device

    device = Device.from_dict(
        {
            "IP": "192.0.2.1",
            "protocols": [" SSH ", "ssh", "HTTP_V2"],
            "credentials": {" SSH ": "fixture-reference"},
            "protocolOptions": {"HTTP_V2": {"port": 8080}},
        }
    )
    assert device.protocols == ["ssh", "http-v2"]
    assert device.credentials == {"ssh": "fixture-reference"}
    assert device.protocol_options == {"http-v2": {"port": 8080}}
