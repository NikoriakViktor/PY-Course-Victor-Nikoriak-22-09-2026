# Task 4

# AI log: not used


class CustomException(Exception):

    def __init__(self, msg):
        super().__init__(msg)
        self.write_log(msg)

    def write_log(self, msg):
        with open('logs.txt', 'a', encoding='utf-8') as log:
            log.write(msg)
            log.write("\n")


try:
    raise CustomException("First error: something went wrong")
except CustomException as e:
    print(f"Caught: {e}")

try:
    raise CustomException("Second error: invalid value")
except CustomException as e:
    print(f"Caught: {e}")

# То что у меня записалось в logs
# First error: something went wrong
# Second error: invalid value


# Использовал режим файла "a" потому что он добавляет в файл текст не переписывая его
# Если бы было w то после каждого открытия файла, он бы перезаписывался
# в файле бы осталась только Second error: invalid value


