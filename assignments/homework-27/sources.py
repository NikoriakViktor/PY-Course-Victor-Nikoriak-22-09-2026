"""External task sources for the TaskFlow importer.

This is the code we work with during the lesson. Do not modify it -- we only
write the drivers that call it.

TaskFlow lets a team import tasks it already has in other trackers. Each source
is one external service: we fetch a batch of raw tasks over the network, then
fingerprint the batch so a repeated import can be skipped.

Two functions, two very different kinds of work:

    fetch_source()  waits on the network  -> I/O-bound
    checksum()      computes              -> CPU-bound

Telling those apart is the whole point of this lesson.
"""

import asyncio
import time

# The trackers a TaskFlow team might import from.
SOURCES = (
    "github",
    "jira",
    "trello",
    "asana",
    "linear",
    "gitlab",
    "notion",
    "clickup",
)

# How long one source takes to answer. A real HTTP round trip to a paginated
# tracker API is this slow or slower.
FETCH_SECONDS = 1.0

# Tuned so one checksum() call takes roughly a third of a second on a laptop.
CHECKSUM_ROUNDS = 12_000

TASKS_PER_SOURCE = 50


def sample_batch(name):
    """One source's tasks without the network wait, for CPU-only experiments."""
    return [
        {
            "source": name,
            "external_id": f"{name}-{number}",
            "title": f"Task {number} from {name}",
        }
        for number in range(1, TASKS_PER_SOURCE + 1)
    ]


def fetch_source(name):
    """Fetch one tracker's tasks. Blocking and I/O-bound: it waits, it does not compute."""
    time.sleep(FETCH_SECONDS)  # stands in for the network round trip
    return sample_batch(name)


async def fetch_source_async(name):
    """The same fetch, awaitable.

    Note asyncio.sleep, not time.sleep. time.sleep would block the event loop
    and every other coroutine along with it.
    """
    await asyncio.sleep(FETCH_SECONDS)
    return sample_batch(name)


def checksum(tasks):
    """Fingerprint a batch so an unchanged re-import can be skipped.

    Deliberately plain Python arithmetic: it holds the GIL from start to finish,
    which is exactly what makes it CPU-bound.
    """
    value = 0
    for _ in range(CHECKSUM_ROUNDS):
        for task in tasks:
            for character in task["external_id"]:
                value = (value * 31 + ord(character)) % 1_000_000_007
    return value
