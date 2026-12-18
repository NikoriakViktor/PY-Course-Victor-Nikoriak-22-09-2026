from api_contract import endpoint, print_report

COLLEAGUE_DRAFT = [
    endpoint("GET", "/projects/{project_id}/comments",
             summary="List the comments of a project.",
             statuses=(200,404), query=("page",), default_sort="id"),
    endpoint("POST", "/tasks",
            headers=("Location",),
             summary="Create a task.",
             statuses=(201, 400), request_body=True),
    endpoint("PUT", "/tasks/{task_id}",
             summary="Rename a task.",
             statuses=(200, 404), request_body=True),
    endpoint("DELETE", "/tasks/{task_id}",
             summary="Delete a task.",
             statuses=(200, 404)),
]

print_report("Colleague's draft", COLLEAGUE_DRAFT)