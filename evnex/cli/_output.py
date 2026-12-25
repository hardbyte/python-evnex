"""Terminal output for text that came from the API."""

from __future__ import annotations

import sys


def echo(text: str, *, err: bool = False) -> None:
    """Print text with control characters replaced.

    Names are set by whoever administers the organisation or charger, so they
    could otherwise carry escape sequences that rewrite the user's terminal.
    """
    safe = "".join(ch if ch.isprintable() or ch == "\n" else "\ufffd" for ch in text)
    print(safe, file=sys.stderr if err else sys.stdout)
