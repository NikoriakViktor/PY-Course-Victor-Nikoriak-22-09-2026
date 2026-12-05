## AI Log: використовувала, щоб допомогти продумати структуру Gym API,
## розібрати помилки з `api_contract` та оформити README


Task1(B)
## Прогноз помилок

### GET /projects/{project_id}/getComments
- помилка через використання великої літери в `getComments`
- у URL використано `get`, але HTTP-метод GET вже визначає дію
- відсутній статус 404
- є пагінація через параметр `page`, але не визначено `default_sort`

### POST /task
- назва ресурсу в однині (`task`), але колекція повинна бути у множині (`tasks`)
- для створення нового ресурсу повинен використовуватися статус 201 Created замість 200 OK

### PUT /tasks/{task_id}
- помилок не очікую

### DELETE /tasks/{task_id}
- явних помилок, які може знайти автоматичний перевіряльник, не очікую
- потрібно додатково перевірити, чи правильно обраний статус успішного видалення


## проблеми, які автоматично не помічаються

### PUT /tasks/{task_id}
PUT призначений для повної заміни ресурсу, тому якщо потрібно змінити тільки назву завдання, краще використовувати PATCH

### DELETE /tasks/{task_id}
для видалення ресурсу треба статус 204 No Content, тому що після успішного видалення серверу не обов'язково повертати тіло відповіді.


## Фінальний звіт:
=== Colleague's draft: 4 endpoint(s), 0 problem(s)
  OK    every rule holds



Task2
## Початковий звіт перевірки контракту
=== Gym API: 10 endpoint(s), 18 problem(s)
  FAIL  GET /members/{member_id}: addresses a resource by id but never declares 404
  FAIL  POST /members: POST creates a resource, so it should answer 201, not 200
  FAIL  POST /members: POST without a request body -- what is being written?
  FAIL  POST /members: writes but declares no 4xx; every write can be refused
  FAIL  PATCH /members/{member_id}: PATCH without a request body -- what is being written?
  FAIL  PATCH /members/{member_id}: writes but declares no 4xx; every write can be refused
  FAIL  PATCH /members/{member_id}: addresses a resource by id but never declares 404
  FAIL  POST /memberships: POST creates a resource, so it should answer 201, not 200
  FAIL  POST /memberships: POST without a request body -- what is being written?
  FAIL  POST /memberships: writes but declares no 4xx; every write can be refused
  FAIL  POST /training_sessions: POST creates a resource, so it should answer 201, not 200
  FAIL  POST /training_sessions: POST without a request body -- what is being written?
  FAIL  POST /training_sessions: writes but declares no 4xx; every write can be refused
  FAIL  GET /training_sessions/{training_session_id}/bookings: addresses a resource by id but never declares 404
  FAIL  POST /training_sessions/{training_session_id}/bookings: POST creates a resource, so it should answer 201, not 200
  FAIL  POST /training_sessions/{training_session_id}/bookings: POST without a request body -- what is being written?
  FAIL  POST /training_sessions/{training_session_id}/bookings: writes but declares no 4xx; every write can be refused
  FAIL  POST /training_sessions/{training_session_id}/bookings: addresses a resource by id but never declares 404


- GET /members/{member_id} додала статус 404, якщо учасника з таким ID не існує
- POST /members статус успішної відповіді змінено з 200 на 201, додано 400, request_body=True та заголовок Location
- PATCH /members/{member_id} додано статуси 400 і 40 та request_body=True
- POST /memberships статус успішної відповіді змінено на 201, додано 400, request_body=True та заголовок Location
- POST /training_sessions статус успішної відповіді змінено на 201, додано 400, request_body=True та заголовок Location
- GET /training_sessions/{training_session_id}/bookings додано 404, якщо тренування з таким ID не існує
- POST /training_sessions/{training_session_id}/bookings статус успішної відповіді змінено на 201, додано 400, 404, request_body=True та заголовок Location

=== Gym API: 10 endpoint(s), 0 problem(s)
OK    every rule holds


## PATCH чи PUT
- обрала PATCH, тому що він дозволяє змінити тільки потрібні поля учасника,
- наприклад email або номер телефону, PUT замінює весь ресурс

## Версіонування API
Зміна, яка порушує сумісність із попередніми версіями API потребує створення нової версії API, наприклад /v2/members
зміна, яка не порушує зворотну сумісність, не потребує створення нової версії API