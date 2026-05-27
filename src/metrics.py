from __future__ import annotations

from .todo_core import Todo


def open_count(items: list[Todo]) -> int:
    return sum(1 for item in items if not item.done)

