"""Middleware, кеш і rate limit: запити з Python до FastAPI і Django поруч.

Скрипт сам запускає ДВА сервери з однаковими нотатками і однаковими власними middleware
і надсилає їм ті самі запити через requests. Після кожного запиту друкує:
  • що прийшло клієнту — статус і заголовки (X-Request-ID, X-Process-Time, …);
  • що в цей момент надрукували консолі серверів — рядки ДО / ПІСЛЯ показують «цибулю» middleware.

    сервер    порт   папка
    FastAPI   8431   ../step_04_rate_limit      — middleware, CORS, GZip, кеш Redis, rate limit
    Django    8432   ../../crispy_notes_project    — проєкт нотаток з уроку 36 + middleware і кеш (урок 40)

Запуск (з цієї папки, у venv, де встановлено requirements обох проєктів — див. README.md):

    python requests_middleware.py

Redis не потрібен: без REDIS_URL FastAPI бере fakeredis (Redis у пам'яті процесу),
а Django — LocMemCache. Бази — тимчасові файли поруч зі скриптом; твої notes.db і db.sqlite3
скрипт не чіпає, а наприкінці прибирає за собою.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
STEP_4 = HERE.parent / "step_04_rate_limit"           # FastAPI: middleware + кеш + rate limit
DJANGO = HERE.parent.parent / "crispy_notes_project"         # Django: проєкт нотаток + middleware і кеш
FA_DB = HERE / "demo_fastapi.db"                      # окремі бази скрипта
DJ_DB = HERE / "demo_django.sqlite3"
FASTAPI = "http://127.0.0.1:8431"
DJ = "http://127.0.0.1:8432"

# Службові рядки серверів, які не стосуються middleware: банери запуску, рядки доступу uvicorn/runserver.
NOISE = ("INFO:", "[", "Performing system", "System check", "Django version", "Starting ", "Quit the",
         "WARNING: This is a development", "For more information", "Not Found:", "Forbidden:", "Watching for")


# ─────────────────────────────── допоміжне ───────────────────────────────

class Server:
    """Сервер у фоновому процесі. Його консоль пишеться у файл, а log() друкує нові рядки.

    Так видно одночасно і відповідь (у клієнті), і те, що в цей момент надрукували middleware (на сервері).
    """

    def __init__(self, name, cmd, folder, port, env=None, ready="/health"):
        self.name, self.cmd, self.folder, self.port, self.ready = name, cmd, folder, port, ready
        # PYTHONUNBUFFERED: друкувати одразу, а не накопичувати в буфері — інакше рядки запізнюються
        self.env = {**os.environ, "PYTHONUNBUFFERED": "1", **(env or {})}
        self.log_file = HERE / f"server_{port}.log"
        self.process, self.seen = None, 0

    def start(self):
        self.log_file.write_text("")
        self.process = subprocess.Popen(self.cmd, cwd=self.folder, env=self.env,
                                        stdout=self.log_file.open("w"), stderr=subprocess.STDOUT)
        for _ in range(60):                         # чекаємо, поки сервер почне відповідати
            try:
                requests.get(f"http://127.0.0.1:{self.port}{self.ready}", timeout=0.5)
                break
            except requests.ConnectionError:
                time.sleep(0.25)
        self.skip()                                 # банер запуску і перевірку готовності не друкуємо

    def skip(self):
        """Пропустити все, що вже є в консолі (службові запити)."""
        time.sleep(0.3)
        self.seen = len(self.log_file.read_text(encoding="utf-8").splitlines())

    def log(self):
        """Надрукувати нові рядки консолі сервера — без службових."""
        time.sleep(0.3)                             # дати серверу дописати рядки «ПІСЛЯ»
        lines = self.log_file.read_text(encoding="utf-8").splitlines()
        for line in lines[self.seen:]:
            if line.strip() and not line.startswith(NOISE):
                print(f"  {self.name} │", line if len(line) <= 160 else line[:160] + " …")
        self.seen = len(lines)

    def stop(self):
        self.process.terminate()                    # як Ctrl+C
        self.process.wait()


def heads(r, *names):
    """Статус і вибрані заголовки відповіді."""
    print(f"{r.request.method} {r.request.path_url} → {r.status_code}")
    for name in names:
        print(f"    {name}: {r.headers.get(name, '—')}")   # requests шукає заголовки без урахування регістру


def title(text):
    print(f"\n{'═' * 100}\n{text}\n{'═' * 100}")


def fastapi_server(**env):
    """FastAPI з кроку 4 на окремій базі. env — RATE_LIMIT, RATE_WINDOW (див. notes_app/rate_limit.py)."""
    return Server("FastAPI", [sys.executable, "-m", "uvicorn", "notes_app.main:app", "--port", "8431"], STEP_4, 8431,
                  {"DATABASE_URL": f"sqlite:///{FA_DB}", **env})


# ─────────────────────────────── 0. сервери ───────────────────────────────

def start_servers():
    title("0. Сервери: FastAPI (крок 4) і Django (crispy_notes_project)")

    # FastAPI: окрема база + міграції, як `alembic upgrade head` у терміналі (міграції додають 2 нотатки)
    FA_DB.unlink(missing_ok=True)
    result = subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=STEP_4,
                            env={**os.environ, "DATABASE_URL": f"sqlite:///{FA_DB}"}, capture_output=True, text=True)
    print("\n".join(line for line in result.stderr.splitlines() if "Running upgrade" in line))

    # Django: окрема база (SQLITE_PATH у settings.py), таблиці, користувач olena і дві нотатки — як у FastAPI
    dj_env = {**os.environ, "SQLITE_PATH": str(DJ_DB)}
    DJ_DB.unlink(missing_ok=True)
    subprocess.run([sys.executable, "manage.py", "migrate", "-v", "0"], cwd=DJANGO, env=dj_env, check=True)
    subprocess.run([sys.executable, "manage.py", "shell", "-v", "0", "-c",
                    "from django.contrib.auth.models import User; from hello_app import services; "
                    "u = User.objects.create_user('olena', password='pass-12345'); "
                    "services.create_note(user=u, title='Купити молоко'); "
                    "services.create_note(user=u, title='Вивчити FastAPI')"],
                   cwd=DJANGO, env=dj_env, check=True, capture_output=True)

    # RATE_LIMIT=5: не більше 5 змін за хвилину (розділ 6)
    fa = fastapi_server(RATE_LIMIT="5")
    dj = Server("Django ", [sys.executable, "manage.py", "runserver", "8432", "--noreload"], DJANGO, 8432,
                {"SQLITE_PATH": str(DJ_DB)}, ready="/accounts/login/")   # у Django-проєкті немає /health
    fa.start()
    dj.start()

    # Django API пускає лише після входу. Входимо, як браузер:
    #   1) GET сторінки входу → cookie csrftoken (його ставить CsrfViewMiddleware);
    #   2) POST форми з логіном, паролем і тим самим токеном → cookie sessionid.
    # requests.Session зберігає cookie між запитами — як браузер.
    djs = requests.Session()
    djs.get(f"{DJ}/accounts/login/")
    djs.post(f"{DJ}/accounts/login/", data={"username": "olena", "password": "pass-12345",
                                            "csrfmiddlewaretoken": djs.cookies["csrftoken"]})
    # POST / PATCH / DELETE через API з сесією DRF перевіряє на CSRF: токен — у заголовку X-CSRFToken
    djs.headers["X-CSRFToken"] = djs.cookies["csrftoken"]

    print("FastAPI:", requests.get(f"{FASTAPI}/health").json(),
          "   Django: увійшли як olena, нотатка 1 —", djs.get(f"{DJ}/api/notes/1/").json()["title"])
    fa.skip()
    dj.skip()
    return fa, dj, djs


# ─────────────────────── 1. той самий запит — два фреймворки ───────────────────────

def same_request(fa, dj, djs):
    title("1. GET однієї нотатки: заголовки й порядок рядків у консолях")
    # Обидва сервери допишуть X-Request-ID (номер запиту) і X-Process-Time (час обробки).
    # У консолях: ──► (лог-middleware, найзовнішній) → ДО … ПІСЛЯ → ◄──.
    heads(requests.get(f"{FASTAPI}/notes/1"), "X-Request-ID", "X-Process-Time")
    fa.log()
    print()
    heads(djs.get(f"{DJ}/api/notes/1/"), "X-Request-ID", "X-Process-Time")
    dj.log()


# ───────────────────── 2. свій номер запиту; 404, на який відповів фреймворк ─────────────────────

def request_id_and_404(fa, dj, djs):
    title("2. Свій X-Request-ID і 404 на адресу, якої немає")
    # Клієнт надсилає свій номер — middleware його не замінює, а повертає у відповіді.
    heads(requests.get(f"{FASTAPI}/notes/2", headers={"X-Request-ID": "taras-42"}), "X-Request-ID")
    heads(djs.get(f"{DJ}/api/notes/2/", headers={"X-Request-ID": "taras-42"}), "X-Request-ID")
    fa.log()
    dj.log()

    # Адреси немає: відповідає сам фреймворк. Middleware обгортають і пошук маршруту — заголовки є.
    print()
    r = requests.get(f"{FASTAPI}/no-such-page")
    heads(r, "X-Request-ID", "X-Process-Time", "Content-Type")
    print("    тіло:", r.text)
    fa.log()
    print()
    r = djs.get(f"{DJ}/no-such-page")
    heads(r, "X-Request-ID", "X-Process-Time", "Content-Type")
    print("    тіло:", len(r.text), "символів HTML")    # Django з DEBUG = True — сторінка для людини
    dj.log()


# ─────────────────────────────── 3. CORS ───────────────────────────────

def cors(fa):
    title("3. CORS: попередній запит OPTIONS (preflight) від імені браузера")
    # Браузер перед PATCH з чужого сайту сам надсилає OPTIONS: «чи можна сайту <Origin> надіслати PATCH?».
    # requests — не браузер і цього не робить, тож надсилаємо OPTIONS руками. Відповідає CORSMiddleware,
    # до ендпоінтів (і наших middleware всередині нього) запит не доходить.
    for origin in ("http://localhost:5173", "https://evil.example"):
        r = requests.options(f"{FASTAPI}/notes/1",
                             headers={"Origin": origin, "Access-Control-Request-Method": "PATCH"})
        heads(r, "Access-Control-Allow-Origin", "Access-Control-Allow-Methods")
        print("    тіло:", r.text)
    fa.log()


# ─────────────────────────────── 4. GZip ───────────────────────────────

def gzip(fa):
    title("4. GZip: велика відповідь стискається, маленька — ні")
    # GZipMiddleware(minimum_size=500): стискає від 500 байтів, якщо клієнт написав Accept-Encoding: gzip.
    # Довга нотатка — щоб список став великим.
    long = requests.post(f"{FASTAPI}/notes", json={"title": "Конспект уроку",
                                                   "content": "middleware обгортає запит. " * 30})
    print("створили:", long.status_code, long.json()["id"])

    plain = requests.get(f"{FASTAPI}/notes", headers={"Accept-Encoding": "identity"})   # «не стискай»
    packed = requests.get(f"{FASTAPI}/notes", stream=True)          # requests сам просить gzip і сам розпаковує
    raw = packed.raw.read(decode_content=False)                     # байти саме так, як прийшли мережею

    print("без стиснення:  ", plain.headers.get("Content-Encoding", "—"), len(plain.content), "байтів")
    print("зі стисненням:  ", packed.headers.get("Content-Encoding"), len(raw), "байтів мережею")
    print("запит requests:  Accept-Encoding:", packed.request.headers["Accept-Encoding"])
    heads(requests.get(f"{FASTAPI}/health"), "Content-Encoding", "Content-Length")   # 15 байтів — не стискаємо
    fa.log()


# ─────────────────────────────── 5. кеш ───────────────────────────────

def cache(fa, dj, djs):
    title("5. Кеш: MISS → HIT → запис скидає кеш (FastAPI + Redis, потім Django)")
    # FastAPI, крок 3–4: GET /notes спершу дивиться в Redis. MISS — SQL і запис на 60 с; HIT — без бази.
    for _ in range(3):
        heads(requests.get(f"{FASTAPI}/notes", params={"search": "мол"}), "X-Process-Time")
    fa.log()

    # Будь-який запис через API робить INCR notes:version. Номер версії — частина ключа,
    # тож наступний GET шукає НОВИЙ ключ → MISS → свіжі дані.
    print()
    heads(requests.patch(f"{FASTAPI}/notes/1", json={"done": True}), "X-RateLimit-Remaining")
    heads(requests.get(f"{FASTAPI}/notes", params={"search": "мол"}), "X-Process-Time")
    print(requests.get(f"{FASTAPI}/notes", params={"search": "мол"}).json())
    fa.log()

    # Django: кеш читає selector get_user_notes_cached (ключ notes:list:user:<id>),
    # а скидає service, що змінює нотатку (forget_notes_list → cache.delete).
    print()
    for _ in range(2):
        heads(djs.get(f"{DJ}/api/notes/"), "X-Process-Time")
    heads(djs.post(f"{DJ}/api/notes/1/pin/"), "X-Request-ID")
    print([(n["title"], n["is_pinned"]) for n in djs.get(f"{DJ}/api/notes/").json()])
    dj.log()


# ─────────────────────────────── 6. rate limit ───────────────────────────────

def rate_limit(fa):
    title("6. Rate limit: POST, поки не прийде 429")
    # Ліміт рахує ЗМІНИ (POST, PATCH, DELETE) з однієї адреси; читати можна скільки завгодно.
    # Зміни з розділів 4–5 теж у лічильнику.
    while True:
        r = requests.post(f"{FASTAPI}/notes", json={"title": "Ще одна"})
        print(r.status_code, "  залишилось:", r.headers.get("X-RateLimit-Remaining"))
        if r.status_code == 429:
            break
    print()
    heads(r, "Retry-After", "X-RateLimit-Limit", "X-RateLimit-Remaining", "X-Request-ID")
    print("    тіло:", r.json())
    heads(requests.get(f"{FASTAPI}/notes"), "X-RateLimit-Remaining")   # GET — без ліміту
    fa.log()


def post_with_retry(url, payload, attempts=3):
    """POST; на 429 — чекати Retry-After секунд і повторити; інші помилки — виняток.

    Так і має поводитись клієнт: 429 — «зачекай», а 4xx на кшталт 422 — «виправ запит»,
    повтор того самого запиту не допоможе.
    """
    for attempt in range(1, attempts + 1):
        r = requests.post(url, json=payload)
        if r.status_code == 429:
            wait = int(r.headers["Retry-After"])
            print(f"  спроба {attempt}: 429, чекаю {wait} с")
            time.sleep(wait)
            continue
        r.raise_for_status()                        # 4xx/5xx, крім 429 → виняток
        print(f"  спроба {attempt}: {r.status_code}")
        return r
    raise RuntimeError("ліміт так і не відпустив")


def retry(fa):
    title("6б. Клієнт, що вміє чекати: Retry-After")
    # Перезапускаємо FastAPI з лімітом 2 зміни за 5 секунд, щоб справді дочекатись нового вікна.
    # (Лічильник у fakeredis живе в пам'яті процесу і обнуляється разом із сервером.)
    fa.stop()
    fa = fastapi_server(RATE_LIMIT="2", RATE_WINDOW="5")
    fa.start()

    start = time.perf_counter()
    for i in range(3):
        post_with_retry(f"{FASTAPI}/notes", {"title": f"Терпляча нотатка {i + 1}"})
    print(f"три нотатки за {time.perf_counter() - start:.1f} с")

    try:
        requests.post(f"{FASTAPI}/notes", json={"title": ""}).raise_for_status()   # 422: порожній title
    except requests.HTTPError as error:
        print("raise_for_status:", error)
    return fa


# ─────────────────────────────── запуск ───────────────────────────────

def main():
    fa, dj, djs = start_servers()
    try:
        same_request(fa, dj, djs)
        request_id_and_404(fa, dj, djs)
        cors(fa)
        gzip(fa)
        cache(fa, dj, djs)
        rate_limit(fa)
        fa = retry(fa)
    finally:                                         # навіть після помилки — зупинити сервери і прибрати файли
        fa.stop()
        dj.stop()
        for path in (FA_DB, DJ_DB, HERE / "server_8431.log", HERE / "server_8432.log"):
            path.unlink(missing_ok=True)
        print("\nсервери зупинено, тимчасові файли прибрано")


if __name__ == "__main__":
    main()
