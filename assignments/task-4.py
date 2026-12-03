# Task 4

# AI log: not used

from functools import reduce

prices = ["120", "80", "45", "300"]

numbers = list(map(int, prices))
cheap = filter(lambda p: p < 100, numbers)
print("Cheap:", cheap)

total = reduce(lambda acc, p: acc + p, numbers)
print("Total:", total)

names = sorted(["Olena", "Ira", "Bohdan"], key=len)
print(names)


# Ошибки были две первая была такая что map возвращает iterator
# в первом преобразование в лист исчерпало весь итератор из за чего мы получили сразу ошибку
# все это исправляется тем что мы превращаем итеатор сразу в список и дальше уже с ним работаем
# Вторая ошибка это в sorted когда мы передаем обьект функции то мы передаем саму функцию, а не ее значение