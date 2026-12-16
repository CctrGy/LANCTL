from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TuiTheme:
    accent: str = "bright_cyan"
    muted: str = "bright_black"
    selected: str = "bold black on bright_cyan"
    keycap: str = "bold black on bright_white"
    success: str = "bold green"
    warning: str = "bold yellow"
    error: str = "bold red"


DEFAULT_THEME = TuiTheme()

THEMES = {
    "cyan": DEFAULT_THEME,
    "green": TuiTheme(accent="bright_green", selected="bold black on bright_green"),
    "magenta": TuiTheme(accent="bright_magenta", selected="bold black on bright_magenta"),
}


def configured_theme(value: object) -> TuiTheme:
    """Unknown historical values retain the established default palette."""
    return THEMES.get(str(value), DEFAULT_THEME)
