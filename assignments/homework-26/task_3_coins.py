# AI log: Використовував Gemini як ментора.
# Ментор допоміг розібратися з логікою заповнення таблиці.

# min_coins шукає найменшу кількість монет.
# make_change спочатку бере найбільшу монету, і переходить до менших, коли не виходить зібрати суму далі.
# Для [1, 3, 4] кожне наступне проблемне число йде через 4 (6, 10, 14, 18, 22, 26, 30)
# і дає остачу 2 при діленні на 4, тому жадібний алгоритм витрачає більше монет.

from task_2_change import make_change


def min_coins(amount: int, coins):
    coins = sorted(coins)
    table = dict()
    table[0] = 0

    for s in range(1, amount + 1):
        for coin in coins:
            if s - coin >= 0:
                if s - coin in table:
                    candidate = table[s - coin] + 1
                    if s not in table or table[s] > candidate:
                        table[s] = candidate
    return table.get(amount, None)


if __name__ == '__main__':
    assert min_coins(6, [1, 3, 4]) == 2
    assert min_coins(68, [1, 2, 5, 10, 20, 50]) == 5
    assert min_coins(3, [2, 5]) is None
    assert min_coins(0, [1]) == 0

    coins1 = [1, 3, 4]
    list1 = []
    
    for i in range(1, 31):
        if len(make_change(i, coins1)) > min_coins(i, coins1):
            list1.append(i)
    print(list1)
