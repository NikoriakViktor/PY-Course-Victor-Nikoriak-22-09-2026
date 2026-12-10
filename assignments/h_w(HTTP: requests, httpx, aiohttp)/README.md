# AI log:
# використовувала для пояснення роботи requests.Session,
# перевірки HTTP-запитів авторизації та пояснення обробки відповідей сервера

Task 1
## Помилка 1: Сервер зупинений
очікую ConnectionError, оскільки сервер не працює і неможливо підключитися до нього
отримала ConnectionError
requests.exceptions.ConnectionError: HTTPConnectionPool(host='127.0.0.1', port=8029): Max retries exceeded with url: /auth/login
(Caused by NewConnectionError("HTTPConnection(host='127.0.0.1', port=8029): Failed to establish a new connection: [Errno 61]
Connection refused"))

## Помилка 2: TASKFLOW_TOKEN не заданий
очікую KeyError, оскільки змінна TASKFLOW_TOKEN відсутня
отримала KeyError: 'TASKFLOW_TOKEN'
KeyError: 'TASKFLOW_TOKEN'


## Помилка 3: Неіснуючий ID проєкту (999)
очікую HTTPError, оскільки проєкту з таким ID не існує
отримала HTTPError зі статусом 404
requests.exceptions.HTTPError: 404 Client Error: Not Found for url: http://127.0.0.1:8029/projects/999/tasks?status=todo


Task 2
## налаштування Timeout
`connect=1.0` та `read=4.0`.
connect це час, який дається на підключення до серверa, read час очікування відповіді від сервера
На підключення виділяється 1 секунда, а на отримання відповіді 4 секунди, щоб в сумі було 5 сек

## Помилки
Stub stopped: TaskFlowUnavailable
Project 999: TaskFlowRejected, код not_found (тому що такого проєкту немає)
/lab/html-error: TaskFlowUnavailable, код None
status=banana: TaskFlowRejected, код invalid_query

## Пагінація
У функції `get_tasks()` 
програма перевіряє кількість завдань і переходить до наступної сторінки, поки не отримає всі дані
у першому проєкті є 25 завдань, тому для отримання всіх завдань потрібно зробити два запити