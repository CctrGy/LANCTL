from __future__ import annotations

import ctypes
import os
import shutil
import sys

from lanctl.core.terminal.text import fit_text as fit_text
from lanctl.core.terminal.text import shrink_widths as shrink_widths
from lanctl.core.terminal.text import wrapped_lines as wrapped_lines


def _windows_viewport(stream) -> tuple[int, int] | None:
    """Devuelve el tamaño visible, no el búfer desplazable, de Windows."""

    if os.name != "nt" or not getattr(stream, "isatty", lambda: False)():
        return None

    class _Coord(ctypes.Structure):
        _fields_ = (("x", ctypes.c_short), ("y", ctypes.c_short))

    class _SmallRect(ctypes.Structure):
        _fields_ = (
            ("left", ctypes.c_short),
            ("top", ctypes.c_short),
            ("right", ctypes.c_short),
            ("bottom", ctypes.c_short),
        )

    class _ConsoleInfo(ctypes.Structure):
        _fields_ = (
            ("size", _Coord),
            ("cursor", _Coord),
            ("attributes", ctypes.c_ushort),
            ("window", _SmallRect),
            ("maximum", _Coord),
        )

    try:
        handle_id = -12 if stream is sys.stderr else -11
        handle = ctypes.windll.kernel32.GetStdHandle(handle_id)
        info = _ConsoleInfo()
        if ctypes.windll.kernel32.GetConsoleScreenBufferInfo(handle, ctypes.byref(info)):
            return (
                info.window.right - info.window.left + 1,
                info.window.bottom - info.window.top + 1,
            )
    except (AttributeError, OSError, ValueError):
        pass
    return None


def terminal_columns(stream=None, fallback: int = 120) -> int | None:
    """Devuelve el ancho utilizable solo cuando la salida es una terminal real."""
    stream = stream or sys.stdout
    if not getattr(stream, "isatty", lambda: False)():
        return None
    viewport = _windows_viewport(stream)
    if viewport:
        return max(20, viewport[0])
    return max(20, shutil.get_terminal_size(fallback=(fallback, 24)).columns)


def terminal_rows(stream=None, fallback: int = 24) -> int | None:
    """Devuelve la altura visible y evita usar el búfer desplazable."""

    stream = stream or sys.stdout
    if not getattr(stream, "isatty", lambda: False)():
        return None
    viewport = _windows_viewport(stream)
    if viewport:
        return max(6, viewport[1])
    return max(6, shutil.get_terminal_size(fallback=(120, fallback)).lines)
