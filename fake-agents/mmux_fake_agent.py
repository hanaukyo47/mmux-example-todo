#!/usr/bin/env python3
from __future__ import annotations

import json
import os
from pathlib import Path
import sys


GOOD_SOURCE = '''from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Todo:
    title: str
    done: bool = False


def normalize_title(title: str) -> str:
    normalized = title.strip()
    if not normalized:
        raise ValueError("todo title cannot be empty")
    return normalized


def add_todo(items: list[Todo], title: str) -> list[Todo]:
    return [*items, Todo(title=normalize_title(title))]


def completed_count(items: list[Todo]) -> int:
    return sum(1 for item in items if item.done)
'''


FLAWED_SOURCE = '''from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Todo:
    title: str
    done: bool = False


def normalize_title(title: str) -> str:
    return title.strip()


def add_todo(items: list[Todo], title: str) -> list[Todo]:
    return [*items, Todo(title=normalize_title(title))]


def completed_count(items: list[Todo]) -> int:
    return sum(1 for item in items if item.done)
'''


def arg_after(flag: str) -> str:
    if flag not in sys.argv:
        return ""
    index = sys.argv.index(flag)
    if index + 1 >= len(sys.argv):
        return ""
    return sys.argv[index + 1]


def prompt_text() -> str:
    return "\n".join(arg for arg in sys.argv[1:] if "\n" in arg or "role:" in arg)


def execution_root() -> Path:
    explicit = arg_after("--cd")
    if explicit:
        return Path(explicit).resolve()
    return Path.cwd().resolve()


def main_project_from(root: Path) -> Path:
    parts = root.parts
    if ".mmux" in parts:
        index = parts.index(".mmux")
        if index > 0:
            return Path(*parts[:index])
    return root


def state_path(project: Path) -> Path:
    path = project / ".mmux" / "example-agent-state.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def load_state(project: Path) -> dict[str, int]:
    path = state_path(project)
    if not path.exists():
        return {"driver_attempts": 0}
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"driver_attempts": 0}
    return {"driver_attempts": int(loaded.get("driver_attempts", 0))}


def save_state(project: Path, state: dict[str, int]) -> None:
    state_path(project).write_text(json.dumps(state, sort_keys=True), encoding="utf-8")


def write_last_message(message: str) -> None:
    output = arg_after("--output-last-message")
    if output:
        Path(output).write_text(message, encoding="utf-8")


def run_driver(root: Path, project: Path, agent: str) -> int:
    state = load_state(project)
    state["driver_attempts"] += 1
    attempt = state["driver_attempts"]
    save_state(project, state)

    target = root / "src" / "todo_core.py"
    if attempt == 1:
        target.write_text(FLAWED_SOURCE, encoding="utf-8")
        message = (
            f"{agent} driver attempt 1 changed normalize_title to strip whitespace, "
            "but left empty-title validation out."
        )
    else:
        target.write_text(GOOD_SOURCE, encoding="utf-8")
        message = f"{agent} driver attempt {attempt} rejects blank titles after trimming."

    print(message)
    print("changed files: src/todo_core.py")
    write_last_message(message)
    return 0


def run_reviewer(root: Path, agent: str) -> int:
    source = (root / "src" / "todo_core.py").read_text(encoding="utf-8")
    if "raise ValueError" not in source:
        message = "empty titles still become valid Todo items after whitespace is stripped"
        print(f"{agent} reviewer: request changes: {message}")
        print(f"MMUX_REVIEW REQUEST_CHANGES: {message}")
        write_last_message(f"MMUX_REVIEW REQUEST_CHANGES: {message}")
        return 0

    print(f"{agent} reviewer: approve scoped normalization fix")
    print("MMUX_REVIEW APPROVE")
    write_last_message("MMUX_REVIEW APPROVE")
    return 0


def main() -> int:
    agent = Path(sys.argv[0]).name
    root = execution_root()
    project = main_project_from(root)
    prompt = prompt_text()
    if "role: reviewer" in prompt:
        return run_reviewer(root, agent)
    return run_driver(root, project, agent)


if __name__ == "__main__":
    raise SystemExit(main())

