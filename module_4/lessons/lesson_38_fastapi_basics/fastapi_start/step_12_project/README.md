# Крок 12. Справжній проєкт з кількох файлів

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 11](../step_11_depends_chain/README.md) · [Карта кроків](../README.md) · [news_hub →](../../news_hub/README.md)

**Що нового порівняно з [кроком 11](../step_11_depends_chain/README.md):** ті самі ендпоінти, розкладені на файли: `main`, `schemas`, `storage`, `dependencies`.

Порівняй `notes_app/main.py` з `../step_09_validation_docs/main.py`: ендпоінти ті самі, змінилось лише, де лежить код.

## Файли

| Файл | Що в ньому |
|---|---|
| `notes_app/main.py` | HTTP: `app` і ендпоінти |
| `notes_app/schemas.py` | моделі: `NoteCreate`, `NoteUpdate`, `Note` |
| `notes_app/storage.py` | зберігання: `NoteStorage` + залежність `get_storage` |
| `notes_app/dependencies.py` | залежності: `get_note_or_404`, `pagination`, `StorageDep`, `NoteDep`, `PageDep` |
| `notes_app/request_log.py` | логи запитів у консоль uvicorn |
| `requirements.txt`, `pytest.ini` | залежності й налаштування тестів |
| `tests/test_main.py` | тест усього CRUD з підміненим сховищем |

## Ендпоінти

| Метод | Шлях | Що робить | Відповіді |
|---|---|---|---|
| `GET` | `/health` | сервер працює | 200 |
| `GET` | `/notes?search=&done=&skip=&limit=` | список | 200, 422 |
| `GET` | `/notes/{note_id}` | одна нотатка | 200, 404, 422 |
| `POST` | `/notes` | створити | 201, 422 |
| `PATCH` | `/notes/{note_id}` | змінити | 200, 404, 422 |
| `DELETE` | `/notes/{note_id}` | видалити | 204, 404 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_12_project
```

```bash
uvicorn notes_app.main:app --reload
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

`notes_app.main:app` читається так: «пакет `notes_app`, файл `main.py`, змінна `app`». Тому запускати треба з `step_12_project`, де лежить папка `notes_app`.

```text
step_12_project/
└── notes_app/
    ├── __init__.py
    ├── main.py           HTTP: app і ендпоінти
    ├── schemas.py        моделі: NoteCreate, NoteUpdate, Note
    ├── storage.py        зберігання: NoteStorage + get_storage
    ├── dependencies.py   залежності: get_note_or_404, pagination, StorageDep, NoteDep, PageDep
    └── request_log.py    логи запитів у консоль (той самий, що в fastapi_start)
```

| Файл | Відповідає за | Звідки взявся |
|---|---|---|
| `main.py` | HTTP: адреси, методи, статуси, `summary`, `tags` | ендпоінти кроку 9 |
| `schemas.py` | які дані приходять і йдуть | моделі кроку 9 |
| `storage.py` | де і як лежать нотатки: клас `NoteStorage` з методами `list`, `get`, `create`, `update`, `delete` | словник `NOTES` + код з ендпоінтів |
| `dependencies.py` | що FastAPI викликає перед ендпоінтом | залежності кроків 10–11 |

Хто кого імпортує:

```mermaid
flowchart LR
    main["main.py<br/>ендпоінти"] --> deps["dependencies.py<br/>get_note_or_404, pagination"]
    main --> schemas["schemas.py<br/>моделі"]
    deps --> storage["storage.py<br/>NoteStorage, get_storage"]
```

Хто від чого залежить під час запиту:

| Ендпоінт | Залежності |
|---|---|
| `GET /health` | — |
| `GET /notes` | `get_storage`, `pagination` |
| `GET /notes/{id}` | `get_note_or_404` ← `get_storage` |
| `POST /notes` | `get_storage` + тіло `NoteCreate` |
| `PATCH /notes/{id}` | `get_note_or_404` ← `get_storage` + тіло `NoteUpdate` |
| `DELETE /notes/{id}` | `get_note_or_404` ← `get_storage` |

Ендпоінти стали по одному рядку:

```python
@app.post("/notes", response_model=Note, status_code=201, tags=["notes"], summary="Створити нотатку")
def create_note(note: NoteCreate, storage: StorageDep):
    return storage.create(note.model_dump())
```

Ендпоінти ті самі, що в кроці 9. Змінилось лише, **де** лежить код: кожен файл відповідає за одне. У уроці 39 ми замінимо `get_storage` на функцію з `yield`, яка відкриває сесію бази, — і жоден ендпоінт не зміниться.

**Що спробувати:** пройди в `/docs` увесь CRUD з кроку 8 (`POST` → `GET` → `PATCH` → `DELETE` → `GET` = 404). Результат той самий, що в кроці 9.

У консолі видно, як запит проходить крізь файли проєкту — `storage.py` → `dependencies.py` → `main.py`:

```text
──► DELETE /notes/1
    залежність get_storage                                        storage.py
    залежність get_note_or_404(note_id=1)                         dependencies.py
    ендпоінт delete_note(note={'id': 1, 'title': 'Купити молоко', 'done': False})     main.py
◄── 204 DELETE /notes/1 · 1.7 мс
```

Логи підключені так само, як у кроках 1–11, лише модуль лежить усередині пакета: `notes_app/request_log.py`, імпорт `from .request_log import ...`.

Та сама будова — у [`news_hub`](../../news_hub/README.md): `api.py` ↔ `main.py`, `schemas.py` ↔ `schemas.py`, `store.py` ↔ `storage.py`; там залежності `get_store` і `get_scrapers` теж підмінюються в тестах.

**Що далі з будовою.** Коли ендпоінтів стає багато, `main.py` теж ділять на файли за темами (`notes.py`, `users.py`) через `APIRouter`.

**У книзі:**

- [Більший застосунок: `APIRouter`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/routers/): історія «файл на тисячу рядків» і як його розділити
- [Лаба 8. APIRouter](https://nikoriakviktor.github.io/news_hub/labs/lab_08_api_routers/): практика
- [Архітектура News Hub](https://nikoriakviktor.github.io/news_hub/deep_dive/architecture/): та сама будова на більшому проєкті

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

## Далі

[`news_hub`](../../news_hub/README.md) — ті самі ідеї на справжніх новинах. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
