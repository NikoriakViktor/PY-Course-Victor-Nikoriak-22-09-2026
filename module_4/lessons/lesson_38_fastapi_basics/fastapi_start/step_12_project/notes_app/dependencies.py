"""Залежності ендпоінтів: спільний код, який FastAPI викликає перед ендпоінтом.

Хто від чого залежить:

    get_storage            ← нічого (повертає одне сховище на весь застосунок)
    get_note_or_404        ← note_id (шлях) + get_storage
    pagination             ← skip, limit (рядок запиту)

    GET    /notes          ← pagination, get_storage
    GET    /notes/{id}     ← get_note_or_404 ← get_storage
    POST   /notes          ← get_storage                       + тіло NoteCreate
    PATCH  /notes/{id}     ← get_note_or_404 ← get_storage     + тіло NoteUpdate
    DELETE /notes/{id}     ← get_note_or_404, get_storage      (get_storage викличеться один раз — кеш)

`get_storage` лежить у storage.py поруч зі сховищем; тут — ті, що потрібні лише ендпоінтам.
"""
from typing import Annotated

from fastapi import Depends, HTTPException, Query

from .request_log import log_step
from .storage import NoteStorage, get_storage

# Сховище: `storage: StorageDep` = «FastAPI, виклич get_storage() і дай мені результат»
StorageDep = Annotated[NoteStorage, Depends(get_storage)]


def get_note_or_404(note_id: int, storage: StorageDep) -> dict:
    """Нотатка за `note_id` зі шляху або 404. Залежить від get_storage."""
    log_step("залежність get_note_or_404", note_id=note_id)
    note = storage.get(note_id)
    if note is None:
        raise HTTPException(status_code=404, detail=f"Нотатку {note_id} не знайдено")
    return note


def pagination(
    skip: int = Query(0, ge=0, description="скільки нотаток пропустити"),
    limit: int = Query(10, ge=1, le=100, description="скільки нотаток віддати (1–100)"),
) -> dict:
    """Спільні параметри сторінки для списків."""
    log_step("залежність pagination", skip=skip, limit=limit)
    return {"skip": skip, "limit": limit}


NoteDep = Annotated[dict, Depends(get_note_or_404)]
PageDep = Annotated[dict, Depends(pagination)]
