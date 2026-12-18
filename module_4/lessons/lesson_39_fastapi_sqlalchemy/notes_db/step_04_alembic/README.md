# Крок 4. Міграції Alembic: змінюємо таблицю, не втрачаючи нотаток

> Частина [`notes_db`](../README.md). [← Крок 3](../step_03_orm/README.md) · [Карта кроків](../README.md) · [Далі: `news_hub` →](../../news_hub/README.md)

**Що нового порівняно з [кроком 3](../step_03_orm/README.md):** у нотатки додається поле `content` (текст нотатки). Таблицю тепер створюють і змінюють **міграції** Alembic — файли в `migrations/versions/`. Сервер таблиць не створює: спершу `alembic upgrade head`, як `migrate` у Django.

**Що не змінилось:** `routers/notes.py` і `storage.py` — ні символу. Нове поле пройшло крізь них само: `data.model_dump()` і `setattr` не знають назв полів.

## Проблема: база вже є, а схема змінилась

У базі вже лежать нотатки. Ми хочемо додати колонку `content`. У кроці 3 ти бачив: `create_all` існуючу таблицю **не змінює**. Видалити `notes.db` і створити заново? На своєму комп'ютері — можна. На сервері, де нотатки користувачів, — ні.

> **🔮 Подумай.** Ти й колега працюєте над одним проєктом. Ти додав колонку, колега — ще одну. Як кожна база (твоя, колеги, на сервері) дізнається, які зміни вже застосовано, а які — ні?
>
> <details><summary>Відповідь</summary>
>
> Потрібен **журнал змін** схеми, що лежить у репозиторії поруч з кодом: «зміна 1 — створити таблицю», «зміна 2 — додати колонку». А база має пам'ятати, на якій зміні вона зараз. Тоді команда «онови до останньої» застосує лише відсутні зміни.
>
> Це і є **міграції**. У Django — `migrations/0001_initial.py` і таблиця `django_migrations`. В Alembic — `migrations/versions/0001_...py` і таблиця `alembic_version`.
> </details>

## Файли

| Файл | Що в ньому |
|---|---|
| `alembic.ini` | **новий**: налаштування Alembic (команди — у коментарі вгорі) |
| `migrations/env.py` | **новий**: як підключитись до бази (`DATABASE_URL`) і де опис таблиць (`Base.metadata`) |
| `migrations/versions/0001_create_notes_table.py` | **нова** міграція: таблиця `notes` + три перші нотатки |
| `migrations/versions/0002_add_note_content.py` | **нова** міграція: колонка `content` |
| `notes_app/tables.py` | + поле `content` |
| `notes_app/schemas.py` | + `content` у `NoteCreate`, `NoteUpdate`, `Note` |
| `notes_app/db.py` | без `create_all` і перших нотаток; перевірка, що таблиця є |
| `tests/conftest.py` | **новий**: перед кожним тестом — `alembic upgrade head` для тестової бази |
| `requirements.txt` | + `alembic` |

## Запуск

З папки `step_04_alembic`:

```bash
pip install -r requirements.txt
```

```bash
alembic upgrade head
```

```bash
uvicorn notes_app.main:app --reload
```

Без `alembic upgrade head` сервер не стартує і підказує, що робити:

```text
RuntimeError: У базі немає таблиці notes. Спершу виконай з папки step_04_alembic: alembic upgrade head
ERROR:    Application startup failed. Exiting.
```

## 1. Як з'явились файли Alembic

Один раз, на початку, з папки проєкту:

```bash
alembic init migrations
```

Команда створила `alembic.ini` і папку `migrations/`. У `migrations/env.py` змінено три речі (позначені `★` у файлі):

```python
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///notes.db")   # ★ та сама адреса, що в застосунку
target_metadata = Base.metadata                                       # ★ з tables.py: опис усіх таблиць
context.configure(..., render_as_batch=True)                          # ★ SQLite не вміє більшість ALTER TABLE
```

`target_metadata` — головне: так Alembic **бачить класи таблиць** і може порівняти їх з базою.

## 2. Перша міграція: таблиця з кроку 3

Поки в `NoteRow` ще не було `content`, на порожній базі:

```bash
alembic revision --autogenerate -m "create notes table" --rev-id 0001
```

```text
INFO  [alembic.autogenerate.compare.tables] Detected added table 'notes'
Generating .../migrations/versions/0001_create_notes_table.py ...  done
```

Alembic порівняв `Base.metadata` з порожньою базою, побачив нову таблицю і **написав** міграцію:

```python
def upgrade() -> None:
    op.create_table('notes',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('title', sa.String(length=100), nullable=False),
    sa.Column('done', sa.Boolean(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    # Дописано руками: перші нотатки (autogenerate бачить лише схему, дані він не пише)
    notes = sa.table('notes', sa.column('title', sa.String), sa.column('done', sa.Boolean))
    op.bulk_insert(notes, [...])


def downgrade() -> None:
    op.drop_table('notes')
```

Кожна міграція має дві функції: `upgrade` — вперед, `downgrade` — назад.

## 3. Нове поле — друга міграція

Додаємо поле в клас:

```python
# tables.py
content: Mapped[str] = mapped_column(Text, default="", server_default="")
```

і просимо Alembic знайти різницю між класами і базою:

```bash
alembic revision --autogenerate -m "add note content" --rev-id 0002
```

```text
INFO  [alembic.autogenerate.compare.tables] Detected added column 'notes.content'
Generating .../migrations/versions/0002_add_note_content.py ...  done
```

```python
def upgrade() -> None:
    with op.batch_alter_table('notes', schema=None) as batch_op:
        batch_op.add_column(sa.Column('content', sa.Text(), server_default='', nullable=False))


def downgrade() -> None:
    with op.batch_alter_table('notes', schema=None) as batch_op:
        batch_op.drop_column('content')
```

> **🔮 Подумай.** Навіщо `server_default=""`, якщо вже є `default=""`?
>
> <details><summary>Відповідь</summary>
>
> `default=""` — значення, яке підставляє **Python** (SQLAlchemy), коли ти створюєш новий `NoteRow`. А в таблиці вже лежать три нотатки, для яких Python нічого не підставляв. Колонка `NOT NULL` без значення для них — помилка. `server_default=""` записується **в саму базу** (`DEFAULT ''`): база заповнить нею існуючі рядки під час міграції.
>
> Django в такому випадку питає під час `makemigrations`: «Provide a one-off default now».
> </details>

**Autogenerate — чернетка, а не істина.** Він бачить нові таблиці й колонки, але не бачить, наприклад, перейменування (для нього це «видалити стару колонку + додати нову» — з втратою даних). Міграцію завжди **читають** перед комітом.

## 4. Застосувати й подивитись

Справжній вивід на свіжій базі:

```text
$ alembic current

$ alembic upgrade 0001
INFO  [alembic.runtime.migration] Running upgrade  -> 0001, create notes table
$ alembic current
0001
$ alembic upgrade head
INFO  [alembic.runtime.migration] Running upgrade 0001 -> 0002, add note content
$ alembic history
0001 -> 0002 (head), add note content
<base> -> 0001, create notes table
$ alembic current
0002 (head)
```

Яку версію має база, Alembic зберігає в ній самій — у таблиці `alembic_version` (один рядок: `0002`). Тому `upgrade head` на базі, яка вже на `0001`, виконає **лише** `0002`.

Побачити SQL міграції, не виконуючи її:

```text
$ alembic upgrade 0001:0002 --sql
-- Running upgrade 0001 -> 0002

ALTER TABLE notes ADD COLUMN content TEXT DEFAULT '' NOT NULL;

UPDATE alembic_version SET version_num='0002' WHERE alembic_version.version_num = '0001';
```

Як `python manage.py sqlmigrate` у Django.

## 5. Нове поле — в API

`schemas.py`: поле `content` у трьох моделях. Роутер і сховище не змінились. Справжній лог:

```text
──► POST /notes   тіло: {"title": "Купити хліб", "content": "Житній, половинку"}
    залежність get_session: відкрили сесію
    ендпоінт create_note(note=NoteCreate(title='Купити хліб', done=False, content='Житній, половинку'))
    SQL  INSERT INTO notes (title, done, content) VALUES (?, ?, ?)   параметри: ('Купити хліб', 0, 'Житній, половинку')
    SQL  COMMIT
    SQL  SELECT notes.id, notes.title, notes.done, notes.content FROM notes WHERE notes.id = ?   параметри: (4,)
◄── 201 POST /notes · 20.3 мс

──► PATCH /notes/4   тіло: {"content": "Житній, цілий"}
    ...
    SQL  UPDATE notes SET content=? WHERE notes.id = ?   параметри: ('Житній, цілий', 4)
    SQL  COMMIT
```

Стара нотатка `GET /notes/1` → `{"id": 1, "title": "Купити молоко", "done": false, "content": ""}`: значення з `server_default`.

## Що спробувати

1. Видали `notes.db` і запусти сервер без міграцій — прочитай підказку. Потім `alembic upgrade head`.
2. `alembic downgrade -1` → `alembic current` → `GET /notes` (помилка: моделі чекають `content`, а колонки вже немає) → `alembic upgrade head`.
3. Додай поле `priority: Mapped[int] = mapped_column(default=1, server_default="1")` у `NoteRow`, згенеруй міграцію `0003` і **прочитай** її, перш ніж застосувати. Потім додай `priority` у моделі `schemas.py` і перевір у `/docs`.
4. Відкрий `notes.db` у PyCharm і знайди таблицю `alembic_version`.
5. `alembic upgrade head --sql` — увесь SQL усіх міграцій.

## Django ↔ FastAPI

| Що | Django | Alembic |
|---|---|---|
| підготувати міграції | вбудовано | `alembic init migrations` + `env.py` (один раз) |
| створити міграцію з моделей | `python manage.py makemigrations` | `alembic revision --autogenerate -m "..."` |
| застосувати | `python manage.py migrate` | `alembic upgrade head` |
| що вже застосовано | `python manage.py showmigrations` | `alembic current`, `alembic history` |
| SQL міграції | `python manage.py sqlmigrate app 0002` | `alembic upgrade 0001:0002 --sql` |
| відкотити | `python manage.py migrate app 0001` | `alembic downgrade 0001` або `-1` |
| де зберігається стан | таблиця `django_migrations` | таблиця `alembic_version` |
| дані в міграції | `RunPython` | `op.bulk_insert`, `op.execute` |

## Документація простими словами

- Alembic (англійською): [туторіал](https://alembic.sqlalchemy.org/en/latest/tutorial.html) — `init`, `revision`, `upgrade`, `downgrade`, `current`, `history`; [autogenerate](https://alembic.sqlalchemy.org/en/latest/autogenerate.html) — що він бачить, а [що ні](https://alembic.sqlalchemy.org/en/latest/autogenerate.html#what-does-autogenerate-detect-and-what-does-it-not-detect); [batch-режим для SQLite](https://alembic.sqlalchemy.org/en/latest/batch.html); [SQL без виконання (`--sql`)](https://alembic.sqlalchemy.org/en/latest/offline.html).
- SQLAlchemy: [`server_default`](https://docs.sqlalchemy.org/en/20/core/defaults.html#server-invoked-ddl-explicit-default-expressions) — значення за замовчуванням у самій базі.
- FastAPI: офіційний туторіал створює таблиці через `create_all` і окремо радить міграції для справжніх проєктів — [SQL (реляційні) бази даних](https://fastapi.tiangolo.com/tutorial/sql-databases/).
- Django: [міграції](https://docs.djangoproject.com/en/5.2/topics/migrations/) — для порівняння.

## Тести

```bash
pytest -q
```

`tests/conftest.py`: перед кожним тестом — свій файл бази і `command.upgrade(Config("alembic.ini"), "head")`, тобто ті самі міграції, що й для справжньої бази. `test_migrations_up_and_down` відкочує `0002` і накочує знову; `test_no_table_gives_hint` перевіряє підказку без міграцій.

## У книзі

[11. Міграції Alembic](https://nikoriakviktor.github.io/news_hub/notes_tutorial/11_migrations/) — цей крок як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

Ти пройшов шлях від словника до бази з міграціями. Та сама будова у більшому проєкті — [`news_hub`](../../news_hub/README.md): асинхронний SQLAlchemy, PostgreSQL, `ON CONFLICT`, сесія і транзакція на запит. Як читати його після нотаток — на [карті](../README.md#далі-news_hub).

**Наступний урок:** ті самі нотатки обростають тим, що обгортає кожен запит, — middleware, кеш у Redis і rate limit, з порівнянням з Django: [`lesson_40_middleware_redis/notes_middleware`](../../../lesson_40_middleware_redis/notes_middleware/README.md).
