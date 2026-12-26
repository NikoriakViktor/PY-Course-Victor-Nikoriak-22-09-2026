# Task 3


# AI log: not used

class Boss:
    def __init__(self, id_, name, company):
        self.id = id_
        self.name = name
        self.company = company
        self._workers = []

    def __repr__(self):
        return f"{self.__class__.__name__}({self.id}, {self.name!r}, {self.company!r})"

    @property
    def workers(self):
        return tuple(self._workers)

    def add_worker(self, new_worker):
        if not isinstance(new_worker, Worker):
            raise TypeError("worker must be Worker")
        new_worker.boss = self


class Worker:
    def __init__(self, id_, name, company, boss):
        if not isinstance(id_, int) or isinstance(id_, bool):
            raise TypeError("id must be an integer")
        self.id = id_
        self.name = name
        self.company = company
        self._boss = None
        self.boss = boss



    @property
    def boss(self):
        return self._boss

    @boss.setter
    def boss(self, new_boss):
        if not isinstance(new_boss, Boss):
            raise TypeError("boss must be a Boss")
        if new_boss is self._boss:
            return
        if self._boss is not None:
            self._boss._workers.remove(self)
        new_boss._workers.append(self)
        self._boss = new_boss

    def __repr__(self):
        return f"{self.__class__.__name__}({self.id}, {self.name!r}, {self.company!r}, boss={self._boss.name!r})"


anna = Boss(1, "Anna", "Beetroot")
print(anna)  # Boss(1, 'Anna', 'Beetroot')
print(anna.workers)  # ()

anna = Boss(1, "Anna", "Beetroot")
oleh = Boss(2, "Oleh", "Beetroot")
ira = Worker(10, "Ira", "Beetroot", anna)

# Повторение с прошлого урока это сеттер, новое это связь двух обьектов которые нужно обновлять одновременно для работы кода
