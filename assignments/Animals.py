# Task 2

# AI log:not used


class Animals:



    def talk(self):
        return "..."


class Dog(Animals):

    def talk(self):
        return "Woof woof"


class Cat(Animals):

    def talk(self):
        return "Meow meow"


def talk(object):
    print(object.talk())


class Duck:


    def talk(self):
        return "quack quack"


cat = Cat()

talk(cat)

talk(Duck())
# Я ожидал что это сработает потому что это называется утиной типизацией
# то есть не обьязательно быть потомком Animal. Обьекту достаточно иметь то что от него просят
