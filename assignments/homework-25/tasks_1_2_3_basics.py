# AI log: ментор допоміг зрозуміти механіку стеку викликів у рекурсії, формулу правого індексу (-1 - index) в is_palindrome,
# порядок перевірок в sum_of_digits та різницю між стеком рекурсії й роботою циклу/зрізу.

# У рекурсії кожен крок створює новий виклик на стеку, тому 1500 викликів перевищують ліміт Python у 1000,
# в циклі чи зрізі нових викликів немає, код працює в межах одного виклику, тому глибина стеку не росте.
# RecursionError: maximum recursion depth exceeded

import sys


def to_power(x, exp):
    if not isinstance(exp, int) or isinstance(exp, bool):
        raise ValueError("Expect number.")
    elif exp < 0:
        raise ValueError(f"Exponent {exp} must be >= 0.")
    elif exp == 0:
        return 1
    return x * to_power(x, exp - 1)


def mult(a, n):
    if not isinstance(n, int) or isinstance(n, bool):
        raise ValueError("Expect number.")
    elif n < 0:
        raise ValueError(f"Multiplier {n} must be >= 0.")
    if n == 0:
        return 0
    return a + mult(a, n - 1)


def reverse(text):
    if len(text) < 1:
        return ''
    return reverse(text[1:]) + text[0]


def is_palindrome(text, index=0):
    if index >= len(text) // 2:
        return True
    elif text[index] != text[-1 - index]:
        return False
    return is_palindrome(text, index + 1)


def sum_of_digits(digits):
    if not isinstance(digits, str):
        raise TypeError("Expect string.")
    elif len(digits) < 1:
        return 0
    elif digits[0] not in ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']:
        raise ValueError("Expect digits str.")
    return int(digits[0]) + sum_of_digits(digits[1:])


# to_power(), mult()

# Спуск (виклики):
# 1. to_power(2, 3) -> чекає 2 * to_power(2, 2)
# 2. to_power(2, 2) -> чекає 2 * to_power(2, 1)
# 3. to_power(2, 1) -> чекає 2 * to_power(2, 0)
# 4. to_power(2, 0) -> базовий випадок, повертає 1

# Підйом (повернення):
# 5. to_power(2, 0) повернуло 1
# 6. to_power(2, 1) повернуло 2 * 1 = 2
# 7. to_power(2, 2) повернуло 2 * 2 = 4
# 8. to_power(2, 3) повернуло 4 * 2 = 8

try:
    to_power(2, -1)  # ValueError
except ValueError as e:
    print(e)

try:
    mult(2, -4)  # ValueError
except ValueError as e:
    print(e)

assert to_power(2, 3) == 8
assert to_power(3.5, 2) == 12.25
assert to_power(5, 0) == 1
assert mult(2, 4) == 8
assert mult(2, 0) == 0

# reverse()
print(reverse('hello'))
print(reverse("o") == "o")
print(reverse("") == "")

print(sys.getrecursionlimit())  # 1000
try:
    reverse("a" * 1500)  # RecursionError: maximum recursion depth exceeded
except RecursionError as e:
    print('RecursionError:', e)

# is_palindrome()
print(is_palindrome("mom"))
print(is_palindrome("sassas"))
print(is_palindrome("o"))
print(is_palindrome(""))
print(is_palindrome("moon"))

# sum_of_digits()
print(sum_of_digits('26'))
print(sum_of_digits('1111'))
print(sum_of_digits('2948'))
print(sum_of_digits(''))

try:
    # print(sum_of_digits(26))
    # print(sum_of_digits(True))
    print(sum_of_digits("test"))
except ValueError as e:
    print('ValueError:', e)
except TypeError as e:
    print('TypeError:', e)
