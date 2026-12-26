# Task 5

import functools


# AI log: not used

class TypeDecorators:
    @staticmethod
    def to_int(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            try:
                return int(result)
            except (TypeError, ValueError, OverflowError):
                return result

        return wrapper

    @staticmethod
    def to_str(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            try:
                return str(result)
            except (TypeError, ValueError, OverflowError):
                return result

        return wrapper

    @staticmethod
    def to_bool(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            if isinstance(result,str):
                try:
                    text = result.strip().lower()
                except (TypeError, ValueError, OverflowError):
                    return result
                if text == "true" or text == "1":
                    return True
                elif text == "false" or text == "0" or text == "":
                    return False
                return result
            try:
                return bool(result)
            except (TypeError, ValueError, OverflowError):
                return result

        return wrapper

    @staticmethod
    def to_float(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            try:
                return float(result)
            except (TypeError, ValueError, OverflowError):
                return result

        return wrapper

@TypeDecorators.to_int
def do_nothing(string):
    return string


@TypeDecorators.to_bool
def do_something(string):
    return string


assert do_nothing("25") == 25
assert do_something("True") is True
assert do_something("False") is False
assert do_something("Unknown") == "Unknown"


# В данной задаче использовал @staticmethod потому что здесь не нужен экземпляр класса,
# здесь с наружи класа приходит функции, не нужен ни self ни cls
# Также использовал импорт functools что бы оставить имя функции прежним
