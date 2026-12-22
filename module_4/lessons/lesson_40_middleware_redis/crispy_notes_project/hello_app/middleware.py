"""Власні middleware (урок 40) — за документацією Django «Writing your own middleware»:
https://docs.djangoproject.com/en/5.2/topics/http/middleware/#writing-your-own-middleware

Middleware — шар навколо КОЖНОГО запиту: частина «ДО» view, виклик get_response(request), частина «ПІСЛЯ».
Django будує ланцюжок один раз при старті сервера: для кожного рядка MIDDLEWARE викликає
Клас(get_response), де get_response — наступний шар (а для останнього — сам Django, що шукає view).

Порядок у settings.MIDDLEWARE (наші — в кінці, після вбудованих):

    ... AuthenticationMiddleware      → є request.user
    RequestLogMiddleware              → ──► і ◄── у консолі; process_view, process_exception
    request_id_middleware             → request.request_id, заголовок X-Request-ID
    ReadOnlyMiddleware                → лише з READ_ONLY=1: зміни → 503, view не викликається
    ProcessTimeMiddleware             → найближчий до view: заголовок X-Process-Time

Перший у списку — найзовнішній: бачить запит першим, а відповідь — останнім.
"""
import logging
import time
import uuid

from django.conf import settings
from django.core.exceptions import MiddlewareNotUsed
from django.http import JsonResponse

# Друкуємо через logging, а не print: куди і в якому вигляді — вирішує LOGGING у settings.py.
log = logging.getLogger("hello_app.middleware")


class RequestLogMiddleware:
    """Рядки ──► (запит прийшов) і ◄── (відповідь пішла) з часом усього шляху.

    Стоїть ПІСЛЯ AuthenticationMiddleware, тому вже бачить request.user.
    Показує ще два хуки з документації: process_view і process_exception.
    """

    def __init__(self, get_response):
        # Один раз при старті сервера (не на кожен запит!)
        self.get_response = get_response

    def __call__(self, request):
        # ── ДО: запит іде всередину ──
        user = request.user.username if request.user.is_authenticated else "анонім"
        log.info("──► %s %s  (%s)", request.method, request.get_full_path(), user)
        start = time.perf_counter()

        response = self.get_response(request)          # ← решта middleware, пошук view, сама view

        # ── ПІСЛЯ: відповідь іде назовні ──
        ms = (time.perf_counter() - start) * 1000
        log.info("◄── %s %s %s · %.1f мс", response.status_code, request.method, request.path, ms)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        """Django вже знайшов view за urls.py, але ще не викликав її.

        Повернути None — «продовжуй». Повернути HttpResponse — view не викличеться.
        """
        # Для класу-view (LoginView, NoteViewSet) as_view() повертає функцію з назвою «view»,
        # а сам клас кладе в атрибут view_class — беремо назву класу.
        view_class = getattr(view_func, "view_class", None)
        name = view_class.__name__ if view_class else view_func.__name__
        actions = getattr(view_func, "actions", None)  # DRF ViewSet: {'get': 'list', 'post': 'create'}
        if actions and request.method.lower() in actions:
            name = f"{name}.{actions[request.method.lower()]}"
        log.info("  process_view: далі буде view %s%s", name, f" {view_kwargs}" if view_kwargs else "")
        return None

    def process_exception(self, request, exception):
        """View кинула виняток. Повернути None — Django сам зробить відповідь 500."""
        log.info("  process_exception: %s: %s", type(exception).__name__, exception)
        return None


def request_id_middleware(get_response):
    """Номер запиту — у request.request_id і в заголовок X-Request-ID.

    Друга форма з документації — функція-фабрика: зовнішня функція викликається один раз
    при старті (як __init__), внутрішня — на кожен запит (як __call__).
    """

    def middleware(request):
        # ── ДО ──
        # Клієнт прислав свій номер — беремо його (запит можна простежити через кілька сервісів)
        request.request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:8]
        log.info("  request_id: ДО — номер запиту %s", request.request_id)

        response = get_response(request)

        # ── ПІСЛЯ ──
        response["X-Request-ID"] = request.request_id
        log.info("  request_id: ПІСЛЯ — дописали X-Request-ID")
        return response

    return middleware


class ReadOnlyMiddleware:
    """Режим «лише читання» на час обслуговування: зміни → 503, view навіть не викликається.

    Вмикається змінною середовища READ_ONLY=1 (settings.READ_ONLY). Без неї __init__ кидає
    MiddlewareNotUsed — і Django ВИКИДАЄ цей шар з ланцюжка: на запити він не витрачає нічого.
    """

    SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
    ALWAYS_ALLOWED = ("/accounts/login/", "/accounts/logout/")   # увійти й вийти можна завжди

    def __init__(self, get_response):
        if not settings.READ_ONLY:
            raise MiddlewareNotUsed("READ_ONLY вимкнено")
        self.get_response = get_response

    def __call__(self, request):
        if request.method not in self.SAFE_METHODS and request.path not in self.ALWAYS_ALLOWED:
            log.info("  read_only: %s заборонено — відповідаємо 503 самі, view не викликається", request.method)
            return JsonResponse({"detail": "Сервіс у режимі лише читання. Спробуйте пізніше."}, status=503,
                                json_dumps_params={"ensure_ascii": False})   # кирилиця як є, без \uXXXX
        log.info("  read_only: %s — пропускаємо далі", request.method)
        return self.get_response(request)


class ProcessTimeMiddleware:
    """Заголовок X-Process-Time: скільки мілісекунд працювали шари ГЛИБШЕ за цей (view, ORM, DRF).

    Останній у MIDDLEWARE → найближчий до view: зовнішні middleware в цей час не входять.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        log.info("  process_time: ДО — запускаємо секундомір")
        start = time.perf_counter()
        response = self.get_response(request)
        ms = (time.perf_counter() - start) * 1000
        response["X-Process-Time"] = f"{ms:.1f}ms"
        log.info("  process_time: ПІСЛЯ — %.1f мс, дописали X-Process-Time", ms)
        return response
