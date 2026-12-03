# Task 1

# AI log: not used
from collections import Counter


text = "the cat and the dog and the bird and the cat"

counts = {}

for word in text.split():
    counts[word] = counts.get(word, 0) + 1



print(counts)

print(sorted(counts.items(), key=lambda x:x[1], reverse=True)[:3])

print(Counter(text.split()).most_common(3))

nums = [11, 2, 15, 7, 26, 19]


def two_sum(nums, target):
    seen = {}
    for index,num in enumerate(nums):
        if target - num in seen:
            return (seen[target-num], index)
        seen[num] = index

    return None


print(two_sum(nums, 9))
print(two_sum(nums, 26))
print(two_sum(nums, 100))
