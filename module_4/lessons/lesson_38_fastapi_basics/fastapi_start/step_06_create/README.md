# Крок 6. Створити нотатку (POST)

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 5](../step_05_query_params/README.md) · [Карта кроків](../README.md) · [Крок 7 →](../step_07_response_model/README.md)

**Що нового порівняно з [кроком 5](../step_05_query_params/README.md):** `POST`, тіло JSON, модель `NoteCreate`, статус 201.

Порівняй з попереднім кроком: у PyCharm виділи `../step_05_query_params/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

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
| `GET` | `/notes?search=&done=&limit=` | пошук, фільтр, кількість | 200, 422 |
| `GET` | `/notes/{note_id}` | одна нотатка | 200, 404, 422 |
| `POST` | `/notes` | створити нотатку | 201, 422 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_06_create
```

```bash
uvicorn main:app --reload
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`main:app` читається так: «у файлі `main.py` візьми змінну `app`». Тому `uvicorn` запускаємо з папки кроку, де лежить `main.py`.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Що нового.** Дані для створення приходять не в адресі, а в **тілі** запиту як JSON. Яким має бути тіло, описує модель Pydantic з уроку 37:

```python
class NoteCreate(BaseModel):
    title: str              # обов'язкове
    done: bool = False      # необов'язкове

@app.post("/notes", status_code=201)
def create_note(note: NoteCreate):            # модель → з тіла
    new_id = max(NOTES, default=0) + 1
    NOTES[new_id] = {"id": new_id, **note.model_dump()}
    return NOTES[new_id]
```

`id` клієнт не надсилає — його дає сервер. Тому в `NoteCreate` немає поля `id`.

**Що спробувати.** У `/docs` → **POST /notes → Try it out**, тіло:

```json
{"title": "Прочитати книгу"}
```

→ `201 {"id": 4, "title": "Прочитати книгу", "done": false}`. Далі:

- тіло `{}` → `422 Field required`
- тіло `{"title": "x", "done": "може"}` → `422`: `done` має бути `true` або `false`
- **GET /notes** → нотатка 4 вже в списку

У консолі — що прийшло в тілі і що з нього зробив FastAPI:

```text
──► POST /notes   тіло: {"title": "Прочитати книгу"}
    ендпоінт create_note(note=NoteCreate(title='Прочитати книгу', done=False))
◄── 201 POST /notes · 3.4 мс

──► POST /notes   тіло: {}
◄── 422 POST /notes · 0.4 мс   ← FastAPI відповів сам, наш код не викликався
```

Клієнт надіслав JSON без `done`, а функція отримала готовий об'єкт `NoteCreate` з `done=False`.

**Правило:** параметр-модель Pydantic (`note: NoteCreate`) → береться з тіла запиту.

**У книзі:**

- [Тіло запиту і валідація](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/): спершу тіло перевіряється вручну, потім [як це вирішує FastAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/#solution) і [як працює всередині](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/#inside)
- [Моделі Pydantic 2](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/pydantic_models/)
- [Коди успіху: 201 і 204](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#status-codes)

## Документація FastAPI простими словами

Офіційна документація FastAPI є українською: [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/). Нижче — сторінки, які стосуються цього кроку, і що на них сказано, коротко і простою мовою. Посилання ведуть просто на потрібний розділ сторінки.

> В офіційних прикладах сервер запускають командою `fastapi dev`. У нас — `uvicorn main:app --reload`: це те саме, лише видно, що саме запускається ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)).

### [Тіло запиту](https://fastapi.tiangolo.com/uk/tutorial/body/)

- Тіло — дані, які клієнт надсилає в запиті (зазвичай JSON). Для `POST` — нормально, для `GET` — ні.
- [Створи модель даних](https://fastapi.tiangolo.com/uk/tutorial/body/#create-your-data-model): клас від `BaseModel`. Поле без значення за замовчуванням — обов'язкове (`title: str`), зі значенням — ні (`done: bool = False`).
- [Оголоси її як параметр](https://fastapi.tiangolo.com/uk/tutorial/body/#declare-it-as-a-parameter): `note: NoteCreate` — і FastAPI знає, що це тіло.
- [Що FastAPI робить сам](https://fastapi.tiangolo.com/uk/tutorial/body/#results): читає JSON → перетворює типи → перевіряє (помилка → `422` з поясненням) → дає функції готовий об'єкт → додає схему в `/docs`.
- [Використання моделі](https://fastapi.tiangolo.com/uk/tutorial/body/#use-the-model): у функції доступ до полів через крапку (`note.title`), `note.model_dump()` — словник.
- [Тіло + шлях + запит](https://fastapi.tiangolo.com/uk/tutorial/body/#request-body-path-query-parameters) — правило, звідки береться параметр:

| Параметр | Звідки |
|---|---|
| ім'я є в шляху | шлях |
| простий тип (`int`, `str`, `bool`…) | рядок запиту |
| модель Pydantic | тіло |

### [Код статусу відповіді](https://fastapi.tiangolo.com/uk/tutorial/response-status-code/)

- `@app.post(..., status_code=201)` — успішне створення відповідає `201 Created`, а не `200`. Статус видно і в `/docs`.

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

Офіційно про тести: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) — [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient), [тести в окремому файлі](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests).

## Далі

[Крок 7](../step_07_response_model/README.md) — `response_model`: що сервер обіцяє повернути. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
