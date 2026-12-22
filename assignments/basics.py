# Task 1


# AI log: not used


def to_power(x, exp):
    # print(f"to_power({x}, {exp})")
    if not isinstance(exp, int) or isinstance(exp, bool) or exp < 0:
        raise ValueError("Exp is not good")
    if exp == 0:
        return 1
    return x * to_power(x, exp - 1)


def mult(a, n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("N is not good")
    if n == 0:
        return 0
    return a + mult(a, n - 1)


assert to_power(2, 3) == 8
assert to_power(3.5, 2) == 12.25
assert to_power(5, 0) == 1
assert mult(2, 4) == 8
assert mult(2, 0) == 0


# to_power(2, -1)  # ValueError
# mult(2, -4)  # ValueError


def reverse(text):
    if text == "":
        return ""
    return reverse(text[1:]) + text[0]


# print(reverse("hello"))


def is_palindrome(text, index=0):
    if index >= len(text) / 2:
        return True
    if text[index] != text[-1 - index]:
        return False

    return is_palindrome(text,index+1)


# print(is_palindrome("hello"))


def sum_of_digits(numbers):
    if numbers == "":
        return 0
    if not isinstance(numbers,str):
        raise TypeError("Numbers should be a string")
    if numbers[0] not in "1234567890":
        raise ValueError("Number should be int in string")
    return sum_of_digits(numbers[1:]) + int(numbers[0])



print(sum_of_digits("289"))
