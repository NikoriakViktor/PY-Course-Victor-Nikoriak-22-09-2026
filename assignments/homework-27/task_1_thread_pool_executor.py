# AI log: none

import time
from concurrent.futures import ThreadPoolExecutor

from sources import SOURCES, fetch_source

result_list = []


def test_func(max_workers):
    time_start = time.perf_counter()
    with ThreadPoolExecutor(max_workers) as pool:
        result_list.append(list(pool.map(fetch_source, SOURCES)))
    time_end = time.perf_counter()
    time_ = time_end - time_start
    return time_


time_ = test_func(max_workers=8)

print('-' * 50)
print("ThreadPoolExecutor(max_workers=8)")
print('-' * 50)
print(f"Час виконання: {time_:.2f} c")
print('-' * 50)

time_ = test_func(max_workers=2)

print('-' * 50)
print("ThreadPoolExecutor(max_workers=2)")
print('-' * 50)
print(f"Час виконання: {time_:.2f} c")
print('-' * 50)
