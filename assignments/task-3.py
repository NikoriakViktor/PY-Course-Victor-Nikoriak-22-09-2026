# Task 3

# AI log: not used

def inspector(func):
    return (f"Func name: {func.__code__.co_name}\n"
            f"Func docs: {func.__doc__}\n"
            f"Num of local variables: {func.__code__.co_nlocals}\n"
            f"Name of local variables: {func.__code__.co_varnames}\n")



def make_order(item, qty=1):
    '''Hello world its make_order'''
    price = 100
    total = price * qty
    return f"{qty} x {item}: {total}"


print(inspector(make_order))


# print(inspector(len))

# У нас возникла ошибка из за того что у len нет такого атрибута как __code__, так как len написан на языке C

# AttributeError: 'builtin_function_or_method' object has no attribute '__code__'. Did you mean: '__call__'?

# print(inspector(inspector))

# Func name: inspector
# Func docs: None
# Num of local variables: 1
# Name of local variables: ('func',)