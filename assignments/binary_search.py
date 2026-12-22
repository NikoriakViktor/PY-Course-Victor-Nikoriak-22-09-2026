# Task 4

# AI log: not used

calls = 0

def binary_search(items, target, low=0, high=None):
    global calls
    calls += 1
    if high is None:
        high = len(items) - 1
    if low > high:
        return -1
    mid = (low + high) // 2
    if items[mid] == target:
        return mid
    if target > items[mid]:
        low = mid + 1
        return binary_search(items, target, low, high)
    else:
        high = mid - 1
        return binary_search(items,target,low,high)




data = list(range(0, 2000, 2))
assert binary_search(data, 42) == 21
assert binary_search(data, 41) == -1
assert binary_search(data, 1998) == 999
assert binary_search([], 5) == -1


# 1000 элементов: будет всего 11 вызовов ведь именно столько нужно что бы поделить 1000 на 2 что бы остался 1 элемент
# 1 000 000 элементов: А для него 21 все также столько раз нужно поделить на 2

max_calls = 0
for target in range(-1, 2001):
    calls = 0
    binary_search(data, target)
    if calls > max_calls:
        max_calls = calls
print("1000 элементов, максимум вызовов:", max_calls)

big = list(range(1_000_000))
calls = 0
binary_search(big, 1_000_000)
print("1 000 000 элементов, вызовов:", calls)


