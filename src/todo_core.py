from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Todo:
    title: str
    done: bool = False


def normalize_title(title: str) -> str:
    # TODO: trim surrounding whitespace and reject empty titles.
    return title


def add_todo(items: list[Todo], title: str) -> list[Todo]:
    return [*items, Todo(title=normalize_title(title))]


def completed_count(items: list[Todo]) -> int:
    return sum(1 for item in items if item.done)

