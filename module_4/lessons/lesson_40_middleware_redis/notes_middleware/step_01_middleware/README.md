# Крок 1. Власні middleware: код до і після кожного запиту

> Частина [`notes_middleware`](../README.md). [Карта кроків](../README.md) · [Крок 2 →](../step_02_builtin/README.md)

**Що нового порівняно з [кроком 4 уроку 39](../../../lesson_39_fastapi_sqlalchemy/notes_db/step_04_alembic/README.md):** два **middleware** — функції, які FastAPI викликає для **кожного** запиту: `add_process_time` дописує заголовок `X-Process-Time` (скільки тривала обробка), `add_request_id` — `X-Request-ID` (номер запиту).

**Що не змінилось:** `routers/notes.py`, `storage.py`, `db.py`, міграції — ні символу.

## Проблема: одне й те саме в кожному ендпоінті

Тарас пише мобільний застосунок і каже: «Іноді список нотаток вантажиться довго. Можеш у **кожну** відповідь дописати, скільки сервер її обробляв? І номер запиту — я пришлю його тобі, коли щось зламається».

Перша думка — дописати в кожен ендпоінт:

```python
def list_notes(...):
    start = time.perf_counter()
    ...
    response.headers["X-Process-Time"] = ...
```

Ендпоінтів шість. Завтра буде двадцять — і в одному ти забудеш. А ще є відповіді, які наш код узагалі не пише: `404` на неіснуючу адресу і `422` на `?limit=0` FastAPI повертає сам.

> **🔮 Подумай.** Ти вже бачив у Django список `MIDDLEWARE` у `settings.py`. Що він робить з кожним запитом?
>
> <details><summary>Відповідь</summary>
>
> Кожен клас зі списку `MIDDLEWARE` обгортає **кожен** запит: щось робить до view і щось — після. `SessionMiddleware` дістає сесію з cookie, `AuthenticationMiddleware` кладе в `request.user` користувача, `CsrfViewMiddleware` перевіряє токен у формах. View про це навіть не знає.
>
> У FastAPI — те саме, лише middleware зазвичай — функція, а не клас.
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `notes_app/middleware.py` | **новий**: `add_process_time`, `add_request_id` |
| `notes_app/main.py` | підключення двох middleware; `log_requests(app)` тепер **після** них |
| `notes_app/request_log.py` | `log_layer` — рядок від middleware в консолі |
| `notes_app/db.py` | лише текст підказки «Спершу виконай з папки кроку: alembic upgrade head» |
| `tests/test_main.py` | тести заголовків і порядку |
| `middleware_from_scratch.py` | **новий**, для розуміння: що таке `call_next` і як FastAPI обгортає застосунок — 5 кроків без магії (розділ 7) |

## Запуск

З папки `step_01_middleware` (бібліотеки ті самі, що в уроці 39):

```bash
alembic upgrade head
```

```bash
fastapi dev
```

## 1. Що таке middleware

Middleware — функція з двома параметрами: запит і `call_next` («передай далі»).

```python
# middleware.py
async def add_process_time(request: Request, call_next) -> Response:
    """Заголовок X-Process-Time: скільки мілісекунд сервер обробляв запит (без мережі)."""
    log_layer("middleware add_process_time: ДО — запускаємо секундомір")
    start = time.perf_counter()
    response = await call_next(request)          # ← тут відпрацьовують наступні middleware, залежності, ендпоінт
    ms = (time.perf_counter() - start) * 1000
    response.headers["X-Process-Time"] = f"{ms:.1f}ms"
    log_layer(f"middleware add_process_time: ПІСЛЯ — {ms:.1f} мс, дописали X-Process-Time")
    return response
```

| Частина | Що відбувається |
|---|---|
| до `call_next` | **ДО**: запит ще не дійшов до ендпоінта. Можна прочитати заголовки, адресу, запам'ятати час |
| `await call_next(request)` | передати запит далі: наступний middleware → … → залежності → ендпоінт. Повертає готову **відповідь** |
| після `call_next` | **ПІСЛЯ**: відповідь уже є. Можна дописати заголовки, записати в журнал |
| `return response` | віддати відповідь назовні |

Чому `async def`: middleware чекає (`await`) на `call_next`. Ендпоінти лишаються звичайними `def`.

### `add_process_time` рядок за рядком

1. **`log_layer("… ДО …")`** — рядок у консоль сервера. `log_layer` з `request_log.py` друкує з відступом і **не** рахує рядок «нашим кодом»: тому для `404` / `422` примітка «FastAPI відповів сам» лишається правдивою (розділ 4).
2. **`start = time.perf_counter()`** — запускаємо секундомір. `perf_counter()` — найточніший годинник Python для вимірювання проміжків; він не стрибає, коли змінюють системний час (на відміну від `time.time()`). Саме число нічого не означає — важлива лише **різниця** двох викликів.
3. **`response = await call_next(request)`** — запит іде **всередину**: наступні middleware → пошук маршруту → залежності → ендпоінт → база. Поки чекаємо на `await`, сервер не стоїть — обслуговує інші запити.
4. **`ms = (time.perf_counter() - start) * 1000`** — різниця в секундах → мілісекунди.
5. **`response.headers["X-Process-Time"] = f"{ms:.1f}ms"`** — дописуємо заголовок у готову відповідь: `X-Process-Time: 0.9ms`. Ендпоінт про нього не знає. `X-` на початку — традиційна позначка «нестандартний, свій заголовок».
6. **`return response`** — віддаємо відповідь далі назовні: зовнішнім middleware, а потім клієнту.

**Що саме міряє цей час:** лише те, що **всередині** `call_next`, тобто шари глибше за цей middleware. Мережа і зовнішні middleware сюди не входять. Тому `add_process_time` підключено **першим** — він найближчий до ендпоінта (розділ 2). Зовнішній `log_requests` у `◄──` завжди показує трохи більше, бо міряє ще й шари між ними.

### `add_request_id` рядок за рядком

```python
async def add_request_id(request: Request, call_next) -> Response:
    request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:8]
    request.state.request_id = request_id
    log_layer(f"middleware add_request_id: ДО — номер запиту {request_id}")
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    log_layer("middleware add_request_id: ПІСЛЯ — дописали X-Request-ID")
    return response
```

1. **`request.headers.get("X-Request-ID") or uuid.uuid4().hex[:8]`**
   - клієнт надіслав свій номер (фронтенд, інший сервіс) — беремо його: так один номер проходить через кілька сервісів, і запит можна простежити наскрізь;
   - не надіслав — `.get()` повертає `None`, і спрацьовує права частина `or`;
   - `uuid.uuid4()` — випадковий унікальний ідентифікатор, `.hex` — він же 32 шістнадцятковими символами, `[:8]` — перші 8 (`a6b9e79b`): для навчального лога досить і легко читати;
   - заголовки нечутливі до регістру: `x-request-id` теж знайдеться.
2. **`request.state.request_id = request_id`** — кладемо номер у «кишеню» запиту (див. нижче): залежності й ендпоінт прочитають `request.state.request_id`, наприклад щоб дописати номер у свої рядки лога.
3. **`log_layer(… ДО …)`** — номер у консолі: за ним видно, які рядки лога належать одному запиту.
4. **`response = await call_next(request)`** — далі всередину, як і в першому middleware.
5. **`response.headers["X-Request-ID"] = request_id`** — номер повертається клієнту. Тарас пише «помилка, запит `a6b9e79b`» — і ти знаходиш саме його рядки в консолі сервера.
6. **`return response`**.

Другий middleware ще й **кладе значення в запит** — `request.state.request_id`.

`request.state` — «кишеня» запиту: що туди поклав middleware, те бачать залежності й ендпоінт цього самого запиту. У Django для цього просто дописують атрибут: `request.request_id = ...` (так само з'являється `request.user`).

## 2. Підключення і порядок: «цибуля»

```python
# main.py
app.middleware("http")(add_process_time)     # 1-й: найближчий до ендпоінта
app.middleware("http")(add_request_id)       # 2-й: обгортає add_process_time
log_requests(app)                            # 3-й: найзовнішній — друкує ──► і ◄──
```

`app.middleware("http")(функція)` — те саме, що декоратор `@app.middleware("http")` над функцією; так порядок видно в одному місці.

**Правило FastAPI:** middleware, підключений **останнім**, — **зовнішній**. Він бачить запит першим, а відповідь — останнім.

```mermaid
flowchart LR
    client(["клієнт"]) --> log["request_log<br>(3-й, зовнішній)"]
    log --> rid["add_request_id<br>(2-й)"]
    rid --> pt["add_process_time<br>(1-й)"]
    pt --> ep["залежності<br>+ ендпоінт"]
    ep -.->|відповідь| pt
    pt -.-> rid
    rid -.-> log
    log -.-> client
    class log,rid,pt step;
    class ep success;
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;
```

**У Django навпаки:** **перший** у списку `MIDDLEWARE` — зовнішній. Той самий порядок у Django — [`crispy_notes_project/hello_project/settings.py`](../../crispy_notes_project/hello_project/settings.py):

```python
MIDDLEWARE = [
    "debug_toolbar.middleware.DebugToolbarMiddleware",
    ...                                             # 7 вбудованих: сесії, CSRF, вхід …
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    ...
    "hello_app.middleware.RequestLogMiddleware",    # 1-й з наших: найзовнішній з них
    "hello_app.middleware.request_id_middleware",
    "hello_app.middleware.ReadOnlyMiddleware",
    "hello_app.middleware.ProcessTimeMiddleware",   # найближчий до view
]
```

> **🔮 Подумай.** Ти поміняв місцями два рядки в `main.py`: `add_request_id` підключив першим, `add_process_time` — другим. Що зміниться в консолі? А в `X-Process-Time`?
>
> <details><summary>Відповідь</summary>
>
> Тепер `add_process_time` — зовнішній із двох: його `ДО` друкується першим, а `ПІСЛЯ` — останнім. `X-Process-Time` стане трохи більшим: секундомір обгортає ще й `add_request_id`. Заголовки будуть обидва — кожен middleware дописує свій.
> </details>

## 3. Результат: що прийшло і що в консолі

Справжній запуск, `curl -i` (рядки `date` і `server` прибрано):

```text
$ curl -i http://127.0.0.1:8000/notes/1
HTTP/1.1 200 OK
content-length: 70
content-type: application/json
x-process-time: 18.6ms
x-request-id: d2cfbc91

{"id":1,"title":"Купити молоко","done":false,"content":""}

$ curl -i -H "X-Request-ID: taras-42" http://127.0.0.1:8000/notes/99
HTTP/1.1 404 Not Found
content-length: 52
content-type: application/json
x-process-time: 1.4ms
x-request-id: taras-42

{"detail":"Нотатку 99 не знайдено"}
```

Тарас надіслав свій номер `taras-42` — сервер його повернув. Тепер у логах сервера легко знайти саме цей запит.

Консоль сервера для `GET /notes/1`:

```text
──► GET /notes/1
  middleware add_request_id: ДО — номер запиту d2cfbc91
  middleware add_process_time: ДО — запускаємо секундомір
    залежність get_session: відкрили сесію
    залежність get_note_or_404(note_id=1)
    SQL  SELECT notes.id, notes.title, notes.done, notes.content FROM notes WHERE notes.id = ?   параметри: (1,)
    ендпоінт get_note(note=Note(id=1, title='Купити молоко', done=False, content=''))
  middleware add_process_time: ПІСЛЯ — 18.6 мс, дописали X-Process-Time
  middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
◄── 200 GET /notes/1 · 19.2 мс
    залежність get_session: закриваємо сесію
```

Читай відступи: два пробіли — middleware, чотири — залежності, SQL, ендпоінт. Що глибше в «цибулі» — те правіше.

## 4. Middleware працює навіть тоді, коли наш код — ні

```text
──► GET /nope
  middleware add_request_id: ДО — номер запиту 2ad268b3
  middleware add_process_time: ДО — запускаємо секундомір
  middleware add_process_time: ПІСЛЯ — 0.1 мс, дописали X-Process-Time
  middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
◄── 404 GET /nope · 0.4 мс   ← FastAPI відповів сам, наш код не викликався
```

Адреси `/nope` немає — FastAPI відповів `404` сам, але **middleware відпрацювали**, і відповідь має обидва заголовки:

```text
$ curl -i http://127.0.0.1:8000/nope
HTTP/1.1 404 Not Found
content-length: 22
content-type: application/json
x-process-time: 0.1ms
x-request-id: 2ad268b3

{"detail":"Not Found"}
```

Так само `422` на `?limit=0` — теж з `x-process-time` і `x-request-id`. Ось чому «заголовок у **кожну** відповідь» роблять middleware: залежність не викличеться, якщо маршрут не знайдено.

`log_layer` (у `request_log.py`) друкує рядки middleware, але не рахує їх «нашим кодом» — тому примітка «FastAPI відповів сам» лишилась правдивою.

## 5. `log_requests` — теж middleware

З уроку 38 у кожному кроці є `request_log.py`, який друкує `──►` і `◄──`. Тоді ми казали «це middleware, розберемо пізніше». Тепер видно: `log_requests(app)` усередині робить той самий `@app.middleware("http")`. Він підключений **останнім**, тому зовнішній: його `──►` друкується раніше за всі `ДО`, а `◄──` — після всіх `ПІСЛЯ`.

## 6. Чого ці middleware не роблять

- **Ендпоінт кинув виняток — «ПІСЛЯ» не виконується.** `await call_next(request)` не повертає відповідь, а кидає той самий виняток далі. Рядки після нього не виконуються ні в `add_process_time`, ні в `add_request_id`, і `◄──` теж немає. Відповідь `500` робить вбудований зовнішній шар FastAPI — **без** `x-request-id` і `x-process-time`. Перевірено: ті самі два middleware і `log_requests`, що в `main.py`, плюс ендпоінт `/boom`, що ділить на нуль (`uvicorn`):

  ```text
  ──► GET /boom
    middleware add_request_id: ДО — номер запиту b4da4afb
    middleware add_process_time: ДО — запускаємо секундомір
      ендпоінт boom: ділимо на нуль
  INFO:     127.0.0.1:49372 - "GET /boom HTTP/1.1" 500 Internal Server Error
  ERROR:    Exception in ASGI application
  ```

  Рятує обробник **конкретного** винятку, `@app.exception_handler(ZeroDivisionError)`: він робить відповідь ще всередині, і обидва «ПІСЛЯ» спрацьовують. `@app.exception_handler(Exception)` не допоможе — FastAPI віддає його тому самому зовнішньому шару. У Django інакше: виняток з view стає відповіддю `500` одразу біля view, і «ПІСЛЯ» кожного middleware виконується (див. [`Як працює middleware у Django і FastAPI.html`](../../Як%20працює%20middleware%20у%20Django%20і%20FastAPI.html), сценарій ③).
- **Не знають, який ендпоінт спрацює.** Маршрут шукають уже всередині `call_next`: middleware бачить лише метод, шлях і заголовки. Те, що стосується конкретних ендпоінтів, роблять залежністю (`Depends`) — як rate limit у [кроці 4](../step_04_rate_limit/README.md).
- **Не можна блокувати.** Middleware — `async def`: повільний синхронний виклик усередині (наприклад, звичайний клієнт Redis, `time.sleep`) зупиняє **весь** сервер, а не лише цей запит.

## 7. Під капотом: що таке `call_next` і хто його передає

У `main.py` ти пишеш `response = await call_next(request)`. Але що таке `call_next`, хто його передає і чому останній підключений middleware — найзовнішній? [`middleware_from_scratch.py`](middleware_from_scratch.py) відповідає на це у 5 кроків, без магії. Кожен крок — окрема функція `step_N()`, і кожен друкує, на що дивитись. Запуск з папки кроку:

```bash
python middleware_from_scratch.py
```

### Крок 1. `call_next` — просто «наступна функція»

Ні FastAPI, ні HTTP: запит — рядок, відповідь — рядок.

```python
async def endpoint(request):
    print("      endpoint: працюю з", request)
    return "відповідь 200"


async def timing(request, call_next):                 # той самий вигляд, що add_process_time
    print("  timing: ДО")
    response = await call_next(request)               # call_next — функція, яку нам ПЕРЕДАЛИ
    print("  timing: ПІСЛЯ, отримав:", response)
    return response


await timing("GET /notes", call_next=endpoint)        # endpoint — без дужок: передаємо функцію, а не викликаємо
```

```text
  timing: ДО
      endpoint: працюю з GET /notes
  timing: ПІСЛЯ, отримав: відповідь 200
результат: відповідь 200
```

`call_next` — це і є `endpoint`. Функцію можна передати аргументом, як число чи рядок.

### Крок 2. Два middleware — «цибуля»

Що має бути `call_next` для зовнішнього `timing`? «Решта застосунку» — тобто `logging` разом з ендпоінтом. Таку функцію треба зібрати:

```python
async def rest_of_app(request):
    return await logging(request, call_next=endpoint)

await timing("GET /notes", call_next=rest_of_app)
```

```text
  timing: ДО
    logging: ДО
      endpoint: працюю з GET /notes
    logging: ПІСЛЯ
  timing: ПІСЛЯ, отримав: відповідь 200
```

Саме це FastAPI робить для кожного твого middleware: збирає йому `call_next` з усього, що всередині.

### Крок 3. Що насправді кличе `uvicorn`

Сервер не знає ні про FastAPI, ні про `request`. За стандартом **ASGI** він кличе одну функцію з трьома аргументами:

```python
await app(scope, receive, send)
```

| Аргумент | Що це |
|---|---|
| `scope` | словник: що за запит — метод, шлях, заголовки |
| `receive` | функція «дай мені тіло запиту» |
| `send` | функція «відправ клієнту» — спершу статус і заголовки, потім тіло |

Найменший такий застосунок, руками:

```python
async def hello_app(scope, receive, send):
    print("      hello_app: отримав", scope["method"], scope["path"])
    await send({"type": "http.response.start", "status": 200,
                "headers": [(b"content-type", b"text/plain")]})
    await send({"type": "http.response.body", "body": b"hello"})
```

Скрипт підставляє замість `uvicorn` свої `scope`, `receive`, `send` (функція `fake_server_parts`): його `send` не відправляє в мережу, а друкує.

```text
      hello_app: отримав GET /notes
  [сервер → клієнту] статус 200, заголовки [(b'content-type', b'text/plain')]
  [сервер → клієнту] тіло b'hello'
```

Відповідь на цьому рівні — не `return`, а два виклики `send`.

### Крок 4. ASGI-middleware — застосунок, що обгортає інший застосунок

```python
class LogMiddleware:
    def __init__(self, app, name):                    # ОДИН раз: запам'ятати наступний шар
        self.app = app
        self.name = name

    async def __call__(self, scope, receive, send):   # на КОЖЕН запит — той самий вигляд, що в застосунку
        print(f"  {self.name}: ДО")
        await self.app(scope, receive, send)          # ← те саме, що await call_next(request)
        print(f"  {self.name}: ПІСЛЯ")


app = hello_app
app = LogMiddleware(app, name="inner")                # inner(hello_app)
app = LogMiddleware(app, name="outer")                # outer(inner(hello_app))
await app(scope, receive, send)
```

```text
  outer: ДО
  inner: ДО
      hello_app: отримав GET /notes
  [сервер → клієнту] статус 200, заголовки [(b'content-type', b'text/plain')]
  [сервер → клієнту] тіло b'hello'
  inner: ПІСЛЯ
  outer: ПІСЛЯ
```

- `__call__` має той самий вигляд `(scope, receive, send)`, що й застосунок. Тому сервер не бачить різниці між застосунком і обгорткою, а обгортки можна вкладати одна в одну.
- Кожен рядок `app = LogMiddleware(app, ...)` обгортає те, що вже є. Обгорнутий **останнім** — найзовнішній.
- «ПІСЛЯ» друкується, коли відповідь **уже відправлена** клієнту. Тому на цьому рівні заголовок не можна дописати «після»: його дописують, підмінивши `send`. `@app.middleware("http")` робить це за тебе — збирає повідомлення в об'єкт `Response` і дає `call_next`.

### Крок 5. Те саме навколо справжнього FastAPI

```python
fastapi_app = FastAPI()

@fastapi_app.get("/notes/{note_id}")
def get_note(note_id: int):
    print(f"      ендпоінт FastAPI get_note({note_id})")
    return {"id": note_id}

fastapi_app.add_middleware(LogMiddleware, name="inner")   # доданий ПЕРШИМ  → найглибший
fastapi_app.add_middleware(LogMiddleware, name="outer")   # доданий ОСТАННІМ → найзовнішній

await fastapi_app(scope, receive, send)                    # FastAPI кличемо так само, як hello_app
```

```text
  outer: ДО
  inner: ДО
      ендпоінт FastAPI get_note(7)
  [сервер → клієнту] статус 200, заголовки [(b'content-length', b'8'), (b'content-type', b'application/json')]
  [сервер → клієнту] тіло b'{"id":7}'
  inner: ПІСЛЯ
  outer: ПІСЛЯ
```

`FastAPI()` — теж ASGI-застосунок. `add_middleware` робить рівно те, що ми робили руками в кроці 4: обгортає все, що вже є. Звідси правило з розділу 2: **останній підключений — найзовнішній**.

**Що з цього ти вже знав:** функції як значення (крок 1), функція, що кличе передану функцію (кроки 1–2), клас з `__call__` — об'єкт, який викликають як функцію (крок 4), обгортання одного об'єкта іншим з тим самим інтерфейсом — декоратор / композиція (кроки 4–5). Middleware — це ці механізми, складені разом.

Те саме в Django — функція-обгортка і клас з `__call__` без сервера: [`crispy_notes_project/middleware_from_scratch.py`](../../crispy_notes_project/README.md#як-це-працює-від-функції-до-middleware).

## Що спробувати

1. Поміняй місцями два рядки `app.middleware("http")(...)` у `main.py`. Як змінився порядок у консолі?
2. Перенеси `log_requests(app)` **вище** двох middleware. Чому рядки `ДО` тепер друкуються **над** `──►`?
3. `curl -i -H "X-Request-ID: мій-номер" http://127.0.0.1:8000/health` — що в `x-request-id`?
4. Прибери `return response` з `add_process_time` і зроби запит. Прочитай помилку в консолі: middleware **мусить** повернути відповідь.
5. Відкрий `/docs`: чи видно там middleware? (Ні — middleware не належить жодному ендпоінту.)

## Django ↔ FastAPI

| Що | Django | FastAPI (цей крок) |
|---|---|---|
| що таке middleware | клас: `__init__(get_response)` один раз, `__call__(request)` на кожен запит | функція `async def mw(request, call_next)` |
| «передати далі» | `self.get_response(request)` | `await call_next(request)` |
| де підключають | список `MIDDLEWARE` у `settings.py` | `app.middleware("http")(...)` / `app.add_middleware(...)` у `main.py` |
| хто зовнішній | **перший** у списку | **останній** підключений |
| покласти значення в запит | `request.request_id = ...` | `request.state.request_id = ...` |
| дописати заголовок | `response["X-Request-ID"] = ...` | `response.headers["X-Request-ID"] = ...` |
| знати, яку view викличуть | `process_view(request, view_func, ...)` | немає: маршрут шукають уже всередині `call_next` |
| стандартні middleware | 7 штук уже в новому проєкті | список порожній — [крок 2](../step_02_builtin/README.md) |

Ті самі middleware у Django — [`crispy_notes_project/hello_app/middleware.py`](../../crispy_notes_project/hello_app/middleware.py), розбір і вивід консолі — у [README проєкту](../../crispy_notes_project/README.md#що-побачиш-у-консолі).

## Документація простими словами

- FastAPI: [Middleware](https://fastapi.tiangolo.com/tutorial/middleware/) — `@app.middleware("http")`, `call_next`, [порядок кількох middleware](https://fastapi.tiangolo.com/tutorial/middleware/#multiple-middleware-execution-order) (останній доданий — зовнішній).
- Starlette (на ньому побудований FastAPI): [`request.state`](https://starlette.dev/requests/#other-state).
- Django: [Middleware](https://docs.djangoproject.com/en/5.2/topics/http/middleware/) — [як написати свій](https://docs.djangoproject.com/en/5.2/topics/http/middleware/#writing-your-own-middleware), [порядок і шари](https://docs.djangoproject.com/en/5.2/topics/http/middleware/#middleware-order-and-layering).

## Тести

```bash
pytest -q
```

4 тести: CRUD працює як раніше; **кожна** відповідь (`200`, наш `404`, `404` FastAPI, `422`) має обидва заголовки; номер від клієнта зберігається; порядок «цибулі»: `add_request_id ДО → add_process_time ДО → add_process_time ПІСЛЯ → add_request_id ПІСЛЯ`.

## У книзі

[12. Middleware: обгортка кожного запиту](https://nikoriakviktor.github.io/news_hub/notes_tutorial/12_middleware/) — цей крок як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

[Крок 2](../step_02_builtin/README.md): готові middleware — CORS для Тарасового вебфронтенду і GZip для великих відповідей. І пастка з порядком.
