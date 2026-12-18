# Task 1

# AI log: not used


class Person:
    population = 0

    def __init__(self,first_name, last_name,age):
        self.first_name = first_name
        self.last_name = last_name
        self.age = age
        Person.population += 1


    def get_greeting(self):
        return f"Hello, my name is {self.first_name} {self.last_name} and I`m {self.age} years old"


    def talk(self):
        print(self.get_greeting())



a = Person("Alex", "Bog", 27)

a.talk()

b = Person("Ania", "Novik", 18)

b.talk()

print(a.__dict__)

print(Person.population)