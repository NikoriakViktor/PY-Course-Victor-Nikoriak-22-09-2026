"""TaskFlow as a FastAPI application -- the starter file for this lesson.
"""

from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Response
from schemas import TaskCreate, TaskUpdate, TaskRead

app = FastAPI(
    title="TaskFlow API",
    version="0.1.0",
    summary="Team task tracker -- the API designed in the REST design lesson.",
)

# --- the store --------------------------------------------------------------

# The status and priority values the API accepts. Same spelling as in the SQL lesson.
STATUSES = ("todo", "in_progress", "done", "cancelled")
PRIORITIES = ("low", "medium", "high", "urgent")

USERS = {
    1: {
        "id": 1,
        "email": "olena@taskflow.dev",
        "full_name": "Olena Kovalenko",
        # A password hash belongs in the row and must never leave the server.
        "password_hash": "$2b$12$fkYh4Xk1Qq0m0Nn8bYh9wZ5v0m6y5auQ1o5m8Qf3Kx7Lw2Rt6Vu",
        "created_at": "2026-01-12T09:00:00Z",
    },
    2: {
        "id": 2,
        "email": "taras@taskflow.dev",
        "full_name": "Taras Bondarenko",
        "password_hash": "$2b$12$8bYh9wZ5v0m6y5auQ1o5m8Qf3Kx7Lw2Rt6VufkYh4Xk1Qq0m0Nn8",
        "created_at": "2026-01-12T09:04:00Z",
    },
}

PROJECTS = {
    1: {
        "id": 1,
        "name": "Website relaunch",
        "slug": "website-relaunch",
        "owner_id": 1,
        "created_at": "2026-02-01T10:00:00Z",
    },
    2: {
        "id": 2,
        "name": "Mobile app",
        "slug": "mobile-app",
        "owner_id": 1,
        "created_at": "2026-02-03T11:30:00Z",
    },
}

TASKS = {
    1: {
        "id": 1,
        "project_id": 1,
        "title": "Draft the new landing page copy",
        "description": "Three variants, one per audience segment.",
        "status": "in_progress",
        "priority": "high",
        "assignee_id": 2,
        "due_date": "2026-03-01",
        "created_at": "2026-02-01T10:15:00Z",
        "updated_at": "2026-02-08T16:40:00Z",
    },
    2: {
        "id": 2,
        "project_id": 1,
        "title": "Audit the current page load time",
        "description": "",
        "status": "todo",
        "priority": "medium",
        "assignee_id": None,
        "due_date": None,
        "created_at": "2026-02-02T09:05:00Z",
        "updated_at": "2026-02-02T09:05:00Z",
    },
    3: {
        "id": 3,
        "project_id": 2,
        "title": "Pick a push notification provider",
        "description": "Compare pricing above 100k devices.",
        "status": "todo",
        "priority": "urgent",
        "assignee_id": 1,
        "due_date": "2026-02-20",
        "created_at": "2026-02-03T11:45:00Z",
        "updated_at": "2026-02-03T11:45:00Z",
    },
}

_counters = {"project": len(PROJECTS), "task": len(TASKS)}


def new_id(table: str) -> int:
    """Hand out the next id for one table, the way a database sequence would."""
    _counters[table] += 1
    return _counters[table]


def utc_now():
    """A UTC timestamp in the same shape as the seeded rows."""
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return stamp.replace("+00:00", "Z")


# --- endpoints --------------------------------------------------------------
# One endpoint ships with the starter so the app answers something the moment
# you run it. We write the rest of the API surface together during the lesson.

@app.get('/tasks/{task_id}')
def get_task(task_id: int):
    if task_id not in TASKS:
        raise HTTPException(status_code=404, detail="ID not found")

    return TASKS[task_id]

@app.delete("/tasks/{task_id}", status_code=204)
def delete_item(task_id: int):
    if task_id not in TASKS:
        raise HTTPException(status_code=404, detail="Item not found")

    del TASKS[task_id]
    return None

@app.patch("/tasks/{task_id}", response_model=TaskRead)
def update_task(task_id: int, payload: TaskUpdate):
    if task_id not in TASKS:
        raise HTTPException(status_code=404, detail="Item not found")

    TASKS[task_id].update(payload.model_dump(exclude_unset=True))
    TASKS[task_id]["updated_at"] = utc_now()

    return TASKS[task_id]

@app.post("/projects/{project_id}/tasks", response_model=TaskRead)
def create_task(project_id: int, payload: TaskCreate, response: Response):
    if project_id not in PROJECTS:
        raise HTTPException(status_code=404, detail="ID not found")

    task_id = new_id("task")
    new_task = {
        "id": task_id,
        "project_id": project_id,
        "title": payload.title,
        "description": payload.description,
        "status": payload.status,
        "priority": payload.priority,
        "assignee_id": payload.assignee_id,
        "due_date": payload.due_date,
        "created_at": utc_now(),
        "updated_at": utc_now(),
    }
    TASKS[task_id] = new_task
    response.headers["Location"] = f"/tasks/{task_id}"
    return new_task

@app.get("/projects")
def list_projects():
    """List every project. Filtering by owner arrives with authentication, later in this module."""
    return [PROJECTS[project_id] for project_id in sorted(PROJECTS)]