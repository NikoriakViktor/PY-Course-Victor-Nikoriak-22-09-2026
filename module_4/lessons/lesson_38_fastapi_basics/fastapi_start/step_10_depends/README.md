# Крок 10. Залежності: спільний код для ендпоінтів

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 9](../step_09_validation_docs/README.md) · [Карта кроків](../README.md) · [Крок 11 →](../step_11_depends_chain/README.md)

**Що нового порівняно з [кроком 9](../step_09_validation_docs/README.md):** **залежності** `Depends`: спільна пагінація і `get_note_or_404`.

Порівняй з попереднім кроком: у PyCharm виділи `../step_09_validation_docs/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

## Файли

| Файл | Що в ньому |
|---|---|
| `main.py` | застосунок цього кроку: `app` і ендпоінти. Угорі docstring — що нового, як запустити, що спробувати |
| `request_log.py` | логи запитів у консоль uvicorn (однаковий у всіх кроках, розбирати не треба) |
| `requirements.txt` | залежності: `fastapi`, `uvicorn`, `httpx2`, `pytest` |
| `pytest.ini` | налаштування тестів: шукати в `tests/`, імпортувати `main` з цієї папки |
| `tests/test_main.py` | тести: перевіряють те, що обіцяє крок |

## Ендпоінти

| Метод | Шлях | Що робить | Відповіді |
|---|---|---|---|
| `GET` | `/notes?search=&skip=&limit=` | список; `skip`, `limit` — із залежності `pagination` | 200, 422 |
| `GET` | `/done?skip=&limit=` | лише виконані, та сама пагінація | 200, 422 |
| `GET` | `/notes/{note_id}` | нотатка з `get_note_or_404` | 200, 404, 422 |
| `PATCH` | `/notes/{note_id}` | змінити | 200, 404, 422 |
| `DELETE` | `/notes/{note_id}` | видалити | 204, 404 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_10_depends
```

```bash
uvicorn main:app --reload
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`main:app` читається так: «у файлі `main.py` візьми змінну `app`». Тому `uvicorn` запускаємо з папки кроку, де лежить `main.py`.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Проблема кроку 9.** `limit: int = Query(10, ge=1, le=100)` треба переписувати в кожному списку, а `find_note(note_id)` — викликати вручну в кожному ендпоінті з `{note_id}`. Забув в одному місці — там немає 404.

**Рішення — залежність.** Це звичайна функція. Ендпоінт каже FastAPI: «перш ніж викликати мене, виклич цю функцію і дай мені її результат».

```python
def get_note_or_404(note_id: int) -> dict:
    if note_id not in NOTES:
        raise HTTPException(status_code=404, detail=f"Нотатку {note_id} не знайдено")
    return NOTES[note_id]

@app.get("/notes/{note_id}")
def get_note(note: Annotated[dict, Depends(get_note_or_404)]):
    return note          # нотатка вже знайдена
```

Як читати `Annotated[dict, Depends(get_note_or_404)]`: тип результату — `dict`, а отримати його — викликавши `get_note_or_404`.

Щоб не писати це в кожному ендпоінті, у файлі є скорочення:

```python
PageDep = Annotated[dict, Depends(pagination)]
NoteDep = Annotated[dict, Depends(get_note_or_404)]

def get_note(note: NoteDep): ...
```

Хто від чого залежить:

```text
GET    /notes          ← pagination       ← skip, limit   (рядок запиту)
GET    /done           ← pagination       ← skip, limit   (рядок запиту)
GET    /notes/{id}     ← get_note_or_404  ← note_id       (шлях)
PATCH  /notes/{id}     ← get_note_or_404  ← note_id       (шлях)   + тіло NoteUpdate
DELETE /notes/{id}     ← get_note_or_404  ← note_id       (шлях)
```

Що робить FastAPI на запит `GET /notes/99`:

```text
1. маршрут GET /notes/{note_id} → ендпоінт get_note
2. get_note потребує note ← Depends(get_note_or_404)
3. get_note_or_404 потребує note_id → бере зі шляху: 99
4. get_note_or_404(99) → raise HTTPException(404)
5. get_note не викликається → клієнт отримує 404
```

У консолі сервера видно весь шлях — спершу залежність, потім ендпоінт:

```text
──► GET /notes?skip=1&limit=1
    залежність pagination(skip=1, limit=1)
    ендпоінт list_notes(page={'skip': 1, 'limit': 1}, search='')
◄── 200 GET /notes?skip=1&limit=1 · 3.4 мс

──► GET /notes/99
    залежність get_note_or_404(note_id=99)
◄── 404 GET /notes/99 · 1.4 мс

──► PATCH /notes/1   тіло: {"done": true}
    залежність get_note_or_404(note_id=1)
    ендпоінт update_note(changes=NoteUpdate(title=None, done=True), note={'id': 1, 'title': 'Купити молоко', 'done': False})
◄── 200 PATCH /notes/1 · 1.5 мс
```

Для `/notes/99` залежність викликалась, кинула 404, а рядка «ендпоінт» немає.

**Що спробувати:**

- http://127.0.0.1:8000/done?limit=0 → `422`: правило з `pagination` працює в обох списках, описане один раз.
- http://127.0.0.1:8000/notes?skip=1&limit=1 → друга нотатка.
- http://127.0.0.1:8000/notes/99 → `404` від `get_note_or_404`; сам ендпоінт навіть не викликався.
- `/docs` → у `GET /notes` є параметри `skip` і `limit`, хоча у функції `list_notes` їх немає: FastAPI бере параметри залежності і додає їх до ендпоінта.

**Правило:** параметри залежності FastAPI заповнює так само, як параметри ендпоінта — зі шляху, з рядка запиту, з тіла.

**У книзі:**

- [Залежності: `Depends`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/): спершу простий Python («ресурс передають ззовні»), потім [спільні параметри двох ендпоінтів](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#first)
- [Інтеграція з OpenAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#openapi): чому `skip` і `limit` з'явились у `/docs`
- [Клас як залежність](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#class) і [перевірка без значення: `dependencies=[...]`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#decorator): чого в цьому кроці немає, але варто знати

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

## Далі

[Крок 11](../step_11_depends_chain/README.md) — **ланцюжок залежностей**: що від чого залежить, `yield`, кеш, підміна в тестах. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
