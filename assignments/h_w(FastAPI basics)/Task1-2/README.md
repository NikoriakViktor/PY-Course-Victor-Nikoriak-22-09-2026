## AI log
використовувала для пояснення завдання та допомоги з реалізацією Pydantic-моделей,
та обробки помилок, використання `model_dump(exclude_unset=True)`, перевірку `status` і `priority`
обробку дубльованого `slug`

## Task 1 - CRUD endpoints
## Прогнози

1. Перший DELETE /tasks/2 очікую 204 No Content, оскільки завдання існує і буде видалене
2. Другий DELETE /tasks/2 очікую 404 Not Found, оскільки завдання вже видалене
3. PATCH /tasks/99 очікую 404 Not Found, оскільки завдання з таким ID не існує
4. PATCH /taskuvicorn main:app --reloaduvicorn main:app --reloads/1 з тілом {"status": "dooone"} очікую 200 OK, оскільки endpoint не перевіряє допустимі значення статусу
DELETE /tasks/2 — 204 No Content

##  Результати

1. DELETE /tasks/2 — 204 No Content
2. DELETE /tasks/2 — 404 Not Found
3. PATCH /tasks/99 — 404 Not Found
4. PATCH /tasks/1 — 200 OK

## Location header

POST /projects/1/tasks — 200 OK
Location: /tasks/4

## Експеримент зі зміною ID

1. PATCH /tasks/3 з тілом {"id": 77} - 200 OK
2. GET /tasks/3 - 200 OK, але поле id змінилося на 77
3. GET /tasks/77 - 404 Not Found

## Task 2 — Pydantic, Validation and OpenAPI
Task 2 виконано на основі файлу `main.py` із Task 1
продовжено та доповнено той самий main.py

1. Додано моделі `TaskUpdate`, `TaskCreate` та `ProjectCreate`
2. Додано `response_model=TaskRead` для endpoint, які повертають завдання
3. PATCH із `model_dump()` без `exclude_unset=True` повернув 500 Internal Server Error, оскільки відсутні поля перезаписалися значеннями None
4. Після додавання `exclude_unset=True` PATCH повернув 200 OK, назва завдання залишилася без змін
5. Додано перевірку допустимих значень `status` та `priority`
6. PATCH із неправильним статусом повернув 422 Unprocessable Entity: `{"detail":"Invalid status"}`
7. POST /projects/1/tasks із числовим значенням priority повернув 422 Unprocessable Entity через автоматичну валідацію FastAPI
8. Власна помилка 422 повертає рядок у полі detail, автоматична валідація повертає масив об'єктів із деталями помилки
9. Додано POST /projects зі статусом 201 Created
10. Повторне використання slug повертає 409 Conflict: `{"detail":"Project slug already exists"}`
