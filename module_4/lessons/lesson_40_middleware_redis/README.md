# Урок 40. Middleware, кеш і Redis

У папці три речі. **Починай з першої.**

| Що | Для чого |
|---|---|
| [`notes_middleware/`](notes_middleware/README.md) | **основа уроку.** API нотаток з уроку 39 отримує те, що працює **навколо** кожного запиту: 4 кроки — свої middleware, готові CORS і GZip, кеш у Redis, rate limit. Поруч [`crispy_notes_project/`](notes_middleware/crispy_notes_project/README.md) — проєкт нотаток з уроку 36, у якому ті самі middleware і кеш зроблено в Django. Роутер не змінюється |
| [`note_lesson_40_redis.ipynb`](note_lesson_40_redis.ipynb) | ноутбук уроку з вправами |
| [`news_hub/`](news_hub/README.md) | **додатково**, складніше: новинний агрегатор на тих самих ідеях — async Redis, rate limit як middleware, `X-Cache`, фоновий збір |

Клієнт на `requests` до запущених серверів FastAPI і Django поруч: [`notes_middleware/requests_client/`](notes_middleware/requests_client/README.md) — скрипт з коментарями і README зі справжнім виводом.

## Шлях уроку

```text
урок 39: notes_db, крок 4     notes_middleware                                                        news_hub
нотатки в базі SQLite    →    1 свої middleware → 2 CORS, GZip → 3 кеш у Redis → 4 rate limit    →    те саме на async
                              роутер без змін;  crispy_notes_project — те саме в Django               (додатково)
```

Чим middleware у Django відрізняється від FastAPI і що куди класти — middleware чи залежність: [`notes_middleware/README.md` → «Django ↔ FastAPI: middleware»](notes_middleware/README.md#django--fastapi-middleware).

Презентація уроку: [`Як працюють middleware і кеш.html`](Як%20працюють%20middleware%20і%20кеш.html).

Middleware у Django і FastAPI поруч — інтерактивна схема шляху запиту (звичайний запит, middleware відповідає сам, помилка у view), зі справжнім виводом консолі: [`Як працює middleware у Django і FastAPI.html`](Як%20працює%20middleware%20у%20Django%20і%20FastAPI.html).
