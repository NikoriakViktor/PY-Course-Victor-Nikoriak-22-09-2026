# Крок 3. Параметр шляху

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 2](../step_02_more_endpoints/README.md) · [Карта кроків](../README.md) · [Крок 4 →](../step_04_not_found/README.md)

**Що нового порівняно з [кроком 2](../step_02_more_endpoints/README.md):** параметр шляху `/notes/{note_id}`, `int` → 422 на `abc`.

Порівняй з попереднім кроком: у PyCharm виділи `../step_02_more_endpoints/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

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
| `GET` | `/notes` | усі нотатки | 200 |
| `GET` | `/notes/{note_id}` | одна нотатка (немає → `null`) | 200, 422 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_03_path_params
```

```bash
uvicorn main:app --reload
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`main:app` читається так: «у файлі `main.py` візьми змінну `app`». Тому `uvicorn` запускаємо з папки кроку, де лежить `main.py`.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Що нового.** Частина адреси в `{…}` стає параметром функції. Назви мають збігатися:

```python
@app.get("/notes/{note_id}")
def get_note(note_id: int):        # "2" з адреси → число 2
    return NOTES.get(note_id)
```

Анотація `int` — це правило. FastAPI перевіряє його **до** виклику функції.

**Що спробувати:**

- http://127.0.0.1:8000/notes/2 → нотатка 2
- http://127.0.0.1:8000/notes/abc → `422`: `note_id: int`, а `abc` — не число. Твоя функція навіть не викликалась.
- http://127.0.0.1:8000/notes/99 → `null`. Помилки немає, а мала б бути — наступний крок.

У консолі сервера — різниця між `2` і `abc`:

```text
──► GET /notes/2
    ендпоінт get_note(note_id=2)
◄── 200 GET /notes/2 · 4.7 мс

──► GET /notes/abc
◄── 422 GET /notes/abc · 0.3 мс   ← FastAPI відповів сам, наш код не викликався
```

`note_id=2` без лапок: функція отримала вже число. Для `abc` функцію не викликано зовсім.

Подивись тіло помилки 422: там є `loc` (де помилка: `["path", "note_id"]`), `msg` (що не так) і `input` (що прийшло). За ним клієнт розуміє, що виправити.

**У книзі:**

- [Параметр шляху](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#path) і [обмеження для шляху `Path`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#path-validation)
- [Підпис функції — це бланк](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/#signature): чому анотація типу стає перевіркою

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

## Далі

[Крок 4](../step_04_not_found/README.md) — `HTTPException` → 404. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
