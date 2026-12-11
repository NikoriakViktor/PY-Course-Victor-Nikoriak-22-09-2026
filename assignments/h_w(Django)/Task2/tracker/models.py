from django.conf import settings
from django.db import models


class Status(models.TextChoices):
    """The four task states, spelled exactly as in lesson 29's CHECK clause."""

    TODO = "todo", "To do"
    IN_PROGRESS = "in_progress", "In progress"
    DONE = "done", "Done"
    CANCELLED = "cancelled", "Cancelled"


class Priority(models.TextChoices):
    """The four priority levels, likewise."""

    LOW = "low", "Low"
    MEDIUM = "medium", "Medium"
    HIGH = "high", "High"
    URGENT = "urgent", "Urgent"


class Project(models.Model):
    """A board a team works on. Owned by exactly one user."""

    name = models.TextField()
    slug = models.TextField(unique=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="projects",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(name=""),
                name="tracker_project_name_not_empty",
            ),
        ]

    def __str__(self):
        return self.name


class Task(models.Model):
    """One unit of work on a project."""

    Status = Status
    Priority = Priority

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="tasks",
    )
    title = models.TextField()
    # blank=True, no null: an empty description is an empty string, not NULL.
    description = models.TextField(blank=True)
    status = models.TextField(choices=Status, default=Status.TODO)
    priority = models.TextField(choices=Priority, default=Priority.MEDIUM)
    # null=True and blank=True: an unassigned task really has no assignee.
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tasks",
    )
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(title=""),
                name="tracker_task_title_not_empty",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=Status.values),
                name="tracker_task_status_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(priority__in=Priority.values),
                name="tracker_task_priority_valid",
            ),
        ]

    def __str__(self):
        return self.title


class Comment(models.Model):
    """A message on a task."""

    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(body=""),
                name="tracker_comment_body_not_empty",
            ),
        ]

    def __str__(self):
        return f"{self.author} on {self.task}"
