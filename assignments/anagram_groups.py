# Task 3
import string

# AI log: Not used

# words = ["eat", "tea", "tan", "ate", "nat", "bat"]

def group_anagrams(words):
    anagrams = {}
    for i in range(0, len(words)):
        key = sorted(words[i])
        key = "".join(key)
        anagrams.setdefault(key,[])
        if words[i] in anagrams[key]:
            continue
        anagrams.setdefault(key,[]).append(words[i])


    # Данный цикл был добавлен для 3 задания что бы он не возвращал анограмы с 1 словом
    anagrams_keys = list(anagrams.keys())
    for key in anagrams_keys:
        if len(anagrams[key]) == 1:
            del anagrams[key]




    return list(anagrams.values())

# print(group_anagrams(words))


words = []

with open("notes.txt", "r", encoding="utf-8") as f:
    table = str.maketrans("", "", string.punctuation)
    for line in f:
        words.extend(line.translate(table).lower().split())


file_anagrams = group_anagrams(words)

sorted_file_anagrams = sorted(file_anagrams, key=len, reverse=True)

print(sorted_file_anagrams[:3])



# Функция написанная ии

# def group_anagrams(words):
#     groups = {}
#
#     for word in words:
#         key = "".join(sorted(word.lower()))
#         groups.setdefault(key, []).append(word)
#
#     return list(groups.values())



