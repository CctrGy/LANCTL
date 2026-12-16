"""Windows visible viewport adapter; no terminal policy or layout import."""

from __future__ import annotations

import ctypes
import os
import sys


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


_windows_viewport.__module__ = "lanctl.core.layout"
