# Task 2

# AI log:not used

class Safe:
    def __init__(self,code):
        self.__code = code

    def open(self,code):
        return code == self.__code

s = Safe("4821")

print(s.__dict__)
# {'_Safe__code': '4821'}

print(s._Safe__code)

# При запуске этого кода, обьект просто созздаст еще один атрибут с буквальным именем __code
# Когда мы в класе создаем такое имя оно переписывается на _Safe__code, и это абсолютно два разных атрибута
# При вызове метода open клас все также будет сравнивать атрибут _Safe__code с ново введеным
s.__code = "0000"
print(s.open("4821")) # True

print(s.__dict__)