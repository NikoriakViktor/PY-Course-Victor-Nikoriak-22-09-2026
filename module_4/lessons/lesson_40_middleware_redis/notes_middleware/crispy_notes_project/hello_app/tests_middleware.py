"""Тести middleware і кешу (урок 40).

    python manage.py test hello_app.tests_middleware
"""
from django.contrib.auth.models import User
from django.core.cache import cache
from django.db import connection
from django.http import HttpResponse
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import path

from . import services


def boom(request):
    return HttpResponse(1 / 0)                 # ZeroDivisionError — view «падає»


urlpatterns = [path("boom/", boom)]          # для тесту винятку: ROOT_URLCONF=hello_app.tests_middleware


class MiddlewareTests(TestCase):
    def setUp(self):
        cache.clear()
        self.olena = User.objects.create_user("olena", password="pass-12345")
        services.create_note(user=self.olena, title="Вивчити middleware")
        self.client.force_login(self.olena)    # сесія: її бачить і Django-middleware, і DRF

    def test_headers_on_every_response(self):
        for url in ["/api/notes/", "/nope/"]:  # 200 і 404 — заголовки однаково є
            response = self.client.get(url)
            self.assertRegex(response["X-Request-ID"], r"^[0-9a-f]{8}$")
            self.assertRegex(response["X-Process-Time"], r"^\d+\.\dms$")

    def test_client_request_id_is_kept(self):
        response = self.client.get("/api/notes/", headers={"X-Request-ID": "taras-42"})
        self.assertEqual(response["X-Request-ID"], "taras-42")

    def test_onion_order(self):
        with self.assertLogs("hello_app.middleware", "INFO") as logs:
            self.client.get("/api/notes/")
        lines = [line.split(":", 2)[2].strip() for line in logs.output]
        self.assertTrue(lines[0].startswith("──► GET /api/notes/  (olena)"))
        self.assertEqual(lines[1:4], ["request_id: ДО — номер запиту " + lines[1].rsplit(" ", 1)[1],
                                      "process_time: ДО — запускаємо секундомір",
                                      "process_view: далі буде view NoteViewSet.list"])
        self.assertTrue(lines[4].startswith("process_time: ПІСЛЯ"))
        self.assertEqual(lines[5], "request_id: ПІСЛЯ — дописали X-Request-ID")
        self.assertTrue(lines[6].startswith("◄── 200 GET /api/notes/"))

    @override_settings(ROOT_URLCONF="hello_app.tests_middleware")
    def test_view_exception_still_passes_after_parts(self):
        self.client.raise_request_exception = False
        with self.assertLogs("hello_app.middleware", "INFO") as logs:
            response = self.client.get("/boom/")
        self.assertEqual(response.status_code, 500)
        self.assertIn("X-Request-ID", response)        # «ПІСЛЯ» виконалось, хоча view впала
        self.assertIn("X-Process-Time", response)
        self.assertTrue(any("process_exception: ZeroDivisionError" in line for line in logs.output))

    def test_read_only_is_off_by_default(self):
        response = self.client.post("/api/notes/", {"title": "Нова"}, content_type="application/json")
        self.assertEqual(response.status_code, 201)     # MiddlewareNotUsed: шару в ланцюжку немає

    @override_settings(READ_ONLY=True)
    def test_read_only_blocks_changes(self):
        response = self.client.post("/api/notes/", {"title": "Нова"}, content_type="application/json")
        self.assertEqual(response.status_code, 503)
        self.assertIn("X-Request-ID", response)        # зовнішні шари бачать і цю відповідь
        self.assertNotIn("X-Process-Time", response)   # ProcessTime глибше — до нього запит не дійшов
        self.assertEqual(self.client.get("/api/notes/").status_code, 200)


class NotesListCacheTests(TestCase):
    def setUp(self):
        cache.clear()   # кеш, на відміну від тестової БД, між тестами не відкочується
        self.olena = User.objects.create_user("olena", password="pass-12345")
        self.note = services.create_note(user=self.olena, title="Перша")
        self.client.force_login(self.olena)

    def note_queries(self):
        with CaptureQueriesContext(connection) as ctx:
            data = self.client.get("/api/notes/").json()
        return data, [q["sql"] for q in ctx.captured_queries if "hello_app_note" in q["sql"]]

    def test_second_request_skips_database(self):
        _, first = self.note_queries()
        _, second = self.note_queries()
        self.assertTrue(first)                 # MISS: SELECT ... FROM hello_app_note
        self.assertEqual(second, [])           # HIT: нотатки з кешу

    def test_service_forgets_list(self):
        self.note_queries()
        services.toggle_pin_note(self.note)    # service змінив нотатку → cache.delete
        data, queries = self.note_queries()
        self.assertTrue(queries)
        self.assertTrue(data[0]["is_pinned"])

    def test_each_user_has_own_list(self):
        self.note_queries()
        bob = User.objects.create_user("bob", password="pass-12345")
        self.client.force_login(bob)
        data, _ = self.note_queries()
        self.assertEqual(data, [])             # ключ з user.pk: список Олени Боб не бачить
