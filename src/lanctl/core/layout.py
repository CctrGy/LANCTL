from __future__ import annotations

import ctypes as ctypes
import os as os
import shutil
import sys

from lanctl.core.terminal.dimensions import columns as _columns
from lanctl.core.terminal.dimensions import rows as _rows
from lanctl.core.terminal.text import fit_text as fit_text
from lanctl.core.terminal.text import shrink_widths as shrink_widths
from lanctl.core.terminal.text import wrapped_lines as wrapped_lines
from lanctl.core.terminal.windows_viewport import _windows_viewport as _windows_viewport


def terminal_columns(stream=None, fallback: int = 120) -> int | None:
    """Devuelve el ancho utilizable solo cuando la salida es una terminal real."""
    return _columns(
        stream,
        fallback,
        get_stdout=lambda: sys.stdout,
        get_viewport=lambda: _windows_viewport,
        get_size=lambda: shutil.get_terminal_size,
    )


def terminal_rows(stream=None, fallback: int = 24) -> int | None:
    """Devuelve la altura visible y evita usar el búfer desplazable."""

    return _rows(
        stream,
        fallback,
        get_stdout=lambda: sys.stdout,
        get_viewport=lambda: _windows_viewport,
        get_size=lambda: shutil.get_terminal_size,
    )
