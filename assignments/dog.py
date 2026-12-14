# Task 3

import math
# AI log: not used

class Dog:
    age_factor = 7

    def __init__(self, age):
        self.age = age

    @property
    def age(self):
        return self._age

    @age.setter
    def age(self,age):
        if not(isinstance(age,(int,float))) or isinstance(age,bool):
            raise TypeError("Age must be only number")
        if not math.isfinite(age):
            raise ValueError("Age must be only number")
        if age <= 0:
            raise ValueError("Age cannot be negative.")
        self._age = age

    @property
    def human_age(self):
        return round(self.age * self.age_factor, 2)



d = Dog(3)
print(d.human_age)   # 21
d.age = 2.5
print(d.human_age)   # 17.5
Dog("three")        # TypeError
d.human_age = 5

# В отличии от старой версии кода здесь присутсвую гетеры и сетеры, старый код сломается потому что вызов human_age теперь без скобок
# код сам решает когда прочитать, а когда запустить проверку и записать данные
# теперь при попытке напрямую изменить атрибут age будет запускатся проверка, по сути код не сломается просто добавляется проверка
# которую никто не заметит до момента ввода неправильного значения


