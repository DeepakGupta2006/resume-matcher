"""Keeps the user's inputs across page refreshes using the browser's own localStorage."""
from __future__ import annotations

from pathlib import Path

import streamlit.components.v1 as components

_component = components.declare_component("resume_matcher_storage", path=str(Path(__file__).parent / "storage_frontend"))


def browser_storage(save: dict | None = None, clear: bool = False):
    """Render the invisible bridge.

    Returns None until the browser has answered, then {"loaded": <saved dict or None>}.
    `save` is written to localStorage; `clear=True` deletes it.
    """
    return _component(save=save, clear=clear, key="rm_storage", default=None)
