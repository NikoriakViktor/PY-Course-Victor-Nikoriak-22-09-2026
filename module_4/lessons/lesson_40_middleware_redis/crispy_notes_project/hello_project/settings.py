"""
Django settings for crispy_notes_project.

Що нового порівняно з notes_project:
  + crispy_forms      → FormHelper + Layout замість raw widget attrs
  + crispy_bootstrap5 → Bootstrap5 template pack для crispy
  - unfold            → прибрано (акцент цього проєкту — фронтенд, не адмін)
  - django_bootstrap5 → прибрано (crispy заміняє його для форм)

Урок 40: власні middleware (hello_app/middleware.py), LOGGING для їхніх рядків, CACHES (Redis або пам'ять)
і READ_ONLY — див. блоки «урок 40» нижче.

TEMPLATES → DIRS: [BASE_DIR / "templates"]
  → дозволяє шаблонам в templates/ (layouts/, components/) знаходитись поза apps
  → APP_DIRS: True → hello_app/templates/ теж шукається автоматично
"""

import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-crispy-notes-dev-key-change-in-production"

DEBUG = True

ALLOWED_HOSTS = []

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # ── Crispy Forms ────────────────────────────────────────────────────────────
    "crispy_forms",       # core: FormHelper, Layout objects
    "crispy_bootstrap5",  # Bootstrap5 template pack
    # ── REST API (урок 36) ─────────────────────────────────────────────────────────
    "rest_framework",     # Django REST Framework: серіалізатори, ViewSet, роутер
    "drf_spectacular",    # OpenAPI-схема з ViewSet і серіалізаторів
    # ── Debug ────────────────────────────────────────────────────────────────────
    "debug_toolbar",
    # ── Our app ──────────────────────────────────────────────────────────────────
    "hello_app",
]

# ── Crispy Forms Config ──────────────────────────────────────────────────────────
# Tells crispy-forms which HTML/CSS to generate
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

# ── Django REST Framework (урок 36) ──────────────────────────────────────────────
# Вхід — ті самі сесії, що й у HTML-частини (+ Basic для curl/скриптів).
# Без входу API не віддає нічого: нотатки приватні.
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.BasicAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}
SPECTACULAR_SETTINGS = {
    "TITLE": "CrispyNotes API",
    "VERSION": "1.0.0",
    "DESCRIPTION": "REST API нотаток CrispyNotes поверх тих самих selectors і services, що й HTML-сторінки. "
                   "Кожен запит бачить лише нотатки поточного користувача. Увійдіть на сайті "
                   "(/accounts/login/) — Swagger UI на /api/docs/ надсилатиме запити з вашою сесією.",
    "SERVE_INCLUDE_SCHEMA": False,   # сам /api/schema/ у списку ендпоінтів не показуємо
}

# ── Middleware (урок 40) ─────────────────────────────────────────────────────────
# Перший у списку — найзовнішній: бачить запит першим, відповідь — останнім.
# Порядок вбудованих — з документації Django (Middleware ordering):
#   debug_toolbar — якомога раніше (його документація), Session → … → Auth: request.user з'являється
#   лише після SessionMiddleware і AuthenticationMiddleware.
# Наші — В КІНЦІ: їм потрібен request.user, а ProcessTime має бути найближчим до view.
MIDDLEWARE = [
    "debug_toolbar.middleware.DebugToolbarMiddleware", # not product
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # ── наші (hello_app/middleware.py) ──
    "hello_app.middleware.RequestLogMiddleware",    # ──► і ◄──, process_view, process_exception
    "hello_app.middleware.request_id_middleware",   # request.request_id, X-Request-ID (форма-функція)
    "hello_app.middleware.ReadOnlyMiddleware",      # лише з READ_ONLY=1, інакше MiddlewareNotUsed
    "hello_app.middleware.ProcessTimeMiddleware",   # найближчий до view: X-Process-Time
]

# Режим «лише читання» (ReadOnlyMiddleware): READ_ONLY=1 python manage.py runserver
READ_ONLY = os.environ.get("READ_ONLY") == "1"

# ── Кеш (урок 40) ───────────────────────────────────────────────────────────────
# Є REDIS_URL (redis://localhost:6379/0) — кеш у Redis, спільний для всіх процесів сервера.
# Немає — у пам'яті цього процесу (LocMemCache): для навчального runserver досить.
# Що кешуємо і хто скидає — hello_app/selectors.py і services.py.
if os.environ.get("REDIS_URL"):
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.redis.RedisCache",
                          "LOCATION": os.environ["REDIS_URL"]}}
else:
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                          "LOCATION": "crispy-notes"}}

# ── Логи (урок 40) ──────────────────────────────────────────────────────────────
# Рядки middleware і кешу — у консоль runserver, без дати й рівня: лише текст повідомлення.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"plain": {"format": "%(message)s"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "plain"}},
    "loggers": {"hello_app": {"handlers": ["console"], "level": "INFO"}},
}
if "test" in sys.argv:   # python manage.py test: рядки middleware не засмічують вивід тестів
    LOGGING["loggers"]["hello_app"]["level"] = "WARNING"

INTERNAL_IPS = ["127.0.0.1"]

ROOT_URLCONF = "hello_project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # ── DIRS: project-level templates (base.html, layouts/, components/) ──
        # Without this, {% extends 'layouts/dashboard.html' %} would fail!
        # APP_DIRS only searches <app>/templates/, not project root templates/
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,   # also searches hello_app/templates/hello_app/
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                # Sidebar: notebooks + tags available in every template
                "hello_app.context_processors.sidebar_context",
            ],
        },
    },
]

WSGI_APPLICATION = "hello_project.wsgi.application"

# ── Messages → Bootstrap alert variants ─────────────────────────────────────────
from django.contrib.messages import constants as messages_constants
MESSAGE_TAGS = {
    messages_constants.DEBUG:   'secondary',
    messages_constants.INFO:    'info',
    messages_constants.SUCCESS: 'success',
    messages_constants.WARNING: 'warning',
    messages_constants.ERROR:   'danger',
}

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        # SQLITE_PATH (урок 40) — інший файл бази, напр. для ../notes_middleware/requests_client/requests_middleware.py
        "NAME": os.environ.get("SQLITE_PATH", BASE_DIR / "db.sqlite3"),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "uk"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# ── Static files ─────────────────────────────────────────────────────────────────
STATIC_URL = "/static/"
# STATICFILES_DIRS: project-level static/ (custom CSS overrides)
# hello_app/static/ is found automatically via APP_DIRS
STATICFILES_DIRS = [BASE_DIR / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Auth redirects
LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/notes/"
LOGOUT_REDIRECT_URL = "/accounts/login/"
