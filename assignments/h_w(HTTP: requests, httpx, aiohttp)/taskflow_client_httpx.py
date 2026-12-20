import os
import httpx

BASE = "http://127.0.0.1:8029"

timeout = httpx.Timeout(connect=1.0, read=4.0, write=4.0, pool=1.0)

class TaskFlowUnavailable(Exception):
    pass


class TaskFlowRejected(Exception):
    pass

def _request(client, method, path, **kwargs):
    try:
        response = client.request(method, path, **kwargs)

    except httpx.TransportError as error:
        raise TaskFlowUnavailable(
            f"TaskFlow недоступний: {type(error).__name__}"
        ) from error

    check_response(response)
    return response



def check_response(response):
    if response.is_success:
        return

    try:
        code = response.json()["error"]["code"]
    except (ValueError, KeyError, TypeError):
        code = None

    if response.status_code >= 500:
        raise TaskFlowUnavailable(f"TaskFlow недоступний, code: {code}")

    if response.status_code >= 400:
        raise TaskFlowRejected(f"Запит відхилено, code: {code}")


def get_tasks(client, project_id, status=None, assignee_id=None):
    tasks = []
    page = 1

    params = {}

    if status is not None:
        params["status"] = status

    if assignee_id is not None:
        params["assignee_id"] = assignee_id

    while True:
        params["page"] = page

        response = _request(
            client,
            "GET",
            f"/projects/{project_id}/tasks",
            params=params
        )

        data = response.json()

        tasks.extend(data["results"])

        if data["page"] * data["page_size"] >= data["count"]:
            break

        page = data["page"] + 1

    return tasks


def main():
    with httpx.Client(base_url=BASE, timeout=timeout) as client:
        client.headers.update({
            "Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"
        })

        login_response = _request(
            client,
            "POST",
            "/auth/login",
            json={
                "email": os.getenv("TASKFLOW_EMAIL"),
                "password": os.getenv("TASKFLOW_PASSWORD")
            }
        )

        print("Login successful:", login_response.json())
        tasks = get_tasks(client, 1)
        print(f"Отримано завдань: {len(tasks)}")
        print(tasks)


if __name__ == "__main__":
    main()



