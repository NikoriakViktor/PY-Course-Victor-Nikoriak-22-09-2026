# Task 1

# AI log: not used

class Ball:

    def __init__(self,color):
        self.color = color

    def __str__(self):
        return f"a {self.color} ball"

    def __repr__(self):
        return f"{self.__class__.__name__}({self.color!r})"




b = Ball("red")

print(b)
print(repr(b))

print([b, Ball("blue")]) # [Ball('red'), Ball('blue')] здесь из за списка вызывается метод repr

print(f"I have {b}") # I have a red ball здесь используется метод str потому получим такой вывод

# Если мы в консоле вызывовем обьект b, то автоматически вызовится метод repr


# property-dunder-methonds % python3 -i task_1.py
# a red ball
# Ball('red')
# [Ball('red'), Ball('blue')]
# I have a red ball
# >>> b
# Ball('red')
# >>> b
# Ball('red')

