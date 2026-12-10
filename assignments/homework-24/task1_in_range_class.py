# AI log: запитував, чому yield у __next__ повертає об'єкт-генератор,
# та чим клас-ітератор відрізняється від генератора.

class InRange:
    def __init__(self, start, end, step=1):
        self._check(start, end, step)
        if step == 0:
            raise ValueError("Step cannot be 0.")
        self.start = start
        self.end = end
        self.step = step

    def __iter__(self):
        return self

    def __next__(self):
        if self.step > 0:
            if self.start >= self.end:
                raise StopIteration
        else:
            if self.start <= self.end:
                raise StopIteration
        result = self.start
        self.start += self.step
        return result

    @staticmethod
    def _check(*arg):
        for arg_ in arg:
            if isinstance(arg_, bool) or not isinstance(arg_, int):
                raise TypeError('Start and end must be int.')


# стара версія написана на функціях
# def in_range(start, end, step=1):
#     if step == 0:
#         raise ValueError("Крок не може бути 0.")
#     if step > 0:
#         while start < end:
#             yield start
#             start += step
#     if step < 0:
#         while start > end:
#             yield start
#             start += step


assert list(InRange(0, 5)) == list(range(0, 5))
assert list(InRange(10, 0, -3)) == [10, 7, 4, 1]
assert list(InRange(5, 1)) == []

# створили об'єкт ітератор без помилок
r = InRange(0, 3)

# викликавши двічі list(r), ми отримаємо пустий лист [], бо ітератор вже вичерпаний
print(list(r), list(r))  # [0, 1, 2] []

# в старому коді ми використовували функцію ітератор, вона має компактний вигляд, сама зберігає локальний стан змінних та підіймає StopIteration,
# в новому коді ми написали клас, в ньому можна додати власний інтерфейс та методи(наприклад подивитися поточний або наступний елемент),
# для простої послідовності, я б обрав функцію генератор, а клас використовував би в складніших ситуаціях
