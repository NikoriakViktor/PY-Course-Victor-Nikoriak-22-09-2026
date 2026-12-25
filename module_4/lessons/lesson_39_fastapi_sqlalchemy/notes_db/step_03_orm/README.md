# Крок 3. ORM: таблиця — це клас, рядок — це об'єкт

> Частина [`notes_db`](../README.md). [← Крок 2](../step_02_engine_text/README.md) · [Карта кроків](../README.md) · [Крок 4 →](../step_04_alembic/README.md)

**Що нового порівняно з [кроком 2](../step_02_engine_text/README.md):** SQL більше не пишемо. Таблиця `notes` описана **класом** `NoteRow` (`tables.py`), запити — методами Python `select(...)`, рядки — **об'єктами**. Це **ORM** (Object-Relational Mapping) — те, що ти знаєш з Django: `models.py` і `Note.objects`.

**Що не змінилось:** `routers/notes.py` — ні символу. У `schemas.py` — один рядок: `from_attributes=True`.

## Проблема: рядки замість об'єктів

У кроках 1–2 кожен метод сховища — це текст SQL, а кожен результат — рядок, який треба руками перекласти в `Note`. Додай нове поле — і переписуй `CREATE TABLE`, кожен `SELECT`, кожен `INSERT`, `row_to_note`.

> **🔮 Подумай.** Ти вже бачив, як цю проблему розв'язує Django. Як там описують таблицю і як отримують нотатки?
>
> <details><summary>Відповідь</summary>
>
> Таблиця — клас у `models.py`: `class Note(models.Model): title = models.CharField(...)`. Нотатки — `Note.objects.filter(done=False)`, і повертаються не рядки, а **об'єкти** `Note` з атрибутами `note.title`. SQL Django складає сам.
>
> SQLAlchemy ORM — те саме для будь-якого Python-проєкту, не лише Django.
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `notes_app/tables.py` | **новий**: `Base` і `NoteRow` — таблиця `notes` як клас |
| `notes_app/db.py` | `create_all` замість `CREATE TABLE`; `get_session` (сесія ORM) замість `get_connection` |
| `notes_app/storage.py` | `select(NoteRow)`, `session.get/add/delete/commit` замість тексту SQL |
| `notes_app/schemas.py` | `Note`: `model_config = ConfigDict(from_attributes=True)` |
| `tests/test_main.py` | + тест `from_attributes` |

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `step_03_orm` (бібліотеки ті самі, що в кроці 2):


2. Перейти у WSL:  
```bash
cd /mnt/c/Users/victo/PycharmProjects/PY-Course-Victor-Nikoriak-22-09-2026/module_4/lessons/lesson_39_fastapi_sqlalchemy/notes_db/step_03_orm                                                    
python3 -m venv ~/.venvs/notes                                                                                                                                                                   
source ~/.venvs/notes/bin/activate                                                                                                                                                               
pip install -r requirements.txt                                                                                                                                                                  
fastapi dev --port 8001 
```
                                                                                                                                                                         

```bash
fastapi dev
```

## 1. Клас = таблиця

```python
# tables.py
class Base(DeclarativeBase):
    """Спільний предок усіх таблиць."""


class NoteRow(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    done: Mapped[bool] = mapped_column(default=False)
```

Поруч — те саме в Django:

```python
# Django: hello_app/models.py (спрощено)
class Note(models.Model):
    title = models.CharField(max_length=100)
    done = models.BooleanField(default=False)
```

| Що | Django | SQLAlchemy |
|---|---|---|
| предок | `models.Model` | свій `Base(DeclarativeBase)` |
| назва таблиці | автоматично: `hello_app_note` | явно: `__tablename__ = "notes"` |
| `id` | додається сам | пишемо явно: `primary_key=True` |
| рядок до 100 символів | `CharField(max_length=100)` | `Mapped[str]` + `String(100)` |
| bool з замовчуванням | `BooleanField(default=False)` | `Mapped[bool]` + `default=False` |
| може бути порожнім | `null=True` | `Mapped[str \| None]` — тип вирішує `NULL` / `NOT NULL` |

`Mapped[...]` — анотація типу, як у Pydantic: SQLAlchemy з неї бере тип колонки і чи може вона бути `NULL`. А редактор знає, що `row.title` — це `str`.

**`NoteRow` ≠ `Note`.** Це два різні класи з різною роботою:

| | `NoteRow` (`tables.py`) | `Note` (`schemas.py`) |
|---|---|---|
| бібліотека | SQLAlchemy | Pydantic |
| описує | як дані **лежать у базі** | що клієнт **отримує в JSON** |
| Django-аналог | модель `models.Model` | серіалізатор DRF |

Сьогодні поля однакові. Завтра в таблиці з'явиться `user_id` чи `password_hash`, якого клієнт бачити не повинен, — і саме тому класів два.

## 2. Таблиця з класу: `create_all`

```python
Base.metadata.create_all(engine)       # CREATE TABLE для кожного класу, якого ще немає в базі
```

У консолі видно, який SQL склав SQLAlchemy з класу (справжній лог):

```text
    SQL  PRAGMA main.table_info("notes")
    SQL  PRAGMA temp.table_info("notes")
    SQL  CREATE TABLE notes ( id INTEGER NOT NULL, title VARCHAR(100) NOT NULL, done BOOLEAN NOT NULL, PRIMARY KEY (id) )
    SQL  COMMIT
```

Спершу SQLAlchemy перевіряє, чи таблиця вже є (`PRAGMA table_info`), і лише тоді створює.

> **🔮 Подумай.** Таблиця вже є, а ти додав у `NoteRow` нове поле. Що зробить `create_all`?
>
> <details><summary>Відповідь</summary>
>
> **Нічого.** `create_all` створює лише таблиці, яких немає; змінювати існуючі він не вміє. Нова колонка в базі не з'явиться, і перший же `SELECT` впаде з помилкою «no such column». Для змін схеми потрібні **міграції** — [крок 4](../step_04_alembic/README.md). Як `makemigrations` / `migrate` у Django.
> </details>

## 3. Сесія: робоче місце з об'єктами

```python
def get_session(engine: EngineDep) -> Iterator[Session]:      # НА КОЖЕН запит
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]
```

Так само це зроблено в [офіційному туторіалі FastAPI](https://fastapi.tiangolo.com/tutorial/sql-databases/#create-a-session-dependency): engine один, сесія — залежність з `yield` на кожен запит.

**Сесія** (`Session`) — «робоче місце»: ти кладеш у неї нові об'єкти (`add`), змінюєш атрибути завантажених, позначаєш на видалення (`delete`), а `commit()` перетворює все це на `INSERT`, `UPDATE`, `DELETE` і зберігає однією транзакцією. Закрив сесію без `commit()` — зміни відкотились.

### `sessionmaker`: фабрика сесій

Коли налаштувань сесії стає більше, їх задають один раз у фабриці ([`../engine_basics/05_sessionmaker.py`](../engine_basics/05_sessionmaker.py)):

```python
SessionLocal = sessionmaker(sync_engine, expire_on_commit=False)          # фабрика: створюється один раз
AsyncSessionLocal = async_sessionmaker(async_engine, expire_on_commit=False)


def get_session() -> Iterator[Session]:
    with SessionLocal() as session:          # нова сесія на кожен запит
        yield session
```

Ендпоінт `GET /factory` показує, що фабрика дає ту саму `Session`, лише з іншими налаштуваннями ([`sessionmaker_sqlite.txt`](../engine_basics/expected_output/sessionmaker_sqlite.txt)):

```text
──► GET /factory
◄── 200 · SQL-запитів: 0
    {
      "Session(engine)": "Session",
      "SessionLocal()": "Session",
      "expire_on_commit": {"Session(engine)": true, "SessionLocal()": false}
    }
```

Різниця видно в журналі: `POST /notes` через `SessionLocal` — 1 SQL, а `POST /notes/plain` через `Session(engine)` після `commit()` ще раз читає нотатку (`expire_on_commit=True`) — 2 SQL:

```text
──► POST /notes/plain   тіло: {"title": "Вивчити FastAPI"}
    SQL  BEGIN (implicit)
    SQL  INSERT INTO notes (title) VALUES (?)
    SQL  [cached since 0.02641s ago] ('Вивчити FastAPI',)
    SQL  COMMIT
    SQL  BEGIN (implicit)
    SQL  SELECT notes.id, notes.title 
         FROM notes 
         WHERE notes.id = ?
    SQL  [generated in 0.00024s] (2,)
    SQL  ROLLBACK
◄── 201 · SQL-запитів: 2
```

Пастка — одне ім'я для фабрики і сесії:

```python
session = sessionmaker(sync_engine)
with session() as session:              # після цього рядка session — вже сесія, а не фабрика
    pass


def get_session_module_name() -> Iterator[Session]:
    with session() as s:                # session тут — сесія з рядка вище, а не фабрика
        yield s


def get_session_same_name() -> Iterator[Session]:
    with session() as session:          # Python бачить присвоєння → session у функції локальна, ще порожня
        yield session
```

```text
──► GET /a
    помилка в ендпоінті: TypeError: 'Session' object is not callable
◄── 500 · SQL-запитів: 0
    Internal Server Error

──► GET /b
    помилка в ендпоінті: UnboundLocalError: cannot access local variable 'session' where it is not associated with a value
◄── 500 · SQL-запитів: 0
    Internal Server Error
```

Залежність ламається на кожному запиті, а не один раз під час старту.

Фабрику називають `SessionLocal` або `session_factory`.

### Варіанти колонок: `Enum`, час, `NULL`, `Annotated`

Скрипти [`../engine_basics/06_column_variants.py`](../engine_basics/06_column_variants.py) і [`07_annotated.py`](../engine_basics/07_annotated.py) запущено на PostgreSQL 16 і SQLite. Кожен варіант колонки — окремий ендпоінт, і в журналі видно, хто відмовляє погане значення: Pydantic, база чи ніхто. Виводи: [`column_variants_pg.txt`](../engine_basics/expected_output/column_variants_pg.txt), [`column_variants_sqlite.txt`](../engine_basics/expected_output/column_variants_sqlite.txt), [`annotated_pg.txt`](../engine_basics/expected_output/annotated_pg.txt), [`annotated_sqlite.txt`](../engine_basics/expected_output/annotated_sqlite.txt).

**`choices` → чотири варіанти** на `repeat_pattern` з Django-моделі `Reminder`:

| | Django `choices` | `String` + `CHECK` | `Mapped[Enum]` | `Enum` + `values_callable` | `Enum(native_enum=False, create_constraint=True)` |
|---|---|---|---|---|---|
| у базі після `DAILY` | `'daily'` | `'daily'` | **`'DAILY'`** (ім'я) | `'daily'` | `'daily'` |
| PostgreSQL не прийме `'yearly'` | ні | так | так (`CREATE TYPE … AS ENUM`) | так | так |
| SQLite не прийме `'yearly'` | ні | так | **ні** — падає читання: `LookupError` | **ні** | так |

У FastAPI перший шар захисту — схема: `repeat_pattern: RepeatPattern` у Pydantic-моделі відповідає 422 ще до бази. Схема без `Enum` пропускає `'yearly'` до `INSERT`, і тоді відмовляє база (застосунок ловить `IntegrityError` / `DataError` і відповідає 422). А сирий SQL на SQLite проходить, і падає вже наступний `GET`:

```text
──► POST /reminders/r2/raw-sql
    SQL  BEGIN (implicit)
    SQL  INSERT INTO r2_enum (repeat_pattern) VALUES ('yearly')
    SQL  [generated in 0.00017s] ()
    SQL  COMMIT
◄── 201 · SQL-запитів: 1
    {"записано": "yearly"}

──► GET /reminders/r2
    SQL  BEGIN (implicit)
    SQL  SELECT r2_enum.id, r2_enum.repeat_pattern 
         FROM r2_enum ORDER BY r2_enum.id
    SQL  [generated in 0.00020s] ()
    SQL  ROLLBACK
    помилка в ендпоінті: LookupError: 'yearly' is not among the defined enum values. Enum name: repeatpattern. Possible values: NONE, DAILY, WEEKLY
◄── 500 · SQL-запитів: 1
    Internal Server Error
```

На PostgreSQL той самий `POST /reminders/r2/raw-sql` отримує 422 з `"InvalidTextRepresentation: invalid input value for enum repeatpattern: \"yearly\""`.

Нове значення (`'monthly'`) Alembic autogenerate **не бачить** (`autogenerate бачить змін: 0 []`) ні в `Enum`, ні в `CHECK`. Міграцію пишуть руками: `op.execute("ALTER TYPE … ADD VALUE 'monthly'")`.

**`created_at` — п'ять варіантів**, PostgreSQL, пояс сесії `Europe/Kyiv` (T1 — `TIMEZONE('utc', now())`, T2 — `func.now()` без поясу, T3 — `DateTime(timezone=True)` + `func.now()`):

```text
──► POST /times/t1
◄── 201 · SQL-запитів: 2
    {"created_at": "2026-12-20T21:09:41.114618", "repr": "datetime.datetime(2026, 12, 20, 21, 9, 41, 114618)"}

──► POST /times/t2
◄── 201 · SQL-запитів: 2
    {"created_at": "2026-12-20T23:09:41.123792", "repr": "datetime.datetime(2026, 12, 20, 23, 9, 41, 123792)"}

──► POST /times/t3
◄── 201 · SQL-запитів: 2
    {
      "created_at": "2026-12-20T23:09:41.132795+02:00",
      "repr": "datetime.datetime(2026, 12, 20, 23, 9, 41, 132795, tzinfo=zoneinfo.ZoneInfo(key='Europe/Kyiv'))"
    }
```

(рядки `SQL` між запитом і відповіддю тут прибрано). T1 — UTC без поясу, T2 — київський час без поясу: у JSON обидва без `+02:00`, і клієнт не знає, який це час. T3 — як Django з `USE_TZ = True`. На SQLite `POST /times/t1` дає 500: `OperationalError: (sqlite3.OperationalError) unknown function: TIMEZONE()`. А `now()` у PostgreSQL — час **початку транзакції**.

**`NULL`:** `Mapped[Optional[int]]`, `Mapped[int | None]` і `mapped_column(nullable=True)` дають однакову колонку `INTEGER`; без них — `INTEGER NOT NULL`.

**`Annotated` для колонок** — той самий, що в FastAPI:

```python
intpk = Annotated[int, mapped_column(primary_key=True)]
created_at = Annotated[datetime.datetime, mapped_column(server_default=func.now())]

class Note(Base):
    id: Mapped[intpk]
    created_at: Mapped[created_at]
```

`datetime.datetime.utcnow` у шаблонах на Python 3.12 дає попередження і час без поясу:

```text
──► POST /reminders
    ...
◄── 201 · SQL-запитів: 1
    {"remind_at": "2026-12-20T21:09:44.140834", "repr": "datetime.datetime(2026, 12, 20, 21, 9, 44, 140834)"}
    DeprecationWarning: datetime.datetime.utcnow() is deprecated and scheduled for removal in a future version. Use timezone-aware objects to represent datetimes in UTC: datetime.datetime.now(datetime.UTC).
```

Замість нього пиши `datetime.datetime.now(datetime.UTC)` (з `DateTime(timezone=True)`) або `func.now()`.

Докладно, з питаннями «Подумай», — у [книзі, розділ 11+](https://nikoriakviktor.github.io/news_hub/notes_tutorial/11b_whole_project/#enum).

### `__table_args__`: індекси й обмеження

[`../engine_basics/17_table_args.py`](../engine_basics/17_table_args.py) — аналог Django `class Meta: indexes / constraints`:

```python
__table_args__ = (
    Index("ix_notes_title", "title"),
    CheckConstraint("priority > 0", name="ck_notes_priority_positive"),
    UniqueConstraint("notebook_id", "title", name="uq_notes_notebook_title"),
    {"comment": "нотатки користувача"},          # словник — лише останнім
)
```

Ендпоінт `POST /notes` ловить `IntegrityError` і перекладає його на HTTP-статус ([`table_args_sqlite.txt`](../engine_basics/expected_output/table_args_sqlite.txt), [`table_args_pg.txt`](../engine_basics/expected_output/table_args_pg.txt)):

| `POST /notes` | Статус | SQLite (`detail`) | PostgreSQL (`detail`) |
|---|---|---|---|
| `{"title": "План", "priority": -1}` | 422 | `CHECK constraint failed: ck_notes_priority_positive` | `new row for relation "notes" violates check constraint "ck_notes_priority_positive"` |
| `{"title": "Дзвінок", "priority": null}` | 201 | записано | записано |
| `{"title": "Звіт", "priority": 1}` — дубль у записнику | 409 | `UNIQUE constraint failed: notes.notebook_id, notes.title` | `duplicate key value violates unique constraint "uq_notes_notebook_title"` |

`GET /debug/explain` показує, що індекс працює: `SEARCH notes USING COVERING INDEX ix_notes_title (title=?)` (SQLite), `Index Scan using ix_notes_title on notes` (PostgreSQL).

> 🔮 **Подумай:** чому `priority=None` пройшов `CHECK (priority > 0)`?
> <details><summary>Відповідь</summary>
> `NULL > 0` дає `NULL` («невідомо»), а `CHECK` відкидає лише `False`. Тому `compensation: Mapped[Optional[int]]` з `CHECK (compensation > 0)` пропускає резюме без зарплати. Заборонити: колонка без `| None` або `IS NOT NULL AND …`.
> </details>

## 4. Запити: методи замість тексту

| Дія | Крок 2: SQL | Крок 3: ORM | Django ORM |
|---|---|---|---|
| список з пошуком | `SELECT ... WHERE title LIKE :pattern` | `select(NoteRow).where(NoteRow.title.contains(search))` | `Note.objects.filter(title__contains=search)` |
| фільтр | `AND done = :done` | `.where(NoteRow.done == done)` | `.filter(done=done)` |
| порядок, сторінка | `ORDER BY id LIMIT :limit OFFSET :skip` | `.order_by(NoteRow.id).offset(skip).limit(limit)` | `.order_by("id")[skip:skip + limit]` |
| одна за id | `SELECT ... WHERE id = :id` | `session.get(NoteRow, note_id)` | `Note.objects.get(pk=note_id)` |
| створити | `INSERT ... RETURNING` | `session.add(NoteRow(...))` + `commit()` | `Note.objects.create(...)` |
| змінити | `UPDATE notes SET ...` | `row.done = True` + `commit()` | `note.done = True; note.save()` |
| видалити | `DELETE FROM notes WHERE id = :id` | `session.delete(row)` + `commit()` | `note.delete()` |

Метод `list` (`storage.py`) — той самий «запит по шматку», що в кроках 1–2:

```python
query = select(NoteRow).where(NoteRow.title.contains(search))
if done is not None:
    query = query.where(NoteRow.done == done)
query = query.order_by(NoteRow.id).offset(skip).limit(limit)
return [Note.model_validate(row) for row in self.session.scalars(query)]
```

`NoteRow.title.contains(search)` — це **не** перевірка в Python, а шматок SQL. Ось що з нього склав SQLAlchemy (справжній лог):

```text
──► GET /notes?search=мол
    залежність get_session: відкрили сесію
    ендпоінт list_notes(page=Pagination(skip=0, limit=10), search='мол', done=None)
    SQL  SELECT notes.id, notes.title, notes.done FROM notes WHERE (notes.title LIKE '%' || ? || '%') ORDER BY notes.id LIMIT ? OFFSET ?   параметри: ('мол', 10, 0)
◄── 200 GET /notes?search=мол · 14.1 мс
    залежність get_session: закриваємо сесію
```

Значення `'мол'` знову пішло **параметром** — ORM захищає від ін'єкції сам, як і Django ORM.

`update` — змінюємо атрибути, а SQL складає SQLAlchemy, і **лише для змінених колонок**:

```python
row = self.session.get(NoteRow, note_id)
for field, value in changes.items():          # changes = {"done": True} — лише те, що надіслав клієнт
    setattr(row, field, value)                # row.done = True
self.session.commit()
```

```text
──► PATCH /notes/4   тіло: {"done": true}
    ...
    SQL  UPDATE notes SET done=? WHERE notes.id = ?   параметри: (1, 4)
    SQL  COMMIT
```

У кроках 1–2 ми переписували обидві колонки (`SET title = ?, done = ?`). Тепер — лише `done`.

### `execute` чи `scalars`

[`../engine_basics/08_results.py`](../engine_basics/08_results.py), три нотатки; ендпоінти друкують, що повернув кожен метод ([`results_sqlite.txt`](../engine_basics/expected_output/results_sqlite.txt)):

```text
    у Python (execute().all()): [(NoteRow(id=1, title='Купити молоко'),), (NoteRow(id=2, title='Вивчити FastAPI'),), (NoteRow(id=3, title='Подзвонити мамі'),)]
    у Python (session.scalars(...).all()): [NoteRow(id=1, title='Купити молоко'), NoteRow(id=2, title='Вивчити FastAPI'), NoteRow(id=3, title='Подзвонити мамі')]
    у Python (execute(select(id, title))): [(1, 'Купити молоко'), (2, 'Вивчити FastAPI'), (3, 'Подзвонити мамі')]
    у Python (scalars(select(id, title))): [1, 2, 3]
```

`execute` завжди дає рядки `Row`, тобто кортежі, навіть з одним елементом. `scalars()` бере з кожного рядка **перший** елемент. Тому для одного класу чи однієї колонки — `scalars`, для кількох колонок — `execute` або `.mappings()`.

У FastAPI помилка з `Row` видно одразу: ендпоінт з `response_model=list[NoteOut]` повертає `execute(select(NoteRow)).all()`, і відповідь не проходить перевірку:

```text
──► GET /notes/rows
    ...
    помилка в ендпоінті: ResponseValidationError: 6 validation errors:
        перша: missing ('response', 0, 'id') — Field required
◄── 500 · SQL-запитів: 1
```

А `.one()` без рядка — теж 500 (`NoResultFound: No row was found when one was required`), тому для «немає такого id → 404» беруть `one_or_none()` або `session.get()`. Два `get()` в одній сесії — один `SELECT` (identity map); наступний HTTP-запит отримує нову сесію, і `SELECT` іде знову.

| Метод | Нуль рядків | Кілька рядків | Django |
|---|---|---|---|
| `.first()` | `None` | перший | `.first()` |
| `.one()` | `NoResultFound` | `MultipleResultsFound` | `.get()` → `DoesNotExist` / `MultipleObjectsReturned` |
| `.one_or_none()` | `None` | `MultipleResultsFound` | — |
| `session.get(NoteRow, id)` | `None` | — (за первинним ключем) | `.filter(pk=id).first()` |
| `session.scalar(select(func.count())…)` | — | — | `.count()` |

### N+1, `joinedload` і `selectinload`

[`../engine_basics/09_loading.py`](../engine_basics/09_loading.py): три записники, шість нотаток, `Notebook.notes` — колекція.

Кожен спосіб — свій ендпоінт; у журналі видно, скільки SQL пішло на один HTTP-запит ([`loading_sqlite.txt`](../engine_basics/expected_output/loading_sqlite.txt), [`loading_pg.txt`](../engine_basics/expected_output/loading_pg.txt)):

```text
=== 1. lazy (за замовчуванням): N+1 — 1 SELECT записників + по SELECT на кожен
──► GET /notebooks/lazy
◄── 200 · SQL-запитів: 4

=== 2. joinedload на колекції БЕЗ .unique()
──► GET /notebooks/joined-no-unique
    помилка в ендпоінті: InvalidRequestError: The unique() method must be invoked on this Result, as it contains results that include joined eager loads against collections
◄── 500 · SQL-запитів: 1

=== 3. joinedload на колекції з .unique() — один запит
──► GET /notebooks/joined
◄── 200 · SQL-запитів: 1

=== 5. selectinload на колекції — другий запит з IN (…)
──► GET /notebooks
◄── 200 · SQL-запитів: 2

=== 6. joinedload на «один» (Note.notebook) — unique не потрібен
──► GET /notes
◄── 200 · SQL-запитів: 1
```

(тут лишено заголовки й рядки запиту та відповіді; SQL і JSON — у файлі виводу).

`joinedload` на колекції повторює батьківський рядок для кожного дочірнього, тому SQLAlchemy 2 вимагає `.unique()`:

```python
session.execute(select(Notebook).options(joinedload(Notebook.notes))).unique().scalars().all()
```

| | Запитів | Django |
|---|---|---|
| lazy | 1 + N | без `select_related` / `prefetch_related` |
| `joinedload` на «один» | 1 | `select_related("notebook")` |
| `selectinload` на колекції | 2 | `prefetch_related("notes")` |

Правило: `joinedload` — для зв'язку «до одного», `selectinload` — для колекцій. В `AsyncSession` lazy-завантаження не працює: `MissingGreenlet` (нижче, у `15_lazy_contains_eager.py`).

#### `lazy=` у моделі і `contains_eager`

[`../engine_basics/15_lazy_contains_eager.py`](../engine_basics/15_lazy_contains_eager.py): два записники; ендпоінт `GET /notebooks` робить просто `select(Notebook)`, а `nb.notes` читає вже FastAPI, коли серіалізує відповідь за `response_model` ([`lazy_contains_eager_sqlite.txt`](../engine_basics/expected_output/lazy_contains_eager_sqlite.txt), [`lazy_contains_eager_pg.txt`](../engine_basics/expected_output/lazy_contains_eager_pg.txt)).

| `relationship(lazy=…)` | SQL на запит | Відповідь |
|---|---|---|
| `"select"` (за замовчуванням) | 3 | 200, N+1 |
| `"selectin"` | 2 | 200, `WHERE notes.notebook_id IN (?, ?)` без `options()` у запиті |
| `"joined"` | 1 | 500: без `.unique()` → `InvalidRequestError` |
| `"raise"` | 1 | 500: `'Notebook.notes' is not available due to lazy='raise'` — жодного зайвого SQL, зручно для async |

Помилка під час серіалізації приходить від FastAPI як `ResponseValidationError`, а справжня причина — у тексті першої помилки:

```text
──► GET /notebooks
    помилка в ендпоінті: ResponseValidationError: 2 validation errors:
        перша: get_attribute_error ('response', 0, 'notes') — Error extracting attribute: InvalidRequestError: 'Notebook.notes' is not available due to lazy='raise'
◄── 500 · SQL-запитів: 1
```

`async def` ендпоінт з `AsyncSession` і тим самим `select(Notebook)` (модель з `lazy="select"`) на PostgreSQL:

```text
    помилка в ендпоінті: ResponseValidationError: 2 validation errors:
        перша: get_attribute_error ('response', 0, 'notes') — Error extracting attribute: MissingGreenlet: greenlet_spawn has not been called; can't call await_() here. Was IO attempted in an unexpected place?
```

На SQLite (aiosqlite) та сама причина загорнута в `StatementError: (sqlalchemy.exc.MissingGreenlet) …`. Рятує `selectinload` у запиті: `GET /notebooks/selectin` — 200, 2 SQL.

`contains_eager` заповнює колекцію з **твого** `join` разом з фільтром:

```python
select(Notebook).join(Notebook.notes).where(Note.is_pinned).options(contains_eager(Notebook.notes))
```

```text
──► GET /notebooks/pinned
◄── 200 · SQL-запитів: 1
    [{"title": "Робота", "notes": [{"title": "Звіт"}, {"title": "План"}]}]

──► GET /notebooks/pinned-no-contains-eager
◄── 200 · SQL-запитів: 2
    [{"title": "Робота", "notes": [{"title": "Звіт"}, {"title": "Дзвінок"}, {"title": "План"}]}]
```

> 🔮 **Подумай:** що буде, якщо `notes` цього записника вже завантажені в сесії?
> <details><summary>Відповідь</summary>
> Нічого не зміниться: колекція лишиться повною (`GET /notebooks/1/pinned-after-full` → `"після contains_eager з фільтром": ["Звіт", "Дзвінок", "План"]`). Перезаписати її можна через `execution_options(populate_existing=True)` (`?populate_existing=true` → `["Звіт", "План"]`), але тоді в сесії лежить «обрізана» колекція. Тому `contains_eager` з фільтром — лише для читання.
> </details>

#### По 2 останні нотатки в кожному записнику

[`../engine_basics/16_eager_limit.py`](../engine_basics/16_eager_limit.py): `.limit(2)` у головному запиті обрізає записники, тому ліміт ставлять у корельований підзапит:

```python
subq = (select(Note.id).where(Note.notebook_id == Notebook.id)
        .order_by(Note.id.desc()).limit(2)
        .scalar_subquery().correlate(Notebook))
select(Notebook).join(Note, Note.id.in_(subq)).options(contains_eager(Notebook.notes))
```

```text
──► GET /notebooks/last-notes?limit=2
    SQL  BEGIN (implicit)
    SQL  SELECT notes.id, notes.title, notes.notebook_id, notebooks.id AS id_1, notebooks.title AS title_1 
         FROM notebooks JOIN notes ON notes.id IN (SELECT notes.id 
         FROM notes 
         WHERE notes.notebook_id = notebooks.id ORDER BY notes.id DESC
          LIMIT ? OFFSET ?) ORDER BY notebooks.id
    SQL  [generated in 0.00016s] (2, 0)
    SQL  ROLLBACK
◄── 200 · SQL-запитів: 1
    [
      {"title": "Робота", "notes": [[2, "Дзвінок"], [3, "План"]]},
      {"title": "Дім", "notes": [[6, "Сир"], [7, "Ремонт"]]}
    ]
```

Той самий результат, 1 SQL, і на PostgreSQL ([`eager_limit_sqlite.txt`](../engine_basics/expected_output/eager_limit_sqlite.txt), [`eager_limit_pg.txt`](../engine_basics/expected_output/eager_limit_pg.txt)).

> 🔮 **Подумай:** а якщо в підзапиті написати `order_by(Notebook.id.desc())`?
> <details><summary>Відповідь</summary>
> У межах одного записника `Notebook.id` однаковий, тож нотатки не відсортовано. `GET /notebooks/last-notes-parent-order?limit=2` на PostgreSQL повернув перші: `{"title": "Робота", "notes": [[1, "Звіт"], [2, "Дзвінок"]]}`, а на SQLite — 500: `OperationalError: (sqlite3.OperationalError) no such column: notebooks.id`. Сортуй те, що обмежуєш: `Note.id.desc()`.
> </details>

Там само: `joinedload(Notebook.notes).joinedload(Note.tags)` завантажує три рівні одним запитом (Django: `prefetch_related("notes__tags")`), а `select_from(Notebook, Note)` без умови дає `{"рядків": 14, …}` замість 7 і `SAWarning: SELECT statement has a cartesian product between FROM element(s) …`.

### Чотири види зв'язків і SELECT до кожного

[`../engine_basics/10_relationships.py`](../engine_basics/10_relationships.py) — як оголосити, [`11_relationship_selects.py`](../engine_basics/11_relationship_selects.py) — як запитувати. Кожен запит — ендпоінт, і результати нижче — його справжня відповідь ([`relationships_sqlite.txt`](../engine_basics/expected_output/relationships_sqlite.txt), [`relationship_selects_sqlite.txt`](../engine_basics/expected_output/relationship_selects_sqlite.txt), а також `*_pg.txt`).

| Вид | Django | SQLAlchemy |
|---|---|---|
| один до одного (`User` ── `UserProfile`) | `OneToOneField` | `ForeignKey(..., unique=True)` + `Mapped["UserProfile \| None"]` |
| багато до одного (`Note` → `Notebook`) | `ForeignKey` | `ForeignKey(...)` + `Mapped[Notebook \| None]` |
| один до багатьох (`Notebook` → `notes`) | `related_name` | та сама FK, `Mapped[list["Note"]]` |
| багато до багатьох (`Note` ── `Tag`) | `ManyToManyField` | `Table("note_tags", …)` + `relationship(secondary=note_tags)` |

З `unique=True` другий профіль не пройде: `POST /users/1/profile` → `409`, `{"detail": "UNIQUE constraint failed: user_profiles.user_id"}`. Без `unique=True` «один до одного» є лише в Python: база прийме два профілі (`{"профілів у базі для u2.id=1": 2}`), а `GET /u2/1/profile` відповість 200 з першим і попередженням `SAWarning: Multiple rows returned with uselist=False for lazily-loaded attribute 'U2.profile'`.

`back_populates` пов'язує два боки одного зв'язку ([`../engine_basics/13_back_populates.py`](../engine_basics/13_back_populates.py)). Після `work.notes.append(draft)`:

```text
--- 1. back_populates з обох боків

──► POST /notebooks/1/notes
◄── 201 · SQL-запитів: 3
    {"до commit: draft.notebook": "Робота", "після commit: draft.notebook_id": 1, "draft.notebook": "Робота"}

--- 2. два relationship БЕЗ back_populates

──► POST /notebooks/1/notes
◄── 201 · SQL-запитів: 3
    {"до commit: draft.notebook": null, "після commit: draft.notebook_id": 1, "draft.notebook": "Робота"}
    SAWarning: relationship 'Note.notebook' will copy column notebooks.id to column notes.notebook_id, which conflicts with relationship(s): 'Notebook.notes' (copies notebooks.id to notes.notebook_id).

--- 3. backref — relationship лише в Notebook

──► POST /notebooks/1/notes
◄── 201 · SQL-запитів: 3
    {"до commit: draft.notebook": "Робота", "після commit: draft.notebook_id": 1, "draft.notebook": "Робота"}
```

(рядки `SQL` прибрано; [`back_populates_sqlite.txt`](../engine_basics/expected_output/back_populates_sqlite.txt)). Без `back_populates` у базі все правильно, але до `commit()` ендпоінт бачить `null`. З `backref="notebook"` атрибут `Note.notebook` створено автоматично, у класі його не видно.

У Django обидва боки дає один `ForeignKey(related_name="notes")`.

Фільтрований зв'язок «лише закріплені нотатки» через `primaryjoin` ([`../engine_basics/14_primaryjoin.py`](../engine_basics/14_primaryjoin.py), [`primaryjoin_sqlite.txt`](../engine_basics/expected_output/primaryjoin_sqlite.txt)):

| Варіант | Результат запуску |
|---|---|
| `primaryjoin` + `back_populates="notebook"` | `GET /notebooks/1/pinned` → `["Звіт", "План"]`, але `POST` (`append`) → 500: `ValueError: Bidirectional attribute conflict detected: …` + `SAWarning` |
| `primaryjoin` + `viewonly=True` + `order_by` | `["План", "Звіт"]`; `POST` → 201 `{"append": "без помилки"}`, але в базі нічого не змінилось — пиши через `notes` |
| `selectinload(Notebook.notes.and_(Note.is_pinned))` | фільтр лише в цьому запиті; Django: `Prefetch("notes", queryset=Note.objects.filter(is_pinned=True))` |

| Запит | Django | SQLAlchemy | Результат |
|---|---|---|---|
| нотатки з тегом «дім» | `filter(tags__name="дім")` | `select(Note).join(Note.tags).where(Tag.name == "дім")` | `['Купити молоко', 'Полити квіти', 'Звіт']` |
| те саме без повторів | — | `select(Note).where(Note.tags.any(Tag.name == "дім"))` | `EXISTS (SELECT 1 …)` |
| з обома тегами | `.filter(tags__name="дім").filter(tags__name="покупки")` | `.where(Tag.name.in_([...])).group_by(Note.id).having(func.count(Tag.id) == 2)` | `['Купити молоко']` |
| без тегів | `filter(tags__isnull=True)` | `.where(~Note.tags.any())` | `['Біг', 'Чернетка']` |
| нотатки Олени | `filter(notebook__user__username="olena")` | `.join(Note.notebook).join(Notebook.user).where(User.username == "olena")` | 4 нотатки |
| нотаток у записнику | `annotate(n=Count("notes"))` | `func.count(Note.id)` + `outerjoin(Notebook.notes)` + `group_by` | `[('Ідеї', 0), ('Спорт', 1), ('Робота', 3), ('Дім', 1)]` |
| прибрати / додати тег | `milk.tags.remove(buy)`, `.add(buy)` | `milk.tags.remove(buy)`, `.append(buy)` | `DELETE FROM note_tags …`, `INSERT INTO note_tags …` |

Правило завантаження: `joinedload` — для «один до одного» й «багато до одного», `selectinload` — для «один до багатьох» і «багато до багатьох». `.unique()` потрібен лише `joinedload` на колекції.

### `__repr__` в `Base`

[`../engine_basics/12_repr.py`](../engine_basics/12_repr.py): `__repr__` пишуть один раз у `Base`, і його отримують усі моделі. Це аналог `__str__` у Django-моделях.

```python
class Base(DeclarativeBase):
    repr_cols_num = 3
    repr_cols: tuple[str, ...] = ()

    def __repr__(self) -> str:
        cols = [f"{col}={getattr(self, col)!r}"
                for idx, col in enumerate(self.__table__.columns.keys())
                if col in self.repr_cols or idx < self.repr_cols_num]
        return f"<{self.__class__.__name__} {', '.join(cols)}>"
```

Ендпоінти пишуть завантажені об'єкти в лог ([`repr_sqlite.txt`](../engine_basics/expected_output/repr_sqlite.txt)):

```text
──► GET /plain/1
    лог: завантажили <__main__.NoReprNote object at 0x…>
◄── 200 · SQL-запитів: 1

──► GET /notebooks/1
    лог: завантажили <Notebook id=1, title='Робота'>
    лог: нотатки [<Note id=1, title='Звіт', done=False>, <Note id=2, title='Дзвінок', done=True>]
◄── 200 · SQL-запитів: 2
```

Тільки колонки, без `relationship`: `note.notebook` у `repr` дає зайвий `SELECT` (`GET /notes/1/log-relationship` — 2 SQL замість 1), а після закриття сесії ламає сам ендпоінт:

```text
──► GET /notes/2/log-detached
    помилка в ендпоінті: DetachedInstanceError: Parent instance <Note at 0x…> is not bound to a Session; lazy load operation of attribute 'notebook' cannot proceed
◄── 500 · SQL-запитів: 1
```

Там само показано `str_256 = Annotated[str, 256]` + `type_annotation_map = {str_256: String(256)}` → `title VARCHAR(256) NOT NULL`.

## 5. Об'єкт ORM → модель Pydantic: `from_attributes`

Сховище, як і раніше, віддає `Note`, а з бази тепер приходить `NoteRow`. Pydantic за замовчуванням читає поля зі **словника** (`data["title"]`). Щоб він читав їх з **атрибутів об'єкта** (`row.title`), у моделі вмикаємо `from_attributes`:

```python
class Note(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    done: bool

Note.model_validate(row)        # row — об'єкт NoteRow → модель Note
```

Детально — у довіднику [Pydantic докладно, §12](../../../lesson_38_fastapi_basics/fastapi_start/PYDANTIC.md#12-словник--json--обєкт--модель). **DRF:** це робить `ModelSerializer` — читає поля з об'єкта моделі Django.

Увесь шлях «об'єкт ORM → DTO → JSON» з виводами, вкладеними DTO, DTO для агрегатів і пастками — у ноутбуці [`../dto_pydantic.ipynb`](../dto_pydantic.ipynb).

Те саме у FastAPI-ендпоінтах — [`../engine_basics/18_dto.py`](../engine_basics/18_dto.py). Одна пастка звідти, якої немає в Django: `avg(...).cast(Integer)` для середнього 2.5 дає на PostgreSQL `3` (округлення), а на SQLite `2` (відкидає дробову частину): `rows=[('Робота', 2, 3), ('Дім', 1, 1)]` проти `rows=[('Робота', 2, 2), ('Дім', 1, 1)]` ([`dto_pg.txt`](../engine_basics/expected_output/dto_pg.txt), [`dto_sqlite.txt`](../engine_basics/expected_output/dto_sqlite.txt)). Якщо потрібне саме округлення, пиши `func.round(...)` явно.

## 6. Сторінка `/`: нотатки і шлях кожного запиту

`fastapi dev` → http://127.0.0.1:8000/. Ліворуч — звичайний застосунок нотаток: додати, знайти, відфільтрувати, позначити виконаною (галочка), перейменувати (подвійний клік), видалити. Кожна дія — запит до того самого API, що в `/docs`. Праворуч — **шлях цього запиту**:

```text
1 HTTP-запит → 2 FastAPI: маршрут → 3 Pydantic: вхід → 4 Залежності → 5 Ендпоінт → 6 Сховище → SQLAlchemy → 7 База → 8 Pydantic: вихід → JSON
```

Шари, які запит пройшов, зелені. Шар, де він зупинився, червоний. Під смужкою три панелі: ① запит (метод, адреса, тіло), ② що виконав сервер (залежності, ендпоінт, кожен SQL з параметрами), ③ відповідь (статус, час, JSON). Блок «А що буде, якщо…» надсилає хибні запити.

Справжні кроки з консолі (сторінка показує те саме):

```text
201 POST /notes  тіло: {"title": "Купити хліб"}
    залежність get_session: відкрили сесію
    ендпоінт create_note(note=NoteCreate(title='Купити хліб', done=False))
    SQL  INSERT INTO notes (title, done) VALUES (?, ?)   параметри: ('Купити хліб', 0)
    SQL  COMMIT
    SQL  SELECT notes.id, notes.title, notes.done FROM notes WHERE notes.id = ?   параметри: (4,)
    залежність get_session: закриваємо сесію

422 POST /notes  тіло: {"title": ""}
    залежність get_session: відкрили сесію
    залежність get_session: закриваємо сесію

404 GET /notes/999
    залежність get_session: відкрили сесію
    залежність get_note_or_404(note_id=999)
    SQL  SELECT notes.id, notes.title, notes.done FROM notes WHERE notes.id = ?   параметри: (999,)
    залежність get_session: закриваємо сесію

404 GET /nothing
    (жодного кроку: FastAPI відповів сам)
```

Що з цього видно:

| Запит | Де зупинився | SQL |
|---|---|---|
| `POST {"title": "Купити хліб"}` | дійшов до кінця | 3: `INSERT`, `COMMIT`, `SELECT` (це `session.refresh(row)`) |
| `POST {"title": ""}` | Pydantic: `min_length=1` | 0: сесію вже відкрили, але ендпоінт не викликався |
| `GET /notes/999` | залежність `get_note_or_404` | 1: шукала в базі, не знайшла → 404 |
| `GET /nothing` | маршрут | 0: наш код не викликався взагалі |

> 🔮 **Подумай:** обидва запити повернули 404. Як клієнт відрізнить «немає адреси» від «немає нотатки»?
> <details><summary>Відповідь</summary>
> За статусом — ніяк. Різниця в тілі: `{"detail": "Not Found"}` дає сам FastAPI, а `{"detail": "Нотатку 999 не знайдено"}` — наша залежність `get_note_or_404`. На сторінці це видно ще й за кроками: у першому випадку їх немає зовсім, у другому є `SELECT`.
> </details>

Як це зроблено: `routers/notes.py` не змінився. `request_log.py` і так збирав кроки запиту для консолі, тепер він ще й запам'ятовує останні 50 і ставить заголовок `X-Trace-Id`. `debug_page.py` віддає сторінку `/` і кроки за номером (`/debug/traces/{id}`). У `/docs` їх не видно: це не частина API нотаток.

## Що спробувати

1. Порівняй `storage.py` кроків 2 і 3: де зник SQL? Що стало замість `row_to_note`?
2. Дивись у консоль: SQL тепер пише SQLAlchemy (`notes.id, notes.title, ...`). Порівняй з SQL кроку 2.
3. `PATCH` лише `title` — у консолі `UPDATE notes SET title=?`.
4. Додай у `NoteRow` поле `content: Mapped[str] = mapped_column(default="")`, перезапусти сервер з **тим самим** `notes.db` і відкрий `GET /notes`. Прочитай помилку — і поверни як було. Це проблема кроку 4.
5. У Python-консолі з папки кроку:

   ```python
   from sqlalchemy import select
   from notes_app.tables import NoteRow
   print(select(NoteRow).where(NoteRow.done == False).order_by(NoteRow.id))
   ```

   `print` запиту показує SQL, який він дасть, — як `print(queryset.query)` у Django.

## Django ↔ FastAPI

| Що | Django | Тут |
|---|---|---|
| опис таблиці | `models.py`, `class Note(models.Model)` | `tables.py`, `class NoteRow(Base)` |
| хто відкриває сесію | Django сам | `get_session` з `yield` |
| вибірка | `Note.objects.filter(...)` — ледача, `QuerySet` | `select(NoteRow).where(...)` — запит; виконує `session.scalars(...)` |
| зберегти | `note.save()` — одразу в базу | `session.add(row)` + `session.commit()` — коли скажеш |
| модель → JSON | `ModelSerializer` (DRF) | `Note.model_validate(row)` (`from_attributes`) |
| створити таблиці | `migrate` | `create_all` (лише нові таблиці) → міграції в кроці 4 |

## Документація простими словами

- SQLAlchemy ORM (англійською): [швидкий старт ORM](https://docs.sqlalchemy.org/en/20/orm/quickstart.html) — клас-таблиця, `Session`, `select`, `add`, `commit`; [опис таблиць класами](https://docs.sqlalchemy.org/en/20/tutorial/metadata.html#declaring-mapped-classes) — `DeclarativeBase`, `Mapped`, `mapped_column`; [`select`, `where`, `order_by`](https://docs.sqlalchemy.org/en/20/tutorial/data_select.html); [зміна і видалення через ORM](https://docs.sqlalchemy.org/en/20/tutorial/orm_data_manipulation.html).
- FastAPI: [SQL (реляційні) бази даних](https://fastapi.tiangolo.com/tutorial/sql-databases/) — та сама будова: engine, `SessionDep`, `session.add/commit/refresh/get/delete` (на SQLModel).
- Pydantic: [`from_attributes`](https://docs.pydantic.dev/latest/concepts/models/#arbitrary-class-instances).
- Django: [моделі](https://docs.djangoproject.com/en/5.2/topics/db/models/), [запити](https://docs.djangoproject.com/en/5.2/topics/db/queries/) — для порівняння.

## У хмарі

Цей крок можна розгорнути в [FastAPI Cloud](https://fastapicloud.com/) (план Hobby безкоштовний): за адресою в інтернеті працюватимуть і сторінка `/`, і `/docs`. Усе потрібне вже є: список бібліотек у `pyproject.toml`, а `.fastapicloudignore` не пускає в хмару `notes.db` і тести.

```bash
fastapi login
```

```bash
fastapi deploy
```

Покроково, з поясненням, чому перший запит довгий і чому нотатки згодом зникають, — у [`dto_api/README.md`](../dto_api/README.md#розгортання-в-fastapi-cloud). Саме розгортання для цього README не запускалось; перевірено, що з файлів, які забирає команда, застосунок стартує в Docker.

## Тести

```bash
pytest -q
```

Ті самі тести + `test_note_from_orm_object`: `Note.model_validate(NoteRow(...))` дає ту саму модель.

## У книзі

[10. ORM: клас = таблиця](https://nikoriakviktor.github.io/news_hub/notes_tutorial/10_orm/) — цей крок як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

[Крок 4](../step_04_alembic/README.md): нове поле `content` — і міграції Alembic, які змінюють таблицю, не втрачаючи нотаток.
