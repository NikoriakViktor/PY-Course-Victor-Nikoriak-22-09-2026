"""Крок 12. Той самий API — розкладений на файли, як справжній проєкт.

Що нового (порівняно з кроками 9–11):
    - чотири файли замість одного, кожен відповідає за одне:
        main.py          HTTP: app і ендпоінти
        schemas.py       моделі: що приходить і що повертається
        storage.py       зберігання: NoteStorage + get_storage
        dependencies.py  залежності: get_note_or_404, pagination, StorageDep, NoteDep, PageDep
    - ендпоінти стали короткими: отримати готове з залежностей → викликати сховище → повернути.

Хто від чого залежить (докладно — у dependencies.py):

    main.py ──► dependencies.py ──► storage.py
       │                              ▲
       └──────► schemas.py            └── get_storage — нижній рівень ланцюжка

Запуск (з папки step_12_project):
    uvicorn notes_app.main:app --reload

Ендпоінти ті самі, що в кроці 9 — відкрий http://127.0.0.1:8000/docs.
Така сама будова — у news_hub: api.py, schemas.py, store.py.
"""
from fastapi import FastAPI

from .dependencies import NoteDep, PageDep, StorageDep
from .request_log import log_requests, log_step
from .schemas import Note, NoteCreate, NoteUpdate

app = FastAPI(
    title="Нотатки",
    description="Навчальний API нотаток: створити, знайти, змінити, видалити. Дані — у пам'яті процесу.",
    version="1.0.0",
)
log_requests(app)                    # друкує кожен запит у консоль uvicorn (див. request_log.py)


@app.get("/health", tags=["system"], summary="Сервер працює")
def health():
    """Відповідає {"status": "ok"}, якщо сервер запущений. Залежностей немає."""
    log_step("ендпоінт health")
    return {"status": "ok"}


@app.get("/notes", response_model=list[Note], tags=["notes"], summary="Список нотаток")
def list_notes(storage: StorageDep, page: PageDep, search: str = "", done: bool | None = None):
    """Нотатки з пошуком і фільтром. Залежить від: get_storage, pagination."""
    log_step("ендпоінт list_notes", page=page, search=search, done=done)
    return storage.list(search=search, done=done, **page)


@app.get("/notes/{note_id}", response_model=Note, tags=["notes"], summary="Одна нотатка")
def get_note(note: NoteDep):
    """Нотатка за id. Залежить від: get_note_or_404 ← get_storage. Немає — 404."""
    log_step("ендпоінт get_note", note=note)
    return note


@app.post("/notes", response_model=Note, status_code=201, tags=["notes"], summary="Створити нотатку")
def create_note(note: NoteCreate, storage: StorageDep):
    """Створює нотатку з новим id. Залежить від: get_storage. Порожній title → 422."""
    log_step("ендпоінт create_note", note=note)
    return storage.create(note.model_dump())


@app.patch("/notes/{note_id}", response_model=Note, tags=["notes"], summary="Змінити нотатку")
def update_note(changes: NoteUpdate, note: NoteDep, storage: StorageDep):
    """Змінює лише поля з тіла. Залежить від: get_note_or_404 ← get_storage."""
    log_step("ендпоінт update_note", changes=changes, note=note)
    return storage.update(note["id"], changes.model_dump(exclude_unset=True))


@app.delete("/notes/{note_id}", status_code=204, tags=["notes"], summary="Видалити нотатку")
def delete_note(note: NoteDep, storage: StorageDep):
    """Видаляє нотатку. Залежить від: get_note_or_404 ← get_storage."""
    log_step("ендпоінт delete_note", note=note)
    storage.delete(note["id"])
