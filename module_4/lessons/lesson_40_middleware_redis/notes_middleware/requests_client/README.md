# requests_client — запити з Python до FastAPI і Django поруч

> Частина [`notes_middleware`](../README.md). Код: [`requests_middleware.py`](requests_middleware.py) · повний вивід одного запуску: [`run_output.txt`](run_output.txt)

У кроках 1–4 ти дивився на middleware зсередини: код і тести. Тут — **ззовні**, очима клієнта: що приходить у відповіді, і що в цей самий момент друкує сервер.

Скрипт сам запускає **два** сервери з однаковими нотатками і однаковими власними middleware:

| Сервер | Порт | Папка | Що там |
|---|---|---|---|
| FastAPI | `8431` | [`step_04_rate_limit`](../step_04_rate_limit/README.md) | `add_request_id`, `add_process_time`, CORS, GZip, кеш у Redis, rate limit |
| Django | `8432` | [`crispy_notes_project`](../../crispy_notes_project/README.md) | проєкт нотаток з уроку 36 + `RequestLogMiddleware`, `request_id_middleware`, `ProcessTimeMiddleware`, кеш списку |

Потім надсилає їм ті самі запити через `requests` і після кожного друкує:

- **що прийшло клієнту** — статус і заголовки (`X-Request-ID`, `X-Process-Time`, `Retry-After` …);
- **що надрукували консолі серверів** — з позначкою `FastAPI │` або `Django  │`. Рядки `ДО` / `ПІСЛЯ` показують «цибулю» middleware.

## Зміст

- [Запуск](#запуск)
- [Як влаштований скрипт](#як-влаштований-скрипт)
- [0. Сервери і вхід у Django](#0-сервери-і-вхід-у-django)
- [1. Той самий запит — два фреймворки](#1-той-самий-запит--два-фреймворки)
- [2. Свій номер запиту і 404](#2-свій-номер-запиту-і-404)
- [3. CORS](#3-cors)
- [4. GZip](#4-gzip)
- [5. Кеш](#5-кеш)
- [6. Rate limit і Retry-After](#6-rate-limit-і-retry-after)
- [Самоперевірка](#самоперевірка)
- [Що спробувати](#що-спробувати)

## Запуск

Усі команди — з кореня репозиторію курсу. Кожен блок — одна команда. Redis і Docker не потрібні.

**1. Перейди в папку.**

Windows (PowerShell):

```powershell
cd module_4\lessons\lesson_40_middleware_redis\notes_middleware\requests_client
```

Linux / macOS:

```bash
cd module_4/lessons/lesson_40_middleware_redis/notes_middleware/requests_client
```

**2. Створи віртуальне середовище** (один раз):

```bash
python -m venv .venv
```

**3. Увімкни його.**

Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

**4. Встанови залежності FastAPI-кроку:**

```bash
python -m pip install -r ../step_04_rate_limit/requirements.txt
```

**5. Встанови залежності Django-проєкту** (у те саме середовище — скрипт запускає обидва сервери тим самим Python):

```bash
python -m pip install -r ../../crispy_notes_project/requirements.txt
```

**6. Запусти скрипт** (≈ 15 секунд; наприкінці він сам зупиняє сервери і прибирає тимчасові бази):

```bash
python requests_middleware.py
```

Порти `8431` і `8432` мають бути вільні. Твої `notes.db` і `db.sqlite3` скрипт не чіпає: бази — тимчасові файли `demo_fastapi.db` і `demo_django.sqlite3` поруч зі скриптом.

## Як влаштований скрипт

| Що в коді | Навіщо |
|---|---|
| `class Server` | запускає сервер через `subprocess.Popen` у фоні; консоль сервера пишеться у файл `server_<порт>.log`; `log()` друкує нові рядки з того моменту, як ми їх востаннє читали |
| `NOISE` | службові рядки серверів (банер запуску, рядки доступу uvicorn / runserver), які до middleware не стосуються |
| `heads(r, ...)` | друкує статус і вибрані заголовки відповіді |
| `start_servers()` | бази, міграції, користувач для Django, запуск обох серверів, вхід у Django |
| `same_request()` … `retry()` | розділи 1–6 нижче — по функції на розділ |
| `main()` | запускає розділи по черзі; у `finally` — зупинка серверів навіть після помилки |

Чому сервери, а не `TestClient`? `TestClient` викликає застосунок прямо в процесі — це зручно для тестів (вони є в кожному кроці). А тут треба побачити **справжній** HTTP: стиснення в мережі, CORS-заголовки, консоль `uvicorn` і `runserver`.

## 0. Сервери і вхід у Django

```text
INFO  [alembic.runtime.migration] Running upgrade  -> 0001, create notes table
INFO  [alembic.runtime.migration] Running upgrade 0001 -> 0002, add note content
FastAPI: {'status': 'ok'}    Django: увійшли як olena, нотатка 1 — Купити молоко
```

- FastAPI: міграції Alembic на окремій базі. Друга міграція додає дві нотатки.
- Django: `manage.py migrate`, потім `manage.py shell -c "..."` створює користувача `olena` і такі самі дві нотатки через `services.create_note`. Окрему базу задає змінна `SQLITE_PATH` у `settings.py`.

**Чому Django треба «увійти», а FastAPI — ні?** У Django-проєкті API приватний (`IsAuthenticated` з уроку 36), а FastAPI-нотатки уроку 40 ще без входу (вхід — урок 41). Скрипт входить як браузер:

```python
djs = requests.Session()                                     # зберігає cookie між запитами — як браузер
djs.get(f"{DJ}/accounts/login/")                             # → cookie csrftoken
djs.post(f"{DJ}/accounts/login/", data={"username": "olena", "password": "pass-12345",
                                        "csrfmiddlewaretoken": djs.cookies["csrftoken"]})   # → cookie sessionid
djs.headers["X-CSRFToken"] = djs.cookies["csrftoken"]        # для POST через API
```

Тут видно вбудовані middleware Django в роботі: `CsrfViewMiddleware` ставить cookie `csrftoken` і перевіряє його у формі, `SessionMiddleware` і `AuthenticationMiddleware` перетворюють cookie `sessionid` на `request.user`. Тому далі в рядку `──►` Django видно `(olena)`.

## 1. Той самий запит — два фреймворки

```python
heads(requests.get(f"{FASTAPI}/notes/1"), "X-Request-ID", "X-Process-Time")
heads(djs.get(f"{DJ}/api/notes/1/"), "X-Request-ID", "X-Process-Time")
```

```text
GET /notes/1 → 200
    X-Request-ID: b7cbd664
    X-Process-Time: 8.2ms
  FastAPI │ ──► GET /notes/1
  FastAPI │   middleware add_request_id: ДО — номер запиту b7cbd664
  FastAPI │   middleware add_process_time: ДО — запускаємо секундомір
  FastAPI │     залежність get_session: відкрили сесію
  FastAPI │     залежність get_note_or_404(note_id=1)
  FastAPI │     SQL  SELECT notes.id, notes.title, notes.done, notes.content FROM notes WHERE notes.id = ?   параметри: (1,)
  FastAPI │     ендпоінт get_note(note=Note(id=1, title='Купити молоко', done=False, content=''))
  FastAPI │   middleware add_process_time: ПІСЛЯ — 8.2 мс, дописали X-Process-Time
  FastAPI │   middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
  FastAPI │ ◄── 200 GET /notes/1 · 8.9 мс
  FastAPI │     залежність get_session: закриваємо сесію

GET /api/notes/1/ → 200
    X-Request-ID: ffe10360
    X-Process-Time: 5.8ms
  Django  │ ──► GET /api/notes/1/  (olena)
  Django  │   request_id: ДО — номер запиту ffe10360
  Django  │   process_time: ДО — запускаємо секундомір
  Django  │   process_view: далі буде view NoteViewSet.retrieve {'pk': '1'}
  Django  │   process_time: ПІСЛЯ — 5.8 мс, дописали X-Process-Time
  Django  │   request_id: ПІСЛЯ — дописали X-Request-ID
  Django  │ ◄── 200 GET /api/notes/1/ · 6.1 мс
```

**Однаково:**

- обидва дописали `X-Request-ID` і `X-Process-Time` — клієнт бачить ті самі заголовки;
- порядок «цибулі» той самий: `──►` → `request_id ДО` → `process_time ДО` → … → `process_time ПІСЛЯ` → `request_id ПІСЛЯ` → `◄──`;
- час у `◄──` трохи більший за `X-Process-Time`: лог зовнішній і міряє ще й шари між ними.

**Різне:**

| | FastAPI | Django |
|---|---|---|
| хто найзовнішній | підключений **останнім** (`app.middleware("http")`, `add_middleware`) | **перший** у списку `MIDDLEWARE` |
| вигляд | функція `async def mw(request, call_next)` | клас з `__init__(get_response)` і `__call__(request)` або функція-фабрика (`request_id_middleware`) |
| чи знає middleware, яка view буде | ні: маршрут шукають усередині `call_next` | так: `process_view` → `далі буде view NoteViewSet.retrieve {'pk': '1'}` |
| сесія бази, SQL | рядки `залежність get_session`, `SQL …` — це залежності, не middleware | ORM усередині view; рядків SQL наш лог не друкує |
| хто користувач | ще ніхто (урок 41) | `(olena)` — від `AuthenticationMiddleware`, який стоїть вище за наші |

Зверни увагу: у FastAPI `залежність get_session: закриваємо сесію` друкується **після** `◄──`. Залежність з `yield` закривається, коли відповідь уже пішла клієнту.

## 2. Свій номер запиту і 404

```python
heads(requests.get(f"{FASTAPI}/notes/2", headers={"X-Request-ID": "taras-42"}), "X-Request-ID")
heads(djs.get(f"{DJ}/api/notes/2/", headers={"X-Request-ID": "taras-42"}), "X-Request-ID")
```

```text
GET /notes/2 → 200
    X-Request-ID: taras-42
GET /api/notes/2/ → 200
    X-Request-ID: taras-42
  FastAPI │   middleware add_request_id: ДО — номер запиту taras-42
  Django  │   request_id: ДО — номер запиту taras-42
```

(показано лише рядки з номером). Клієнт надіслав свій номер — обидва middleware його **не замінили**: `request.headers.get("X-Request-ID") or uuid4()…`. Так мобільний застосунок Тараса може знайти свій запит у логах сервера, а один номер — пройти через кілька сервісів.

Адреси немає:

```text
GET /no-such-page → 404
    X-Request-ID: b2790d6c
    X-Process-Time: 0.2ms
    Content-Type: application/json
    тіло: {"detail":"Not Found"}
  FastAPI │ ──► GET /no-such-page
  FastAPI │   middleware add_request_id: ДО — номер запиту b2790d6c
  FastAPI │   middleware add_process_time: ДО — запускаємо секундомір
  FastAPI │   middleware add_process_time: ПІСЛЯ — 0.2 мс, дописали X-Process-Time
  FastAPI │   middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
  FastAPI │ ◄── 404 GET /no-such-page · 0.5 мс   ← FastAPI відповів сам, наш код не викликався

GET /no-such-page → 404
    X-Request-ID: 096300b3
    X-Process-Time: 2.9ms
    Content-Type: text/html; charset=utf-8
    тіло: 42066 символів HTML
  Django  │ ──► GET /no-such-page  (olena)
  Django  │   request_id: ДО — номер запиту 096300b3
  Django  │   process_time: ДО — запускаємо секундомір
  Django  │   process_time: ПІСЛЯ — 2.9 мс, дописали X-Process-Time
  Django  │   request_id: ПІСЛЯ — дописали X-Request-ID
  Django  │ ◄── 404 GET /no-such-page · 3.1 мс
```

- Middleware обгортає **увесь** застосунок, разом із пошуком маршруту. Маршруту немає, ендпоінт не викликався — а «ДО» і «ПІСЛЯ» є, і заголовки в `404` є.
- У Django немає рядка `process_view`: view не знайдено, тож і показувати нічого.
- Тіло різне: FastAPI — JSON `{"detail":"Not Found"}`, Django з `DEBUG = True` — HTML-сторінка для людини (список усіх URL проєкту — тому 42 тисячі символів). Для API це важливо: мобільний клієнт чекає JSON.

## 3. CORS

Браузер перед `PATCH` з чужого сайту сам надсилає «попередній» запит `OPTIONS` (preflight): «чи можна сайту `http://localhost:5173` надіслати `PATCH`?». `requests` — не браузер і цього не робить, тож скрипт надсилає `OPTIONS` **руками**, щоб побачити, що сервер відповів би браузеру:

```python
for origin in ("http://localhost:5173", "https://evil.example"):
    r = requests.options(f"{FASTAPI}/notes/1",
                         headers={"Origin": origin, "Access-Control-Request-Method": "PATCH"})
```

```text
OPTIONS /notes/1 → 200
    Access-Control-Allow-Origin: http://localhost:5173
    Access-Control-Allow-Methods: GET, POST, PATCH, DELETE
    тіло: OK
OPTIONS /notes/1 → 400
    Access-Control-Allow-Origin: —
    Access-Control-Allow-Methods: GET, POST, PATCH, DELETE
    тіло: Disallowed CORS origin
  FastAPI │ ──► OPTIONS /notes/1
  FastAPI │ ◄── 200 OPTIONS /notes/1 · 0.3 мс   ← FastAPI відповів сам, наш код не викликався
  FastAPI │ ──► OPTIONS /notes/1
  FastAPI │ ◄── 400 OPTIONS /notes/1 · 0.1 мс   ← FastAPI відповів сам, наш код не викликався
```

- Дозволений сайт → `200` і `Access-Control-Allow-Origin: http://localhost:5173` — браузер надішле справжній `PATCH`.
- Чужий сайт → `400 Disallowed CORS origin` — браузер **не** надішле `PATCH`, а в консолі JavaScript буде помилка CORS.
- Між `──►` і `◄──` немає жодного рядка: `CORSMiddleware` відповів сам — це «коротке замикання». Наші `add_request_id` і `add_process_time` стоять **всередині** нього і запиту не побачили.

CORS захищає **користувача браузера**, а не сервер: `requests`, `curl`, Postman надсилають що завгодно. Захист сервера — вхід, перевірка даних, rate limit (розділ 6).

У Django CORS — окремий пакет [`django-cors-headers`](https://pypi.org/project/django-cors-headers/) з `CorsMiddleware` у `MIDDLEWARE`; у `crispy_notes_project` його немає: сторінки і API живуть на одному сайті.

## 4. GZip

`GZipMiddleware(minimum_size=500)` стискає відповідь, якщо вона від 500 байтів і клієнт написав `Accept-Encoding: gzip`. `requests` пише це **сам** і сам розпаковує — тому `r.json()` працює як завжди. Щоб побачити байти «як у мережі», скрипт читає `packed.raw.read(decode_content=False)`:

```text
створили: 201 4
без стиснення:   — 1487 байтів
зі стисненням:   gzip 222 байтів мережею
запит requests:  Accept-Encoding: gzip, deflate
GET /health → 200
    Content-Encoding: —
    Content-Length: 15
```

Список з довгою нотаткою стиснувся в ~7 разів, а `/health` (`{"status":"ok"}`, 15 байтів) — ні: менше 500 байтів.

**Пастка з порядком.** У [`step_04_rate_limit/notes_app/main.py`](../step_04_rate_limit/notes_app/main.py) GZip підключено **першим** — найближче до ендпоінта. Middleware з `@app.middleware("http")` передають тіло далі потоком, без `Content-Length`; якби GZip стояв **зовні** від них, він не знав би розміру і стискав би навіть `/health`. Це перевіряє тест `test_gzip_only_big_responses`.

Django: `django.middleware.gzip.GZipMiddleware` у `MIDDLEWARE` — вбудований, але в новому проєкті вимкнений.

## 5. Кеш

**FastAPI** (кроки 3–4): `GET /notes` спершу дивиться в Redis.

```python
for _ in range(3):
    heads(requests.get(f"{FASTAPI}/notes", params={"search": "мол"}), "X-Process-Time")
```

```text
  FastAPI │     Redis  GET notes:list:v1:done=None&limit=10&search=%D0%BC%D0%BE%D0%BB&skip=0 → немає (MISS)
  FastAPI │     SQL  SELECT notes.id, notes.title, notes.done, notes.content FROM notes WHERE (notes.title LIKE '%' || ? || '%') ORDER BY notes.id LIMIT ? OFFSET ?   параме …
  FastAPI │     Redis  SET notes:list:v1:done=None&limit=10&search=%D0%BC%D0%BE%D0%BB&skip=0 EX 60
  ...
  FastAPI │     Redis  GET notes:list:v1:done=None&limit=10&search=%D0%BC%D0%BE%D0%BB&skip=0 → є (HIT)
  ...
  FastAPI │     Redis  GET notes:list:v1:done=None&limit=10&search=%D0%BC%D0%BE%D0%BB&skip=0 → є (HIT)
```

`SQL` — лише один раз, для першого запиту (`MISS`). Другий і третій — `HIT`, без бази.

Потім `PATCH /notes/1` з `{"done": true}`:

```text
  FastAPI │     Redis  INCR notes:version → 2   (старі списки більше не читаються)
  ...
  FastAPI │     Redis  GET notes:list:v2:done=None&limit=10&search=%D0%BC%D0%BE%D0%BB&skip=0 → немає (MISS)
[{'id': 1, 'title': 'Купити молоко', 'done': True, 'content': ''}]
```

Номер версії — частина ключа (`v1` → `v2`). Наступний `GET` шукає **новий** ключ → `MISS` → `SQL` → свіжий список з `done: True`. Старі ключі ніхто не видаляє — вони самі зникнуть через 60 секунд.

**Django** (`crispy_notes_project`): кеш читає selector `get_user_notes_cached`, а скидає service, що змінює нотатку.

```python
for _ in range(2):
    heads(djs.get(f"{DJ}/api/notes/"), "X-Process-Time")
heads(djs.post(f"{DJ}/api/notes/1/pin/"), "X-Request-ID")
print([(n["title"], n["is_pinned"]) for n in djs.get(f"{DJ}/api/notes/").json()])
```

```text
GET /api/notes/ → 200
    X-Process-Time: 4.5ms
GET /api/notes/ → 200
    X-Process-Time: 0.6ms
POST /api/notes/1/pin/ → 200
    X-Request-ID: b94a9db7
[('Купити молоко', True), ('Вивчити FastAPI', False)]
  Django  │     кеш MISS notes:list:user:1 — читаємо з бази і кладемо в кеш на 60 с
  Django  │     кеш HIT  notes:list:user:1 — база не потрібна
  Django  │     кеш DELETE notes:list:user:1 — список змінився
  Django  │     кеш MISS notes:list:user:1 — читаємо з бази і кладемо в кеш на 60 с
```

(показано лише рядки кешу; повністю — у [`run_output.txt`](run_output.txt)). `HIT` у кілька разів швидший. `pin` пройшов через `services.toggle_pin_note` → `forget_notes_list` → `cache.delete`. Тому наступний список знову з бази, і закріплена нотатка вже перша.

| | FastAPI (кроки 3–4) | Django (`crispy_notes_project`) |
|---|---|---|
| сам кеш | `redis-py` руками: `get`, `set(ex=60)`, `incr` | вбудований `cache`, бекенд у `settings.CACHES` (Redis з `REDIS_URL` або пам'ять процесу) |
| де кешуємо | `CachedNoteStorage` — обгортка сховища | selector `get_user_notes_cached` |
| ключ | `notes:list:v<версія>:<параметри>` — один на всіх | `notes:list:user:<id>` — свій у кожного користувача |
| скидання | `INCR notes:version` після будь-якого запису | `cache.delete(ключ)` у кожному service, що змінює нотатки |
| що кешуємо | будь-які `?search=` | лише список без фільтрів |

## 6. Rate limit і Retry-After

FastAPI запущено з `RATE_LIMIT=5`: не більше 5 **змін** (`POST`, `PATCH`, `DELETE`) за хвилину з однієї адреси. Дві зміни вже були в розділах 4–5 — вони теж у лічильнику.

```text
201   залишилось: 2
201   залишилось: 1
201   залишилось: 0
429   залишилось: 0

POST /notes → 429
    Retry-After: 58
    X-RateLimit-Limit: 5
    X-RateLimit-Remaining: 0
    X-Request-ID: 126579cd
    тіло: {'detail': 'Забагато змін: не більше 5 за 60 с. Спробуй через 58 с.'}
GET /notes → 200
    X-RateLimit-Remaining: —
  FastAPI │ ──► POST /notes   тіло: {"title": "Ще одна"}
  FastAPI │   middleware add_request_id: ДО — номер запиту 126579cd
  FastAPI │   middleware add_process_time: ДО — запускаємо секундомір
  FastAPI │     Redis  INCR rate:write:127.0.0.1 → 6   TTL 58 с   (ліміт 5)
  FastAPI │     залежність limit_writes: ліміт для 127.0.0.1 вичерпано → 429
  FastAPI │   middleware add_process_time: ПІСЛЯ — 1.0 мс, дописали X-Process-Time
  FastAPI │   middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
  FastAPI │ ◄── 429 POST /notes · 1.4 мс
```

- `429 Too Many Requests` і `Retry-After` — скільки секунд чекати.
- `X-Request-ID` є і в `429`: ліміт — **залежність** `limit_writes`, і middleware обгортають її відповідь так само, як відповідь ендпоінта.
- Ендпоінт `create_note` не викликався, `SQL` немає.
- `GET /notes` → `200`, `X-RateLimit-Remaining` немає: ліміт лише на зміни.

**Як клієнту поводитись з `429`** — функція `post_with_retry` у скрипті: на `429` зачекати `Retry-After` секунд і повторити; інші `4xx` / `5xx` — `raise_for_status()`. Щоб справді дочекатись, скрипт перезапускає FastAPI з `RATE_LIMIT=2`, `RATE_WINDOW=5`:

```text
  спроба 1: 201
  спроба 1: 201
  спроба 1: 429, чекаю 5 с
  спроба 2: 201
три нотатки за 5.1 с
raise_for_status: 422 Client Error: Unprocessable Entity for url: http://127.0.0.1:8431/notes
```

Третя нотатка дочекалась нового вікна і пройшла. Порожній `title` — помилка клієнта (`422`): повторювати її немає сенсу, тому `raise_for_status()` кидає виняток.

**Django:** у самому Django rate limit немає. У DRF — throttling на рівні view: `throttle_classes = [UserRateThrottle]` і `DEFAULT_THROTTLE_RATES`. Тобто теж «на ендпоінтах», як залежність у FastAPI, а не в `MIDDLEWARE`.

## Самоперевірка

1. Чому `X-Request-ID` є навіть у відповіді `404` на адресу, якої немає?
2. У FastAPI ти підключив `A`, потім `B`. У Django написав `MIDDLEWARE = [A, B]`. Хто найзовнішній у кожному?
3. Чому `requests` отримав відповідь для сайту `https://evil.example`, хоча CORS його не дозволяє?
4. Чому після `PATCH` наступний `GET /notes` знову пішов у базу, хоча 60 секунд ще не минуло? А в Django — після `pin`?
5. Що клієнт має зробити з `429`, а що — з `422`?
6. Чому в консолі Django видно `(olena)`, а в FastAPI — ні?

<details>
<summary>Відповіді</summary>

1. Middleware обгортає весь застосунок, разом із пошуком маршруту. `404` зробив фреймворк, але відповідь пройшла назад крізь middleware.
2. FastAPI: `B` (останній підключений). Django: `A` (перший у списку).
3. CORS перевіряє **браузер**. `requests` нічого не перевіряє; сервер лише сказав би браузеру «не можна».
4. FastAPI: `PATCH` зробив `INCR notes:version`, а номер версії — частина ключа, тож старий ключ більше ніхто не читає. Django: `toggle_pin_note` викликав `forget_notes_list` → `cache.delete`.
5. `429` — зачекати `Retry-After` і повторити. `422` — виправити запит; повтор того самого не допоможе.
6. У Django вхід — це сесія, і `AuthenticationMiddleware` (вище за наш лог у `MIDDLEWARE`) уже поклав `request.user`. У FastAPI-нотатках уроку 40 входу ще немає (урок 41).
</details>

## Що спробувати

1. Зміни в `same_request()` номер нотатки на `999`. Що надрукують обидва сервери і які заголовки будуть у `404`?
2. Прибери рядок `djs.headers["X-CSRFToken"] = ...` у `start_servers()`. Що поверне `POST /api/notes/1/pin/` у розділі 5 і хто з middleware це вирішив? (Підказка: DRF з входом через сесію перевіряє CSRF.)
3. У `start_servers()` додай `READ_ONLY="1"` у змінні Django-сервера (поруч із `SQLITE_PATH`). Що станеться з `pin` у розділі 5? Які рядки зникнуть з консолі?
4. У `rate_limit()` додай перед циклом `time.sleep(61)`. Скільки `201` буде тепер до `429` і чому?
