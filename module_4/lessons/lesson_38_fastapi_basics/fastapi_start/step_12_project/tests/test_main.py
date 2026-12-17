"""Тести кроку 12: перевіряють саме те, що обіцяє цей крок.

Запуск (з папки цього кроку):
    pytest -q

TestClient викликає застосунок напряму — сервер uvicorn для тестів не потрібен.
"""
from fastapi.testclient import TestClient


def test_step_12_project() -> None:
    from notes_app.main import app
    from notes_app.storage import NoteStorage, get_storage

    fresh = NoteStorage()                                  # чисте сховище для тесту
    app.dependency_overrides[get_storage] = lambda: fresh
    try:
        c = TestClient(app)
        created = c.post("/notes", json={"title": "Тест"}).json()
        assert created == {"id": 4, "title": "Тест", "done": False}
        assert c.patch("/notes/4", json={"title": "Тест 2"}).json()["title"] == "Тест 2"
        assert [n["id"] for n in c.get("/notes?skip=1&limit=2").json()] == [2, 3]
        assert c.delete("/notes/4").status_code == 204
        assert c.get("/notes/4").status_code == 404
        assert c.get("/health").json() == {"status": "ok"}
    finally:
        app.dependency_overrides.clear()
