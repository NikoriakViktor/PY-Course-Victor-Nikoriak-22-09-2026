"""Fill the TaskFlow database with the same rows lesson 29 inserted in SQL.

Run it from the project root, next to manage.py:

    python seed_taskflow.py

It is safe to run twice: it deletes what it created and recreates it, so every
student ends up with byte-identical data and therefore identical query counts.

Two things worth reading before you run it:

1. The three lines under "bootstrap" are how any plain Python script gets access
   to Django. manage.py does exactly this for you; outside manage.py you do it
   yourself.
2. Nothing here is a password. Seeded teammates get an unusable password, so
   none of them can log in. Your own login comes from `manage.py createsuperuser`.
"""

# --- bootstrap: teach Django where the settings are, then load the apps ------
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "taskflow.settings")
django.setup()
# ---------------------------------------------------------------------------

import datetime

from django.contrib.auth.models import User
from django.db import transaction

from tracker.models import Comment, Project, Task

TEAM = [
    ("olena", "olena.kovalenko@taskflow.dev", "Olena", "Kovalenko"),
    ("andrii", "andrii.bondarenko@taskflow.dev", "Andrii", "Bondarenko"),
    ("kateryna", "kateryna.tkachenko@taskflow.dev", "Kateryna", "Tkachenko"),
    ("dmytro", "dmytro.shevchuk@taskflow.dev", "Dmytro", "Shevchuk"),
    ("iryna", "iryna.melnyk@taskflow.dev", "Iryna", "Melnyk"),
]

PROJECTS = [
    ("Website Redesign", "website-redesign", "olena"),
    ("Mobile App", "mobile-app", "andrii"),
    ("Billing", "billing", "olena"),
    ("Data Platform", "data-platform", "olena"),
]

# project slug, title, status, priority, assignee username or None, due date
TASKS = [
    (
        "website-redesign",
        "Draft the new landing page copy",
        "in_progress",
        "high",
        "andrii",
        "2026-09-01",
    ),
    (
        "website-redesign",
        "Pick a colour palette",
        "todo",
        "medium",
        "kateryna",
        "2026-09-05",
    ),
    (
        "website-redesign",
        "Migrate the blog to the new layout",
        "todo",
        "low",
        None,
        None,
    ),
    (
        "website-redesign",
        "Fix the mobile navigation menu",
        "done",
        "urgent",
        "andrii",
        "2026-08-20",
    ),
    ("website-redesign", "Audit page load times", "todo", "high", None, "2026-09-10"),
    (
        "website-redesign",
        "Replace the stock photos",
        "cancelled",
        "low",
        "dmytro",
        None,
    ),
    (
        "website-redesign",
        "Write the release notes",
        "todo",
        "medium",
        "olena",
        "2026-09-12",
    ),
    (
        "website-redesign",
        "Set up analytics on the new pages",
        "in_progress",
        "medium",
        "kateryna",
        "2026-09-03",
    ),
    (
        "mobile-app",
        "Ship the push-notification prototype",
        "in_progress",
        "high",
        "dmytro",
        "2026-09-08",
    ),
    (
        "mobile-app",
        "Investigate crash on Android 14",
        "todo",
        "urgent",
        "iryna",
        "2026-08-25",
    ),
    (
        "billing",
        "Reconcile last month invoices",
        "done",
        "medium",
        "iryna",
        "2026-08-05",
    ),
]

COMMENTS = [
    (
        "Draft the new landing page copy",
        "olena",
        "First draft is in the shared doc, please review the hero section.",
    ),
    (
        "Draft the new landing page copy",
        "andrii",
        "Hero section reads well. The pricing paragraph is still too long.",
    ),
    (
        "Fix the mobile navigation menu",
        "kateryna",
        "Reproduced on iOS 18 as well, not Android only.",
    ),
    (
        "Fix the mobile navigation menu",
        "andrii",
        "Fixed by moving the menu out of the sticky header.",
    ),
]

# Project 4 stands in for a board the lesson 27 importer filled up. It exists so
# that a query count that looks harmless on 8 rows becomes obvious on 300.
IMPORTED_TASK_COUNT = 300

STATUSES = ["todo", "todo", "in_progress", "done", "cancelled"]
PRIORITIES = ["low", "medium", "medium", "high", "urgent"]


def date_or_none(value):
    return datetime.date.fromisoformat(value) if value else None


@transaction.atomic
def seed():
    """Rebuild the demo data from scratch, inside one transaction."""
    Comment.objects.all().delete()
    Task.objects.all().delete()
    Project.objects.all().delete()
    User.objects.filter(username__in=[username for username, *_ in TEAM]).delete()

    users = {}
    for username, email, first_name, last_name in TEAM:
        user = User(
            username=username, email=email, first_name=first_name, last_name=last_name
        )
        # Seeded teammates are not meant to log in, so they get no usable
        # password at all -- safer than inventing one and leaving it in a file.
        user.set_unusable_password()
        user.save()
        users[username] = user

    projects = {
        slug: Project.objects.create(name=name, slug=slug, owner=users[owner])
        for name, slug, owner in PROJECTS
    }

    tasks = {}
    for slug, title, status, priority, assignee, due in TASKS:
        tasks[title] = Task.objects.create(
            project=projects[slug],
            title=title,
            status=status,
            priority=priority,
            assignee=users[assignee] if assignee else None,
            due_date=date_or_none(due),
        )

    for title, author, body in COMMENTS:
        Comment.objects.create(task=tasks[title], author=users[author], body=body)

    team = list(users.values())
    Task.objects.bulk_create(
        Task(
            project=projects["data-platform"],
            title=f"Imported task {number}",
            description="Pulled in by the TaskFlow importer from an external tracker.",
            status=STATUSES[number % len(STATUSES)],
            priority=PRIORITIES[number % len(PRIORITIES)],
            assignee=team[number % len(team)],
            due_date=datetime.date(2026, 9, 1) + datetime.timedelta(days=number % 30),
        )
        for number in range(1, IMPORTED_TASK_COUNT + 1)
    )


def report():
    for model in (User, Project, Task, Comment):
        print(f"{model.__name__:<10}{model.objects.count():>6}")


if __name__ == "__main__":
    seed()
    report()
