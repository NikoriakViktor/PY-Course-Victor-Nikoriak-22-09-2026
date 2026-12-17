# fastapi_start — FastAPI з нуля, крок за кроком

Найпростіший вхід у FastAPI: API нотаток без бази даних і без скрапінгу. Починаємо з одного рядка «Привіт» і на кожному кроці додаємо **одну** нову річ. Після кроку 12 у тебе вийде маленький, але справжній проєкт — з тією самою будовою, що й [`news_hub`](../news_hub/README.md).

Кожен крок — окремий файл, який можна запустити. Відкрий файл кроку: угорі в docstring написано, **що нового**, як запустити і що спробувати. Цей README пояснює те саме докладніше і для кожного кроку дає посилання на розділ книги, де тема розібрана повністю.

**Книга:** [FastAPI News Hub](https://nikoriakviktor.github.io/news_hub/). Головна для цієї папки — [Частина III. Ядро FastAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/): її розділи йдуть у тому самому порядку, що й кроки тут (як в [офіційному туторіалі FastAPI](https://fastapi.tiangolo.com/uk/tutorial/)).

## Зміст

- [Кроки](#кроки)
- [Як працювати з кроком](#як-працювати-з-кроком)
- [Підготовка (один раз)](#підготовка-один-раз)
- [Як запускати кожен крок](#як-запускати-кожен-крок)
- Кроки: [1](#крок-1-привіт-fastapi) · [2](#крок-2-кілька-ендпоінтів) · [3](#крок-3-параметр-шляху) · [4](#крок-4-404--не-знайдено) · [5](#крок-5-параметри-запиту) · [6](#крок-6-створити-нотатку-post) · [7](#крок-7-модель-відповіді) · [8](#крок-8-змінити-і-видалити-crud) · [9](#крок-9-правила-і-документація) · [10](#крок-10-залежності-спільний-код-для-ендпоінтів) · [11](#крок-11-ланцюжок-залежностей-що-від-чого-залежить) · [12](#крок-12-справжній-проєкт-з-кількох-файлів)
- [Тести](#тести)
- [Типові помилки](#типові-помилки)
- [Книга: усі посилання](#книга-усі-посилання)
- [Далі](#далі)

## Кроки

| Крок | Файл | Що нового | Ендпоінти | Книга |
|---|---|---|---|---|
| 1 | `step_01_hello.py` | `FastAPI()`, перший ендпоінт, `/docs` | `GET /` | [Що таке FastAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/) |
| 2 | `step_02_more_endpoints.py` | кілька ендпоінтів, дані в словнику, список → JSON | `GET /`, `GET /about`, `GET /notes` | [Методи HTTP](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_methods/) |
| 3 | `step_03_path_params.py` | параметр шляху `/notes/{note_id}`, `int` → 422 на `abc` | `GET /notes/{note_id}` | [Параметр шляху](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#path) |
| 4 | `step_04_not_found.py` | `HTTPException` → 404 | ті самі | [Помилка — це `raise`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#http-exception) |
| 5 | `step_05_query_params.py` | параметри запиту `?search=&done=&limit=` | `GET /notes?…` | [Параметри рядка запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#query) |
| 6 | `step_06_create.py` | `POST`, тіло JSON, модель `NoteCreate`, статус 201 | `POST /notes` | [Тіло запиту і валідація](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/) |
| 7 | `step_07_response_model.py` | `response_model`: що сервер обіцяє повернути | ті самі | [Модель відповіді](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#response-model) |
| 8 | `step_08_crud.py` | `PATCH`, `DELETE`, 204, спільна функція `find_note` | `PATCH /notes/{id}`, `DELETE /notes/{id}` | [`PATCH`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/#patch), [201 і 204](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#status-codes) |
| 9 | `step_09_validation_docs.py` | `Field`, `Query(ge=, le=)`, `summary`, `tags`, опис API | `GET /health` | [`Query`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#query-validation), [OpenAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/) |
| 10 | `step_10_depends.py` | **залежності** `Depends`: спільна пагінація і `get_note_or_404` | `GET /done` | [Залежності: `Depends`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/) |
| 11 | `step_11_depends_chain.py` | **ланцюжок залежностей**: що від чого залежить, `yield`, кеш, підміна в тестах | `GET /events` | [Підзалежності](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#sub-dependencies), [`yield`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#yield) |
| 12 | `step_12_project/notes_app/` | ті самі ендпоінти, розкладені на файли: `main`, `schemas`, `storage`, `dependencies` | ті самі | [Більший застосунок](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/routers/) |

```text
step 1      step 2-5           step 6-8               step 9           step 10-11          step 12
GET /   →   читати дані   →   створити, змінити,  →  правила і   →   залежності:     →   окремі файли:
            (шлях, ?query)    видалити (CRUD)        документація     що від чого         main / schemas /
                                                                      залежить            storage / dependencies
```

Звідки FastAPI бере кожен параметр функції — головне правило всієї папки. Ти зустрінеш його в кроках 3, 5, 6 і 10:

| Як оголошено параметр | Звідки береться значення | Крок |
|---|---|---|
| ім'я є в шляху: `/notes/{note_id}` і `note_id: int` | зі шляху | 3 |
| простий тип (`int`, `str`, `bool`), у шляху немає | з рядка запиту після `?` | 5 |
| модель Pydantic: `note: NoteCreate` | з тіла запиту (JSON) | 6 |
| `Annotated[..., Depends(функція)]` | результат іншої функції — залежності | 10 |

Докладно: [Як FastAPI вирішує, звідки взяти параметр](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#where-from).

## Як працювати з кроком

Для кожного кроку повторюй той самий цикл:

1. **Прочитай docstring** угорі файлу: що нового і що спробувати.
2. **Порівняй з попереднім кроком.** Міняється одна річ, решта коду та сама. У PyCharm: виділи два файли → правий клік → **Compare Files** (`Ctrl+D`).
3. **Запусти** і відкрий адреси з розділу «Що спробувати» нижче.
4. **Зламай навмисно:** надішли не те число, порожнє поле, неіснуючий id. Подивись, яку помилку дасть FastAPI.
5. **Прочитай розділ книги** з посилання «У книзі». Там та сама ідея докладно: спершу простий Python, потім проблема і як її вирішує FastAPI.

## Підготовка (один раз)

Потрібен Python 3.10 або новіший: у коді є записи `bool | None`.

**1. Перейди в папку** (з кореня репозиторію):

```bash
cd module_4/lessons/lesson_38_fastapi_basics/fastapi_start
```

**2. Створи віртуальне середовище.** Windows PowerShell:

```powershell
python -m venv .venv
```

Linux / macOS:

```bash
python3 -m venv .venv
```

**3. Увімкни його.** Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

На початку рядка терміналу з'явиться `(.venv)`. Якщо PowerShell пише «running scripts is disabled» — дивись [Типові помилки](#типові-помилки).

**4. Встанови залежності:**

```bash
pip install -r requirements.txt
```

Що встановиться:

| Пакет | Навіщо |
|---|---|
| `fastapi` | сам фреймворк: маршрути, перевірка даних, `/docs` |
| `uvicorn[standard]` | сервер: приймає HTTP-запити і передає їх застосунку FastAPI |
| `httpx2` | потрібен `TestClient` у тестах |
| `pytest` | запуск тестів |

Налаштування середовища для всієї книги: [Налаштування](https://nikoriakviktor.github.io/news_hub/00_getting_started/local_setup/).

## Як запускати кожен крок

Команда завжди однакова: `uvicorn <файл без .py>:app --reload`. Наприклад, крок 1:

```bash
uvicorn step_01_hello:app --reload
```

Як читати `step_01_hello:app`: «у файлі `step_01_hello.py` візьми змінну `app`». Тому `uvicorn` треба запускати з папки, де лежить цей файл.

Відкрий http://127.0.0.1:8000/ і http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`, потім запускаєш наступний крок.

`--reload` перезапускає сервер, коли ти зберігаєш файл: змінюй код і одразу дивись результат.

Що відкривати в браузері:

| Адреса | Що там |
|---|---|
| http://127.0.0.1:8000/… | сам ендпоінт: відповідь JSON |
| http://127.0.0.1:8000/docs | Swagger UI: усі ендпоінти, кнопка **Try it out** → **Execute** надсилає справжній запит |
| http://127.0.0.1:8000/redoc | та сама документація в іншому вигляді, лише для читання |
| http://127.0.0.1:8000/openapi.json | опис API у форматі OpenAPI, з нього будуються `/docs` і Postman-колекції |

GET-запити можна відкривати прямо в браузері. Для `POST`, `PATCH` і `DELETE` користуйся `/docs` або Postman.

> **У книзі** використовують команду `fastapi dev`: вона теж запускає uvicorn, лише сама знаходить `app`. Для неї потрібен пакет `fastapi[standard]`. У цій папці лишаємо `uvicorn …:app --reload`, бо так видно, що саме запускається. Детальніше — [Перший API на 13 рядків](https://nikoriakviktor.github.io/news_hub/tutorials/00_first_api/first_app/).

---

## Що спробувати на кожному кроці

### Крок 1. Привіт, FastAPI

```bash
uvicorn step_01_hello:app --reload
```

**Що нового.** Увесь застосунок займає три рядки суті:

```python
app = FastAPI()          # застосунок — його запускає uvicorn

@app.get("/")            # метод GET + адреса "/"
def hello():
    return {"message": "Привіт, FastAPI!"}   # словник → JSON
```

**Що спробувати:**

- http://127.0.0.1:8000/ → `{"message": "Привіт, FastAPI!"}`
- http://127.0.0.1:8000/docs → сторінка з одним ендпоінтом. **Try it out → Execute**.
- http://127.0.0.1:8000/openapi.json → опис API, який FastAPI склав сам. Docstring функції став описом ендпоінта.

**Головне:** функція + декоратор `@app.get("/")` = ендпоінт. Повернула словник — клієнт отримав JSON.

**Як це працює.** Декоратор не викликає функцію: він лише записує в таблицю маршрутів, що на `GET /` треба викликати `hello`. Функцію викличе FastAPI, коли прийде запит.

```text
браузер ──GET /──► uvicorn ──► FastAPI: шукає в таблиці маршрутів "GET /" ──► hello() ──► dict ──► JSON ──► браузер
```

**У книзі:**

- [Що таке FastAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/): спершу той самий ендпоінт без фреймворку, потім [декоратор записує функцію на адресу](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/#decorator)
- [Перший API на 13 рядків](https://nikoriakviktor.github.io/news_hub/tutorials/00_first_api/first_app/)
- [HTTP-запит і відповідь](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_anatomy/): що насправді передає браузер

### Крок 2. Кілька ендпоінтів

```bash
uvicorn step_02_more_endpoints:app --reload
```

**Що нового.** Кілька функцій з декораторами в одному `app`. Дані лежать у словнику `NOTES`: ключ — id, значення — нотатка. Функція може повернути список: у JSON це масив `[...]`.

```python
@app.get("/notes")
def list_notes():
    return list(NOTES.values())     # список словників → JSON-масив
```

**Що спробувати:**

- http://127.0.0.1:8000/about → `notes_count: 3`
- http://127.0.0.1:8000/notes → масив із трьох нотаток
- http://127.0.0.1:8000/nothing → `404 {"detail": "Not Found"}` — такої адреси немає, FastAPI відповів сам

**Зверни увагу:** дані в пам'яті процесу. Зупинив сервер — зміни зникли. До бази даних дійдемо в уроці 39.

**У книзі:**

- [Методи HTTP](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_methods/): навіщо `GET`, `POST`, `PATCH`, `DELETE`
- [Принципи REST](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/rest_principles/): чому адреса `/notes` — це іменник (колекція), а не дієслово

### Крок 3. Параметр шляху

```bash
uvicorn step_03_path_params:app --reload
```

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

Подивись тіло помилки 422: там є `loc` (де помилка: `["path", "note_id"]`), `msg` (що не так) і `input` (що прийшло). За ним клієнт розуміє, що виправити.

**У книзі:**

- [Параметр шляху](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#path) і [обмеження для шляху `Path`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#path-validation)
- [Підпис функції — це бланк](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/#signature): чому анотація типу стає перевіркою

### Крок 4. 404 — «не знайдено»

```bash
uvicorn step_04_not_found:app --reload
```

**Що нового.** Помилку не повертають, а **кидають**:

```python
if note_id not in NOTES:
    raise HTTPException(status_code=404, detail=f"Нотатку {note_id} не знайдено")
return NOTES[note_id]
```

`raise` зупиняє функцію. FastAPI ловить виняток і сам робить з нього відповідь `404` з JSON `{"detail": ...}`.

**Що спробувати:**

- http://127.0.0.1:8000/notes/2 → `200`
- http://127.0.0.1:8000/notes/99 → `404 {"detail": "Нотатку 99 не знайдено"}`

| Код | Значення |
|---|---|
| 200 | усе добре |
| 201 | створено (крок 6) |
| 204 | успіх, тіла немає (крок 8) |
| 404 | такого немає |
| 422 | запит неправильний: не той тип, немає поля, порушене правило |

**Чому не `return {"error": ...}`:** тоді статус лишиться `200`, і клієнт вирішить, що все добре.

**У книзі:**

- [Помилка — це `raise`, а не `return`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#http-exception)
- [Коди відповідей](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/status_codes/) і [Формат помилок](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/errors/)

### Крок 5. Параметри запиту

```bash
uvicorn step_05_query_params:app --reload
```

**Що нового.** Параметри функції, яких **немає** в шляху, FastAPI бере з рядка запиту після `?`. Значення за замовчуванням робить параметр необов'язковим:

```python
@app.get("/notes")
def list_notes(search: str = "", done: bool | None = None, limit: int = 10):
    ...
```

`done: bool | None = None` розрізняє три стани: `None` — фільтр не задано, `True` — лише виконані, `False` — лише невиконані.

**Що спробувати:**

- http://127.0.0.1:8000/notes?search=молоко → одна нотатка
- http://127.0.0.1:8000/notes?done=true → лише виконані (FastAPI розуміє також `1`, `yes`, `on`)
- http://127.0.0.1:8000/notes?done=false&limit=1 → кілька параметрів через `&`
- http://127.0.0.1:8000/notes?limit=abc → `422`

**Правило:** параметр функції є в шляху (`{note_id}`) → береться зі шляху; немає в шляху → з рядка запиту після `?`.

**У книзі:**

- [Параметри рядка запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#query) і [обов'язковий, необов'язковий, так/ні](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#required)
- [Звідки береться кожен параметр](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/#where-from)

### Крок 6. Створити нотатку (POST)

```bash
uvicorn step_06_create:app --reload
```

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

**Правило:** параметр-модель Pydantic (`note: NoteCreate`) → береться з тіла запиту.

**У книзі:**

- [Тіло запиту і валідація](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/): спершу тіло перевіряється вручну, потім [як це вирішує FastAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/#solution) і [як працює всередині](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/#inside)
- [Моделі Pydantic 2](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/pydantic_models/)
- [Коди успіху: 201 і 204](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#status-codes)

### Крок 7. Модель відповіді

```bash
uvicorn step_07_response_model:app --reload
```

**Що нового.** Дві моделі — для входу і для виходу:

| Модель | Напрям | Поля |
|---|---|---|
| `NoteCreate` | клієнт → сервер | `title`, `done` |
| `Note` | сервер → клієнт | `id`, `title`, `done` |

```python
@app.get("/notes/{note_id}", response_model=Note)
def get_note(note_id: int):
    return NOTES[note_id]        # у словнику є "secret" → у відповідь не потрапить
```

`response_model` — це обіцянка сервера: «повертаю саме такі поля». FastAPI перевіряє відповідь і відкидає все зайве.

**Що спробувати:**

- http://127.0.0.1:8000/notes/1 → без поля `secret`, хоча у словнику воно є: `response_model=Note` віддає лише поля моделі.
- `/docs` → унизу розділ **Schemas**: `Note`, `NoteCreate`. Клієнт ще до запиту знає, які поля прийдуть.
- Прибери `response_model=Note` у `get_note`, збережи файл і знову відкрий `/notes/1`: `secret` з'явиться у відповіді. Поверни як було.

**Навіщо:** у справжньому проєкті так ховають хеш пароля, внутрішні поля бази тощо.

**У книзі:**

- [Модель відповіді](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#response-model): історія [«зайве поле у відповіді»](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#story) і [що буде, коли функція повернула не те](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#response-validation)

### Крок 8. Змінити і видалити (CRUD)

```bash
uvicorn step_08_crud:app --reload
```

**Що нового.** Ще дві операції, і CRUD повний:

| Операція | Метод і шлях | Успіх |
|---|---|---|
| Create | `POST /notes` | `201` + нотатка |
| Read | `GET /notes`, `GET /notes/{id}` | `200` |
| Update | `PATCH /notes/{id}` | `200` + нотатка |
| Delete | `DELETE /notes/{id}` | `204`, тіла немає |

Для `PATCH` окрема модель, де всі поля необов'язкові. `exclude_unset=True` віддає лише ті поля, які клієнт справді надіслав:

```python
class NoteUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None

note.update(changes.model_dump(exclude_unset=True))   # {"done": true} → змінюється лише done
```

Перевірка «чи є така нотатка» тепер потрібна трьом ендпоінтам. Щоб не копіювати `if` тричі, вона винесена у функцію `find_note`.

**Що спробувати** в `/docs`:

1. **PATCH /notes/1**, тіло `{"done": true}` → змінилось лише `done`, `title` лишився.
2. **DELETE /notes/1** → `204`.
3. **GET /notes/1** → `404`.
4. **PATCH /notes/99** → `404` від `find_note`.

**Чому `exclude_unset`:** без нього `model_dump()` поверне `{"title": None, "done": True}`, і назва нотатки зітреться.

**У книзі:**

- [Часткове оновлення: `PATCH`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/#patch)
- [Коди успіху: 201 і 204](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#status-codes)
- [Методи HTTP](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_methods/): чим `PATCH` відрізняється від `PUT`

### Крок 9. Правила і документація

```bash
uvicorn step_09_validation_docs:app --reload
```

**Що нового.** Правила для даних і описи для `/docs`:

| Що | Де в коді | Результат |
|---|---|---|
| `Field(min_length=1, max_length=100)` | поле моделі | порожня назва → `422` |
| `Query(ge=1, le=100)` | параметр запиту | `limit=0` → `422` |
| `description=`, `examples=` | `Field`, `Query` | підказки і приклади в `/docs` |
| `summary=`, `tags=` | декоратор | заголовок ендпоінта і група в `/docs` |
| `title=`, `description=`, `version=` | `FastAPI(...)` | опис усього API вгорі `/docs` |

**Що спробувати:**

- **POST /notes** з тілом `{"title": ""}` → `422 String should have at least 1 character`
- http://127.0.0.1:8000/notes?limit=0 → `422`
- http://127.0.0.1:8000/health → `{"status": "ok"}`
- `/docs` → ендпоінти згруповані (`notes`, `system`), у кожного короткий заголовок і опис. Розгорни **Schemas → NoteCreate**: там правила `minLength`, `maxLength` і приклад.

**Старий і новий запис.** У цьому кроці написано `limit: int = Query(10, ge=1, le=100)`: значення за замовчуванням передано першим аргументом у `Query`. Так писали раніше, і такий код ти часто зустрінеш. Офіційна документація і книга радять запис через `Annotated`:

```python
limit: Annotated[int, Query(ge=1, le=100)] = 10
```

Працює однаково. Різниця: тип і правила лежать в `Annotated`, а значення за замовчуванням — там, де звичайно в Python.

**У книзі:**

- [Правила для рядка запиту: `Query`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#query-validation)
- [Куди записати правила: `Annotated`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/#annotated) і [старий запис, який ти ще зустрінеш](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/#old-style)
- [OpenAPI: опис API з коду](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/): [що звідки береться](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/#mapping) в `/docs`
- [Валідатори і `computed_field`](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/validators/): правила, складніші за `min_length`

### Крок 10. Залежності: спільний код для ендпоінтів

```bash
uvicorn step_10_depends:app --reload
```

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

### Крок 11. Ланцюжок залежностей: що від чого залежить

```bash
uvicorn step_11_depends_chain:app --reload
```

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
| 4 | `get_storage: закрили` | код після `yield` — коли ендпоінт завершився |

Для `GET /notes/99` рядка 3 немає: `get_note_or_404` кинула 404, ендпоінт не викликався. Але «закрили» все одно є — бо `yield` стоїть у `try/finally`.

Що ще показує цей крок:

| Що | Де в коді | Навіщо |
|---|---|---|
| `yield` замість `return` | `get_storage` | «відкрити → віддати → закрити»; в уроці 39 так відкриватимемо і закриватимемо сесію бази |
| кеш у межах запиту | `delete_note` | `get_storage` потрібна двічі (для `get_note_or_404` і для ендпоінта), але викликається один раз |
| підміна в тестах | `tests/test_steps.py` | `app.dependency_overrides[get_storage] = ...` — тест підставляє свої дані, код ендпоінтів не змінюється |

**Що спробувати:**

1. http://127.0.0.1:8000/notes/1 → у консолі uvicorn 4 рядки в порядку з таблиці.
2. http://127.0.0.1:8000/events → ті самі 4 події в JSON.
3. http://127.0.0.1:8000/notes/99 → `404`; потім `/events` → лише «відкрили», `get_note_or_404`, «закрили».
4. **DELETE /notes/2** у `/docs`, потім `/events` → «відкрили» лише **один** раз, хоча `get_storage` потрібна двічі.
5. Прибери `try/finally` у `get_storage` (лиши `yield NOTES` і `log` після нього), повтори пункт 3: «закрили» не з'явиться. Поверни як було.

**У книзі:**

- [Залежність, яка сама залежить](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#sub-dependencies)
- [Відкрити — віддати — прибрати: `yield`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#yield) і [коли саме виконується код після `yield`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies_lifecycle/#yield-timing)
- [Підміна в тестах](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#overrides)
- [Усе разом: журнал одного запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#all-together): той самий журнал, що на `/events`, докладно

### Крок 12. Справжній проєкт з кількох файлів

Цей крок запускається з його папки:

```bash
cd step_12_project
```

```bash
uvicorn notes_app.main:app --reload
```

`notes_app.main:app` читається так: «пакет `notes_app`, файл `main.py`, змінна `app`». Тому запускати треба з `step_12_project`, де лежить папка `notes_app`. Повернутись назад — `cd ..`.

```text
step_12_project/
└── notes_app/
    ├── __init__.py
    ├── main.py           HTTP: app і ендпоінти
    ├── schemas.py        моделі: NoteCreate, NoteUpdate, Note
    ├── storage.py        зберігання: NoteStorage + get_storage
    └── dependencies.py   залежності: get_note_or_404, pagination, StorageDep, NoteDep, PageDep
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

Та сама будова — у [`news_hub`](../news_hub/README.md): `api.py` ↔ `main.py`, `schemas.py` ↔ `schemas.py`, `store.py` ↔ `storage.py`; там залежності `get_store` і `get_scrapers` теж підмінюються в тестах.

**Що далі з будовою.** Коли ендпоінтів стає багато, `main.py` теж ділять на файли за темами (`notes.py`, `users.py`) через `APIRouter`.

**У книзі:**

- [Більший застосунок: `APIRouter`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/routers/): історія «файл на тисячу рядків» і як його розділити
- [Лаба 8. APIRouter](https://nikoriakviktor.github.io/news_hub/labs/lab_08_api_routers/): практика
- [Архітектура News Hub](https://nikoriakviktor.github.io/news_hub/deep_dive/architecture/): та сама будова на більшому проєкті

## Тести

Сервер для тестів не потрібен: `TestClient` викликає застосунок напряму. З папки `fastapi_start`:

```bash
pytest -q
```

Очікується `19 passed`. Тести в `tests/test_steps.py` перевіряють саме те, що обіцяє кожен крок.

Як влаштований тест:

```python
def client_for(module_name):
    module = importlib.reload(importlib.import_module(module_name))   # свіжий NOTES для кожного тесту
    return TestClient(module.app)

def test_step_01_hello():
    c = client_for("step_01_hello")
    assert c.get("/").json() == {"message": "Привіт, FastAPI!"}
```

Запустити тести лише одного кроку: `pytest -q -k step_04`. Детальний вивід: `pytest -v`.

Для кроків 11–12 тест підставляє власне сховище через `app.dependency_overrides`. Так у справжньому проєкті тести працюють з тестовою базою замість робочої.

**У книзі:** [Тестування FastAPI](https://nikoriakviktor.github.io/news_hub/07_testing/testing_fastapi/), [Основи pytest](https://nikoriakviktor.github.io/news_hub/07_testing/pytest_basics/).

## Типові помилки

| Що бачиш | Причина | Що зробити |
|---|---|---|
| `Error loading ASGI app. Could not import module "step_01_hello"` | `uvicorn` запущено не з папки `fastapi_start` | `cd` у папку з файлом кроку |
| `Could not import module "notes_app.main"` | крок 12 запущено з `fastapi_start` | `cd step_12_project` |
| `[Errno 10048]` / `address already in use` | порт 8000 зайнятий іншим запущеним кроком | зупини той сервер (`Ctrl+C`) або додай `--port 8001` |
| `running scripts is disabled on this system` (PowerShell) | заборонені скрипти, `Activate.ps1` не запускається | один раз: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `ModuleNotFoundError: No module named 'fastapi'` | `.venv` не увімкнено або залежності не встановлено | кроки 3 і 4 з [Підготовки](#підготовка-один-раз) |
| Змінив код, а відповідь стара | сервер запущено без `--reload` | перезапусти з `--reload` |
| Нотатки, створені раніше, зникли | дані в пам'яті, сервер перезапустився (`--reload` теж перезапускає) | так задумано: база даних — урок 39 |
| `422` замість очікуваної відповіді | запит не пройшов перевірку | читай `detail`: `loc` — де, `msg` — що не так |

Більше — [Типові помилки](https://nikoriakviktor.github.io/news_hub/reference/troubleshooting/) у довіднику книги.

## Книга: усі посилання

Книга [FastAPI News Hub](https://nikoriakviktor.github.io/news_hub/). Розділи в порядку кроків цієї папки:

| Розділ книги | Кроки |
|---|---|
| [Частина I. HTTP і дизайн REST API](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/): [запит і відповідь](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_anatomy/), [методи](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_methods/), [коди відповідей](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/status_codes/) | 1–4, 8 |
| [Частина II. Типи і Pydantic](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/): [моделі Pydantic 2](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/pydantic_models/) | 6–9 |
| [Що таке FastAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/) | 1–5, 9 |
| [Параметри шляху і запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/) | 3, 5, 9 |
| [Тіло запиту і валідація](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/) | 6, 8 |
| [Відповідь і помилки](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/) | 4, 6–8 |
| [OpenAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/) | 1, 9 |
| [Залежності: `Depends`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/) | 10, 11 |
| [Залежності: час життя і ліміти](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies_lifecycle/) | 11 |
| [Більший застосунок: `APIRouter`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/routers/) | 12 |
| [Тестування FastAPI](https://nikoriakviktor.github.io/news_hub/07_testing/testing_fastapi/) | тести |

Під рукою: [Шпаргалка FastAPI](https://nikoriakviktor.github.io/news_hub/reference/fastapi_cheatsheet/), [Коди відповідей](https://nikoriakviktor.github.io/news_hub/reference/http_status_codes/), [Глосарій](https://nikoriakviktor.github.io/news_hub/reference/glossary/).

Якщо знаєш Django: [FastAPI, Flask і Django](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/fastapi_flask_django/), [FastAPI і DRF](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/fastapi_vs_drf/), [Від Django до FastAPI](https://nikoriakviktor.github.io/news_hub/reference/django_to_fastapi/).

## Далі

Пройшов усі 12 кроків — переходь до [`news_hub`](../news_hub/README.md): там ті самі ідеї (ендпоінти, моделі, `Depends`, `response_model`) на справжніх новинах з rbc.ua. У книзі це [Крок 2. Перший API на FastAPI](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/).
