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

## Ланцюжок і `yield` докладно

Основи залежностей — у [кроці 10, «Залежності докладно»](../step_10_depends/README.md#залежності-докладно). Тут три нові речі: залежність від залежності, `yield` і підміна в тестах. Усі результати перевірені на коді.

### 1. Проблема: залежність сама знає, де дані

У кроці 10:

```python
def get_note_or_404(note_id: int) -> dict:
    if note_id not in NOTES:          # ← глобальна змінна
        ...
```

`get_note_or_404` прив'язана до словника `NOTES`. Наслідки:

- переїзд на базу даних (урок 39) — правити кожну функцію, яка торкається `NOTES`;
- тест не може підставити свої нотатки: функція завжди бере справжні;
- немає місця, де «відкрити» і «закрити» сховище (з'єднання з базою треба закривати).

### 2. Рішення: сховище — теж залежність

Той самий прийом, що в кроці 10 («отримати готове ззовні»), але на рівень нижче:

```python
def get_storage():                                  # рівень 1: дає сховище
    yield NOTES

StorageDep = Annotated[dict[int, dict], Depends(get_storage)]

def get_note_or_404(note_id: int, storage: StorageDep) -> dict:   # рівень 2: просить сховище
    if note_id not in storage:
        raise HTTPException(status_code=404, detail=...)
    return storage[note_id]

NoteDep = Annotated[dict, Depends(get_note_or_404)]

@app.get("/notes/{note_id}")
def get_note(note: NoteDep):                        # рівень 3: просить нотатку
    return note
```

Тепер **лише одне місце** знає, де лежать нотатки, — `get_storage`. Заміниш його — зміниться все.

### 3. Як FastAPI розв'язує ланцюжок

FastAPI будує дерево: хто чого потребує. Спускається до листків, викликає їх першими, піднімається вгору:

```text
get_note  ──потребує──►  note = get_note_or_404(...)
                              ├── note_id  ← шлях          (готово відразу)
                              └── storage  ← get_storage()  (викликати першою)

Виклики: get_storage → get_note_or_404 → get_note
```

Глибина ланцюжка будь-яка: залежність може залежати від залежності, яка залежить від ще однієї. Параметри всього дерева (шлях, запит, заголовки) FastAPI збирає в один список — їх видно в `/docs` ендпоінта.

### 4. `yield`: відкрити → віддати → прибрати

`return` віддає значення і закінчує функцію. `yield` віддає значення і **ставить функцію на паузу**. FastAPI повернеться в неї пізніше і виконає код після `yield`:

```python
def get_storage():
    log("get_storage: відкрили")       # ① до yield — перед ендпоінтом
    try:
        yield NOTES                     # ② значення для ендпоінта; функція чекає
    finally:
        log("get_storage: закрили")     # ③ після yield — коли запит завершено
```

Коли саме виконується ③ — перевірено (рядок «відповідь» — це момент, коли сервер віддає відповідь клієнту):

| Випадок | Порядок | Чому |
|---|---|---|
| усе добре, `200` | відкрили → ендпоінт → **відповідь** → закрили | клієнт не чекає на прибирання |
| ендпоінт кинув `HTTPException` | відкрили → ендпоінт → закрили → **відповідь** | виняток проходить крізь `yield`, спрацьовує `finally` |
| залежність нижче кинула 404 (`/notes/99`) | відкрили → `get_note_or_404` → закрили → **відповідь** | те саме: виняток |
| `Depends(get_storage, scope="function")` | відкрили → ендпоінт → закрили → **відповідь** | прибрати **до** відповіді — коли клієнт має отримати відповідь лише після прибирання |
| `Depends(get_storage, scope="lifespan")` | відкрили **один раз** під час старту сервера, закрили під час зупинки | ресурс на весь час роботи: пул з'єднань, HTTP-клієнт — див. [крок 12](../step_12_project/README.md#2-сховище-на-весь-час-роботи-сервера-scopelifespan) |

Те саме видно в консолі кроку (вивід вище, у розділі «Що нового»): для `200` рядок «закрили» стоїть після `◄──`, для `404` — перед.

**Навіщо `try/finally`.** Без нього код після `yield` виконається лише тоді, коли все пройшло добре. Перевірено: залежність без `try/finally`, ендпоінт кинув 404 → у журналі лише «відкрили», «закрили» немає. З базою даних це означало б з'єднання, яке ніхто не закрив. Правило: **код прибирання — завжди у `finally`**.

**Один `yield`.** Залежність має віддати значення рівно один раз. Два `yield` → після відповіді сервер падає з `RuntimeError: generator didn't stop` (перевірено).

Ось як цей шаблон виглядатиме в уроці 39 з базою даних. Ендпоінти при цьому не зміняться:

```python
def get_session():
    session = SessionLocal()           # відкрили з'єднання
    try:
        yield session                  # ендпоінт працює з базою
    finally:
        session.close()                # закрили — навіть якщо була помилка
```

### 5. Кеш у ланцюжку

`delete_note` потребує сховище двічі: напряму і через `get_note_or_404`:

```text
delete_note
├── note    ← get_note_or_404 ← storage ← get_storage
└── storage ← get_storage
```

FastAPI викликає `get_storage` **один раз** і віддає обом той самий об'єкт. У консолі для `DELETE /notes/2` — одне «відкрили» і одне «закрили». Це важливо: з базою обидві функції мають працювати в **одній** сесії, інакше зміни однієї не побачить інша.

### 6. Підміна в тестах: `dependency_overrides`

Тест хоче свої дані, а не справжні `NOTES`. Код застосунку не змінюємо, лише кажемо FastAPI: «замість `get_storage` викликай іншу функцію»:

```python
import main

main.app.dependency_overrides[main.get_storage] = lambda: {7: {"id": 7, "title": "Тестова", "done": False}}
client = TestClient(main.app)

client.get("/notes").json()          # [{"id": 7, "title": "Тестова", "done": False}]
client.get("/notes/1").status_code   # 404 — справжніх нотаток тест не бачить
```

| Що | Пояснення |
|---|---|
| ключ — функція `get_storage` | **сама** функція, без дужок, — та, що стоїть у `Depends(...)` |
| значення — заміна | будь-яка функція: `lambda`, звичайна, з `yield` |
| діє на весь ланцюжок | `get_note_or_404` теж отримала тестове сховище — хоча її ми не чіпали |
| прибрати після тесту | `app.dependency_overrides.clear()` — інакше підміна залишиться для наступних тестів (так у [тесті кроку 12](../step_12_project/tests/test_main.py)) |

Тест цього кроку — `test_step_11_override_in_tests` у [`tests/test_main.py`](tests/test_main.py).

### 7. Типові помилки

| Помилка | Що станеться (перевірено) | Як правильно |
|---|---|---|
| прибирання після `yield` без `try/finally` | після помилки в ендпоінті код прибирання не виконується | `try: yield … finally: прибрати` |
| два `yield` в одній залежності | `RuntimeError: generator didn't stop` | рівно один `yield` |
| `return` замість `yield` там, де треба закрити ресурс | ресурс ніхто не закриє | `yield` + `finally` |
| підміна в тестах не прибрана | наступний тест бачить чужі дані | `dependency_overrides.clear()` у `finally` або фікстурі |
| ключ підміни — інша функція | підміна не спрацює: ключ має бути тією самою функцією, що в `Depends(...)` | `overrides[main.get_storage]`, імпортована з модуля застосунку |

**У книзі:** [Залежності: час життя і ліміти](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies_lifecycle/) — [коли виконується код після `yield`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies_lifecycle/#yield-timing), [ресурс на весь час роботи сервера: `lifespan`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies_lifecycle/#lifespan), [`Depends(scope="lifespan")`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies_lifecycle/#lifespan-deps).

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

## Далі

[Крок 12](../step_12_project/README.md) — ті самі ендпоінти, розкладені на файли: `main`, `schemas`, `storage`, `dependencies`. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
