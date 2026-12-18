# Task 2
import time
# AI log: not used

from collections import Counter

def is_anagram(a, b):
    return Counter(a.lower().replace(" ", "")) == Counter(b.lower().replace(" ", ""))

def is_anagram_is_sorted(a, b):
    return sorted(a.lower().replace(" ", "")) == sorted(b.lower().replace(" ", ""))

# Counte эффективней просто потому что время выполнения алгоритма зависит от величины списка то есть O(n)
# Sorted имеет меньшую эфективность потому что его время выполенния составляет O(log(n)), помимо разбития элементов он также их сортирует что
# тем самым дает большее время выполнения

# print(is_anagram("Listen", "silent"))
# print(is_anagram("conversation", "voices rant on"))



def two_sum(nums, target):
    seen = {}
    for index,num in enumerate(nums):
        if target - num in seen:
            return (seen[target-num], index)
        seen[num] = index

# Функция ломается из за двух циклов, первый цикл записывает все данные в словарь, а второй цикл его уже проверяет
# проблема в том что фунция проверяет есть ли элемент 6-3 в списке, из за этого она и возращает тот же елемент дважды

# Моя новая функция сначало проверяет элемент и только после этого записывает его в словарь

big = list(range(20_000))

def two_sum_nested(nums,target):
    for index, num in enumerate(nums):
        for targetIndex in range(index+1, len(nums)):
            if num + nums[targetIndex] == target:
                return (index, targetIndex)

    return None


# print(two_sum([3, 1, 4], 6))

start = time.perf_counter()

two_sum(big,-1)

end = time.perf_counter()

print(end - start)

# 0.0010408329544588923

start = time.perf_counter()


two_sum_nested(big,-1)

end = time.perf_counter()

print(end - start)

# 4.4322859580861405

