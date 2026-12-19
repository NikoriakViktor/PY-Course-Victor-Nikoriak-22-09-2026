"""A local stand-in for the TaskFlow API, so this lesson needs no internet.

Until now we have written servers. Today we write the client, and a client
needs something to call. This file is that something: the TaskFlow endpoints
answering on 127.0.0.1 with real status lines, real headers and
real JSON.

    python taskflow_stub.py
    curl -i -H "Authorization: Bearer dev-token-change-me" \\
         http://127.0.0.1:8029/projects

Do not modify this file. We only write the clients that call it.

The TaskFlow surface it implements:

    POST   /auth/login
    GET    /projects
    GET    /projects/{project_id}/tasks   ?status=&assignee_id=&page=&page_size=
    POST   /projects/{project_id}/tasks
    GET    /tasks/{task_id}
    PATCH  /tasks/{task_id}

Everything under /lab/ is NOT part of the TaskFlow contract. Those routes exist
only so we can produce a specific failure on demand -- a hang, a 500 that is not
JSON, a service that fails twice and then recovers. They are deliberately named
with verbs, which is exactly what we would never do in a real API.

Two simplifications you would not ship, named here so nobody copies them:

  * the store is a dictionary in memory, where a real service uses the
    PostgreSQL tables of the SQL lesson;
  * the token is a constant instead of a signed JWT, which arrives later in the course.
"""

import json
import os
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HOST = os.environ.get("TASKFLOW_STUB_HOST", "127.0.0.1")
PORT = int(os.environ.get("TASKFLOW_STUB_PORT", "8029"))

# The bearer token this stub accepts. Both sides read it from the environment,
# which is the only reason a default is acceptable here.
TOKEN = os.environ.get("TASKFLOW_TOKEN", "dev-token-change-me")

LOGIN_EMAIL = "dev@taskflow.local"
LOGIN_PASSWORD = "secret"

# How long GET /projects/{project_id}/tasks takes to answer. It stands in for
# the network round trip plus the database query of a real deployment.
LIST_LATENCY_SECONDS = float(os.environ.get("TASKFLOW_LIST_LATENCY", "0.20"))

# Cost of opening one connection. On loopback a TCP handshake is almost free,
# which hides the price of throwing connections away. Set this to 0.02 to see
# what a TLS handshake to a server in another country costs instead.
HANDSHAKE_DELAY_SECONDS = float(os.environ.get("TASKFLOW_HANDSHAKE_DELAY", "0"))

# GET /lab/hang accepts the connection and answers after this long. Long enough
# that "for ever" and "five minutes" look the same from the client.
HANG_SECONDS = 300.0

# GET /lab/flaky fails this many times, then starts working.
FLAKY_FAILURES = 2

PROJECT_COUNT = 20
TASKS_PER_PROJECT = 25

# The spine's page size. A client that ignores ?page= sees only the first 20
# rows of a collection and never learns that the rest exist.
PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

STATUSES = ("todo", "in_progress", "done", "cancelled")
PRIORITIES = ("low", "medium", "high", "urgent")

ITEM_TASK = re.compile(r"^/tasks/(\d+)$")
PROJECT_TASKS = re.compile(r"^/projects/(\d+)/tasks$")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


class Store:
    """The four TaskFlow tables, shrunk to dictionaries."""

    def __init__(self):
        self.lock = threading.Lock()
        self.projects = {}
        self.tasks = {}
        self.next_task_id = 1
        for project_id in range(1, PROJECT_COUNT + 1):
            self.projects[project_id] = {
                "id": project_id,
                "name": f"Project {project_id}",
                "slug": f"project-{project_id}",
                "owner_id": 1,
            }
            for offset in range(TASKS_PER_PROJECT):
                self.add_task(
                    project_id,
                    {
                        "title": f"Task {offset + 1} of project {project_id}",
                        "description": "Seeded by the stub.",
                        "status": STATUSES[offset % len(STATUSES)],
                        "priority": PRIORITIES[offset % len(PRIORITIES)],
                        "assignee_id": (offset % 3) + 1 if offset % 3 else None,
                    },
                )

    def add_task(self, project_id, values):
        with self.lock:
            task_id = self.next_task_id
            self.next_task_id += 1
            task = {
                "id": task_id,
                "project_id": project_id,
                "title": values.get("title"),
                "description": values.get("description", ""),
                "status": values.get("status", "todo"),
                "priority": values.get("priority", "medium"),
                "assignee_id": values.get("assignee_id"),
                "due_date": values.get("due_date"),
                "created_at": now(),
                "updated_at": now(),
            }
            self.tasks[task_id] = task
            return task

    def patch_task(self, task_id, values):
        with self.lock:
            task = self.tasks[task_id]
            for field in ("title", "description", "status", "priority",
                          "assignee_id", "due_date"):
                if field in values:
                    task[field] = values[field]
            task["updated_at"] = now()
            return task

    def project_tasks(self, project_id):
        return sorted(
            (t for t in self.tasks.values() if t["project_id"] == project_id),
            key=lambda t: t["id"],
        )


class Counters:
    """How many TCP connections and requests the TaskFlow routes have seen.

    Requests to /lab/ are not counted, so reading the numbers does not change
    them. This is what makes connection reuse visible instead of theoretical.
    """

    def __init__(self):
        self.lock = threading.Lock()
        self.connections = 0
        self.requests = 0
        self.flaky_calls = 0

    def reset(self):
        with self.lock:
            self.connections = 0
            self.requests = 0
            self.flaky_calls = 0


STORE = Store()
COUNTERS = Counters()


class TaskFlowStubHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # keep-alive, so a reused client can reuse it
    disable_nagle_algorithm = True  # send headers and body without waiting for an ACK
    server_version = "TaskFlowStub/1.0"

    def setup(self):
        if HANDSHAKE_DELAY_SECONDS:
            time.sleep(HANDSHAKE_DELAY_SECONDS)
        super().setup()
        self.counted_connection = False

    # --- plumbing ----------------------------------------------------------

    def log_message(self, fmt, *args):
        if os.environ.get("TASKFLOW_STUB_VERBOSE"):
            super().log_message(fmt, *args)

    def send_body(self, status, body, content_type, extra_headers=()):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        for name, value in extra_headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, payload, extra_headers=()):
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_body(status, body, "application/json", extra_headers)

    def send_api_error(self, status, code, message, details=(), extra_headers=()):
        payload = {"error": {"code": code, "message": message,
                             "details": list(details)}}
        self.send_json(status, payload, extra_headers)

    def read_json(self):
        """Return (values, problem). A malformed body is a 400, not a traceback."""
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length)
        if not raw:
            return None, "the request body is empty"
        try:
            values = json.loads(raw)
        except json.JSONDecodeError as exc:
            return None, f"the request body is not valid JSON: {exc.msg}"
        if not isinstance(values, dict):
            return None, "the request body must be a JSON object"
        return values, None

    def authorized(self):
        header = self.headers.get("Authorization", "")
        return header == f"Bearer {TOKEN}"

    def track(self, path):
        if path.startswith("/lab/"):
            return
        with COUNTERS.lock:
            COUNTERS.requests += 1
            if not self.counted_connection:
                COUNTERS.connections += 1
                self.counted_connection = True

    # --- dispatch ----------------------------------------------------------

    def do_GET(self):
        self.dispatch("GET")

    def do_POST(self):
        self.dispatch("POST")

    def do_PATCH(self):
        self.dispatch("PATCH")

    def dispatch(self, method):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        query = parse_qs(parsed.query, keep_blank_values=True)
        self.track(path)

        if path.startswith("/lab/"):
            self.handle_lab(method, path)
            return

        if path == "/auth/login":
            if method != "POST":
                self.method_not_allowed("POST")
            else:
                self.login()
            return

        if not self.authorized():
            self.send_api_error(
                401, "unauthorized",
                "Send an Authorization: Bearer <token> header.",
                extra_headers=(("WWW-Authenticate", "Bearer"),),
            )
            return

        if path == "/projects":
            if method != "GET":
                self.method_not_allowed("GET")
            else:
                self.send_json(200, list(STORE.projects.values()))
            return

        match = PROJECT_TASKS.match(path)
        if match:
            project_id = int(match.group(1))
            if method == "GET":
                self.list_tasks(project_id, query)
            elif method == "POST":
                self.create_task(project_id)
            else:
                self.method_not_allowed("GET, POST")
            return

        match = ITEM_TASK.match(path)
        if match:
            task_id = int(match.group(1))
            if method == "GET":
                self.read_task(task_id)
            elif method == "PATCH":
                self.update_task(task_id)
            else:
                self.method_not_allowed("GET, PATCH")
            return

        self.send_api_error(404, "not_found", f"No route for {path}.")

    def method_not_allowed(self, allowed):
        self.send_api_error(
            405, "method_not_allowed", f"Allowed methods: {allowed}.",
            extra_headers=(("Allow", allowed),),
        )

    # --- TaskFlow endpoints ------------------------------------------------

    def login(self):
        values, problem = self.read_json()
        if problem:
            self.send_api_error(400, "invalid_body", problem)
            return
        if values.get("email") != LOGIN_EMAIL or values.get("password") != LOGIN_PASSWORD:
            self.send_api_error(401, "invalid_credentials",
                                "Unknown email or wrong password.")
            return
        self.send_json(200, {"token": TOKEN, "user": {"id": 1, "email": LOGIN_EMAIL}})

    def list_tasks(self, project_id, query):
        time.sleep(LIST_LATENCY_SECONDS)
        if project_id not in STORE.projects:
            self.send_api_error(404, "not_found", f"No project {project_id}.")
            return

        rows = STORE.project_tasks(project_id)
        details = []

        status = query.get("status", [None])[0]
        if status is not None:
            if status not in STATUSES:
                details.append(f"status must be one of {', '.join(STATUSES)}")
            else:
                rows = [t for t in rows if t["status"] == status]

        assignee = query.get("assignee_id", [None])[0]
        if assignee is not None:
            if not assignee.isdigit():
                details.append("assignee_id must be an integer")
            else:
                rows = [t for t in rows if t["assignee_id"] == int(assignee)]

        raw_page = query.get("page", ["1"])[0]
        page = int(raw_page) if raw_page.isdigit() and int(raw_page) > 0 else 0
        if page == 0:
            details.append("page must be a positive integer")

        raw_size = query.get("page_size", [str(PAGE_SIZE)])[0]
        size = int(raw_size) if raw_size.isdigit() and int(raw_size) > 0 else 0
        if not 0 < size <= MAX_PAGE_SIZE:
            details.append(f"page_size must be between 1 and {MAX_PAGE_SIZE}")

        unknown = sorted(set(query) - {"status", "assignee_id", "page", "page_size"})
        details.extend(f"unknown query parameter: {name}" for name in unknown)

        if details:
            self.send_api_error(400, "invalid_query",
                                "The query string was rejected.", details)
            return

        start = (page - 1) * size
        self.send_json(200, {
            "count": len(rows),
            "page": page,
            "page_size": size,
            "results": rows[start:start + size],
        })

    def create_task(self, project_id):
        if project_id not in STORE.projects:
            self.send_api_error(404, "not_found", f"No project {project_id}.")
            return
        values, problem = self.read_json()
        if problem:
            self.send_api_error(400, "invalid_body", problem)
            return
        details = self.validate(values, require_title=True)
        if details:
            self.send_api_error(422, "validation_failed",
                                "The task was not created.", details)
            return
        task = STORE.add_task(project_id, values)
        self.send_json(201, task, extra_headers=(("Location", f"/tasks/{task['id']}"),))

    def read_task(self, task_id):
        task = STORE.tasks.get(task_id)
        if task is None:
            self.send_api_error(404, "not_found", f"No task {task_id}.")
            return
        self.send_json(200, task)

    def update_task(self, task_id):
        if task_id not in STORE.tasks:
            self.send_api_error(404, "not_found", f"No task {task_id}.")
            return
        values, problem = self.read_json()
        if problem:
            self.send_api_error(400, "invalid_body", problem)
            return
        details = self.validate(values, require_title=False)
        if details:
            self.send_api_error(422, "validation_failed",
                                "The task was not updated.", details)
            return
        self.send_json(200, STORE.patch_task(task_id, values))

    def validate(self, values, require_title):
        details = []
        if require_title and not str(values.get("title", "")).strip():
            details.append("title is required")
        if "status" in values and values["status"] not in STATUSES:
            details.append(f"status must be one of {', '.join(STATUSES)}")
        if "priority" in values and values["priority"] not in PRIORITIES:
            details.append(f"priority must be one of {', '.join(PRIORITIES)}")
        return details

    # --- lab routes: failures on demand ------------------------------------

    def handle_lab(self, method, path):
        if path == "/lab/hang":
            # The connection is accepted, the request is read, and then nothing
            # happens. This is what a wedged server looks like from outside.
            time.sleep(HANG_SECONDS)
            self.send_json(200, {"finally": True})
        elif path == "/lab/html-error":
            body = (b"<html><head><title>502 Bad Gateway</title></head>"
                    b"<body><h1>502 Bad Gateway</h1><p>nginx</p></body></html>")
            self.send_body(500, body, "text/html; charset=utf-8")
        elif path == "/lab/flaky":
            with COUNTERS.lock:
                COUNTERS.flaky_calls += 1
                attempt = COUNTERS.flaky_calls
            if attempt <= FLAKY_FAILURES:
                self.send_api_error(503, "unavailable",
                                    f"Attempt {attempt} refused.",
                                    extra_headers=(("Retry-After", "1"),))
            else:
                self.send_json(200, {"ok": True, "attempt": attempt})
        elif path == "/lab/redirect":
            self.send_response(302)
            self.send_header("Location", "/lab/stats")
            self.send_header("Content-Length", "0")
            self.end_headers()
        elif path == "/lab/stats":
            with COUNTERS.lock:
                self.send_json(200, {"connections": COUNTERS.connections,
                                     "requests": COUNTERS.requests})
        elif path == "/lab/reset":
            COUNTERS.reset()
            self.send_json(200, {"reset": True})
        else:
            self.send_api_error(404, "not_found", f"No lab route for {path}.")


class TaskFlowStubServer(ThreadingHTTPServer):
    # Room for a burst of simultaneous connections; the default queue of 5
    # makes twenty clients arriving at once wait a full second on Linux.
    request_queue_size = 128


def main():
    server = TaskFlowStubServer((HOST, PORT), TaskFlowStubHandler)
    server.daemon_threads = True
    print(f"TaskFlow stub on http://{HOST}:{PORT}")
    print(f"token: {TOKEN}   (export TASKFLOW_TOKEN to change it on both sides)")
    print(f"GET /projects/<id>/tasks answers after {LIST_LATENCY_SECONDS:.2f}s")
    print(f"opening a connection costs {HANDSHAKE_DELAY_SECONDS:.3f}s")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopping")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
