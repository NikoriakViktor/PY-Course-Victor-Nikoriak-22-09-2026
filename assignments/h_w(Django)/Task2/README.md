AI log: розбиралася з результатом sqlmigrate та порівнювала SQL,
який генерує Django, зі схемою schema.sql із попереднього уроку

## Перевірка кількості SQL-запитів на сторінці `/projects/`
Для підрахунку кількості завдань використано `annotate()` та `Count("tasks")`

На сторінці `/projects/` відображаються 4 проєкти з кількістю завдань для кожного
Для підрахунку SQL-запитів - `connection.queries` після виконання `render()`

Кількість запитів не залежить від кількості проєктів, оскільки Django отримує всі проєкти
та рахує пов'язані завдання одним запитом, а не звертається до бази окремо для кожного проєкту

## Порівняння sqlmigrate та schema.sql

### 1. Індекси

У `sqlmigrate` Django автоматично додає індекси для полів ForeignKey
```sql
CREATE INDEX "tracker_task_project_id_e332341b"
ON "tracker_task" ("project_id");
```
У `schema.sql` для цих полів окремі індекси не створюються

Тобто Django сам додає індекси для зовнішніх ключів, а в SQL-уроці їх потрібно було створювати окремо

### 2. DEFAULT

У `schema.sql` для статусу та пріоритету вказані значення за замовчуванням:
```sql
status   TEXT NOT NULL DEFAULT 'todo'
priority TEXT NOT NULL DEFAULT 'medium'
```

А у виводі `sqlmigrate`:
```sql
"status" text NOT NULL,
"priority" text NOT NULL,
```
Django застосовує значення за замовчуванням на рівні ORM, але вони не записані як обмеження DEFAULT у самій таблиці

### 3. ON DELETE

У `schema.sql` для зовнішніх ключів явно вказано, що робити під час видалення пов'язаного запису
А у `sqlmigrate` явного `ON DELETE CASCADE` або `ON DELETE SET NULL` немає.
У Django правила `on_delete` обробляються ORM під час видалення об'єктів,
а не записуються як відповідна SQL-дія зовнішнього ключа.
```sql
"project_id" bigint NOT NULL
REFERENCES "tracker_project" ("id") DEFERRABLE INITIALLY DEFERRED
```

### 4. Поле description

У `schema.sql` поле опису завдання записане так:
```sql
description TEXT,
```

А у `sqlmigrate`:
```sql
"description" text NOT NULL,
```
У Django в моделі для цього поля використано `blank=True`, але не `null=True`. `blank=True` 
дозволяє залишити поле порожнім під час валідації, але в базі даних воно все одно не може бути NULL
Тому Django зберігає порожній рядок, а не NULL
