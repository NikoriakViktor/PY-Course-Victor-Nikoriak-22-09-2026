# AI log: Використовував Gemini як ментора.
# Розібрав принцип табуляції (знизу вгору) та різницю з мемоізацією (зверху вниз).

# Одна клітинка словника — це кількість способів дійти до конкретної сходинки кроками по 1, 2 або 3.
# Вона сумує значення трьох попередніх сходинок (на 1, 2 і 3 менше).
# У таблиці можна зрозуміти кожен крок, а в інших методах це складно, якщо взагалі можливо.

from functools import cache


# неможливо простежити, виходить дуже багато гілок,
# йдемо від найбільшого значення до найменшого
# дуже багато повторень
def ways_naive(n):
    if n < 0:
        return 0
    if n == 0:
        return 1
    return ways_naive(n - 1) + ways_naive(n - 2) + ways_naive(n - 3)


# неможливо простежити, виходить дуже багато гілок,
# йдемо від найбільшого значення до найменшого
# @cache зберігає значення, тому значення не повторюються
@cache
def ways_memo(n):
    if n < 0:
        return 0
    if n == 0:
        return 1
    return ways_memo(n - 1) + ways_memo(n - 2) + ways_memo(n - 3)


# зрозумілі кроки, можна простежити
# йдемо від найменшого значення до найбільшого
# значення не повторюються
def ways_table(n):
    table = dict()
    table[0] = 1

    for i in range(1, n + 1):
        table[i] = table.get(i - 1, 0) + table.get(i - 2, 0) + table.get(i - 3, 0)
    return table.get(n, 0)


if __name__ == '__main__':
    # print(ways_naive(20))
    # print(ways_memo(20))

    assert [ways_table(n) for n in range(8)] == [1, 1, 2, 4, 7, 13, 24, 44]
    assert ways_table(30) == 53798080
    assert all(ways_naive(n) == ways_memo(n) == ways_table(n) for n in range(15))
