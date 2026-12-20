
from datetime import datetime, timezone
from typing import TypedDict

STATUSES: tuple[str, ...] = ("todo", "in_progress", "done", "cancelled")
PRIORITIES: tuple[str, ...] = ("low", "medium", "high", "urgent")

class Task(TypedDict):
    id: int
    title: str
    project_id: int
    description: str
    status: str
    priority: str
    assignee_id: int | None
    due_date: str | None
    created_at: str
    updated_at: str


class TaskChanges(TypedDict, total=False):
    title: str
    description: str
    status: str
    priority: str
    assignee_id: int | None
    due_date: str | None

_tasks: dict[int, Task] = {}
_next_id: int = 1

def utc_now() -> str:
    """A UTC timestamp in the same shape as the seeded rows in main.py."""
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return stamp.replace("+00:00", "Z")

def create_task(
    project_id: int,
    title: str,
    description="",
    status="todo",
    priority="medium",
    assignee_id: int | None = None,
    due_date: str | None = None,
) -> Task:

    """Store one task and return it. Nothing here is validated -- see for yourself."""
    global _next_id
    now = utc_now()
    task: Task = {
        "id": _next_id,
        "project_id": project_id,
        "title": title,
        "description": description,
        "status": status,
        "priority": priority,
        "assignee_id": assignee_id,
        "due_date": due_date,
        "created_at": now,
        "updated_at": now,
    }
    _tasks[_next_id] = task
    _next_id += 1
    return task


def get_task(task_id: int) -> Task | None:
    """Return one task, or None when there is no task with that id."""
    return _tasks.get(task_id)


def list_tasks(project_id: int, status: str | None = None) -> list[Task]:
    """Every task of one project, optionally narrowed to a single status."""
    tasks = [task for task in _tasks.values() if task["project_id"] == project_id]
    if status is not None:
        tasks = [task for task in tasks if task["status"] == status]
    return tasks


def update_task(task_id: int, changes: TaskChanges) -> Task | None:
    """Apply a partial update. Returns the updated task, or None if it is gone."""
    task = _tasks.get(task_id)
    if task is None:
        return None
    task.update(changes)
    task["updated_at"] = utc_now()
    return task


def count_by_status(project_id: int) -> dict[str, int]:
    """How many tasks of this project sit in each status."""
    counts = {name: 0 for name in STATUSES}
    for task in list_tasks(project_id):
        counts[task["status"]] += 1
    return counts
