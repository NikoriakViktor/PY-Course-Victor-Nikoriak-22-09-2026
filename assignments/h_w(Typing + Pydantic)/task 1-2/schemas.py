

from datetime import date, datetime  # noqa: F401  -- you will need both
from enum import StrEnum # noqa: F401

from pydantic import (  # noqa: F401  -- you will need all of these
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

# A project slug is lowercase words joined by single hyphens: "taskflow-core".
SLUG_PATTERN = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"


class TaskStatus(StrEnum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"

class TaskPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1)
    description: str = ""
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    assignee_id: int | None = None
    due_date: date | None = None


class TaskUpdate(BaseModel):
    """Body of PATCH /tasks/{task_id}. Same fields as TaskCreate, all optional."""
    model_config = ConfigDict(extra="forbid")
    title: str | None = Field(default=None, min_length=1)
    description: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    assignee_id: int | None = None
    due_date: date | None = None

class TaskRead(BaseModel):
    """Response body for a task.

    Fields: id, project_id, title, description, status, priority,
    assignee_id, due_date, created_at, updated_at.
    """
    id: int
    project_id: int
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    assignee_id: int | None
    due_date: date | None
    created_at: datetime
    updated_at: datetime


class ProjectCreate(BaseModel):
    """Body of POST /projects. Fields: name, slug (optional, derived from name)."""
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    slug: str | None = Field(default=None, pattern=SLUG_PATTERN)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        return value.strip()

    @model_validator(mode="before")
    @classmethod
    def generate_slug(cls, data):
        if isinstance(data, dict) and not data.get("slug"):
            data = data.copy()
            name = data.get("name", "")
            if isinstance(name, str):
                data["slug"] = "-".join(name.strip().lower().split())
        return data

class ProjectRead(BaseModel):
    """Response body for a project. Fields: id, name, slug, owner_id, created_at."""
    id: int
    name: str
    slug: str
    owner_id: int
    created_at: datetime

class CommentCreate(BaseModel):
    """Body of POST /tasks/{task_id}/comments. Fields: body."""
    model_config = ConfigDict(extra="forbid")

    body: str = Field(min_length=1)

class CommentRead(BaseModel):
    """Response body for a comment. Fields: id, task_id, author_id, body, created_at."""
    id: int
    task_id: int
    author_id: int
    body: str
    created_at: datetime

class UserRead(BaseModel):
    """Response body for a user. Fields: id, email, full_name, created_at.

    password_hash is deliberately absent. A read model is what leaves the
    server, so anything you put here is something the client will receive.
    """
    id: int
    email: EmailStr
    full_name: str
    created_at: datetime

def _smoke_check() -> None:
    """Print what each model does with one good payload and one bad one."""
    good = {"title": "Write schemas.py", "priority": "high", "assignee_id": "7"}
    bad = {"title": "", "status": "dooone", "piority": "high"}
    for payload in (good, bad):
        try:
            print("OK      ", TaskCreate.model_validate(payload))
        except ValidationError as error:
            print("REJECTED", error.error_count(), "error(s):")
            for detail in error.errors():
                print("         ", detail["loc"], "--", detail["msg"])


if __name__ == "__main__":
    _smoke_check()

