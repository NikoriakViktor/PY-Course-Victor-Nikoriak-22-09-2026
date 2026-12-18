# Task 1

# AI log: not used

class Person:

    def __init__(self, name):
        self.name = name

    def introduce(self):
        return(f"Hello, name is {self.name}")



class Student(Person):

    def __init__(self, name, index_school):
        super().__init__(name)
        self.index_school = index_school

    def introduce(self):
        parents_text = super().introduce()
        return parents_text + f". I have this index: {self.index_school}"

class Teacher(Person):

    def __init__(self, name, salary):
        super().__init__(name)
        self.salary = salary

    def introduce(self):
        parents_text = super().introduce()
        return parents_text + f". My salary is {self.salary}"



student_1 = Student("Rostyslav", 99577)

print(student_1.introduce())

teacher = Teacher("Ola", 20000)

print(isinstance(teacher, Person))  # True потому что обьект teacher относиться к классу Teacher, а сам class Teacher является дочерним классом Person
print(isinstance(teacher, Student)) # False teacher это обьект класса Teacher, Teacher в свою очеред также как и Student дочерний класс Person между Teacher and Student ничего общего кроме наследствия
print(issubclass(Teacher, Person)) # True Клас Teacher является потомком Person