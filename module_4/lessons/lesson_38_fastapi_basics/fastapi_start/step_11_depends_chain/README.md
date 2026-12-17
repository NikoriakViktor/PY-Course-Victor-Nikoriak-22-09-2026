# Крок 11. Ланцюжок залежностей

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 10](../step_10_depends/README.md) · [Карта кроків](../README.md) · [Крок 12 →](../step_12_project/README.md)

**Що нового порівняно з [кроком 10](../step_10_depends/README.md):** **ланцюжок залежностей**: що від чого залежить, `yield`, кеш, підміна в тестах.

Порівняй з попереднім кроком: у PyCharm виділи `../step_10_depends/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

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
| `GET` | `/notes` | список (← `get_storage`) | 200 |
| `GET` | `/notes/{note_id}` | нотатка (← `get_note_or_404` ← `get_storage`) | 200, 404, 422 |
| `PATCH` | `/notes/{note_id}` | змінити | 200, 404, 422 |
| `DELETE` | `/notes/{note_id}` | видалити; `get_storage` викликається раз | 204, 404 |
| `GET` | `/events` | порядок викликів попереднього запиту | 200 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_11_depends_chain
```

```bash
uvicorn main:app --reload
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`main:app` читається так: «у файлі `main.py` візьми змінну `app`». Тому `uvicorn` запускаємо з папки кроку, де лежить `main.py`.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Проблема кроку 10.** `get_note_or_404` бере нотатки з глобальної змінної `NOTES`. Захочемо базу даних або в тесті підставити інші дані — доведеться правити кожну функцію.

**Рішення.** Сховище теж видає залежність — `get_storage`. А `get_note_or_404` сама залежить від `get_storage`:

```python
def get_storage():
    log("get_storage: відкрили")
    try:
        yield NOTES                      # значення для ендпоінта
    finally:
        log("get_storage: закрили")      # після відповіді, навіть після 404

def get_note_or_404(note_id: int, storage: StorageDep) -> dict:
    ...
```

```text
get_note (ендпоінт)
└── note     ← get_note_or_404
               ├── note_id  ← шлях /notes/{note_id}
               └── storage  ← get_storage   (відкрити → yield → закрити)
```

```mermaid
flowchart BT
    path["note_id зі шляху"] --> g404["get_note_or_404"]
    gs["get_storage<br/>(yield)"] --> g404
    g404 --> get["GET /notes/{id}"]
    g404 --> patch["PATCH /notes/{id}"]
    g404 --> del["DELETE /notes/{id}"]
    gs --> del
    gs --> list["GET /notes"]
```

FastAPI розв'язує ланцюжок сам, від найглибшої залежності до ендпоінта. Порядок для `GET /notes/1` (він же — у консолі uvicorn і на http://127.0.0.1:8000/events):

| # | Що викликається | Чому тут |
|---|---|---|
| 1 | `get_storage: відкрили` | найглибша залежність — першою, код до `yield` |
| 2 | `get_note_or_404` | отримала `storage`, знайшла нотатку |
| 3 | `ендпоінт get_note` | отримав готову нотатку |
| 4 | `get_storage: закрили` | код після `yield` — коли ендпоінт завершився і **відповідь уже пішла** клієнту |

Для `GET /notes/99` рядка 3 немає: `get_note_or_404` кинула 404, ендпоінт не викликався. Але «закрили» все одно є — бо `yield` стоїть у `try/finally`.

Ось як це виглядає в консолі uvicorn:

```text
──► GET /notes/1
    get_storage: відкрили
    get_note_or_404
    ендпоінт get_note
◄── 200 GET /notes/1 · 4.6 мс
INFO:     127.0.0.1:50908 - "GET /notes/1 HTTP/1.1" 200 OK
    get_storage: закрили

──► GET /notes/99
    get_storage: відкрили
    get_note_or_404
    get_storage: закрили
◄── 404 GET /notes/99 · 0.7 мс
INFO:     127.0.0.1:50922 - "GET /notes/99 HTTP/1.1" 404 Not Found
```

Зверни увагу, **де** стоїть «закрили»:

- `200`: **після** `◄──` і рядка uvicorn. Клієнт уже отримав відповідь, а сервер ще прибирає за собою. Так FastAPI не змушує клієнта чекати на прибирання.
- `404`: **перед** `◄──`. Виняток пройшов крізь `yield`, і `finally` спрацював одразу.

Детальніше — [коли саме виконується код після `yield`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies_lifecycle/#yield-timing).

Що ще показує цей крок:

| Що | Де в коді | Навіщо |
|---|---|---|
| `yield` замість `return` | `get_storage` | «відкрити → віддати → закрити»; в уроці 39 так відкриватимемо і закриватимемо сесію бази |
| кеш у межах запиту | `delete_note` | `get_storage` потрібна двічі (для `get_note_or_404` і для ендпоінта), але викликається один раз |
| підміна в тестах | `tests/test_main.py` | `app.dependency_overrides[get_storage] = ...` — тест підставляє свої дані, код ендпоінтів не змінюється |

**Що спробувати:**

1. http://127.0.0.1:8000/notes/1 → у консолі uvicorn 4 рядки в порядку з таблиці (вивід вище).
2. http://127.0.0.1:8000/events → ті самі 4 події в JSON.
3. http://127.0.0.1:8000/notes/99 → `404`; потім `/events` → лише «відкрили», `get_note_or_404`, «закрили».
4. **DELETE /notes/2** у `/docs`, потім `/events` → «відкрили» лише **один** раз, хоча `get_storage` потрібна двічі.
5. Прибери `try/finally` у `get_storage` (лиши `yield NOTES` і `log` після нього), повтори пункт 3: «закрили» не з'явиться. Поверни як було.

**У книзі:**

- [Залежність, яка сама залежить](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#sub-dependencies)
- [Відкрити — віддати — прибрати: `yield`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#yield) і [коли саме виконується код після `yield`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies_lifecycle/#yield-timing)
- [Підміна в тестах](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#overrides)
- [Усе разом: журнал одного запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#all-together): той самий журнал, що на `/events`, докладно

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

## Далі

[Крок 12](../step_12_project/README.md) — ті самі ендпоінти, розкладені на файли: `main`, `schemas`, `storage`, `dependencies`. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
