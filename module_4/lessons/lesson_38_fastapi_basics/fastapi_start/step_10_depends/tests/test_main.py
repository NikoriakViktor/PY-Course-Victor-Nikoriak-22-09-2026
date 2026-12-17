"""Тести кроку 10: перевіряють саме те, що обіцяє цей крок.

Запуск (з папки цього кроку):
    pytest -q

TestClient викликає застосунок напряму — сервер uvicorn для тестів не потрібен.
"""
import importlib

from fastapi.testclient import TestClient


def fresh_client() -> TestClient:
    """Свіжий застосунок: reload скидає словник NOTES до початкового стану."""
    module = importlib.reload(importlib.import_module("main"))
    return TestClient(module.app)


def test_step_10_depends_pagination_and_404() -> None:
    c = fresh_client()
    assert len(c.get("/notes?limit=2").json()) == 2
    assert c.get("/done?limit=0").status_code == 422          # правило з pagination працює і тут
    assert c.get("/notes/99").json() == {"detail": "Нотатку 99 не знайдено"}
    params = [p["name"] for p in c.get("/openapi.json").json()["paths"]["/notes"]["get"]["parameters"]]
    assert {"skip", "limit"} <= set(params)                   # параметри залежності «піднялись» у /docs
