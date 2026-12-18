# Task 3
from os import remove


# AI log: not used

class SquareNums:

    def square_nums(self, numbers):
        return [i ** 2 for i in numbers]


class RemovePositives:

    def remove_positives(self, numbers):
        return [i for i in numbers if i <= 0]


class FilterLeaps:

    def filter_leaps(self, list_years):
        return [i for i in list_years if (i % 4 == 0 and i % 100 != 0) or i % 400 == 0]


class Mathematician(SquareNums, RemovePositives, FilterLeaps):
    pass

m = Mathematician()
assert m.square_nums([7, 11, 5, 4]) == [49, 121, 25, 16]
assert m.remove_positives([26, -11, -8, 13, -90]) == [-11, -8, -90]
assert m.filter_leaps([2001, 1884, 1995, 2003, 2020]) == [1884, 2020]

print(Mathematician.__mro__)

# (<class '__main__.Mathematician'>, <class '__main__.SquareNums'>, <class '__main__.RemovePositives'>, <class '__main__.FilterLeaps'>, <class 'object'>)
# Я прогнозировал примерно такой вывод но забыл за object
# При смене порядка наследования класса Mathematician у нас изменится порядок __mro__
# оно будет в том порядке в котором мы выставим в наследовании то есть с лева на право