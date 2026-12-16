"""Bounded incremental stdout/stderr capture without temporary files or readers."""

from __future__ import annotations

import os
import signal
import subprocess
import time
from concurrent.futures import CancelledError
from contextlib import suppress


def _pipe_reader(streams):
    if os.name != "nt":
        for stream in streams:
            os.set_blocking(stream.fileno(), False)
        return lambda stream: os.read(stream.fileno(), 16384)

    import ctypes
    import msvcrt
    from ctypes import wintypes

    peek = ctypes.WinDLL("kernel32", use_last_error=True).PeekNamedPipe
    peek.argtypes = (
        wintypes.HANDLE,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.LPDWORD,
        wintypes.LPDWORD,
        wintypes.LPDWORD,
    )
    peek.restype = wintypes.BOOL

    def read(stream):
        available = wintypes.DWORD()
        handle = msvcrt.get_osfhandle(stream.fileno())
        if not peek(handle, None, 0, None, ctypes.byref(available), None):
            error = ctypes.get_last_error()
            if error in (109, 233):  # ERROR_BROKEN_PIPE, ERROR_PIPE_NOT_CONNECTED
                return b""
            raise ctypes.WinError(error)
        if not available.value:
            raise BlockingIOError()
        return os.read(stream.fileno(), min(16384, available.value))

    return read


def bounded_run(
    command,
    *,
    timeout,
    env=None,
    cwd=None,
    stdin=subprocess.DEVNULL,
    shell=False,
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
    max_output=1024 * 1024,
    cancel_event=None,
):
    """Drain both pipes; retain at most max_output bytes in aggregate.

    Excess output is discarded until exit or deadline. Windows uses
    PeekNamedPipe; POSIX uses nonblocking descriptors. Neither path allocates
    unlimited output or leaves background reader threads behind.
    """
    if shell:
        raise ValueError("REMOTE.PROCESS.SHELL_UNSUPPORTED")
    deadline = time.monotonic() + timeout
    process = subprocess.Popen(
        command,
        shell=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        stdin=stdin,
        env=env,
        cwd=cwd,
        bufsize=0,
        start_new_session=os.name != "nt",
    )
    streams = (process.stdout, process.stderr)
    retained = [bytearray(), bytearray()]
    size, truncated = 0, False
    try:
        pending = dict(enumerate(streams))
        read = _pipe_reader(streams)
        active_until = time.monotonic() + 0.02
        while pending or process.poll() is None:
            if cancel_event is not None and cancel_event.is_set():
                raise CancelledError()
            now = time.monotonic()
            if now >= deadline:
                # Do not attach captured output to exceptions/logs.
                raise subprocess.TimeoutExpired(command, timeout)
            received = False
            for index, stream in tuple(pending.items()):
                try:
                    chunk = read(stream)
                except BlockingIOError:
                    continue
                if not chunk:
                    del pending[index]
                    continue
                received = True
                available = max(0, max_output - size)
                kept = chunk[:available]
                retained[index].extend(kept)
                size += len(kept)
                truncated |= len(kept) != len(chunk)
            if received:
                active_until = now + 0.02
            elif os.name == "nt" and pending and now < active_until:
                # Windows/Python 3.10 can round a 1 ms sleep to a full timer
                # tick. Yield briefly during an output burst so backpressure
                # does not consume the command's deadline. Idle pipes retain
                # their timed backoff; no host-wide timer setting is changed.
                time.sleep(0)
            else:
                interval = 0.001 if os.name == "nt" else 0.01
                time.sleep(min(interval, max(0, deadline - time.monotonic())))
        result = subprocess.CompletedProcess(
            command,
            process.returncode,
            retained[0].decode(encoding, errors) if text else bytes(retained[0]),
            retained[1].decode(encoding, errors) if text else bytes(retained[1]),
        )
        result.truncated = truncated
        return result
    finally:
        try:
            if os.name != "nt":
                # This group belongs exclusively to this invocation, including
                # descendants that inherited pipes after their parent exited.
                with suppress(ProcessLookupError):
                    os.killpg(process.pid, signal.SIGKILL)
            elif process.poll() is None:
                process.kill()
        finally:
            for stream in streams:
                stream.close()
            process.wait()
