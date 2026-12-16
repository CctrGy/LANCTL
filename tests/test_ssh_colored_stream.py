"""Bounded line-mode receive state; synthetic channels and deterministic clock."""

import io
from unittest.mock import Mock

import pytest

from lanctl.apps.ip.infrastructure.protocols import ssh
from lanctl.apps.ip.infrastructure.terminals.ssh_color import ANSI_PATTERN


class Clock:
    now = 0.0

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class Channel:
    def __init__(self, data=b"", *, closed=False, eof=False, status=None):
        self.data = data
        self.closed = closed
        self.eof_received = eof
        self.status = status
        self.requests = []
        self.status_reads = 0

    def recv_ready(self):
        return bool(self.data)

    def recv(self, size):
        self.requests.append(size)
        result, self.data = self.data[:size], self.data[size:]
        return result

    def exit_status_ready(self):
        return self.status is not None

    def recv_exit_status(self):
        assert self.exit_status_ready(), "must never block for unavailable status"
        self.status_reads += 1
        return self.status


@pytest.fixture
def clock(monkeypatch):
    value = Clock()
    monkeypatch.setattr(ssh, "time", value)
    return value


@pytest.mark.parametrize(
    "options",
    [
        {"max_bytes": 0},
        {"max_bytes": -1},
        {"max_bytes": True},
        {"max_bytes": 1.5},
        {"idle": -1},
        {"idle": float("nan")},
        {"idle": float("inf")},
        {"idle": True},
        {"max_seconds": 0},
        {"max_seconds": float("nan")},
        {"max_seconds": float("inf")},
        {"max_seconds": "1"},
    ],
)
def test_invalid_limits_before_channel_io(options):
    channel = Mock()
    with pytest.raises(ValueError):
        ssh._receive_until_idle(channel, **options)
    assert channel.mock_calls == []


def test_exact_byte_budget_closed_queue_and_zero_idle(clock):
    channel = Channel(b"x" * 300000, closed=True, status=9)
    state = ssh._ColoredOutputState("auto")
    assert len(ssh._receive_until_idle(channel, idle=0, state=state)) == 262144
    assert sum(channel.requests) == 262144
    assert channel.data == b"x" * (300000 - 262144)
    assert state.final_deadline == 8


def test_continuous_receive_checks_total_time_not_idle(clock):
    channel = Channel()
    channel.recv_ready = lambda: True

    def recv(size):
        clock.now += 0.2
        return b"x"

    channel.recv = recv
    assert ssh._receive_until_idle(channel) == "xxxxx"
    assert clock.now == pytest.approx(1)


@pytest.mark.parametrize("cut", range(1, 11))
def test_utf8_every_boundary_and_idempotent_finish(cut, clock, monkeypatch):
    raw = "año🙂界".encode()
    state = ssh._ColoredOutputState("auto")
    channel = Channel(raw[:cut], closed=True)
    first = ssh._receive_until_idle(channel, state=state)
    channel.data = raw[cut:]
    second = ssh._receive_until_idle(channel, state=state)
    writes = []
    monkeypatch.setattr(ssh, "_write_colored", lambda value, *a, **k: writes.append(value))
    state.close()
    state.close()
    assert first + second == "año🙂界"
    assert writes == []


def test_truncated_invalid_and_stateless_compatibility(clock, monkeypatch):
    state = ssh._ColoredOutputState("auto")
    assert ssh._receive_until_idle(Channel(b"\xff\xc3", closed=True), state=state) == "�"
    writes = []
    monkeypatch.setattr(ssh, "_write_colored", lambda value, *a, **k: writes.append(value))
    state.close()
    state.close()
    assert writes == ["�"]
    assert ssh._receive_until_idle(Channel(b"\xc3", closed=True)) == "�"


@pytest.mark.parametrize("escape", ["\x1b[31mrouter#\x1b[0m", "\x1b]0;title\x07router#"])
def test_ansi_single_byte_fragments_never_receive_local_style(escape, monkeypatch):
    output = io.StringIO()
    monkeypatch.setattr(ssh.sys, "stdout", output)
    state = ssh._ColoredOutputState("cisco")
    for character in escape:
        ssh._write_colored(character, "cisco", state=state)
    state.close()
    assert output.getvalue() == escape
    assert state.ansi_passthrough
    assert not ssh._ColoredOutputState("cisco").ansi_passthrough


@pytest.mark.parametrize(
    "closed,eof,status,expected",
    [
        (True, False, 9, 9),
        (False, True, 9, 9),
        (True, False, None, -1),
    ],
)
def test_final_drain_larger_than_one_batch(closed, eof, status, expected, clock, monkeypatch):
    data = b"x" * 700000
    channel = Channel(data, closed=closed, eof=eof, status=status)
    output = io.StringIO()
    monkeypatch.setattr(ssh.sys, "stdout", output)
    state = ssh._ColoredOutputState("auto")
    assert ssh._finish_colored(channel, state) == expected
    assert ANSI_PATTERN.sub("", output.getvalue()) == data.decode()
    assert channel.status_reads == (status is not None)
    assert channel.closed == closed


@pytest.mark.parametrize("first", ["status", "eof"])
def test_end_signals_both_orders_and_data_after_status(first, clock, monkeypatch):
    channel = Channel(eof=first == "eof", status=9 if first == "status" else None)
    original_ready = channel.recv_ready
    injected = False

    def ready():
        nonlocal injected
        if clock.now >= 0.1 and not injected:
            channel.data = b"late final bytes"
            channel.eof_received = True
            channel.status = 9
            injected = True
        return original_ready()

    channel.recv_ready = ready
    output = io.StringIO()
    monkeypatch.setattr(ssh.sys, "stdout", output)
    state = ssh._ColoredOutputState("auto")
    assert ssh._finish_colored(channel, state) == 9
    assert ANSI_PATTERN.sub("", output.getvalue()) == "late final bytes"
    assert state.final_deadline == 8
    assert not channel.closed


@pytest.mark.parametrize("continuous", [False, True])
def test_single_final_deadline_never_restarts(continuous, clock, monkeypatch):
    channel = Channel(status=9)
    if continuous:
        channel.recv_ready = lambda: True

        def recv(size):
            clock.now += 0.2
            return b"x"

        channel.recv = recv
    monkeypatch.setattr(ssh, "_write_colored", lambda *a, **k: None)
    state = ssh._ColoredOutputState("auto")
    with pytest.raises(OSError):
        ssh._finish_colored(channel, state)
    assert state.final_deadline == 8
    assert 8 <= clock.now < 8.3
    assert channel.status_reads == 0


def test_recv_empty_records_eof(clock):
    channel = Channel(status=0)
    channel.recv_ready = Mock(side_effect=[True, False])
    channel.recv = lambda size: b""
    state = ssh._ColoredOutputState("auto")
    assert ssh._receive_until_idle(channel, state=state) == ""
    assert state.eof_seen and state.final_deadline == 8


def test_flush_once_even_if_output_fails(monkeypatch):
    state = ssh._ColoredOutputState("auto")
    state.decoder.decode(b"\xc3")
    write = Mock(side_effect=OSError("synthetic output failure"))
    monkeypatch.setattr(ssh, "_write_colored", write)
    with pytest.raises(OSError):
        state.close()
    state.close()
    write.assert_called_once()


@pytest.mark.parametrize("phase", ["write", "flush"])
def test_real_writer_propagates_output_errors(phase, monkeypatch):
    output = Mock()
    getattr(output, phase).side_effect = OSError("synthetic output failure")
    monkeypatch.setattr(ssh.sys, "stdout", output)
    with pytest.raises(OSError):
        ssh._write_colored("plain", "auto", state=ssh._ColoredOutputState("auto"))


def test_receive_error_propagates_without_unbounded_retry(clock):
    channel = Channel(b"x")
    channel.recv = Mock(side_effect=OSError("synthetic receive failure"))
    with pytest.raises(OSError):
        ssh._receive_until_idle(channel, state=ssh._ColoredOutputState("auto"))
    channel.recv.assert_called_once()
