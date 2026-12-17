"""Сховище нотаток: усе, що стосується зберігання, — в одному класі.

Ендпоінти не знають, що всередині словник. Захочемо базу даних (урок 39) —
перепишемо лише цей файл, а main.py не зміниться.
"""
from .request_log import log_step


class NoteStorage:
    """Нотатки в пам'яті процесу: id → словник нотатки."""

    def __init__(self) -> None:
        self._notes: dict[int, dict] = {
            1: {"id": 1, "title": "Купити молоко", "done": False},
            2: {"id": 2, "title": "Вивчити FastAPI", "done": False},
            3: {"id": 3, "title": "Подзвонити мамі", "done": True},
        }

    def list(self, search: str = "", done: bool | None = None, skip: int = 0, limit: int = 10) -> list[dict]:
        """Нотатки з пошуком, фільтром і сторінкою (skip, limit)."""
        result = list(self._notes.values())
        if search:
            result = [n for n in result if search.lower() in n["title"].lower()]
        if done is not None:
            result = [n for n in result if n["done"] == done]
        return result[skip:skip + limit]

    def get(self, note_id: int) -> dict | None:
        """Нотатка за id або None."""
        return self._notes.get(note_id)

    def create(self, data: dict) -> dict:
        """Додати нотатку з наступним вільним id."""
        new_id = max(self._notes, default=0) + 1
        self._notes[new_id] = {"id": new_id, **data}
        return self._notes[new_id]

    def update(self, note_id: int, changes: dict) -> dict:
        """Змінити поля нотатки (нотатка має існувати)."""
        self._notes[note_id].update(changes)
        return self._notes[note_id]

    def delete(self, note_id: int) -> None:
        """Видалити нотатку (нотатка має існувати)."""
        del self._notes[note_id]


# Одне сховище на весь застосунок
storage = NoteStorage()


def get_storage() -> NoteStorage:
    """Залежність: FastAPI викличе її і передасть сховище ендпоінту або іншій залежності.

    Нижній рівень ланцюжка: сама ні від чого не залежить. Урок 39 замінить її на
    функцію з `yield`, яка відкриватиме і закриватиме сесію бази даних.
    У тестах її можна підмінити: app.dependency_overrides[get_storage] = ...
    """
    log_step("залежність get_storage")
    return storage
