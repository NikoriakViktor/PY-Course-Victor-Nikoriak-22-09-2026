"""Middleware без Django: від звичайної функції до «цибулі» з кількох шарів (урок 40).

Запуск — без Django і без сервера, звичайним Python:

    python middleware_from_scratch.py

Ідея: те, що потрібно КОЖНОМУ запиту (лог, час, перевірка доступу), не дописують у кожну view,
а виносять в обгортку навколо view. Це наскрізна логіка (cross-cutting concerns).
Нижче — та сама ідея в чотири кроки; Django робить рівно це з рядками списку MIDDLEWARE.
"""
import time


# ── 1. Бізнес-логіка: «view» ─────────────────────────────────────────────────
def view(request):
    print("      view: виконується бізнес-логіка")
    return f"відповідь на {request}"


# ── 2. Middleware-функція: обгортка навколо наступного кроку ──────────────────
# get_response — «що викликати далі» (view або наступний middleware).
# Зовнішня функція викликається ОДИН раз — при збиранні ланцюжка;
# внутрішня (wrapper) — на КОЖЕН запит. wrapper пам'ятає get_response — це замикання (closure).
def logging_middleware(get_response):
    def wrapper(request):
        print("  logging: ДО")
        response = get_response(request)       # ← далі по ланцюжку
        print("  logging: ПІСЛЯ")
        return response
    return wrapper


def auth_middleware(get_response):
    def wrapper(request):
        print("    auth: ДО")
        response = get_response(request)
        print("    auth: ПІСЛЯ")
        return response
    return wrapper


# ── 3. Той самий middleware класом: __init__ — один раз, __call__ — на кожен запит ──
# Завдяки __call__ об'єкт можна викликати як функцію: app(request).
# Саме так виглядають middleware-класи в Django (TimingMiddleware ↔ ProcessTimeMiddleware).
class TimingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response       # «наступний крок» передають ззовні

    def __call__(self, request):
        start = time.perf_counter()
        response = self.get_response(request)
        print(f"   timing: {(time.perf_counter() - start) * 1000:.3f} мс")
        return response


# ── 4. Охоронець: може відповісти сам, не кличучи get_response (short-circuit) ──
def maintenance_middleware(get_response):
    def wrapper(request):
        if request.startswith("POST"):
            print("    maintenance: зміни заборонені → 503, далі не передаємо")
            return "503 Service Unavailable"
        return get_response(request)
    return wrapper


if __name__ == "__main__":
    print("── 1. Один middleware навколо view")
    app = logging_middleware(view)              # збираємо ланцюжок один раз
    print("результат:", app("GET /notes"))

    print("\n── 2. Два middleware: цибуля")
    # Так Django збирає MIDDLEWARE = ["logging", "auth"]: перший у списку — найзовнішній
    app = logging_middleware(auth_middleware(view))
    print("результат:", app("GET /notes"))

    print("\n── 3. Клас з __call__ у тому самому ланцюжку")
    app = logging_middleware(TimingMiddleware(auth_middleware(view)))
    print("результат:", app("GET /notes"))

    print("\n── 4. Охоронець відповідає сам")
    app = logging_middleware(maintenance_middleware(auth_middleware(view)))
    print("результат:", app("GET /notes"))
    print("результат:", app("POST /notes"))

    print("\n── 5. Ланцюжок зі списку — як у Django")
    MIDDLEWARE = [logging_middleware, TimingMiddleware, auth_middleware]
    handler = view
    for middleware in reversed(MIDDLEWARE):     # з кінця: останній обгортає view першим
        handler = middleware(handler)
    print("результат:", handler("GET /notes"))
