# AI log: за допомогою AI-ментора розібрався з роботою циклу подій, розпакуванням списку корутин, збереженням результату імпорту.

import asyncio
import time

from sources import fetch_source_async, SOURCES


async def main():
    wait_list = []
    for source in SOURCES:
        wait_list.append(fetch_source_async(source))
    return await asyncio.gather(*wait_list)


time_start = time.perf_counter()
result = asyncio.run(main())
time_end = time.perf_counter()
time_ = time_end - time_start

print('-' * 50)
print("Asyncio")
print('-' * 50)
print(f"Час виконання: {time_:.2f} c")
print('-' * 50)
