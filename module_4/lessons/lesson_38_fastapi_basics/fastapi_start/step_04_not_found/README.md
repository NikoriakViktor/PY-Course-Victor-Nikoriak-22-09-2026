# Крок 4. 404 — «не знайдено»

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 3](../step_03_path_params/README.md) · [Карта кроків](../README.md) · [Крок 5 →](../step_05_query_params/README.md)

**Що нового порівняно з [кроком 3](../step_03_path_params/README.md):** `HTTPException` → 404.

Порівняй з попереднім кроком: у PyCharm виділи `../step_03_path_params/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

## Файли

| Файл | Що в ньому |
|---|---|
| `main.py` | застосунок цього кроку: `app` і ендпоінти. Угорі docstring — що нового, як запустити, що спробувати |
| `request_log.py` | логи запитів у консоль uvicorn (однаковий у всіх кроках, розбирати не треба) |
| `requirements.txt` | залежності: `fastapi`, `uvicorn`, `httpx2`, `pytest` |
| `pytest.ini` | налаштування тестів: шукати в `tests/`, імпортувати `main` з цієї папки |
| `tests/test_main.py` | тести: перевіряють те, що обіцяє крок |

## Ендпоінти

| Метод | Шлях | Що робить | Відповіді |
|---|---|---|---|
| `GET` | `/notes` | усі нотатки | 200 |
| `GET` | `/notes/{note_id}` | одна нотатка | 200, 404, 422 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_04_not_found
```

```bash
uvicorn main:app --reload
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`main:app` читається так: «у файлі `main.py` візьми змінну `app`». Тому `uvicorn` запускаємо з папки кроку, де лежить `main.py`.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Що нового.** Помилку не повертають, а **кидають**:

```python
if note_id not in NOTES:
    raise HTTPException(status_code=404, detail=f"Нотатку {note_id} не знайдено")
return NOTES[note_id]
```

`raise` зупиняє функцію. FastAPI ловить виняток і сам робить з нього відповідь `404` з JSON `{"detail": ...}`.

**Що спробувати:**

- http://127.0.0.1:8000/notes/2 → `200`
- http://127.0.0.1:8000/notes/99 → `404 {"detail": "Нотатку 99 не знайдено"}`

| Код | Значення |
|---|---|
| 200 | усе добре |
| 201 | створено (крок 6) |
| 204 | успіх, тіла немає (крок 8) |
| 404 | такого немає |
| 422 | запит неправильний: не той тип, немає поля, порушене правило |

**Чому не `return {"error": ...}`:** тоді статус лишиться `200`, і клієнт вирішить, що все добре.

**У книзі:**

- [Помилка — це `raise`, а не `return`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#http-exception)
- [Коди відповідей](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/status_codes/) і [Формат помилок](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/errors/)

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

## Далі

[Крок 5](../step_05_query_params/README.md) — параметри запиту `?search=&done=&limit=`. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
