"""
selectors.py — SELECT queries only (no mutations).

Скопійовано з notes_project (там — детальна документація ORM оптимізацій, hello_app/selectors.py).

Урок 40: кеш списку нотаток для API — notes_list_key() і get_user_notes_cached().
Правило з книги (Кешування в Django): кеш читає selector, а скидає service, що змінює дані.
"""
import logging

from django.core.cache import cache
from django.db.models import Count, Q, Prefetch
from django.utils import timezone

from .models import Note, Notebook, Tag, TodoList, TodoItem, ShoppingList, Reminder


def get_user_notes(user, *, archived=False, notebook=None, tag=None, search=None):
    qs = Note.objects.filter(
        user=user, is_archived=archived
    ).select_related('notebook').prefetch_related('tags')

    if notebook is not None:
        qs = qs.filter(notebook=notebook)
    if tag is not None:
        qs = qs.filter(tags=tag)
    if search:
        qs = qs.filter(Q(title__icontains=search) | Q(content__icontains=search))

    return qs.order_by('-is_pinned', '-priority', '-updated_at')


# ── Кеш (урок 40) ───────────────────────────────────────────────────────────────
log = logging.getLogger("hello_app.cache")
NOTES_LIST_TIMEOUT = 60   # секунд; навіть якщо скидання десь забули — старий список живе не довше


def notes_list_key(user_id):
    """Ключ кешу списку нотаток. У ключі — id користувача: у кожного свій список."""
    return f"notes:list:user:{user_id}"


def get_user_notes_cached(user, build):
    """Список нотаток для GET /api/notes/ без фільтрів — з кешу, якщо він там є.

    build(notes) перетворює QuerySet на прості дані (список dict). Кешуємо саме їх,
    а не QuerySet: QuerySet лінивий, і в кеші він тягнув би за собою об'єкти моделей.
    """
    key = notes_list_key(user.pk)
    data = cache.get(key)
    if data is not None:
        log.info("    кеш HIT  %s — база не потрібна", key)
        return data
    log.info("    кеш MISS %s — читаємо з бази і кладемо в кеш на %s с", key, NOTES_LIST_TIMEOUT)
    data = build(get_user_notes(user))
    cache.set(key, data, NOTES_LIST_TIMEOUT)
    return data


def get_note_detail(user, note_id):
    return Note.objects.select_related(
        'notebook', 'user'
    ).prefetch_related(
        'tags',
        Prefetch(
            'reminders',
            queryset=Reminder.objects.filter(
                remind_at__gte=timezone.now()
            ).order_by('remind_at'),
            to_attr='upcoming_reminders'
        )
    ).get(id=note_id, user=user)


def get_pinned_notes(user, limit=5):
    return Note.objects.filter(
        user=user, is_pinned=True, is_archived=False
    ).select_related('notebook').prefetch_related('tags')[:limit]


def get_user_notebooks(user):
    return Notebook.objects.filter(user=user).annotate(
        note_count=Count('notes', filter=Q(notes__is_archived=False))
    ).order_by('-is_default', 'title')


def get_user_tags(user):
    return Tag.objects.filter(user=user).annotate(
        note_count=Count('notes', filter=Q(notes__is_archived=False))
    ).order_by('name')


def get_user_todo_lists(user):
    return TodoList.objects.filter(user=user).annotate(
        total_items=Count('items'),
        done_items=Count('items', filter=Q(items__is_done=True))
    ).order_by('is_completed', '-created_at')


def get_shared_todo_lists(user):
    return TodoList.objects.filter(shared_with=user).annotate(
        total_items=Count('items'),
        done_items=Count('items', filter=Q(items__is_done=True))
    ).select_related('user').order_by('is_completed', '-created_at')


def get_todo_list_detail(user, pk):
    try:
        return TodoList.objects.prefetch_related(
            'items', 'shared_with'
        ).get(Q(user=user) | Q(shared_with=user), pk=pk)
    except TodoList.DoesNotExist:
        return None


def get_user_shopping_lists(user):
    return ShoppingList.objects.filter(user=user).annotate(
        total_items=Count('items'),
        pending_items=Count('items', filter=Q(items__is_purchased=False))
    ).order_by('-created_at')


def get_shared_shopping_lists(user):
    return ShoppingList.objects.filter(shared_with=user).annotate(
        total_items=Count('items'),
        pending_items=Count('items', filter=Q(items__is_purchased=False))
    ).select_related('user').order_by('-created_at')


def get_shopping_list_detail(user, pk):
    try:
        return ShoppingList.objects.prefetch_related(
            'items', 'shared_with'
        ).get(Q(user=user) | Q(shared_with=user), pk=pk)
    except ShoppingList.DoesNotExist:
        return None


def get_pending_reminders():
    return Reminder.objects.filter(
        is_sent=False, remind_at__lte=timezone.now()
    ).select_related('note__user')
