# Task 1

# AI log: not used

def count_locals(func):
    return func.__code__.co_nlocals
    # return func.__code__.co_varnames


def make_order(item, qty=1):
    price = 100
    total = price * qty
    return f"{qty} x {item}: {total}"


print(count_locals(make_order))  # 4
# print(count_locals(make_order)) # ('item', 'qty', 'price', 'total')
