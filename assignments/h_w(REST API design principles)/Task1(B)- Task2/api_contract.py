
"""The TaskFlow API contract, written as plain Python data.

An API design is a decision, and a decision can be checked. This file holds two
things:

    CONTRACT       the endpoints of TaskFlow, one dict per endpoint
    check_contract the rules of this lesson, applied to any such list

During the lesson we fill CONTRACT in together, endpoint by endpoint, and run
the checker after every step. The checker never talks about frameworks -- it
only knows the rules a REST interface is expected to keep:

    * a path names a thing, not an action        -> no verbs in paths
    * a collection is a plural noun              -> /tasks, not /task
    * an identifier belongs to its collection    -> /tasks/{task_id}
    * a method already says what is happening    -> no /tasks/{task_id}/delete
    * the status code carries the outcome        -> never 200 with an error body
    * a created resource has an address          -> 201 plus Location
    * an empty response says so                  -> 204 and no body
    * anything that writes can fail              -> declare a 4xx
    * a page is only stable with a stable sort   -> pagination needs an order

Run it directly to see the report:

    python api_contract.py
"""

import re

# The methods this lesson uses. HEAD and OPTIONS exist too, but a server gives
# you sensible defaults for both, so they are not part of a design discussion.
HTTP_METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE")

# Safe: the client asks the server not to change anything (RFC 9110, 9.2.1).
SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})

# Idempotent: sending the same request twice leaves the server in the state one
# request would have left it in (RFC 9110, 9.2.2). Note POST is missing.
IDEMPOTENT_METHODS = frozenset({"GET", "HEAD", "OPTIONS", "PUT", "DELETE"})

# The status codes this lesson claims are worth designing with. Anything else in
# a contract is either a typo or a code nobody agrees on the meaning of.
KNOWN_STATUSES = {
    200: "OK",
    201: "Created",
    204: "No Content",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    409: "Conflict",
    422: "Unprocessable Content",
    429: "Too Many Requests",
    500: "Internal Server Error",
}

# Words that turn a path segment into a remote procedure call. The list is
# short on purpose: these are the ones that actually show up in real reviews.
VERB_WORDS = frozenset({
    "get", "list", "fetch", "read", "show", "find", "search", "query",
    "create", "add", "new", "make", "insert", "post", "save", "store",
    "update", "edit", "modify", "change", "set", "patch", "assign",
    "delete", "remove", "destroy", "drop", "clear", "archive", "close",
    "login", "logout", "register", "signup", "signin", "authenticate",
    "send", "process", "execute", "run", "do", "perform", "check",
})

# Authentication is the honest exception. "Log in" is a procedure, not a
# resource, and every large API on the internet models it as one. We write the
# exception down instead of pretending the rule was never broken.
RPC_EXCEPTIONS = frozenset({
    ("POST", "/auth/register"),
    ("POST", "/auth/login"),
})

VERSION_SEGMENT = re.compile(r"^v\d+$")
PARAMETER_SEGMENT = re.compile(r"^\{[a-z][a-z0-9_]*\}$")
QUERY_PARAMETER = re.compile(r"^[a-z][a-z0-9_]*$")


def endpoint(
    method,
    path,
    summary,
    statuses,
    query=(),
    headers=(),
    request_body=False,
    response_body=True,
    default_sort=None,
    reports_errors_in_body=False,
):
    """Describe one endpoint.

    method                  one of HTTP_METHODS
    path                    the template, e.g. "/projects/{project_id}/tasks"
    summary                 one line of documentation; an endpoint nobody can
                            describe in one line is usually two endpoints
    statuses                every status this endpoint is allowed to return
    query                   query parameter names, for collections
    headers                 response headers worth promising, e.g. "Location"
    request_body            does the client send JSON?
    response_body           does the server send JSON back?
    default_sort            the order rows come back in when the client does not
                            choose one; required for anything paginated
    reports_errors_in_body  set True to describe the anti-pattern where failures
                            come back as 200 with {"error": ...}
    """
    return {
        "method": method,
        "path": path,
        "summary": summary,
        "statuses": tuple(statuses),
        "query": tuple(query),
        "headers": tuple(headers),
        "request_body": request_body,
        "response_body": response_body,
        "default_sort": default_sort,
        "reports_errors_in_body": reports_errors_in_body,
    }


def label(ep):
    """How an endpoint is named in a report line."""
    return f"{ep['method']} {ep['path']}"


def segments(path):
    """The path split into segments, without the empty first one."""
    return [s for s in path.split("/") if s]


def is_parameter(segment):
    return segment.startswith("{") and segment.endswith("}")


def words(segment):
    """Split a segment into lowercase words: getTasks -> ['get', 'tasks']."""
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", segment)
    return [w.lower() for w in re.split(r"[-_\s]+", spaced) if w]


def is_rpc_exception(ep):
    return (ep["method"], ep["path"]) in RPC_EXCEPTIONS


# --- rules -----------------------------------------------------------------
# Each rule takes one endpoint and returns a list of problems with it.


def rule_method_is_known(ep):
    if ep["method"] not in HTTP_METHODS:
        return [f"method {ep['method']!r} is not one of {', '.join(HTTP_METHODS)}"]
    return []


def rule_summary_exists(ep):
    if not ep["summary"].strip():
        return ["has no summary; an endpoint nobody can describe is not designed yet"]
    return []


def rule_path_shape(ep):
    path = ep["path"]
    problems = []
    if not path.startswith("/"):
        problems.append("path must start with '/'")
    if len(path) > 1 and path.endswith("/"):
        problems.append("path must not end with '/'; /tasks and /tasks/ are two URLs")
    for segment in segments(path):
        if is_parameter(segment):
            if not PARAMETER_SEGMENT.match(segment):
                problems.append(f"parameter {segment!r} must look like {{snake_case}}")
        elif segment != segment.lower():
            problems.append(f"segment {segment!r} must be lowercase")
    return problems


def rule_no_verbs_in_path(ep):
    if is_rpc_exception(ep):
        return []
    problems = []
    for segment in segments(ep["path"]):
        if is_parameter(segment):
            continue
        first = words(segment)[0] if words(segment) else ""
        if first in VERB_WORDS:
            problems.append(
                f"segment {segment!r} starts with the verb {first!r}; "
                f"the method already says what happens, the path says to what"
            )
    return problems


def rule_collections_are_plural(ep):
    if is_rpc_exception(ep):
        return []
    problems = []
    for segment in segments(ep["path"]):
        if is_parameter(segment) or VERSION_SEGMENT.match(segment):
            continue
        if not segment.endswith("s"):
            problems.append(
                f"segment {segment!r} is singular; a collection is a plural noun"
            )
    return problems


def rule_parameter_belongs_to_its_collection(ep):
    parts = segments(ep["path"])
    problems = []
    for index, segment in enumerate(parts):
        if not is_parameter(segment):
            continue
        name = segment.strip("{}")
        if not name.endswith("_id"):
            problems.append(f"parameter {segment!r} should be named {{<resource>_id}}")
            continue
        expected = name[: -len("_id")] + "s"
        if index == 0 or parts[index - 1] != expected:
            problems.append(
                f"parameter {segment!r} must follow /{expected}, not /{parts[index - 1]}"
                if index
                else f"parameter {segment!r} cannot be the first segment"
            )
    return problems


def rule_statuses_are_known(ep):
    return [
        f"status {code} is not one of the codes this API commits to"
        for code in ep["statuses"]
        if code not in KNOWN_STATUSES
    ]


def rule_exactly_one_success(ep):
    successes = [code for code in ep["statuses"] if 200 <= code < 300]
    if len(successes) == 0:
        return ["declares no 2xx; what does success look like?"]
    if len(successes) > 1:
        return [
            f"declares several success codes {successes}; a client cannot branch "
            f"on a coin flip -- pick one"
        ]
    return []


def rule_body_matches_status(ep):
    statuses = ep["statuses"]
    problems = []
    if ep["response_body"] and not ({200, 201} & set(statuses)):
        problems.append("returns a body but declares neither 200 nor 201")
    if not ep["response_body"]:
        if 204 not in statuses:
            problems.append("returns no body, so its success code should be 204")
        if {200, 201} & set(statuses):
            problems.append("declares 200/201 but sends no body")
    if 204 in statuses and ep["response_body"]:
        problems.append("204 means No Content, so it cannot carry a body")
    return problems


def rule_created_has_location(ep):
    if 201 not in ep["statuses"]:
        return []
    problems = []
    if ep["method"] not in ("POST", "PUT"):
        problems.append(f"{ep['method']} declares 201; only POST or PUT create resources")
    if "Location" not in ep["headers"] and not is_rpc_exception(ep):
        problems.append("declares 201 but no Location header; where did the thing land?")
    return problems


def rule_post_creates(ep):
    if ep["method"] != "POST" or is_rpc_exception(ep):
        return []
    if 201 not in ep["statuses"]:
        return ["POST creates a resource, so it should answer 201, not 200"]
    return []


def rule_request_body_matches_method(ep):
    method = ep["method"]
    if method in ("POST", "PUT", "PATCH") and not ep["request_body"]:
        return [f"{method} without a request body -- what is being written?"]
    if method in ("GET", "DELETE") and ep["request_body"]:
        return [f"{method} must not require a request body"]
    return []


def rule_safe_method_does_not_write(ep):
    if ep["method"] in SAFE_METHODS and {201, 204} & set(ep["statuses"]):
        return [f"{ep['method']} is safe; it must not report having changed anything"]
    return []


def rule_mutation_declares_failure(ep):
    if ep["method"] in SAFE_METHODS:
        return []
    if not any(400 <= code < 500 for code in ep["statuses"]):
        return ["writes but declares no 4xx; every write can be refused"]
    return []


def rule_addressed_resource_can_be_missing(ep):
    has_parameter = any(is_parameter(s) for s in segments(ep["path"]))
    if has_parameter and 404 not in ep["statuses"]:
        return ["addresses a resource by id but never declares 404"]
    return []


def rule_errors_use_status_codes(ep):
    if ep["reports_errors_in_body"]:
        return [
            "reports errors as 200 with an error field; a client cannot tell that "
            "apart from success without parsing the body"
        ]
    return []


def rule_query_parameters_are_snake_case(ep):
    return [
        f"query parameter {name!r} must be lowercase snake_case"
        for name in ep["query"]
        if not QUERY_PARAMETER.match(name)
    ]


def rule_pagination_needs_a_stable_sort(ep):
    if "page" not in ep["query"]:
        return []
    order = ep["default_sort"]
    if not order:
        return [
            "is paginated but has no default_sort; without a total order the same "
            "row can appear on two pages and another on none"
        ]
    last = order.split(",")[-1].strip().lstrip("-")
    if last != "id":
        return [
            f"default_sort {order!r} does not end in a unique tiebreaker; "
            f"append ',id' so rows with equal values keep a fixed order"
        ]
    return []


RULES = (
    rule_method_is_known,
    rule_summary_exists,
    rule_path_shape,
    rule_no_verbs_in_path,
    rule_collections_are_plural,
    rule_parameter_belongs_to_its_collection,
    rule_statuses_are_known,
    rule_exactly_one_success,
    rule_body_matches_status,
    rule_created_has_location,
    rule_post_creates,
    rule_request_body_matches_method,
    rule_safe_method_does_not_write,
    rule_mutation_declares_failure,
    rule_addressed_resource_can_be_missing,
    rule_errors_use_status_codes,
    rule_query_parameters_are_snake_case,
    rule_pagination_needs_a_stable_sort,
)


def check_contract(contract):
    """Return every rule violation in the contract, as a list of strings.

    An empty list means the design keeps every rule this lesson teaches. It does
    not mean the API is good -- no checker can tell you that.
    """
    problems = []

    seen = set()
    for ep in contract:
        key = (ep["method"], ep["path"])
        if key in seen:
            problems.append(f"{label(ep)}: declared twice")
        seen.add(key)

    versioned = {bool(VERSION_SEGMENT.match(segments(ep["path"])[0])) for ep in contract
                 if segments(ep["path"])}
    if versioned == {True, False}:
        problems.append("some paths carry a version prefix and some do not; pick one")

    for ep in contract:
        for rule in RULES:
            for problem in rule(ep):
                problems.append(f"{label(ep)}: {problem}")
    return problems


def contract_notes(contract):
    """Rules we knowingly break, listed so nobody has to rediscover them."""
    return [
        f"{label(ep)}: accepted RPC exception -- authentication is a procedure, "
        f"not a resource"
        for ep in contract
        if is_rpc_exception(ep)
    ]


def print_report(name, contract):
    """Print the report for one contract. Returns True when it is clean."""
    problems = check_contract(contract)
    print(f"=== {name}: {len(contract)} endpoint(s), {len(problems)} problem(s)")
    for note in contract_notes(contract):
        print(f"  note  {note}")
    for problem in problems:
        print(f"  FAIL  {problem}")
    if not problems:
        print("  OK    every rule holds")
    print()
    return not problems


# --- the contract we design in class ---------------------------------------
# One endpoint to show the shape. We add the rest during the lesson.

CONTRACT = [
    endpoint(
        "GET", "/projects",
        summary="List the projects the caller owns.",
        statuses=(200, 401),
    ),
    # Every endpoint we design today goes here, in the order a newcomer should
    # read them. Add below this line.
]


# --- designs that do not survive review ------------------------------------
# These are the ones we look at in Block 1. Each is a real pattern from a real
# codebase, and each fails for a reason worth being able to say out loud.

SMELLS = [
    endpoint(
        "POST", "/getTasks",
        summary="Return the tasks of a project.",
        statuses=(200,),
        request_body=True,
    ),
    endpoint(
        "POST", "/tasks/{task_id}/delete",
        summary="Delete a task.",
        statuses=(200,),
        request_body=True,
    ),
    endpoint(
        "GET", "/task/{task_id}",
        summary="Read one task.",
        statuses=(200,),
    ),
    endpoint(
        "POST", "/projects",
        summary="Create a project and report failures in the body.",
        statuses=(200,),
        request_body=True,
        reports_errors_in_body=True,
    ),
    endpoint(
        "GET", "/projects/{project_id}/tasks",
        summary="List a project's tasks, page by page.",
        statuses=(200, 401, 403, 404),
        query=("status", "assignee_id", "page"),
    ),
]


def main():
    clean = print_report("TaskFlow contract", CONTRACT)
    print_report("Designs from the wild", SMELLS)
    return 0 if clean else 1


if __name__ == "__main__":
    raise SystemExit(main())