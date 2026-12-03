# Task 2


# AI log: not used

class Dog:
    age_factor = 7

    def __init__(self, age):
        self.age = self.validate(age)

    def validate(self, age):
        if isinstance(age, (int, float)):
            return age
        else:
            raise TypeError("Введите число")

    def human_age(self):
        return round(self.age * self.age_factor, 2)


