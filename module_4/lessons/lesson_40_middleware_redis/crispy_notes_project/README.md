# crispy_notes_project — урок 40. Middleware і кеш у Django

Той самий менеджер нотаток з [уроку 36](../../lesson_36_drf_fastapi/crispy_notes_project/README.md): HTML-сторінки, crispy-форми, REST API `/api/notes/`.
Тепер ще й **власні middleware** — шари навколо кожного запиту — і **кеш** списку нотаток.
Те саме у FastAPI — кроки [`step_01_middleware`](../notes_middleware/step_01_middleware/README.md) … [`step_04_rate_limit`](../notes_middleware/step_04_rate_limit/README.md) поруч; порівняння — у [карті `notes_middleware`](../notes_middleware/README.md#django--fastapi-middleware).

- [Що змінилось порівняно з уроком 36](#що-змінилось-порівняно-з-уроком-36)
- [Карта коду](#карта-коду)
- [Книга і документація](#книга-і-документація)
- [Як це працює: від функції до `MIDDLEWARE`](#як-це-працює-від-функції-до-middleware)
- [Запуск крок за кроком](#запуск-крок-за-кроком)
- [Що побачиш у консолі](#що-побачиш-у-консолі)
- [Що спробувати](#що-спробувати)
- [Ендпоінти API](#ендпоінти-api) (з уроку 36) і далі — туторіал шаблонів і crispy-форм з уроку 35

## Що змінилось порівняно з уроком 36

| Файл | Що змінилось | Навіщо |
|---|---|---|
| `hello_app/middleware.py` (новий) | `RequestLogMiddleware` (клас: `──►`/`◄──`, хуки `process_view` і `process_exception`), `request_id_middleware` (функція-фабрика: `X-Request-ID`), `ReadOnlyMiddleware` (`503` на зміни; без `READ_ONLY=1` — `MiddlewareNotUsed`), `ProcessTimeMiddleware` (`X-Process-Time`) | те, що треба **кожному** запиту, — в одному місці, а не в кожній view |
| `hello_project/settings.py` | 4 рядки в кінці `MIDDLEWARE`; `READ_ONLY`; `CACHES` (Redis з `REDIS_URL`, інакше пам'ять процесу); `LOGGING` для рядків middleware і кешу; `SQLITE_PATH` — інший файл бази (для ноутбука) | порядок у `MIDDLEWARE` — це порядок шарів; логи — через `logging`, а не `print` |
| `hello_app/selectors.py` | `notes_list_key(user_id)`, `get_user_notes_cached(user, build)` — `cache.get` / `cache.set` на 60 с | список нотаток читається часто, а змінюється рідко |
| `hello_app/services.py` | `forget_notes_list(user_id)` у кожному service, що змінює нотатки або записники | «хто змінює дані, той видаляє кеш» — інакше API віддає старий список |
| `hello_app/api.py` | `list` без `?search=` і `?notebook=` бере список з кешу | фільтрованих варіантів безліч — їх не кешуємо |
| `middleware_from_scratch.py` (новий) | middleware без Django: функція-обгортка, клас з `__call__`, охоронець, ланцюжок зі списку | побачити, що `MIDDLEWARE` — це просто вкладені виклики |
| `hello_app/tests_middleware.py` (новий) | 9 тестів: заголовки на 200 і 404, свій `X-Request-ID`, порядок «цибулі», виняток у view, `READ_ONLY`, кеш HIT / скидання / окремий список для кожного | middleware і кеш не видно на сторінці — їх доводимо тестами |
| `hello_app/tests_api.py` | `cache.clear()` у `setUp` | кеш, на відміну від тестової бази, між тестами не відкочується |
| `requirements.txt` | + `redis` | клієнт для `RedisCache`; без `REDIS_URL` не потрібен, але встановлюється одразу |

**Що не змінилось:** моделі, міграції, шаблони, форми, HTML-views, серіалізатори, URL. Усі 18 тестів уроків 35–36 проходять.

## Карта коду

| Файл | Роль |
|---|---|
| `hello_app/middleware.py` | **урок 40**: 4 власні middleware |
| `middleware_from_scratch.py` | **урок 40**: та сама ідея на чистому Python, без Django |
| `hello_project/settings.py` | `MIDDLEWARE` (порядок шарів), `CACHES`, `LOGGING`, `READ_ONLY`; з уроку 36 — `REST_FRAMEWORK`, crispy |
| `hello_app/selectors.py` | читання: `get_user_notes`, `get_note_detail` …; **урок 40**: `get_user_notes_cached` |
| `hello_app/services.py` | зміни: `create_note`, `update_note` …; **урок 40**: `forget_notes_list` |
| `hello_app/api.py` | REST API: серіалізатори, `NoteViewSet` (урок 36) |
| `hello_app/views.py`, `urls.py`, `forms.py`, `templates/` | HTML-частина (урок 35) |
| `hello_app/tests.py` / `tests_api.py` / `tests_middleware.py` | тести сторінок / API / middleware і кешу |

## Книга і документація

| Тема | Де читати |
|---|---|
| Шлях запиту крізь middleware: вхід зверху вниз, вихід знизу вгору | Django-книга, [Життєвий цикл запиту](https://nikoriakviktor.github.io/notes_chat_app/02_django_core/request_lifecycle/) |
| Як написати власний middleware | Django-книга, [Архітектура Django](https://nikoriakviktor.github.io/notes_chat_app/02_django_core/django_architecture_full/), розділ «6. Middleware — цибулина запиту» |
| Чому порядок вбудованих middleware саме такий | Django-книга, [Безпека Django](https://nikoriakviktor.github.io/notes_chat_app/07_auth_and_security/django_security_architecture_full/), розділ «2. Порядок Middleware» |
| Кеш у selector, скидання в service, `CACHES`, типові помилки | Django-книга, [Кешування в Django](https://nikoriakviktor.github.io/notes_chat_app/06_application_architecture/django_cache_full/) |
| Офіційна документація | [Middleware](https://docs.djangoproject.com/en/5.2/topics/http/middleware/) (власні middleware, хуки, `MiddlewareNotUsed`) · [порядок вбудованих](https://docs.djangoproject.com/en/5.2/ref/middleware/#middleware-ordering) · [кеш](https://docs.djangoproject.com/en/5.2/topics/cache/) · [logging](https://docs.djangoproject.com/en/5.2/topics/logging/) |
| Схема: Django і FastAPI поруч, крок за кроком | [`Як працює middleware у Django і FastAPI.html`](../Як%20працює%20middleware%20у%20Django%20і%20FastAPI.html) |

## Як це працює: від функції до `MIDDLEWARE`

**Проблема.** Кожному запиту потрібне те саме: записати в лог, заміряти час, перевірити, чи пускати. Якщо дописати це в кожну view, у проєкті з 30 view буде 30 копій, і в одній ти забудеш. Це **наскрізна логіка** (cross-cutting concerns): вона не належить жодній view, але потрібна всім.

**Ідея.** Не чіпати view, а **обгорнути** її: код «ДО», виклик view, код «ПІСЛЯ». [`middleware_from_scratch.py`](middleware_from_scratch.py) показує це на чистому Python, без Django:

```bash
python middleware_from_scratch.py
```

### 1. Обгортка — функція, що повертає функцію

```python
def view(request):
    print("      view: виконується бізнес-логіка")
    return f"відповідь на {request}"


def logging_middleware(get_response):
    def wrapper(request):
        print("  logging: ДО")
        response = get_response(request)       # ← далі по ланцюжку
        print("  logging: ПІСЛЯ")
        return response
    return wrapper


app = logging_middleware(view)                  # збираємо ланцюжок один раз
app("GET /notes")                               # викликаємо на кожен запит
```

```text
── 1. Один middleware навколо view
  logging: ДО
      view: виконується бізнес-логіка
  logging: ПІСЛЯ
результат: відповідь на GET /notes
```

Тут працюють три речі, які ти вже знаєш: функція — об'єкт (її передають аргументом `get_response`), функція вищого порядку (`logging_middleware` приймає і повертає функцію), **замикання** (`wrapper` пам'ятає `get_response` і після того, як `logging_middleware` завершилась). Це рівно декоратор, тільки без `@`.

### 2. Кілька обгорток — цибуля

```python
app = logging_middleware(auth_middleware(view))
```

```text
── 2. Два middleware: цибуля
  logging: ДО
    auth: ДО
      view: виконується бізнес-логіка
    auth: ПІСЛЯ
  logging: ПІСЛЯ
```

Запит іде ззовні всередину, відповідь — зсередини назовні.

### 3. Те саме класом — як у Django

```python
class TimingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response       # «наступний крок» передають ззовні

    def __call__(self, request):
        start = time.perf_counter()
        response = self.get_response(request)
        print(f"   timing: {(time.perf_counter() - start) * 1000:.3f} мс")
        return response
```

| Що | Коли виконується | Відповідник у функції |
|---|---|---|
| `__init__(self, get_response)` | **один раз**, коли збирають ланцюжок (у Django — при старті сервера) | виклик `logging_middleware(view)` |
| `self.get_response` | — | `get_response` у замиканні |
| `__call__(self, request)` | на **кожен** запит: `app(request)` | `wrapper(request)` |

`__call__` робить об'єкт «викликаним», як функцію, тому клас і функцію можна змішувати в одному ланцюжку:

```text
── 3. Клас з __call__ у тому самому ланцюжку
  logging: ДО
    auth: ДО
      view: виконується бізнес-логіка
    auth: ПІСЛЯ
   timing: 0.001 мс
  logging: ПІСЛЯ
```

У [`hello_app/middleware.py`](hello_app/middleware.py) є обидві форми з документації Django: класи (`RequestLogMiddleware`, `ProcessTimeMiddleware`) і функція-фабрика (`request_id_middleware`).

### 4. Охоронець може не пустити далі

```python
def maintenance_middleware(get_response):
    def wrapper(request):
        if request.startswith("POST"):
            print("    maintenance: зміни заборонені → 503, далі не передаємо")
            return "503 Service Unavailable"
        return get_response(request)
    return wrapper
```

```text
  logging: ДО
    maintenance: зміни заборонені → 503, далі не передаємо
  logging: ПІСЛЯ
результат: 503 Service Unavailable
```

`get_response` не викликано: `auth` і view запиту не побачили, а зовнішній `logging` побачив і запит, і відповідь. Це «коротке замикання» (short-circuit). Так працює `ReadOnlyMiddleware` у цьому проєкті, а з вбудованих — `CsrfViewMiddleware` (`403` на форму без токена).

### 5. Ланцюжок зі списку — що Django робить з `MIDDLEWARE`

```python
MIDDLEWARE = [logging_middleware, TimingMiddleware, auth_middleware]
handler = view
for middleware in reversed(MIDDLEWARE):     # з кінця: останній обгортає view першим
    handler = middleware(handler)
```

Виходить `logging_middleware(TimingMiddleware(auth_middleware(view)))` — тому **перший у списку — найзовнішній**. Django робить те саме при старті (`django/core/handlers/base.py`, `load_middleware`), лише бере рядки з `settings.MIDDLEWARE`, імпортує класи і обгортає кожен шар ще й `convert_exception_to_response` (тому виняток з view стає `500` одразу біля view — [розділ 6 консолі](#6-view-впала--після-все-одно-виконується)).

### Вбудовані middleware: звідки `request.user` і `request.session`

Коли у view пишеш `request.user` або `request.session`, ці атрибути поклали middleware, а не Django «сам»:

| Middleware | Що робить |
|---|---|
| `SecurityMiddleware` | заголовки безпеки (`X-Content-Type-Options: nosniff`, HTTPS-редирект за налаштуваннями) |
| `SessionMiddleware` | дістає сесію з cookie `sessionid` → `request.session` |
| `CommonMiddleware` | загальна обробка URL (напр. `APPEND_SLASH`) |
| `CsrfViewMiddleware` | перевіряє CSRF-токен у POST-формах; без нього — `403` |
| `AuthenticationMiddleware` | за сесією знаходить користувача → `request.user` |
| `MessageMiddleware` | одноразові повідомлення (`messages.success(...)`) |
| `XFrameOptionsMiddleware` | `X-Frame-Options: DENY` — сторінку не вбудувати в чужий `<iframe>` (clickjacking) |

Тому порядок важливий: `AuthenticationMiddleware` бере користувача із сесії — отже стоїть **після** `SessionMiddleware`. А наш `RequestLogMiddleware` друкує `request.user` — отже стоїть **після** обох (спробуй інакше — [«Що спробувати», п. 1](#що-спробувати)).

### Які ідеї тут працюють

| Ідея | Де видно |
|---|---|
| декоратор (обгортка) | кожен middleware додає поведінку, не змінюючи view |
| ланцюжок обробників (Chain of Responsibility) | кожен шар або передає запит далі (`get_response`), або відповідає сам (охоронець) |
| конвеєр (pipeline) | запит проходить шари по черзі, відповідь — у зворотному порядку |
| передача залежності ззовні | `get_response` не створюють усередині — його дає той, хто збирає ланцюжок |
| одна відповідальність | лог, номер запиту, час, охоронець — окремі класи |
| відкритість до розширення | новий шар — новий рядок у `MIDDLEWARE`, жодна view не змінюється |

Та сама ідея є всюди, де є HTTP: FastAPI / Starlette (ASGI-middleware — [крок 1, розділ 7](../notes_middleware/step_01_middleware/README.md#7-під-капотом-що-таке-call_next-і-хто-його-передає)), Express.js, ASP.NET Core, Laravel; у Spring — фільтри та інтерсептори.

## Запуск крок за кроком

Усі команди — з кореня репозиторію курсу. Кожен блок — одна команда.

**1. Перейди в папку проєкту.**

Windows (PowerShell):

```powershell
cd module_4\lessons\lesson_40_middleware_redis\crispy_notes_project
```

Linux / macOS:

```bash
cd module_4/lessons/lesson_40_middleware_redis/crispy_notes_project
```

**2. Створи віртуальне середовище** (один раз):

```bash
python -m venv .venv
```

**3. Увімкни його** (у кожному новому терміналі).

Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

**4. Встанови залежності:**

```bash
python -m pip install -r requirements.txt
```

**5. Створи таблиці в базі** (`db.sqlite3` з'явиться поруч; це окрема база, не та, що в уроці 36):

```bash
python manage.py migrate
```

**6. Створи користувача** (логін і пароль запам'ятай — вони знадобляться для входу):

```bash
python manage.py createsuperuser
```

**7. Запусти сервер** і **дивись у цей термінал** — сюди middleware друкують свої рядки (зупинка — `Ctrl + C`):

```bash
python manage.py runserver
```

**8. Увійди** на http://127.0.0.1:8000/accounts/login/, створи 2–3 нотатки на http://127.0.0.1:8000/notes/new/ і відкрий http://127.0.0.1:8000/api/notes/ — двічі підряд. Порівняй рядки в консолі.

**9. Запусти тести** (у другому терміналі з увімкненим `.venv` або після `Ctrl + C`):

```bash
python manage.py test
```

**10. Режим «лише читання».** Зупини сервер (`Ctrl + C`) і запусти з `READ_ONLY=1`.

Windows (PowerShell):

```powershell
$env:READ_ONLY = "1"; python manage.py runserver
```

Linux / macOS:

```bash
READ_ONLY=1 python manage.py runserver
```

У PowerShell змінна лишається до кінця сесії терміналу — вимкни її перед звичайним запуском:

```powershell
Remove-Item Env:READ_ONLY
```

**11. (Необов'язково) Кеш у Redis.** Підніми Redis у Docker:

```bash
docker run -d --name notes-redis -p 6379:6379 redis:7
```

і запусти сервер з `REDIS_URL`.

Windows (PowerShell):

```powershell
$env:REDIS_URL = "redis://localhost:6379/0"; python manage.py runserver
```

Linux / macOS:

```bash
REDIS_URL=redis://localhost:6379/0 python manage.py runserver
```

Без `REDIS_URL` кеш живе в пам'яті процесу `runserver` (`LocMemCache`) — для навчання досить. Redis потрібен, коли процесів сервера кілька: у кожного своя пам'ять, а Redis — спільний.

## Що побачиш у консолі

Нижче — справжній вивід `runserver` (Django 5.2): вхід як `olena`, потім запити з браузера і `requests`. Рядок `[22/Dec/2026 …] "GET …"` друкує сам `runserver`; решту — наші middleware і кеш.

### 1. Порядок шарів: «цибуля»

```python
# settings.py — кінець MIDDLEWARE
    "hello_app.middleware.RequestLogMiddleware",    # 1-й з наших → найзовнішній
    "hello_app.middleware.request_id_middleware",
    "hello_app.middleware.ReadOnlyMiddleware",      # без READ_ONLY=1 — MiddlewareNotUsed
    "hello_app.middleware.ProcessTimeMiddleware",   # останній → найближчий до view
```

```text
──► GET /api/notes/2/  (olena)
  request_id: ДО — номер запиту taras-42
  process_time: ДО — запускаємо секундомір
  process_view: далі буде view NoteViewSet.retrieve {'pk': '2'}
  process_time: ПІСЛЯ — 3.6 мс, дописали X-Process-Time
  request_id: ПІСЛЯ — дописали X-Request-ID
◄── 200 GET /api/notes/2/ · 3.8 мс
[22/Dec/2026 16:31:46] "GET /api/notes/2/ HTTP/1.1" 200 196
```

- **ДО** — згори вниз, у порядку `MIDDLEWARE`; **ПІСЛЯ** — у зворотному. Перший у списку — найзовнішній.
- `process_view` друкується **після всіх «ДО»**: лише тоді Django шукає view за `urls.py`. Тепер middleware знає, що буде `NoteViewSet.retrieve` з `pk=2`. У FastAPI такого хука немає: там маршрут шукають усередині `call_next`.
- `taras-42` — номер, який клієнт надіслав сам у заголовку `X-Request-ID`. Middleware його не замінив, а повернув у відповіді.
- `ReadOnlyMiddleware` мовчить: без `READ_ONLY=1` його `__init__` кинув `MiddlewareNotUsed`, і Django викинув цей шар з ланцюжка ще при старті.

Відповідь має обидва заголовки (`requests`, `r.headers`):

```text
200 {'Content-Type': 'application/json', 'X-Process-Time': '3.6ms', 'X-Request-ID': 'taras-42'}
```

### 2. Кеш: MISS → HIT → DELETE → MISS

```text
──► GET /api/notes/  (olena)
  request_id: ДО — номер запиту 6778746b
  process_time: ДО — запускаємо секундомір
  process_view: далі буде view NoteViewSet.list
    кеш MISS notes:list:user:1 — читаємо з бази і кладемо в кеш на 60 с
  process_time: ПІСЛЯ — 5.9 мс, дописали X-Process-Time
  request_id: ПІСЛЯ — дописали X-Request-ID
◄── 200 GET /api/notes/ · 6.2 мс
──► GET /api/notes/  (olena)
  ...
    кеш HIT  notes:list:user:1 — база не потрібна
  process_time: ПІСЛЯ — 1.4 мс, дописали X-Process-Time
  ...
──► POST /api/notes/1/pin/  (olena)
  ...
  process_view: далі буде view NoteViewSet.pin {'pk': '1'}
    кеш DELETE notes:list:user:1 — список змінився
  ...
──► GET /api/notes/  (olena)
  ...
    кеш MISS notes:list:user:1 — читаємо з бази і кладемо в кеш на 60 с
  process_time: ПІСЛЯ — 4.7 мс, дописали X-Process-Time
```

(`...` — ті самі рядки middleware, що вище.) Другий запит у кілька разів швидший — без бази. `pin` пройшов через `services.toggle_pin_note`, а той видалив ключ — тому наступний список свіжий. У ключі `user:1` — id користувача: у кожного свій список (тест `test_each_user_has_own_list`).

### 3. Middleware бачить лише вхід Django, а не DRF

```text
──► GET /api/notes/  (анонім)
  ...
    кеш HIT  notes:list:user:1 — база не потрібна
  process_time: ПІСЛЯ — 164.0 мс, дописали X-Process-Time
  ...
◄── 200 GET /api/notes/ · 164.2 мс
```

Це запит з Basic-входом (`requests.get(..., auth=("olena", ...))`). Middleware пише `анонім`, але кеш узяв список `user:1`, тобто Олени. Чому? `AuthenticationMiddleware` знає лише сесію. Basic-заголовок перевіряє DRF — **усередині** view, коли всі «ДО» вже позаду. 164 мс — перевірка пароля: хешування навмисно повільне.

### 4. Адреси немає — `process_view` немає

```text
──► GET /api/nope/  (olena)
  request_id: ДО — номер запиту 0c2733c5
  process_time: ДО — запускаємо секундомір
  process_time: ПІСЛЯ — 5.2 мс, дописали X-Process-Time
  request_id: ПІСЛЯ — дописали X-Request-ID
◄── 404 GET /api/nope/ · 5.5 мс
Not Found: /api/nope/
```

View не знайдено, тож `process_view` не викликався, а «ДО» і «ПІСЛЯ» — так. Заголовки є і в `404`.

### 5. `READ_ONLY=1`: middleware відповідає сам

```text
──► POST /api/notes/  (olena)
  request_id: ДО — номер запиту 98163938
  read_only: POST заборонено — відповідаємо 503 самі, view не викликається
  request_id: ПІСЛЯ — дописали X-Request-ID
◄── 503 POST /api/notes/ · 0.3 мс
Service Unavailable: /api/notes/
```

```text
503 {'Content-Type': 'application/json', 'X-Request-ID': '98163938'} {"detail": "Сервіс у режимі лише читання. Спробуйте пізніше."}
```

`ReadOnlyMiddleware` повернув відповідь, **не** викликавши `get_response`. Глибші шари (`process_time`, view) запиту не побачили, тому `X-Process-Time` немає. Зовнішні (`request_id`, `RequestLog`) відповідь побачили. `GET` у цьому режимі проходить як завжди. Вхід і вихід (`/accounts/login/`, `/accounts/logout/`) дозволені: без них не було б сесії.

### 6. View впала — «ПІСЛЯ» все одно виконується

Тест `test_view_exception_still_passes_after_parts` підставляє view, яка ділить на нуль. Той самий маршрут `/boom/` під `runserver`:

```text
──► GET /boom/  (анонім)
  request_id: ДО — номер запиту 2f07bf3d
  process_time: ДО — запускаємо секундомір
  process_view: далі буде view boom
  process_exception: ZeroDivisionError: division by zero
Internal Server Error: /boom/
Traceback (most recent call last):
  ...
ZeroDivisionError: division by zero
  process_time: ПІСЛЯ — 14.3 мс, дописали X-Process-Time
  request_id: ПІСЛЯ — дописали X-Request-ID
◄── 500 GET /boom/ · 14.7 мс
```

```text
HTTP/1.1 500 Internal Server Error
Content-Type: text/html; charset=utf-8
X-Process-Time: 14.3ms
X-Request-ID: 2f07bf3d
```

Спершу `process_exception` (він повернув `None` — «роби як звичайно»). Потім Django сам перетворив виняток на відповідь `500` — **одразу біля view**. Тому кожен middleware отримав звичайну відповідь і виконав своє «ПІСЛЯ». У FastAPI інакше: виняток пролітає крізь `call_next`, і «ПІСЛЯ» не виконується ([крок 1, розділ 6](../notes_middleware/step_01_middleware/README.md#6-чого-ці-middleware-не-роблять)).

## Що спробувати

1. Перенеси `RequestLogMiddleware` на **перше** місце в `MIDDLEWARE`, вище `debug_toolbar`, і відкрий будь-яку сторінку. Прочитай помилку в консолі: `AttributeError: 'WSGIRequest' object has no attribute 'user'`. Хто кладе в запит `request.user` і де він тепер стоїть відносно нашого шару?
2. Поміняй місцями `request_id_middleware` і `ProcessTimeMiddleware`. Як змінився порядок рядків у консолі?
3. Прибери `forget_notes_list(...)` з `toggle_pin_note` і запусти `python manage.py test hello_app.tests_middleware`. Який тест упав і чому?
4. Зміни нотатку в адмінці (http://127.0.0.1:8000/admin/) і одразу відкрий `/api/notes/`. Чому список старий і скільки він таким буде? (Адмінка зберігає модель напряму, повз `services`.)
5. Запусти з `READ_ONLY=1` і спробуй створити нотатку на сторінці http://127.0.0.1:8000/notes/new/. Що побачиш?
6. Порівняй з FastAPI: у [кроці 1](../notes_middleware/step_01_middleware/README.md) підключено два middleware. Хто з них найзовнішній — і як це записано в Django?

## Ендпоінти API

Усі шість ендпоінтів — методи одного класу `NoteViewSet` у [`hello_app/api.py`](hello_app/api.py).
Адреси з назв методів будує `DefaultRouter` у `hello_project/urls.py`:

| Метод і шлях | Метод у `NoteViewSet` | Що робить | Коди |
|---|---|---|---|
| `GET /api/notes/` | `list` | мої нотатки; `?search=`, `?notebook=<id>` | 200, 403, 404 (чужий записник) |
| `POST /api/notes/` | `create` | створити (власник — з запиту) | 201, 400, 403 |
| `GET /api/notes/<id>/` | `retrieve` | одна своя нотатка | 200, 403, 404 |
| `PATCH /api/notes/<id>/` | `partial_update` | змінити надіслані поля | 200, 400, 403, 404 |
| `DELETE /api/notes/<id>/` | `destroy` | видалити | 204, 403, 404 |
| `POST /api/notes/<id>/pin/` | `pin` (`@action`) | закріпити / відкріпити | 200, 403, 404 |

Кожен запит проходить один шлях:

```text
запит → IsAuthenticated (увійшов? інакше 403) → метод NoteViewSet
      → selectors (читання) / services (зміни) → NoteOutputSerializer → JSON
```

### Спільні правила

- **Вхід обов'язковий.** Без сесії (браузер) чи Basic-заголовка (`curl -u`) — `403 {"detail": "..."}`.
  POST/PATCH/DELETE через сесію ще й потребують CSRF-токена — Browsable API і Swagger UI підставляють його самі.
- **Чуже = не існує.** Нотатку шукають за `id` **і** власником (`selectors.get_note_detail`).
  Чужа нотатка дає 404, а не 403 — так не можна дізнатися, які `id` зайняті (захист від IDOR).
- **`<id>` — лише число.** `/api/notes/abc/` → 404 від роутера (`lookup_value_regex`), а не 500.
- **Помилка в тілі → 400** зі списком помилок по полях: `{"title": ["Це поле обов'язкове."]}`.
  (FastAPI на ту саму помилку відповідає 422 — див. [README уроку 36](../../lesson_36_drf_fastapi/README.md).)

### Що повертає API — одна нотатка

Так виглядає кожна нотатка у відповіді (`NoteOutputSerializer`):

```json
{
  "id": 5,
  "title": "Купити каву",
  "content": "зернову",
  "priority": 2,
  "priority_label": "🟡 Середній",
  "is_pinned": false,
  "notebook": "Особисте",
  "tags": ["покупки"],
  "updated_at": "2026-12-12T10:15:00Z"
}
```

| Поле | Звідки |
|---|---|
| `priority_label` | текст пріоритету з `PRIORITY_CHOICES` (`get_priority_display`) |
| `notebook` | **назва** записника (або `null`), а не його `id` |
| `tags` | назви тегів |
| `user` | **немає** — клієнт і так знає, що нотатки його |

### Що можна надіслати — тіло POST і PATCH

`NoteInputSerializer`:

| Поле | Тип | Обов'язкове | За замовчуванням |
|---|---|---|---|
| `title` | рядок до 200 символів | так (у POST) | — |
| `content` | рядок, можна порожній | ні | `""` |
| `priority` | 1 — низький, 2 — середній, 3 — високий, 4 — терміново | ні | `1` |
| `is_pinned` | `true` / `false` | ні | `false` |
| `notebook` | `id` **свого** записника | ні | `null` |

Поля `user` немає: власника задає сервер (`request.user`). Чужий `notebook` → 400.
Теги через API поки не змінюються — лише на сторінках.

### `GET /api/notes/` — список моїх нотаток

Повертає **неархівні** нотатки поточного користувача: спершу закріплені, далі за пріоритетом
і датою зміни. Порожній список — теж 200, а не 404.

| Параметр | Приклад | Що робить |
|---|---|---|
| `search` | `?search=кава` | шукає в `title` і `content`, без різниці великих і малих літер |
| `notebook` | `?notebook=3` | лише нотатки записника 3; чужий записник або не число → 404 |

```bash
curl -u admin:пароль "http://127.0.0.1:8000/api/notes/?search=кава"
```

Відповідь: `200` і JSON-масив нотаток.

### `POST /api/notes/` — створити нотатку

```bash
curl -u admin:пароль -X POST http://127.0.0.1:8000/api/notes/ -H "Content-Type: application/json" -d '{"title": "Купити каву", "priority": 2}'
```

Відповідь: `201 Created` і створена нотатка — вже з `id`, який дала база.
Без `title` або з `"priority": 9` → `400` з помилками по полях.

Що всередині: `_input` перевіряє тіло → `services.create_note(user=request.user, ...)` → `NoteOutputSerializer`.

### `GET /api/notes/<id>/` — одна нотатка

```bash
curl -u admin:пароль http://127.0.0.1:8000/api/notes/5/
```

Відповідь: `200` і нотатка. Немає такої або вона чужа → `404 {"detail": "Нотатку не знайдено."}`.

### `PATCH /api/notes/<id>/` — змінити частину полів

Надсилай лише те, що змінюєш; решта полів лишається як була.

```bash
curl -u admin:пароль -X PATCH http://127.0.0.1:8000/api/notes/5/ -H "Content-Type: application/json" -d '{"priority": 4}'
```

Відповідь: `200` і оновлена нотатка (з новим `updated_at`).

- `PUT` (заміна всієї нотатки) свідомо не реалізовано → `405 Method Not Allowed`.
- `{"notebook": null}` прибирає нотатку із записника. Якщо `notebook` не надіслали — записник не змінюється:
  `services.update_note` відрізняє «не передали» (`_UNSET`) від «передали `None`».

### `DELETE /api/notes/<id>/` — видалити

```bash
curl -u admin:пароль -X DELETE http://127.0.0.1:8000/api/notes/5/
```

Відповідь: `204 No Content` — успіх без тіла. Повторний DELETE того самого `id` → `404`.

### `POST /api/notes/<id>/pin/` — закріпити / відкріпити

Тіло не потрібне: `is_pinned` перемикається на протилежне (`services.toggle_pin_note`).

```bash
curl -u admin:пароль -X POST http://127.0.0.1:8000/api/notes/5/pin/
```

Відповідь: `200` і нотатка з новим `is_pinned`.

Це не стандартна CRUD-операція, а власна дія `@action(detail=True, methods=["post"])`:
`detail=True` додає `<id>` в адресу, а POST — бо дія змінює дані.

### Де ще описано ці ендпоінти

- **Swagger UI** — http://127.0.0.1:8000/api/docs/: описи задає `extend_schema` над `NoteViewSet`.
- **Коментарі в коді** — docstring кожного методу в `hello_app/api.py`: кроки, коди відповідей і приклад `curl`.
- **Тести** — `hello_app/tests_api.py`: кожне правило вище перевірено тестом.

Приклади `curl` — для Linux / macOS (bash). У Windows PowerShell зручніше пробувати ці запити
у Swagger UI («Try it out») або в Browsable API на http://127.0.0.1:8000/api/notes/.

## Історія проєкту по уроках

Записи попередніх уроків про цей проєкт — як вони були на момент уроку. Урок 40 (middleware і кеш) — на початку цього README.

> **Урок 36 курсу — рефакторинг 3: + REST API.** Це `crispy_notes_project` з уроку 35 (туторіал нижче — без змін) плюс Django REST Framework:
> `hello_app/api.py` (серіалізатори й `NoteViewSet` поверх `services`/`selectors`), `/api/notes/` і `/api/schema/` у `hello_project/urls.py`,
> `REST_FRAMEWORK` у `settings.py`, тести `hello_app/tests_api.py`.
> Розбір змін: [урок 36 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_36/).
>
> ```bash
> pip install -r requirements.txt
> python manage.py migrate && python manage.py createsuperuser
> python manage.py runserver        # увійти на сайт → http://127.0.0.1:8000/api/notes/
> python manage.py test             # тести сторінок (урок 35) + API (урок 36)
> ```

---

# CrispyNotes — Django Templates + Crispy Forms

> Цей туторіал проводить тебе через **еволюцію Django-форм**:
> HTML вручну → widget attrs → FormHelper + Layout.
>
> Проєкт — **менеджер нотаток з SaaS Dashboard**: та сама модель `Note` що в `notes_project`,
> але рендеринг форм переведений на `django-crispy-forms`.
> Три рівні рендерингу форм — від `{{ form.as_p }}` до `{% crispy form %}` — показують **чому** crispy.

---

## Зміст

**Архітектурний фундамент** _(читати перед кодом)_
- [01 · TEMPLATE SOUP — проблема дублювання HTML](#01--template-soup)
- [02 · TEMPLATE INHERITANCE — 3-рівнева ієрархія](#02--template-inheritance)
- [03 · FORMS EVOLUTION — 3 рівні рендерингу](#03--forms-evolution)
- [04 · FORMHELPER + LAYOUT — архітектура crispy](#04--formhelper--layout)
- [05 · DASHBOARD ARCHITECTURE — sidebar, topbar, context](#05--dashboard-architecture)

**Покрокова реалізація**
1. [Крок 0 — Запуск проєкту](#крок-0--запуск)
2. [Крок 1 — Settings: підключення crispy](#крок-1--settings)
3. [Крок 2 — Рівень 1: base.html (HTML-оболонка)](#крок-2--basehtml)
4. [Крок 3 — Рівень 2: layouts/dashboard.html (Sidebar + Topbar)](#крок-3--layoutsdashboardhtml)
5. [Крок 4 — Рівень 3: Сторінки (note_list, note_form...)](#крок-4--сторінки)
6. [Крок 5 — Forms Tier 1: form.as_p (Raw Django)](#крок-5--tier-1-raw)
7. [Крок 6 — Forms Tier 2: Manual Bootstrap HTML](#крок-6--tier-2-manual)
8. [Крок 7 — Forms Tier 3: FormHelper + Layout (Crispy)](#крок-7--tier-3-crispy)
9. [Крок 8 — Sidebar Context Processor](#крок-8--context-processor)
10. [Крок 9 — Components (pagination, empty_state, modal)](#крок-9--components)
11. [Структура файлів проєкту](#структура-файлів)

---

## 01 · TEMPLATE SOUP

> **"Template Soup"** — коли шаблони містять повторювані блоки HTML:
> `<nav>`, `<header>`, Bootstrap CDN — скопійовані в кожному файлі.
> При зміні навігації → правиш 20 файлів.

### Проблема: дублювання на рівні шаблонів

```html
<!-- notes_form.html — 80 рядків для 5 полів -->
<div class="mb-3">
  <label for="id_title" class="form-label fw-semibold">
    Заголовок
    <span class="text-danger">*</span>
  </label>
  <input type="text"
         name="title"
         id="id_title"
         class="form-control {% if form.title.errors %}is-invalid{% endif %}"
         autofocus>
  {% if form.title.errors %}
    {% for error in form.title.errors %}
    <div class="invalid-feedback">{{ error }}</div>
    {% endfor %}
  {% endif %}
</div>

<!-- ... повторити для кожного поля ... -->
```

Це **Tier 2** — ручний Bootstrap HTML. Проблеми:

| Проблема | Приклад |
|----------|---------|
| Дублювання | 15 рядків на поле × 6 полів = 90 рядків тільки для форми |
| Зміна класу | Хочеш `form-control-lg` → правиш кожен `<input>` у кожному шаблоні |
| Синхронізація | Додав поле у `models.py` → не забудь оновити шаблон |
| Немає системи | Кожен розробник пише "трошки по-своєму" |

### Рішення: розподіл відповідальності

```
БУЛО (Tier 2):
  forms.py:    поля + widget attrs + validation
  template:    label + input + error + help_text   ← 80 рядків HTML

СТАЛО (Tier 3):
  forms.py:    поля + FormHelper + Layout           ← опис структури Python-кодом
  template:    {% crispy form %}                    ← 1 рядок
```

> **Ключова ідея:** Форма — це **Python об'єкт**. Її структура описується Python-кодом (Layout),
> а не HTML у шаблоні. Шаблон стає тонким — тільки вказує де рендерити.

---

## 02 · TEMPLATE INHERITANCE

> **"Не повторюй HTML — успадковуй."**
> Django дозволяє будувати шаблони як дерево: батько визначає структуру, дитина — контент.

### 3-рівнева ієрархія (SaaS Dashboard паттерн)

```
base.html                          ← Рівень 1: HTML-оболонка
│  Bootstrap CDN, meta, <body>
│  {% block body %}
│
└── layouts/dashboard.html        ← Рівень 2: Макет застосунку
       Sidebar + Topbar
       Django Messages
       {% block content %}
       {% block topbar_title %}
       │
       ├── hello_app/note_list.html       ← Рівень 3: Контент сторінки
       ├── hello_app/note_form.html
       ├── hello_app/notebook_list.html
       └── hello_app/tag_form.html
```

### Як це виглядає в коді

**`base.html`** — тільки HTML-скелет:
```html
<!DOCTYPE html>
<html>
<head>
  <!-- Bootstrap CDN, CSS -->
</head>
<body>
  {% block body %}{% endblock %}   ← весь застосунок тут
</body>
</html>
```

**`layouts/dashboard.html`** — макет (extends base):
```html
{% extends 'base.html' %}
{% block body %}
  <div class="d-flex vh-100">
    <nav><!-- Sidebar --></nav>
    <div class="flex-grow-1">
      <header>{% block topbar_title %}{% endblock %}</header>
      <main>{% block content %}{% endblock %}</main>
    </div>
  </div>
{% endblock %}
```

**`note_list.html`** — сторінка (extends dashboard):
```html
{% extends 'layouts/dashboard.html' %}
{% block topbar_title %}Мої нотатки{% endblock %}
{% block content %}
  <!-- тільки контент, sidebar/topbar вже є з батька -->
{% endblock %}
```

### Потік наслідування

```
Запит /notes/
     │
     ▼
views.note_list()
  └─► render('hello_app/note_list.html', context)
           │
           ▼
      Django Template Engine
           │
      note_list.html extends dashboard.html
           │
      dashboard.html extends base.html
           │
      base.html — кореневий шаблон
           │
           ▼
      Зборка: base → dashboard → note_list → HTML
           │
           ▼
      200 OK  ·  повна HTML сторінка
```

> **Переваги:**
> - Зміна навігації → тільки `dashboard.html`, всі сторінки оновились
> - Нова сторінка → тільки пишеш `{% block content %}`, решта безкоштовно
> - Немає дублювання Bootstrap CDN у кожному файлі

### Порівняння: з наслідуванням vs без

| | Без наслідування | З 3-рівневою ієрархією |
|--|-----------------|----------------------|
| Нова сторінка | Скопіювати весь HTML | 5 рядків `{% extends %}` + content |
| Зміна навігації | Правити всі файли | Тільки `dashboard.html` |
| Bootstrap CDN | Кожен файл | Тільки `base.html` |
| Sidebar | Копіювати у кожен файл | Один раз у `dashboard.html` |

---

## 03 · FORMS EVOLUTION

> Три рівні еволюції форм — від "просто працює" до "красиво і без дублювання".

### Таблиця порівняння

| Tier | Де дивитись | Метод | HTML у шаблоні | Де Bootstrap-класи |
|------|-------------|-------|----------------|--------------------|
| **1 — Raw** | `notes_project/forms.py` | `{{ form.as_p }}` | ~5 рядків | Ніде (немає стилів) |
| **2 — Manual** | [`django_bootstrap_project/`](../../lesson_35_django_forms/django_bootstrap_project/) | Ручний HTML | ~80 рядків | У шаблоні вручну |
| **3 — Crispy** | **цей проєкт** `/notes/new/` | `{% crispy form %}` | **1 рядок** | У `forms.py` через Layout |

Всі три підходи передають **ту саму** `NoteForm`. Різниця — тільки спосіб рендерингу.

---

### Tier 1: Raw Django — `{{ form.as_p }}`

```python
# views.py — нічого особливого
def note_create_raw(request):
    form = NoteForm(user=request.user)
    return render(request, 'hello_app/note_form_raw.html', {'form': form})
```

```html
<!-- note_form_raw.html -->
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}      ← Django генерує <p><label><input></p> без класів
  <button type="submit">Зберегти</button>
</form>
```

**Що генерується:**
```html
<p>
  <label for="id_title">Заголовок:</label>
  <input type="text" name="title" id="id_title" required>
</p>
```

Жодного `class="form-control"`, жодних Bootstrap-стилів.
Валідація **працює**, але виглядає погано.

> **Коли використовувати:** тільки для debug. Ніколи в production.

---

### Tier 2: Manual Bootstrap HTML

```python
# forms.py — вказуємо Bootstrap-класи через widget attrs
class NoteFormManual(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].widget.attrs.update({'class': 'form-control'})
        self.fields['content'].widget.attrs.update({'class': 'form-control', 'rows': 8})
        self.fields['priority'].widget.attrs.update({'class': 'form-select'})
        # ... повторити для кожного поля
```

```html
<!-- note_form_manual.html — ~80 рядків HTML для 5 полів -->
<form method="post">
  {% csrf_token %}

  <!-- Поле: title -->
  <div class="mb-3">
    <label for="{{ form.title.id_for_label }}" class="form-label fw-semibold">
      {{ form.title.label }}
      {% if form.title.field.required %}<span class="text-danger">*</span>{% endif %}
    </label>
    <input type="text"
           name="{{ form.title.html_name }}"
           id="{{ form.title.id_for_label }}"
           value="{{ form.title.value|default:'' }}"
           class="form-control {% if form.title.errors %}is-invalid{% endif %}"
           autofocus>
    {% if form.title.errors %}
      {% for error in form.title.errors %}<div class="invalid-feedback">{{ error }}</div>{% endfor %}
    {% endif %}
  </div>

  <!-- ... ще ~60 рядків для priority, notebook, content, tags, is_pinned ... -->
</form>
```

**Проблеми Tier 2:**
- 80 рядків HTML тільки для форми
- При додаванні поля в `models.py` → вручну дописати у шаблон
- При зміні Bootstrap-версії → правити кожен шаблон
- 10 форм у застосунку = 800 рядків дублювання

> **Де цей підхід:** у `notes_project` (попередній урок) — саме так там написані форми.
> Це нормальний підхід для невеликих проєктів. Crispy — це upgrade для scale.

---

### Tier 3: Crispy Forms — `{% crispy form %}`

```python
# forms.py — ВСЯ Bootstrap-розмітка описана тут, Python-кодом
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Row, Column, Fieldset, Submit, Field

class NoteForm(forms.ModelForm):
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Fieldset('Основна інформація',
                Field('title', placeholder='Назва нотатки...', autofocus=True),
                Row(Column('priority', css_class='col-md-4'),
                    Column('notebook', css_class='col-md-8')),
            ),
            Fieldset('Зміст нотатки',
                Field('content', rows=8, placeholder='Текст нотатки...'),
            ),
            Submit('submit', 'Зберегти нотатку', css_class='btn btn-primary me-2'),
        )
```

```html
<!-- note_form.html — 1 рядок замість 80 -->
{% load crispy_forms_tags %}
{% crispy form %}
```

**Що генерується автоматично:**
- `<form method="post">` + CSRF токен
- `<div class="mb-3">` для кожного поля
- `<label class="form-label">` з required-зірочкою
- `<input class="form-control">` або `<select class="form-select">`
- `<div class="invalid-feedback">` для помилок
- `<div class="form-text">` для help_text
- `<fieldset>` з `<legend>` для Fieldset
- `<div class="row">` для Row, `<div class="col-md-4">` для Column

---

## 04 · FORMHELPER + LAYOUT

> **FormHelper** — об'єкт, прикріплений до форми, що описує:
> - Атрибути `<form>` тегу (method, action, id, class)
> - Поведінку рендерингу
> - Layout — структуру та порядок полів

### Архітектура FormHelper

```
NoteForm
│
├── fields (Django стандарт)
│   ├── title     CharField
│   ├── content   TextField
│   └── ...
│
└── helper = FormHelper()          ← crispy додає сюди
    ├── form_method = 'post'       ← <form method="post">
    ├── form_id = 'note-form'      ← <form id="note-form">
    ├── form_tag = True            ← рендерити <form>...</form>
    └── layout = Layout(...)       ← структура полів
        ├── Fieldset(...)          ← <fieldset><legend>
        │   ├── Field('title')     ← окреме поле з attrs
        │   └── Row(...)           ← <div class="row">
        │       ├── Column(...)    ← <div class="col-md-4">
        │       └── Column(...)    ← <div class="col-md-8">
        ├── Submit(...)            ← <button type="submit">
        └── HTML('<hr>')           ← довільний HTML
```

### Конвеєр рендерингу

```
{% crispy form %}
     │
     ▼
crispy_forms templatetag
     │  Знаходить form.helper
     │  Знаходить form.helper.layout
     ▼
Layout.render(form, context)
     │
     ├── Fieldset.render()
     │   ├── Field('title').render()  → field.html template
     │   └── Row.render()
     │       └── Column.render()
     ├── Submit.render()              → baseinput.html template
     └── HTML.render()               → direct string
     │
     ▼
Bootstrap 5 HTML
(form-control, mb-3, row, col-md-4, invalid-feedback...)
```

### Атрибути Layout об'єктів

```python
# kwargs → HTML атрибути
Field('title', placeholder='Підказка')   # placeholder="Підказка"
Field('title', autofocus=True)           # autofocus
Field('title', data_custom="val")        # data-custom="val" (підкреслення → дефіс)
Field('title', css_class="extra")        # додатковий CSS клас
Field('title', type="hidden")            # прихований input

# Обгортаючий div
Field('title', wrapper_class="mt-3")     # клас для <div class="mb-3 mt-3">
```

### Де crispy vs де ручний HTML — правило

| Ситуація | Підхід |
|----------|--------|
| Форма займає цілу сторінку | `{% crispy form %}` — повний контроль через Layout |
| Швидкий прототип | `{{ form\|crispy }}` — без FormHelper, просто Bootstrap-стилі |
| Одне поле вбудоване в сторінку | `{{ form.title\|as_crispy_field }}` |
| Форма без Bootstrap (API, email) | `{{ form.as_p }}` або `form.cleaned_data` напряму |

---

## 05 · DASHBOARD ARCHITECTURE

> **SaaS Dashboard** — UI-паттерн для застосунків:
> фіксований sidebar зліва, topbar зверху, scrollable контент по центру.
> Gmail, Notion, Linear — всі побудовані на цьому паттерні.

### Структура Dashboard

```
┌──────────┬───────────────────────────────────────────────────┐
│          │  Topbar: заголовок / пошук / юзер-dropdown        │
│ Sidebar  ├───────────────────────────────────────────────────┤
│          │                                                   │
│ Бренд    │  ← {% block content %}                            │
│ ─────    │                                                   │
│ НОТАТКИ  │  Нотатки / Форма / Записники / Задачі...         │
│  Записн. │                                                   │
│  Всі     │                                                   │
│  + Нова  │                                                   │
│ ЗАДАЧІ   │                                                   │
│  Справи  │                                                   │
│  Покупки │                                                   │
│ ─────    │                                                   │
│ [Запис.] │  (якщо є)                                         │
│ ТЕГИ     │                                                   │
│  + Новий │                                                   │
└──────────┴───────────────────────────────────────────────────┘
```

### Sidebar Context Processor

Sidebar показує **записники** і **теги** — вони потрібні на КОЖНІЙ сторінці.
Але передавати їх з кожного view вручну — це дублювання:

```python
# ❌ Погано — дублювання у кожному view
def note_list(request):
    notes = selectors.get_user_notes(request.user)
    notebooks = selectors.get_user_notebooks(request.user)  # дублювання
    tags = selectors.get_user_tags(request.user)            # дублювання
    return render(request, '...', {'notes': notes, 'notebooks': notebooks, 'tags': tags})

def note_create(request):
    notebooks = selectors.get_user_notebooks(request.user)  # дублювання знову
    tags = selectors.get_user_tags(request.user)            # дублювання знову
    ...
```

**Рішення** — `context_processors.py`:

```python
# ✅ Добре — один раз, автоматично для всіх views
def sidebar_context(request):
    if not request.user.is_authenticated:
        return {}
    return {
        'sidebar_notebooks': selectors.get_user_notebooks(request.user),
        'sidebar_tags': selectors.get_user_tags(request.user),
    }
```

```python
# settings.py — реєструємо процесор
TEMPLATES = [{
    'OPTIONS': {
        'context_processors': [
            ...
            'hello_app.context_processors.sidebar_context',  # ← тут
        ]
    }
}]
```

Тепер `{{ sidebar_notebooks }}` і `{{ sidebar_tags }}` доступні **в кожному шаблоні** автоматично.

### Active State у навігації

```html
<!-- Підсвічуємо активний пункт меню через request.resolver_match -->
<a href="{% url 'hello_app:note_list' %}"
   class="nav-link text-white {% if request.resolver_match.url_name == 'note_list' %}active{% endif %}">
  Всі нотатки
</a>
```

`request.resolver_match.url_name` повертає ім'я поточного URL — без додаткових змінних у View.

---

## Крок 0 — Запуск

```bash
# 1. Переходимо до папки
cd module_4/lessons/lesson_35_django_forms/crispy_notes_project

# 2. Встановлюємо залежності
pip install -r requirements.txt

# 3. Застосовуємо міграції
python manage.py migrate

# 4. Створюємо суперюзера
python manage.py createsuperuser

# 5. Запускаємо сервер
python manage.py runserver
```

### Що дивитись у браузері

| URL | Що показує |
|-----|-----------|
| `http://127.0.0.1:8000/notes/` | Dashboard: список нотаток + sidebar |
| `http://127.0.0.1:8000/notes/new/` | **Tier 3**: `{% crispy form %}` — Bootstrap форма з Layout |
| `http://127.0.0.1:8000/notebooks/` | Список записників |
| `http://127.0.0.1:8000/todo/` | Списки справ (ЗАДАЧІ секція) |
| `http://127.0.0.1:8000/shopping/` | Списки покупок |
| `http://127.0.0.1:8000/register/` | Реєстрація нового користувача |
| `http://127.0.0.1:8000/admin/` | Django Admin |

> **Tier 1 і Tier 2 як код для порівняння** (не як живі URL):
> - Tier 1 (`form.as_p`): `notes_project/hello_app/forms.py`
> - Tier 2 (manual Bootstrap): [`django_bootstrap_project/`](../../lesson_35_django_forms/django_bootstrap_project/)

---

## Крок 1 — Settings

```python
# hello_project/settings.py

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    ...
    'crispy_forms',        # ← 1. базовий пакет
    'crispy_bootstrap5',   # ← 2. template pack для Bootstrap 5
    'debug_toolbar',
    'hello_app',
]

# Налаштовуємо crispy
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"
```

```python
# Де шукати шаблони — критично для 3-рівневої ієрархії
TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [BASE_DIR / 'templates'],   # ← глобальні шаблони (base.html, layouts/)
    'APP_DIRS': True,                   # ← шаблони у hello_app/templates/hello_app/
    'OPTIONS': {
        'context_processors': [
            'django.template.context_processors.request',  # ← для request.user, request.resolver_match
            'django.contrib.auth.context_processors.auth',
            'django.contrib.messages.context_processors.messages',
            'hello_app.context_processors.sidebar_context', # ← sidebar notebooks/tags
        ],
    },
}]

# Django Messages → Bootstrap alert класи
from django.contrib.messages import constants as messages_constants
MESSAGE_TAGS = {
    messages_constants.DEBUG: 'secondary',
    messages_constants.INFO: 'info',
    messages_constants.SUCCESS: 'success',
    messages_constants.WARNING: 'warning',
    messages_constants.ERROR: 'danger',  # ← Bootstrap: alert-danger (не alert-error!)
}

LOGIN_URL = '/accounts/login/'
LOGIN_REDIRECT_URL = '/notes/'
```

> **Чому `'DIRS': [BASE_DIR / 'templates']`?**
> `base.html` і `layouts/dashboard.html` — глобальні шаблони, не прив'язані до app.
> Django шукає шаблони у двох місцях: `DIRS` (глобальні) і `APP_DIRS` (у кожному app).

---

## Крок 2 — base.html

**Місце:** `crispy_notes_project/templates/base.html`

`base.html` — HTML-скелет. Тут ТІЛЬКИ:
- DOCTYPE, `<head>`, `<body>`
- Bootstrap 5 CDN
- Bootstrap Icons CDN
- Глобальний CSS
- Один `{% block body %}` — весь застосунок йде сюди

```html
<!DOCTYPE html>
<html lang="uk">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CrispyNotes</title>

  <!-- Bootstrap 5 CSS -->
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
  <!-- Bootstrap Icons -->
  <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet">
</head>
<body>

  {% block body %}{% endblock %}    ← весь застосунок тут

  <!-- Bootstrap JS -->
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
```

> **Правило:** base.html не знає нічого про sidebar, навігацію або контент.
> Він відповідає тільки за: "я правильний HTML5 документ з Bootstrap".

---

## Крок 3 — layouts/dashboard.html

**Місце:** `crispy_notes_project/templates/layouts/dashboard.html`

Рівень 2 ієрархії. Він:
- Extends `base.html`
- Заповнює `{% block body %}` повною Dashboard-розміткою
- Надає два слоти для дочірніх шаблонів:
  - `{% block topbar_title %}` — заголовок у topbar
  - `{% block content %}` — основний контент сторінки

```html
{% extends 'base.html' %}
{% load static %}

{% block body %}
<div class="d-flex vh-100 overflow-hidden">

  <!-- ════════════════════ SIDEBAR ════════════════════ -->
  <nav id="sidebar" class="sidebar d-flex flex-column p-3 text-bg-dark" style="width: 260px;">

    <!-- Бренд -->
    <a href="{% url 'hello_app:note_list' %}" class="d-flex align-items-center text-white mb-3">
      <i class="bi bi-journal-text fs-4 me-2"></i>
      <span class="fs-5 fw-semibold">CrispyNotes</span>
    </a>
    <hr>

    <!-- НОТАТКИ section -->
    <p class="sidebar-label text-uppercase fw-semibold mb-1 px-2">Нотатки</p>
    <ul class="nav nav-pills flex-column mb-3">
      <li>
        <a href="{% url 'hello_app:notebook_list' %}"
           class="nav-link {% if 'notebook' in request.resolver_match.url_name %}active{% endif %}">
          <i class="bi bi-collection me-2"></i>Записники
        </a>
      </li>
      <li>
        <a href="{% url 'hello_app:note_list' %}"
           class="nav-link {% if request.resolver_match.url_name == 'note_list' %}active{% endif %}">
          <i class="bi bi-journal-text me-2"></i>Всі нотатки
        </a>
      </li>
      <li>
        <a href="{% url 'hello_app:note_create' %}"
           class="nav-link {% if request.resolver_match.url_name == 'note_create' %}active{% endif %}">
          <i class="bi bi-plus-circle me-2"></i>Нова нотатка
        </a>
      </li>
    </ul>

    <!-- ЗАДАЧІ section -->
    <p class="sidebar-label text-uppercase fw-semibold mb-1 px-2">Задачі</p>
    <ul class="nav nav-pills flex-column mb-3">
      <li>
        <a href="{% url 'hello_app:todo_list' %}"
           class="nav-link d-flex justify-content-between {% if 'todo' in request.resolver_match.url_name %}active{% endif %}">
          <span><i class="bi bi-check2-square me-2"></i>Список справ</span>
          {% if sidebar_todo_count %}
          <span class="badge bg-primary rounded-pill">{{ sidebar_todo_count }}</span>
          {% endif %}
        </a>
      </li>
      <li>
        <a href="{% url 'hello_app:shopping_list' %}"
           class="nav-link d-flex justify-content-between {% if 'shopping' in request.resolver_match.url_name %}active{% endif %}">
          <span><i class="bi bi-cart me-2"></i>Покупки</span>
          {% if sidebar_shopping_count %}
          <span class="badge bg-secondary rounded-pill">{{ sidebar_shopping_count }}</span>
          {% endif %}
        </a>
      </li>
    </ul>
    <hr>

    <!-- Записники (список, з sidebar_context — context processor!) -->
    {% if sidebar_notebooks %}
    <p class="sidebar-label text-uppercase fw-semibold mb-1 px-2">Записники</p>
    <ul class="nav nav-pills flex-column mb-3">
      {% for nb in sidebar_notebooks %}
      <li>
        <a href="{% url 'hello_app:note_list' %}?notebook={{ nb.pk }}"
           class="nav-link py-1 d-flex justify-content-between">
          <span><span style="color: {{ nb.color }};">●</span> {{ nb.title|truncatechars:18 }}</span>
          <span class="badge bg-secondary">{{ nb.note_count }}</span>
        </a>
      </li>
      {% endfor %}
    </ul>
    {% endif %}

    <!-- ТЕГИ section (завжди видимий header) -->
    <p class="sidebar-label text-uppercase fw-semibold mb-1 px-2">Теги</p>
    {% if sidebar_tags %}
    <div class="px-2 mb-2 d-flex flex-wrap gap-1">
      {% for tag in sidebar_tags %}
      <a href="{% url 'hello_app:note_list' %}?tag={{ tag.pk }}"
         class="badge text-decoration-none"
         style="background-color: {{ tag.color }}; color: white;">
        #{{ tag.name }}
      </a>
      {% endfor %}
    </div>
    {% endif %}
    <ul class="nav nav-pills flex-column mb-3">
      <li>
        <a href="{% url 'hello_app:tag_create' %}" class="nav-link">
          <i class="bi bi-tags me-2"></i>Новий тег
        </a>
      </li>
    </ul>
  </nav>
  <!-- /SIDEBAR -->

  <!-- ════════════════════ MAIN ════════════════════ -->
  <div class="d-flex flex-column flex-grow-1 overflow-auto">

    <!-- TOPBAR: заголовок | пошук | юзер-dropdown -->
    <header class="topbar d-flex align-items-center px-4 py-2">
      <h6 class="mb-0 me-auto fw-semibold">
        {% block topbar_title %}Нотатки{% endblock %}   ← дочірні шаблони підставляють заголовок
      </h6>
      <form class="d-flex me-3" method="get" action="{% url 'hello_app:note_list' %}">
        <input type="search" name="q" class="form-control form-control-sm" placeholder="Пошук нотаток...">
        <button class="btn btn-sm btn-outline-secondary ms-1" type="submit">
          <i class="bi bi-search"></i>
        </button>
      </form>
      <!-- Профіль / Вихід (dropdown праворуч) -->
      <div class="dropdown">
        <a href="#" class="d-flex align-items-center text-decoration-none dropdown-toggle"
           data-bs-toggle="dropdown">
          <i class="bi bi-person-circle fs-5 me-1"></i>
          <span class="small fw-semibold">{{ request.user.username }}</span>
        </a>
        <ul class="dropdown-menu dropdown-menu-dark dropdown-menu-end shadow">
          <li><a class="dropdown-item" href="{% url 'hello_app:notebook_list' %}">Мої записники</a></li>
          <li><hr class="dropdown-divider"></li>
          <li>
            <form method="post" action="{% url 'logout' %}">
              {% csrf_token %}
              <button type="submit" class="dropdown-item text-danger">Вийти</button>
            </form>
          </li>
        </ul>
      </div>
    </header>

    <!-- Django Messages → Bootstrap Alerts -->
    {% if messages %}
    <div class="px-4 pt-3">
      {% for message in messages %}
      <div class="alert alert-{{ message.tags }} alert-dismissible fade show">
        {{ message }}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
      </div>
      {% endfor %}
    </div>
    {% endif %}

    <!-- PAGE CONTENT -->
    <main class="flex-grow-1 p-4">
      {% block content %}{% endblock %}   ← дочірні шаблони підставляють контент
    </main>

  </div>
  <!-- /MAIN -->

</div>
{% endblock %}
```

---

## Крок 4 — Сторінки

**Місце:** `hello_app/templates/hello_app/`

Дочірні шаблони (рівень 3) пишуть **тільки контент**. Sidebar, topbar, Bootstrap — безкоштовно.

**Приклад `note_list.html`:**

```html
{% extends 'layouts/dashboard.html' %}

{% block topbar_title %}Мої нотатки{% endblock %}    ← тільки заголовок

{% block content %}
{# Тільки контент сторінки — sidebar/topbar вже є #}

{% if notes %}
<div class="row row-cols-1 row-cols-md-2 g-3">
  {% for note in notes %}
  <div class="col">
    <div class="card h-100">
      ...
    </div>
  </div>
  {% endfor %}
</div>
{% else %}
  {% include 'components/empty_state.html' with icon="bi-journal" message="Ще немає нотаток" %}
{% endif %}

{% endblock %}
```

---

## Крок 5 — Tier 1: Raw

**Мета:** показати що є у Django "з коробки", без жодних стилів.

> Tier 1 реалізовано у стартовому `notes_project` — там форми без crispy.
> Код нижче — для порівняння концепцій.

```python
# views.py
@login_required
def note_create_raw(request):
    if request.method == 'POST':
        form = NoteForm(request.POST, user=request.user)
        if form.is_valid():
            # той самий service що і в Tier 3
            note = services.create_note(
                user=request.user,
                **form.cleaned_data_for_service(),
            )
            return redirect('hello_app:note_detail', pk=note.pk)
    else:
        form = NoteForm(user=request.user)

    return render(request, 'hello_app/note_form_raw.html', {
        'form': form,
        'title': 'Нова нотатка (Raw)',
        'current_tier': 'raw',
    })
```

```html
<!-- note_form_raw.html -->
{% extends 'layouts/dashboard.html' %}
{% block content %}

<form method="post">
  {% csrf_token %}
  {{ form.as_p }}    ← Django генерує <p><label><input></p> для кожного поля
  <button type="submit" class="btn btn-warning">Зберегти</button>
</form>

{% endblock %}
```

**Що `as_p` генерує для `title`:**
```html
<p>
  <label for="id_title">Заголовок:</label>
  <input type="text" name="title" maxlength="200" required id="id_title">
</p>
```

Немає `class="form-control"`. Немає Bootstrap. Виглядає погано, але **функціонує коректно**.

---

## Крок 6 — Tier 2: Manual

**Мета:** показати повний Bootstrap HTML — щоб зрозуміти від чого рятує Tier 3.

> Tier 2 реалізовано у [`django_bootstrap_project`](../../lesson_35_django_forms/django_bootstrap_project/) — там форми з ручним Bootstrap HTML.
> Код нижче — для порівняння концепцій.

```html
<!-- note_form_manual.html — дивись скільки коду для ОДНОГО поля -->
<form method="post">
  {% csrf_token %}

  <!-- Поле: title  ← 14 рядків HTML тільки для одного поля -->
  <div class="mb-3">
    <label for="{{ form.title.id_for_label }}" class="form-label fw-semibold">
      {{ form.title.label }}
      {% if form.title.field.required %}<span class="text-danger">*</span>{% endif %}
    </label>
    <input type="text"
           name="{{ form.title.html_name }}"
           id="{{ form.title.id_for_label }}"
           value="{{ form.title.value|default:'' }}"
           placeholder="Назва нотатки..."
           class="form-control {% if form.title.errors %}is-invalid{% endif %}"
           autofocus>
    {% if form.title.errors %}
      {% for error in form.title.errors %}
      <div class="invalid-feedback">{{ error }}</div>
      {% endfor %}
    {% endif %}
  </div>

  <!-- ... ще ~65 рядків для priority, notebook, content, tags, is_pinned ... -->

  <button type="submit" class="btn btn-secondary">Зберегти</button>
</form>
```

**Підрахунок рядків:**
```
title:     14 рядків
priority:  12 рядків (select)
notebook:  14 рядків (select + queryset)
content:   12 рядків (textarea)
tags:      14 рядків (multiple select)
is_pinned: 10 рядків (checkbox)
buttons:    3 рядки
─────────────────
ВСЬОГО:   ~80 рядків HTML тільки для форми
```

> Помнож на 5 форм у застосунку → **400 рядків дублювання**.
> Змінив Bootstrap-версію → правиш 400 рядків.

---

## Крок 7 — Tier 3: Crispy

**Мета:** замінити 80 рядків HTML на 10 рядків Python.

### forms.py — повний код `NoteForm`

```python
# hello_app/forms.py
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import (
    Layout, Submit, Row, Column,
    Fieldset, HTML, Div, Field
)
from .models import Note, Notebook, Tag


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['title', 'content', 'priority', 'notebook', 'tags', 'is_pinned']
        # ↑ НІ ЖОДНИХ widget attrs — crispy додає Bootstrap-класи автоматично!

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        # Security: фільтруємо FK по поточному user
        if user is not None:
            self.fields['notebook'].queryset = Notebook.objects.filter(user=user)
            self.fields['tags'].queryset = Tag.objects.filter(user=user)

        # FormHelper — описуємо форму Python-кодом
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_id = 'note-form'

        # Layout — структура полів
        self.helper.layout = Layout(
            # Секція 1: основна інформація
            Fieldset('Основна інформація',
                Field('title', placeholder='Назва нотатки...', autofocus=True),
                Row(
                    Column('priority', css_class='col-md-4'),
                    Column('notebook', css_class='col-md-8'),
                ),
            ),
            # Секція 2: зміст
            Fieldset('Зміст нотатки',
                Field('content', rows=8, placeholder='Текст нотатки...'),
            ),
            # Секція 3: теги та опції
            Fieldset('Теги та параметри',
                'tags',
                Div(Field('is_pinned'), css_class='form-check mt-2'),
            ),
            # Розділювач
            HTML('<hr class="my-4">'),
            # Кнопки
            Submit('submit', 'Зберегти нотатку', css_class='btn btn-primary me-2'),
            HTML('<a href="javascript:history.back()" class="btn btn-outline-secondary">Скасувати</a>'),
        )
```

### note_form.html — весь шаблон

```html
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}

{% block topbar_title %}{{ title }}{% endblock %}

{% block content %}
<div class="row">
  <div class="col-lg-8">
    <div class="card shadow-sm">
      <div class="card-header bg-primary text-white">
        <h6 class="mb-0"><i class="bi bi-journal-plus me-2"></i>{{ title }}</h6>
      </div>
      <div class="card-body">

        {% crispy form %}

        {# ↑ Один тег замість 80 рядків HTML.
           FormHelper + Layout у forms.py описують ВСЮ Bootstrap-розмітку. #}

      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### Що робить `{% crispy form %}` покроково

```
1. {% load crispy_forms_tags %} — реєструє тег

2. {% crispy form %} — викликає do_uni_form() в crispy_forms_tags.py

3. Знаходить form.helper — наш FormHelper з Layout

4. Рендерить form.helper.layout:
   ├── Fieldset('Основна інформація', ...) →
   │     <fieldset>
   │       <legend>Основна інформація</legend>
   │       ...поля...
   │     </fieldset>
   │
   ├── Field('title', placeholder='...') →
   │     <div class="mb-3">
   │       <label for="id_title" class="form-label">Заголовок *</label>
   │       <input type="text" name="title" id="id_title"
   │              class="form-control" placeholder="Назва нотатки..."
   │              autofocus>
   │     </div>
   │
   ├── Row(Column('priority', css_class='col-md-4'), ...) →
   │     <div class="row">
   │       <div class="col-md-4">...priority field...</div>
   │       <div class="col-md-8">...notebook field...</div>
   │     </div>
   │
   └── Submit('submit', 'Зберегти') →
         <input type="submit" value="Зберегти" class="btn btn-primary me-2">

5. Додає <form method="post"> та {% csrf_token %} автоматично
```

### Порівняння views для Tier 3

```python
# views.py — view для Tier 3 нічим особливим не відрізняється від Tier 2!
# Crispy — це виключно рівень PRESENTATION, не бізнес-логіки.

@login_required
def note_create(request):
    if request.method == 'POST':
        form = NoteForm(request.POST, user=request.user)
        if form.is_valid():
            note = services.create_note(
                user=request.user,
                title=form.cleaned_data['title'],
                content=form.cleaned_data['content'],
                priority=form.cleaned_data['priority'],
                notebook=form.cleaned_data.get('notebook'),
                tag_ids=[t.pk for t in form.cleaned_data.get('tags', [])],
                is_pinned=form.cleaned_data.get('is_pinned', False),
            )
            messages.success(request, f'Нотатку "{note.title}" створено!')
            return redirect('hello_app:note_detail', pk=note.pk)
    else:
        form = NoteForm(user=request.user)

    return render(request, 'hello_app/note_form.html', {
        'form': form,
        'title': 'Нова нотатка',
        'current_tier': 'crispy',
    })
```

> **Висновок:** `services.create_note()` — та сама функція з `notes_project`.
> Crispy не змінює бізнес-логіку. Він змінює тільки те як форма **виглядає**.

### Патерн: `form_tag = False` — вбудовані форми

Іноді форма є **частиною більшої сторінки**, а не окремою сторінкою.
Наприклад: список завдань + inline-форма для додавання нового завдання на тій самій сторінці.

**Проблема:** якщо у шаблоні вже є `<form action="/todo/5/items/add/">`, а crispy теж рендерить
`<form>` — виходить nested `<form>` — **невалідний HTML**, браузери ігнорують внутрішній `<form>`.

**Рішення:** `self.helper.form_tag = False` — crispy рендерить тільки поля та кнопки,
але **не** `<form>...</form>` обгортку. Шаблон сам надає тег форми.

```python
# forms.py — TodoItemForm: вбудовується всередині <form> що є в шаблоні
class TodoItemForm(forms.Form):
    text = forms.CharField(max_length=500, label='Завдання')
    due_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False          # ← не рендерити <form>...</form>
        self.helper.form_show_labels = False  # ← без label (компактний вигляд)
        self.helper.layout = Layout(
            Row(
                Column(Field('text', placeholder='Нове завдання...'), css_class='col-md-7'),
                Column(Field('due_date'), css_class='col-md-3'),
                Column(Submit('submit', '+ Додати', css_class='btn btn-primary w-100'),
                       css_class='col-md-2'),
            ),
        )
```

```html
<!-- todo_detail.html — шаблон надає <form> тег, crispy — тільки поля -->
<form method="post" action="{% url 'hello_app:todo_item_add' list.pk %}">
  {% csrf_token %}
  {% crispy item_form %}   ← рендерить Row з полями та кнопкою, але БЕЗ <form>
</form>
```

| Сценарій | `form_tag` |
|----------|-----------|
| Форма займає окрему сторінку (note_create, note_edit) | `True` (за замовчуванням) |
| Форма вбудована у сторінку (inline add item) | `False` |

---

## Крок 8 — Context Processor

```python
# hello_app/context_processors.py
from django.db import OperationalError
from django.db.models import Q
from .models import TodoList, ShoppingList
from . import selectors


def sidebar_context(request):
    """
    Автоматично додає sidebar_notebooks, sidebar_tags і лічильники задач у кожен шаблон.
    Виконується при кожному запиті для автентифікованих користувачів.
    """
    if not request.user.is_authenticated:
        return {
            'sidebar_notebooks': [], 'sidebar_tags': [],
            'sidebar_todo_count': 0, 'sidebar_shopping_count': 0,
        }

    user = request.user

    # try/except — захист якщо міграція ще не застосована (нові M2M таблиці)
    try:
        todo_count = TodoList.objects.filter(
            Q(user=user) | Q(shared_with=user), is_completed=False
        ).distinct().count()
        shopping_count = ShoppingList.objects.filter(
            Q(user=user) | Q(shared_with=user)
        ).distinct().count()
    except OperationalError:
        todo_count = 0
        shopping_count = 0

    return {
        'sidebar_notebooks': selectors.get_user_notebooks(user),
        'sidebar_tags': selectors.get_user_tags(user),
        'sidebar_todo_count': todo_count,       # ← badge у "Список справ"
        'sidebar_shopping_count': shopping_count,  # ← badge у "Покупки"
    }
```

> **Навіщо `try/except OperationalError`?**
> Context processor виконується при **кожному** запиті. Якщо міграція для нової таблиці
> ще не застосована (наприклад, під час розробки після `git pull`), QuerySet впаде з
> `OperationalError: no such table`. Guard дозволяє серверу продовжити роботу — лічильники
> просто повернуть 0 замість 500 помилки.

**Реєстрація у settings.py:**
```python
'context_processors': [
    'django.template.context_processors.request',
    'django.contrib.auth.context_processors.auth',
    'django.contrib.messages.context_processors.messages',
    'hello_app.context_processors.sidebar_context',   # ← наш
],
```

**Використання у будь-якому шаблоні (без передачі з View):**
```html
{% for nb in sidebar_notebooks %}
  <a href="?notebook={{ nb.pk }}">{{ nb.title }}</a>
{% endfor %}
```

> **Важливо:** Context processor виконується при **кожному** HTTP запиті.
> Тому selector повинен бути ефективним — `select_related`, `annotate`, не N+1.

---

## Крок 9 — Components

**Місце:** `crispy_notes_project/templates/components/`

Компоненти — повторювані блоки UI, що використовуються через `{% include %}`.

### `components/empty_state.html`

```html
{# Порожній стан — "у вас ще немає нотаток" #}
<div class="text-center py-5">
  <i class="bi {{ icon|default:'bi-inbox' }} display-1 text-muted"></i>
  <p class="text-muted mt-3">{{ message }}</p>
  {% if action_url %}
  <a href="{{ action_url }}" class="btn btn-primary">{{ action_label }}</a>
  {% endif %}
</div>
```

**Використання:**
```html
{% if not notes %}
  {% include 'components/empty_state.html' with
     icon="bi-journal"
     message="Ще немає нотаток"
     action_url=note_create_url
     action_label="Створити першу" %}
{% endif %}
```

### `components/pagination.html`

```html
{# Bootstrap Pagination #}
{% if page_obj.has_other_pages %}
<nav>
  <ul class="pagination justify-content-center">
    {% if page_obj.has_previous %}
    <li class="page-item">
      <a class="page-link" href="?page={{ page_obj.previous_page_number }}">←</a>
    </li>
    {% endif %}

    {% for num in page_obj.paginator.page_range %}
    <li class="page-item {% if page_obj.number == num %}active{% endif %}">
      <a class="page-link" href="?page={{ num }}">{{ num }}</a>
    </li>
    {% endfor %}

    {% if page_obj.has_next %}
    <li class="page-item">
      <a class="page-link" href="?page={{ page_obj.next_page_number }}">→</a>
    </li>
    {% endif %}
  </ul>
</nav>
{% endif %}
```

### `components/confirm_modal.html`

```html
{# Bootstrap Modal для підтвердження видалення #}
<div class="modal fade" id="confirmModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header bg-danger text-white">
        <h5 class="modal-title">Підтвердити видалення</h5>
        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
      </div>
      <div class="modal-body">
        Ви впевнені що хочете видалити <strong id="deleteItemName"></strong>?
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Скасувати</button>
        <form id="deleteForm" method="post">
          {% csrf_token %}
          <button type="submit" class="btn btn-danger">Видалити</button>
        </form>
      </div>
    </div>
  </div>
</div>
```

---

## Структура файлів

```
crispy_notes_project/
│
├── requirements.txt              ← django-crispy-forms, crispy-bootstrap5, debug-toolbar
│
├── hello_project/
│   ├── settings.py               ← CRISPY_TEMPLATE_PACK, context_processors, MESSAGE_TAGS
│   └── urls.py                   ← accounts/ (login/logout) + hello_app/ + debug_toolbar
│
├── hello_app/
│   ├── models.py                 ← Note, Notebook, Tag, TodoList, TodoItem,
│   │                                ShoppingList, ShopItem, Reminder
│   ├── services.py               ← create/update/delete для всіх моделей
│   ├── selectors.py              ← get_user_notes, get_user_notebooks, get_user_tags,
│   │                                get_todo_lists, get_shopping_lists...
│   ├── context_processors.py     ← sidebar_context → notebooks, tags,
│   │                                todo_count, shopping_count (+ OperationalError guard)
│   ├── forms.py                  ← ★ NoteForm, NotebookForm, TagForm,
│   │                                TodoListForm, TodoItemForm (form_tag=False),
│   │                                ShoppingListForm, ShopItemForm (form_tag=False),
│   │                                ReminderForm, ShareForm
│   ├── views.py                  ← note CRUD + todo CRUD + shopping CRUD + reminders + register
│   ├── urls.py
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   └── 0002_shoppinglist_shared_with_todolist_shared_with.py  ← M2M shared_with
│   └── templates/hello_app/
│       ├── note_list.html            ← extends layouts/dashboard.html
│       ├── note_detail.html          ← з inline ReminderForm (form_action у view)
│       ├── note_form.html            ← Tier 3: {% crispy form %}  ★
│       ├── note_confirm_delete.html
│       ├── notebook_list.html
│       ├── notebook_form.html        ← {% crispy form %}
│       ├── tag_form.html             ← {% crispy form %}
│       ├── todo_list.html            ← мої + спільні списки справ
│       ├── todo_detail.html          ← inline TodoItemForm (form_tag=False)
│       ├── todo_form.html            ← {% crispy form %}
│       ├── todo_confirm_delete.html
│       ├── shopping_list.html
│       ├── shopping_detail.html      ← inline ShopItemForm (form_tag=False)
│       ├── shopping_form.html        ← {% crispy form %}
│       ├── shopping_confirm_delete.html
│       └── share_form.html           ← ShareForm (додати юзера до shared_with)
│
└── templates/                    ← ГЛОБАЛЬНІ шаблони (DIRS в settings)
    ├── base.html                      ← Рівень 1: HTML5 + Bootstrap CDN
    ├── layouts/
    │   └── dashboard.html             ← Рівень 2: Sidebar (НОТАТКИ/ЗАДАЧІ/ТЕГИ) + Topbar
    ├── registration/
    │   ├── login.html                 ← Bootstrap card, посилання на register
    │   └── register.html             ← реєстрація нового користувача
    └── components/
        ├── pagination.html            ← Bootstrap pagination
        ├── empty_state.html           ← "немає даних" placeholder
        └── confirm_modal.html         ← Bootstrap modal для delete
```

---

## Підсумок: що і де вчити

| Концепція | Де дивитись у коді |
|-----------|-------------------|
| **Template Inheritance** | `base.html` → `layouts/dashboard.html` → `note_list.html` |
| **FormHelper + Layout** | `hello_app/forms.py` — `NoteForm.__init__` |
| **3 рівні форм** | `notes_project` (Tier 1) · `django_bootstrap_project` (Tier 2) · `/notes/new/` (Tier 3) |
| **form_tag = False** | `forms.py` — `TodoItemForm`, `ShopItemForm` (inline forms) |
| **Context Processor** | `hello_app/context_processors.py` + `settings.py TEMPLATES` |
| **OperationalError guard** | `context_processors.py` — `try/except` для нових таблиць |
| **Active nav state** | `dashboard.html` — `request.resolver_match.url_name` |
| **Sidebar секції** | `dashboard.html` — НОТАТКИ / ЗАДАЧІ / ТЕГИ з `sidebar-label` |
| **M2M shared_with** | `models.py` `TodoList.shared_with` + міграція 0002 |
| **Django Messages** | `dashboard.html` блок `{% if messages %}` + `settings.py MESSAGE_TAGS` |
| **Components** | `templates/components/` + `{% include %}` у сторінках |
| **Services/Selectors** | `services.py` / `selectors.py` (детально у `notes_project/README.md`) |

---

## Документація

| Файл | Опис |
|------|------|
| [`../DESIGN_FOUNDATIONS.md`](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/design_foundations_full/) | UX, CRAP, Bootstrap, ієрархія шаблонів, Crispy — теорія |
| [`../CRISPY_FORMS.md`](https://nikoriakviktor.github.io/notes_chat_app/04_forms_and_validation/crispy_forms_full/) | Повний довідник: FormHelper, Layout, Bootstrap компоненти, Dynamic API |
| [`../ADVANCED_TEMPLATES.md §3`](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/advanced_templates_full/) | FormHelper + Layout — деталі |
| [`../ADVANCED_TEMPLATES.md §5`](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/advanced_templates_full/) | SaaS Dashboard Architecture |
| README стартового `notes_project` | ORM, Services/Selectors, міграції — фундамент цього проєкту |
