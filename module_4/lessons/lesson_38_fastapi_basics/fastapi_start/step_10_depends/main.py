"""Крок 10. Залежності (Depends): спільний код для кількох ендпоінтів.

Проблема (подивись на крок 9):
    - параметри `limit` з правилами `Query(10, ge=1, le=100)` треба повторювати
      в кожному ендпоінті, де є список;
    - `find_note(note_id)` ми викликаємо вручну в get, patch і delete —
      забув в одному місці → там немає 404.

Рішення — залежність:
    Залежність — це звичайна функція. Ендпоінт каже FastAPI:
    «перш ніж викликати мене, виклич цю функцію і дай мені її результат».
    Записується так:   page: Annotated[dict, Depends(pagination)]
                       ^ ім'я  ^ тип результату  ^ яку функцію викликати

Що нового (порівняно з кроком 9):
    - `pagination` — спільні параметри skip/limit для двох списків;
    - `get_note_or_404` — дістає нотатку за `note_id` зі шляху або кидає 404;
    - ендпоінти отримують ГОТОВУ нотатку і вже не перевіряють, чи вона є.

Хто від чого залежить:

    GET /notes          ← pagination   ← skip, limit (з рядка запиту)
    GET /done           ← pagination   ← skip, limit (з рядка запиту)
    GET /notes/{id}     ← get_note_or_404 ← note_id (зі шляху)
    PATCH /notes/{id}   ← get_note_or_404 ← note_id (зі шляху)   + тіло NoteUpdate
    DELETE /notes/{id}  ← get_note_or_404 ← note_id (зі шляху)

Запуск:
    uvicorn main:app --reload

Що спробувати:
    http://127.0.0.1:8000/notes?limit=2      → 2 нотатки
    http://127.0.0.1:8000/done?limit=0       → 422: правило з pagination працює і тут
    http://127.0.0.1:8000/notes/99           → 404 від get_note_or_404, ендпоінт не викликався
    /docs → у GET /notes є параметри skip і limit, хоча у функції list_notes їх немає:
            FastAPI «підняв» параметри залежності в ендпоінт.
"""
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from request_log import log_requests, log_step

app = FastAPI(title="Нотатки", version="0.10.0")
log_requests(app)                    # друкує кожен запит у консоль uvicorn (див. request_log.py)

NOTES = {
    1: {"id": 1, "title": "Купити молоко", "done": False},
    2: {"id": 2, "title": "Вивчити FastAPI", "done": False},
    3: {"id": 3, "title": "Подзвонити мамі", "done": True},
}


class NoteUpdate(BaseModel):
    """Вхід для PATCH: надсилаєш лише те, що міняєш."""
    title: str | None = Field(None, min_length=1, max_length=100)
    done: bool | None = None


class Note(BaseModel):
    """Вихід: нотатка, як її бачить клієнт."""
    id: int
    title: str
    done: bool


# ---------------------------------------------------------------------------
# Залежності — звичайні функції. Їхні параметри FastAPI заповнює так само,
# як параметри ендпоінта: зі шляху, з рядка запиту, з тіла.
# ---------------------------------------------------------------------------

def pagination(
    skip: int = Query(0, ge=0, description="скільки нотаток пропустити"),
    limit: int = Query(10, ge=1, le=100, description="скільки нотаток віддати (1–100)"),
) -> dict:
    """Спільні параметри сторінки: описані ОДИН раз, працюють у кожному списку."""
    log_step("залежність pagination", skip=skip, limit=limit)
    return {"skip": skip, "limit": limit}


def get_note_or_404(note_id: int) -> dict:
    """Нотатка за `note_id` зі шляху. Немає — 404, і ендпоінт навіть не викликається."""
    log_step("залежність get_note_or_404", note_id=note_id)
    if note_id not in NOTES:
        raise HTTPException(status_code=404, detail=f"Нотатку {note_id} не знайдено")
    return NOTES[note_id]


# Скорочення, щоб не писати Annotated[...] у кожному ендпоінті
PageDep = Annotated[dict, Depends(pagination)]
NoteDep = Annotated[dict, Depends(get_note_or_404)]


# ---------------------------------------------------------------------------
# Ендпоінти
# ---------------------------------------------------------------------------

@app.get("/notes", response_model=list[Note], tags=["notes"], summary="Список нотаток")
def list_notes(page: PageDep, search: str = ""):
    """Нотатки з пошуком. skip і limit приходять з залежності pagination."""
    log_step("ендпоінт list_notes", page=page, search=search)
    result = [n for n in NOTES.values() if search.lower() in n["title"].lower()]
    return result[page["skip"]:page["skip"] + page["limit"]]


@app.get("/done", response_model=list[Note], tags=["notes"], summary="Виконані нотатки")
def list_done(page: PageDep):
    """Лише виконані — та сама пагінація без жодного повторення коду."""
    log_step("ендпоінт list_done", page=page)
    result = [n for n in NOTES.values() if n["done"]]
    return result[page["skip"]:page["skip"] + page["limit"]]


@app.get("/notes/{note_id}", response_model=Note, tags=["notes"], summary="Одна нотатка")
def get_note(note: NoteDep):
    """Нотатка вже знайдена залежністю — просто повертаємо її."""
    log_step("ендпоінт get_note", note=note)
    return note


@app.patch("/notes/{note_id}", response_model=Note, tags=["notes"], summary="Змінити нотатку")
def update_note(changes: NoteUpdate, note: NoteDep):
    """Нотатка — із залежності, зміни — з тіла запиту."""
    log_step("ендпоінт update_note", changes=changes, note=note)
    note.update(changes.model_dump(exclude_unset=True))
    return note


@app.delete("/notes/{note_id}", status_code=204, tags=["notes"], summary="Видалити нотатку")
def delete_note(note: NoteDep):
    """Видаляємо нотатку, яку знайшла залежність."""
    log_step("ендпоінт delete_note", note=note)
    del NOTES[note["id"]]
