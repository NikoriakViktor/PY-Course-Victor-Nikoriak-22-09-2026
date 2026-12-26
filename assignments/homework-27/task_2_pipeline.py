# AI log: покроково розбирався, як побудувати конвеєр; уточнював різницю між корутиною та Task.
# Були труднощі з ProcessPoolExecutor (що саме передавати в map і як правильно зв'язати
# контрольні суми з назвами джерел) та з реалізацією послідовного baseline для порівняння часу.

import asyncio
import time

from concurrent.futures import ProcessPoolExecutor

from sources import SOURCES, fetch_source_async, checksum, fetch_source


async def download(name, semaphore):
    """
    Оголошуємо корутинну функцію download, яка асинхронно завантажує дані з одного джерела.

    Через async with semaphore запускаємо асинхронний менеджер контексту.
    Семафор тримає в собі лічильник ключів (у нашому випадку їх 3): при кожному вході менеджер бере вільний ключ і віднімає від лічильника 1,
    коли лічильник вичерпується (0), корутина стає в чергу очікування семафора й віддає керування циклу подій.
    На виході з блоку ключ гарантовано повертається (+1) — навіть при винятку — і запускає наступну задачу з черги.

    Якщо отримуємо 'jira', одразу генеруємо штучну помилку ConnectionError для перевірки збоїв.

    Інакше викликаємо fetch_source_async(name), яка повертає об'єкт-корутину.
    Оператор await очікує її результат і на час очікування віддає керування виконанням циклу подій, щоб той міг перемикатися на інші готові задачі.
    Щойно відповідь приходить, функція повертає результат.
    """

    async with semaphore:
        if name == 'jira':
            raise ConnectionError("Connection error")
        return await fetch_source_async(name)


def run_baseline():
    successes_b = dict()
    errors_b = dict()
    for name in SOURCES:
        try:
            if name == 'jira':
                raise ConnectionError("Connection error")
            successes_b[name] = checksum(fetch_source(name))
        except ConnectionError:
            errors_b[name] = "Connection error"
    return successes_b, errors_b


async def main():
    """
    Корутина-координатор усього етапу завантаження даних.

    Створює один спільний лічильник asyncio.Semaphore(3) на 3 ключі та формує список wait_list, із об’єктів-корутин download (ще не запускаючи їх),
    передаючи кожній той самий семафор.

    Далі розпаковує wait_list через * у asyncio.gather: gather огортає корутини в Task і передає в цикл подій для конкурентного виконання.
    Прапор return_exceptions=True не дає виняткам обвалити весь збір, а кладе об’єкт помилки прямо у список result на позицію джерела, яке впало.
    Оператор await ставить main() на паузу, доки не завершаться всі задачі, і повертає результати строго в початковому порядку wait_list.

    Оскільки порядок збережено, цикл for item, value in zip(SOURCES, result) об’єднує кожне джерело з його результатом,
    перевіряє на помилку та повертає два словники — із валідними даними та помилками.
    """

    semaphore = asyncio.Semaphore(3)
    wait_list = [download(source, semaphore) for source in SOURCES]

    result = await asyncio.gather(*wait_list, return_exceptions=True)
    successes, errors = dict(), dict()

    for item, value in zip(SOURCES, result):
        if isinstance(value, Exception):
            errors[item] = value
        else:
            successes[item] = value
    return successes, errors


if __name__ == '__main__':
    time_start = time.perf_counter()
    successes_, errors_ = asyncio.run(main())

    with ProcessPoolExecutor(max_workers=8) as executor:
        result = dict(zip(successes_,
                          executor.map(checksum, successes_.values())))

    time_end = time.perf_counter()
    full_time = time_end - time_start

    print('-' * 50)
    print("Pipeline")
    print('-' * 50)
    print(f"Час виконання: {full_time:.2f} c"
          f"\nКількість успішних джерел: {len(successes_)}"
          f"\nКількість помилок: {len(errors_)} - {errors_}"
          f"\nКонтрольні суми: {result}")
    print('-' * 50)

    time_start = time.perf_counter()
    successes_b, errors_b = run_baseline()
    time_end = time.perf_counter()
    full_time = time_end - time_start

    print("Baseline pipeline")
    print('-' * 50)
    print(f"Час виконання: {full_time:.2f} c"
          f"\nКількість успішних джерел: {len(successes_b)}"
          f"\nКількість помилок: {len(errors_b)} - {errors_b}"
          f"\nКонтрольні суми: {successes_b}")
    print('-' * 50)
