# AI log: розбирали, чому return self робить контейнер одноразовим і ламає вкладені цикли, переписав __iter__ через генератор з yield.

class Sentence:
    def __init__(self, text):
        self.text = text.split()

    def __iter__(self):
        for word in self.text:
            yield word

    def __len__(self):
        return len(self.text)

    def __getitem__(self, item):
        return self.text[item]

    def __contains__(self, item):
        return item in self.text


class Sentence1:
    def __init__(self, text):
        self.text = text.split()

    def __len__(self):
        return len(self.text)

    def __getitem__(self, item):
        return self.text[item]


s = Sentence("Python is fun")
print([word for word in s])  # ['Python', 'is', 'fun']
print([word for word in s])  # ['Python', 'is', 'fun']
print(s[0], s[-1], len(s))  # Python fun 3
print("is" in s)  # True

try:
    s[10]  # IndexError
except IndexError as e:
    print(f"Error: {e}")

for word in s:
    for word1 in s:
        print((word, word1))

## в класі копії, цикл for продовжить працювати, бо коли немає __iter__, Python починає ітеруватися за __getitem__.
for word in Sentence1("Python is fun"):
    print(word)
