"""Як працює middleware у FastAPI — без магії, крок за кроком (урок 40, крок 1).

Запуск з папки step_01_middleware (у venv з requirements.txt цього кроку):

    python middleware_from_scratch.py

У main.py ти пишеш так:

    async def add_process_time(request, call_next):
        ...                                   # ДО
        response = await call_next(request)   # далі
        ...                                   # ПІСЛЯ
        return response

і питаєш: що таке call_next? хто його передає? чому останній підключений — найзовнішній?
Скрипт відповідає на це у 5 кроків. Кожен крок — окрема функція step_N() нижче,
кожен друкує, що відбувається. Читай код кроку і його вивід поруч.

    крок 1   middleware і «ендпоінт» — звичайні async-функції, call_next = ендпоінт
    крок 2   два middleware: call_next першого — це «другий middleware + ендпоінт»
    крок 3   що насправді кличе uvicorn: ASGI-застосунок — функція (scope, receive, send)
    крок 4   ASGI-middleware: обгортка навколо ASGI-застосунку
    крок 5   та сама обгортка навколо справжнього FastAPI
"""
import asyncio

from fastapi import FastAPI


def title(text):
    print(f"\n{'─' * 80}\n{text}\n{'─' * 80}")


# ═════════════════════════════════════════════════════════════════════════════
# КРОК 1. call_next — це просто «наступна функція»
# ═════════════════════════════════════════════════════════════════════════════
# Ні FastAPI, ні HTTP. Запит — рядок, відповідь — рядок.

async def endpoint(request):
    """Наш «ендпоінт»: бізнес-логіка."""
    print("      endpoint: працюю з", request)
    return "відповідь 200"


async def timing(request, call_next):
    """Наш «middleware»: той самий вигляд, що add_process_time у main.py."""
    print("  timing: ДО")
    response = await call_next(request)     # call_next — функція, яку нам ПЕРЕДАЛИ
    print("  timing: ПІСЛЯ, отримав:", response)
    return response


async def step_1():
    title("КРОК 1. Викликаємо middleware і передаємо йому ендпоінт як call_next")
    # Функцію endpoint передаємо як звичайне значення — БЕЗ дужок, не викликаючи її.
    # Усередині timing вона й стане call_next.
    result = await timing("GET /notes", call_next=endpoint)
    print("результат:", result)
    print("Дивись: timing ДО → endpoint → timing ПІСЛЯ. call_next — це і є endpoint.")


# ═════════════════════════════════════════════════════════════════════════════
# КРОК 2. Два middleware — «цибуля»
# ═════════════════════════════════════════════════════════════════════════════

async def logging(request, call_next):
    print("    logging: ДО")
    response = await call_next(request)
    print("    logging: ПІСЛЯ")
    return response


async def step_2():
    title("КРОК 2. Два middleware: timing зовні, logging всередині")

    # Що має бути call_next для timing? «Решта застосунку» = logging + endpoint.
    # Таку функцію треба зібрати — це й робить FastAPI для кожного middleware.
    async def rest_of_app(request):
        return await logging(request, call_next=endpoint)

    result = await timing("GET /notes", call_next=rest_of_app)
    print("результат:", result)
    print("Дивись: ДО — ззовні всередину, ПІСЛЯ — зсередини назовні. Це і є «цибуля».")


# ═════════════════════════════════════════════════════════════════════════════
# КРОК 3. Що насправді кличе uvicorn: ASGI-застосунок
# ═════════════════════════════════════════════════════════════════════════════
# Справжній сервер не знає ні про FastAPI, ні про request.
# Він кличе ОДНУ функцію з трьома аргументами — так домовлено стандартом ASGI:
#
#     await app(scope, receive, send)
#
#   scope   — словник: що за запит (метод, шлях, заголовки)
#   receive — функція: «дай мені тіло запиту»
#   send    — функція: «відправ клієнту ось це» (спершу статус і заголовки, потім тіло)

async def hello_app(scope, receive, send):
    """Найменший ASGI-застосунок, написаний руками: відповідає «hello» на будь-який запит."""
    print("      hello_app: отримав", scope["method"], scope["path"])
    await send({"type": "http.response.start", "status": 200,
                "headers": [(b"content-type", b"text/plain")]})
    await send({"type": "http.response.body", "body": b"hello"})


def fake_server_parts(method, path):
    """Те, що uvicorn створює для кожного запиту: scope, receive, send.

    Наш send не відправляє в мережу, а друкує повідомлення — так видно, що йде клієнту.
    """
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
             "method": method, "scheme": "http", "path": path, "raw_path": path.encode(),
             "query_string": b"", "root_path": "", "headers": [],
             "client": ("127.0.0.1", 50000), "server": ("127.0.0.1", 8000)}

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}   # тіла немає

    async def send(message):
        if message["type"] == "http.response.start":
            print(f"  [сервер → клієнту] статус {message['status']}, заголовки {message['headers']}")
        else:
            print(f"  [сервер → клієнту] тіло {message['body']!r}")

    return scope, receive, send


async def step_3():
    title("КРОК 3. Сервер кличе застосунок: await app(scope, receive, send)")
    scope, receive, send = fake_server_parts("GET", "/notes")
    await hello_app(scope, receive, send)        # саме так uvicorn кличе твій FastAPI
    print("Дивись: відповідь — це не return, а два виклики send: статус+заголовки, потім тіло.")


# ═════════════════════════════════════════════════════════════════════════════
# КРОК 4. ASGI-middleware: застосунок, що обгортає інший застосунок
# ═════════════════════════════════════════════════════════════════════════════
# Middleware на цьому рівні — клас:
#   __init__(app)                    — ОДИН раз: запам'ятати «наступний шар» (як call_next)
#   __call__(scope, receive, send)   — на КОЖЕН запит; той самий вигляд, що в застосунку,
#                                      тож сервер не бачить різниці між застосунком і обгорткою

class LogMiddleware:
    def __init__(self, app, name):
        self.app = app          # наступний шар
        self.name = name

    async def __call__(self, scope, receive, send):
        print(f"  {self.name}: ДО")
        await self.app(scope, receive, send)     # ← те саме, що await call_next(request)
        print(f"  {self.name}: ПІСЛЯ")


async def step_4():
    title("КРОК 4. Обгортаємо hello_app двома middleware вручну")
    # Кожен рядок обгортає те, що вже є. Останній обгорнутий — найзовнішній.
    app = hello_app
    app = LogMiddleware(app, name="inner")       # inner(hello_app)
    app = LogMiddleware(app, name="outer")       # outer(inner(hello_app))

    scope, receive, send = fake_server_parts("GET", "/notes")
    await app(scope, receive, send)              # сервер кличе зовнішній шар — і все
    print("Дивись: outer ДО → inner ДО → hello_app → відповідь пішла → inner ПІСЛЯ → outer ПІСЛЯ.")
    print("        ПІСЛЯ друкується, коли відповідь УЖЕ відправлена клієнту.")


# ═════════════════════════════════════════════════════════════════════════════
# КРОК 5. Те саме — навколо справжнього FastAPI
# ═════════════════════════════════════════════════════════════════════════════
# FastAPI() — теж ASGI-застосунок: його можна викликати як hello_app.
# app.add_middleware(Клас, ...) робить рівно те, що ми робили руками в кроці 4.

fastapi_app = FastAPI()


@fastapi_app.get("/notes/{note_id}")
def get_note(note_id: int):
    print(f"      ендпоінт FastAPI get_note({note_id})")
    return {"id": note_id}


fastapi_app.add_middleware(LogMiddleware, name="inner")   # доданий ПЕРШИМ  → найглибший
fastapi_app.add_middleware(LogMiddleware, name="outer")   # доданий ОСТАННІМ → найзовнішній


async def step_5():
    title("КРОК 5. Ті самі обгортки через add_middleware навколо FastAPI")
    scope, receive, send = fake_server_parts("GET", "/notes/7")
    await fastapi_app(scope, receive, send)      # FastAPI кличемо так само, як hello_app
    print("Дивись: порядок той самий, що в кроці 4. add_middleware = «обгорнути все, що вже є».")
    print("        Тому в main.py останній підключений middleware — найзовнішній.")


async def main():
    await step_1()
    await step_2()
    await step_3()
    await step_4()
    await step_5()


if __name__ == "__main__":
    asyncio.run(main())
