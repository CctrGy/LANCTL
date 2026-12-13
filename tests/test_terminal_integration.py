from unittest.mock import Mock

from lanctl.core.plugins.contracts import FunctionResult
from lanctl.core.terminal_integration import FUNCTION, OWNER, route_tui


def test_bridge_absent_or_wrong_owner():
    manager = Mock()
    manager.functions.owner.side_effect = ValueError("missing")
    assert not route_tui(manager, [])
    manager.functions.owner.side_effect = None
    manager.functions.owner.return_value = "other"
    assert not route_tui(manager, [])
    manager.functions.call.assert_not_called()


def test_bridge_preserves_arguments():
    manager = Mock()
    manager.functions.owner.return_value = OWNER
    manager.functions.call.return_value = FunctionResult(True, data={"relaunched": True})
    args = ["--tui", "-project", "home.vlf"]
    assert route_tui(manager, args)
    manager.functions.call.assert_called_once_with(FUNCTION, args, caller="LANCTL")
