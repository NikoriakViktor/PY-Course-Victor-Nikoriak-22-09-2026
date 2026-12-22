## AI Log
Використовувала для пояснення анотацій типів, виправлення помилок mypy
то розуміння роботи Pydantic-моделей та перевірки правильності валідації даних

## Task 1- Type annotations and Pydantic schemas
## Перевірка mypy
1. Перший запуск `mypy store.py` - 3 помилки
- неправильний тип даних під час присвоєння (`assignment`)
- після виправлення повторний запуск показав `Success: no issues found in 1 source file`

## Перевірка schemas.py
- запуск `python schemas.py` валідний payload прийнятий (`OK`)
- невалідний payload відхилений - `REJECTED 3 error(s)`
  - перша помилка - `title` не може бути порожнім 
  - друга помилка - значення `status` не входить до дозволених 
  - третя помилка - поле `piority` зайве

## Перевірка ProjectCreate
1. `ProjectCreate`- ACCEPTED, Slug автоматично створено: `taskflow-core`
2. `ProjectCreate` - REJECTED, 1 error
3. `loc`: `('slug',)`
4. `msg`: `String should match pattern '^[a-z0-9]+(?:-[a-z0-9]+)*$'`

## Перевірка CommentCreate

1. `CommentCreate` - ACCEPTED.
2. `CommentCreate` - REJECTED, 1 error
3. `loc`: `('body',)`.
4. `msg`: `String should have at least 1 character`.


## Task 2 - FastAPI integration and validation
### Частина 1

- підключила `TaskCreate`, `TaskUpdate` та `TaskRead`
- додала `TaskCreate` до `POST /projects/{project_id}/tasks`
- додала `TaskUpdate` до `PATCH /tasks/{task_id}`
- використала `model_dump(exclude_unset=True)` для оновлення тільки переданих полів
- додала `TaskRead` як `response_model`
- перевірила POST і PATCH, обидва запити повернули `200 OK`

### Перевірка помилки 422
```json
{
  "title": ""
}
```
результат: `422 Unprocessable Entity`

### Частина 2. Literal та Enum
### П'ять тестів PATCH

`{"title": "   "}` результат - 200, пробіли проходять перевірку `min_length=1`
`{"title": null}` результат - 500, `TaskUpdate` дозволяє `None`, але `TaskRead` очікує рядок `str`
`{"assignee_id": null}` результат - 200, поле `assignee_id` дозволяє значення `None`
`{}` результат - 200, усі поля в `TaskUpdate` необов'язкові, порожній запит не змінює поля задачі
`{"priority": "High"}`результат - 422, значення `"High"` не відповідає дозволеним значенням `TaskPriority`

### Частина 2. Literal та Enum
- замінила `Literal` на `StrEnum` для `TaskStatus` і `TaskPriority`
- перевірила POST і PATCH після змін обидва запити повернули `200 OK`

для TaskFlow API обираю `StrEnum`, тому що він створює окремі класи для статусів і пріоритетів
це робить код зрозумілішим і дозволяє звертатися до значень через назви,
та простіший для невеликих наборів фіксованих значень.




