# Task 4
import math, functools


# AI log: not used

@functools.total_ordering
class Fraction:

    def __init__(self, numerator,denominator):
        if not isinstance(numerator, int) or isinstance(numerator, bool):
            raise TypeError("Numerator and denominator must be an integer")
        if not isinstance(denominator, int) or isinstance(denominator, bool):
            raise TypeError("Numerator and denominator must be an integer")
        if denominator == 0:
            raise ZeroDivisionError("Denominator can`t be zero")
        if denominator < 0:
            numerator *= -1
            denominator *= -1
        g = math.gcd(numerator,denominator)

        self._numerator = numerator // g
        self._denominator = denominator // g


    @property
    def numerator(self):
        return self._numerator

    @property
    def denominator(self):
        return self._denominator

    def __str__(self):
        return f"{self._numerator}/{self._denominator}"

    def __repr__(self):
        return f"{self.__class__.__name__}({self._numerator}, {self._denominator})"

    def __add__(self, other):
        if not isinstance(other, Fraction):
            return NotImplemented
        return Fraction((self._numerator * other._denominator + self._denominator * other._numerator), (self._denominator * other._denominator))

    def __sub__(self, other):
        if not isinstance(other, Fraction):
            return NotImplemented
        return Fraction((self._numerator * other._denominator - self._denominator * other._numerator), (self._denominator * other._denominator))

    def __mul__(self, other):
        if not isinstance(other, Fraction):
            return NotImplemented
        return Fraction(self._numerator * other._numerator, self._denominator * other._denominator)


    def __truediv__(self, other):
        if not isinstance(other, Fraction):
            return NotImplemented
        return Fraction(self._numerator * other._denominator, self._denominator * other._numerator)

    def __eq__(self, other):
        if not isinstance(other, Fraction):
            return NotImplemented
        return self._numerator == other._numerator and self._denominator == other._denominator


    def __lt__(self, other):
        if not isinstance(other, Fraction):
            return NotImplemented
        return self._numerator * other._denominator < self._denominator * other._numerator

    def __hash__(self):
        return hash((self._numerator, self._denominator))


f = Fraction(2, 4)
print(f)              # 1/2
print(repr(f))        # Fraction(1, 2)
print(f.numerator)    # 1

print(Fraction(1, 2) + Fraction(1, 4))   # 3/4

x = Fraction(1, 2)
y = Fraction(1, 4)
print(x - y)        # 1/4
print(x * y)        # 1/8
print(x / y)        # 2/1

print(Fraction(1, 2) == Fraction(2, 4))   # True
print(y < x)                              # True
print(x >= y)                             # True
print(sorted([x, y, Fraction(1, 3)]))\


s = {Fraction(1, 2), Fraction(2, 4)}
# Перед запуском: будет ошибка скорее всего неверные данные или типа того
print(s)

# TypeError: unhashable type: 'Fraction'
# Причина данной ошибки в том что после изменения поведения класса через метод eq для сравнения, метод hash стал None

Fraction(1, 2) + 1
# Такое не пройдет в моей классе из за того что я прописал что могут добавлятся только обьекты моего класса
# А так как у 1 свой класс мой код вернет NotImplemented что дословно я не умею, дальше python пойдет в класс
# int что бы узнать умеет ли он, но он тоже ничего не знает о моей классе и уже он вернет ошибку
