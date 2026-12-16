# Task 5

import random
# AI log: not used


def merge_sort(items, low=0, high=None,depth = 0):
    global max_depth
    if depth > max_depth:
        max_depth = depth
    if high is None:
        high = len(items)
    if high - low <= 1:
        return
    mid = (low + high) // 2
    merge_sort(items, low, mid, depth + 1)
    merge_sort(items, mid, high, depth + 1)
    i = low
    j = mid
    result = []
    while i < mid and j < high:
        if items[i] > items[j]:
            result.append(items[j])
            j += 1
        else:
            result.append(items[i])
            i += 1

    while i < mid:
        result.append(items[i])
        i += 1

    while j < high:
        result.append(items[j])
        j += 1

    k = 0
    while k < len(result):
        items[low + k] = result[k]
        return items





random_list = [random.randint(0, 10_000) for _ in range(1000)]
max_depth = 0
merge_sort(random_list)
print("merge sort, случайный:", max_depth)

# Для 1000 будет 11 уровней считая первый
# Для отсортированого из 1000 элементов тоже 11 ведь merge sort делит кусок по индексам, а не по значениям
# Деление всегда идет ровно пополам

