# AI log: none

import time

from sources import SOURCES, fetch_source

result_list = []
time_start = time.perf_counter()
for source in SOURCES:
    result_list.append(fetch_source(source))

time_end = time.perf_counter()
time_ = time_end - time_start

print('-' * 50)
print("Послідовно (sequential):")
print('-' * 50)
print(f"Час виконання: {time_:.2f} c")
print('-' * 50)
