#!/usr/bin/env python3
"""Simple local task tracker.

Usage examples:
  python3 task_tool.py add "Finish report"
  python3 task_tool.py list
  python3 task_tool.py done 1
  python3 task_tool.py clear
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).with_name("tasks.json")


def load_tasks() -> list[dict[str, Any]]:
    if not DB_PATH.exists():
        return []
    try:
        data = json.loads(DB_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    if not isinstance(data, list):
        return []
    return data


def save_tasks(tasks: list[dict[str, Any]]) -> None:
    DB_PATH.write_text(json.dumps(tasks, indent=2), encoding="utf-8")


def add_task(title: str) -> None:
    tasks = load_tasks()
    next_id = max((task.get("id", 0) for task in tasks), default=0) + 1
    tasks.append({"id": next_id, "title": title, "done": False})
    save_tasks(tasks)
    print(f"Added task #{next_id}: {title}")


def list_tasks() -> None:
    tasks = load_tasks()
    if not tasks:
        print("No tasks yet.")
        return

    pending = [task for task in tasks if not task.get("done")]
    completed = [task for task in tasks if task.get("done")]

    print("Pending:")
    if pending:
        for task in pending:
            print(f"  [{task['id']}] {task['title']}")
    else:
        print("  (none)")

    print("\nCompleted:")
    if completed:
        for task in completed:
            print(f"  [{task['id']}] {task['title']}")
    else:
        print("  (none)")


def mark_done(task_id: int) -> None:
    tasks = load_tasks()
    for task in tasks:
        if task.get("id") == task_id:
            if task.get("done"):
                print(f"Task #{task_id} is already completed.")
                return
            task["done"] = True
            save_tasks(tasks)
            print(f"Completed task #{task_id}.")
            return
    print(f"Task #{task_id} not found.")


def clear_tasks() -> None:
    save_tasks([])
    print("Cleared all tasks.")


def print_help() -> None:
    print(
        "Usage:\n"
        "  python3 task_tool.py add \"Task title\"\n"
        "  python3 task_tool.py list\n"
        "  python3 task_tool.py done <id>\n"
        "  python3 task_tool.py clear"
    )


def main() -> int:
    if len(sys.argv) < 2:
        print_help()
        return 1

    command = sys.argv[1].lower()

    if command == "add":
        if len(sys.argv) < 3:
            print("Please provide a task title.")
            return 1
        add_task(" ".join(sys.argv[2:]).strip())
        return 0

    if command == "list":
        list_tasks()
        return 0

    if command == "done":
        if len(sys.argv) != 3 or not sys.argv[2].isdigit():
            print("Please provide a numeric task id.")
            return 1
        mark_done(int(sys.argv[2]))
        return 0

    if command == "clear":
        clear_tasks()
        return 0

    print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
