# Task 1
import math


# AI log: not used

class BankAccount:

    def __init__(self, owner, balance=0):
        self.owner = owner
        if balance == 0:
            self._balance = balance
        else:
            self._balance = self._check_amount(balance)

    @property
    def balance(self):
        return self._balance

    def deposit(self, amount):
        self._check_amount(amount)
        self._balance += amount

    def _check_amount(self, amount):
        if not (isinstance(amount, int) or isinstance(amount, float)) or isinstance(amount,
                                                                                    bool):
            raise ValueError("Amount must be only number")
        if not math.isfinite(amount):
            raise ValueError("Amount must be only number")
        if amount <= 0:
            raise ValueError("Amount cannot be negative.")
        return amount

    def withdraw(self, amount):
        self._check_amount(amount)
        if self._balance - amount < 0:
            raise ValueError(f"Insufficient funds, balance is {self._balance}")
        self._balance -= amount


acc = BankAccount("Ira", 100)
acc.deposit(50)
acc.withdraw(30)
print(acc.balance)

acc.balance = 1000
# AttributeError: property 'balance' of 'BankAccount' object has no setter
# Ошибка здесь из за того что мы вызываем метод, но дальше из за того что мы не прописали повидение класса
# он не знает что делать с этим, из за этго присваивание и не срабатывает
acc._balance = 1000
# Здесь все вызовется и пройдет, но по договерености так делать не нужно ведь это нарушает PEP-8
# Если сделать то то обойдутся все проверки и туда можно поставить что угодно, из за чего код может сломатся
