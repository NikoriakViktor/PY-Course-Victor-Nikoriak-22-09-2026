import requests
import os

BASE = "http://127.0.0.1:8029"
with requests.Session() as session:
    response = session.post(f"{BASE}/auth/login",
    json={
    "email": os.getenv("TASKFLOW_EMAIL"),
    "password": os.getenv("TASKFLOW_PASSWORD")
},
    timeout=5)

    response.raise_for_status()
    data = response.json()
    print(data['token'])
    session.headers.update({"Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"})

    for project_id in (1, 2, 3):
        response = session.get(f"{BASE}/projects/{project_id}/tasks",
                               params={"status": "todo"},
                               timeout=5)

        response.raise_for_status()
        data = response.json()
        print(data)

    response = session.post(f"{BASE}/projects/1/tasks",
    json = {
        "title": "Learn Requests",
        "description": "Practice HTTP requests",
        "status": "todo"
    },
    timeout=5
    )
    response.raise_for_status()
    data = response.json()
    print(response.status_code)
    print(response.headers.get("Location"))


