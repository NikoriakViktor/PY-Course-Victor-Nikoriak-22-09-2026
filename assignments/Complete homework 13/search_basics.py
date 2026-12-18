#

def linear_search(items, target):
    comparisons = 0
    i = 0
    while i < len(items):
        comparisons += 1
        if items[i] == target:
            return (i, comparisons)
        i += 1
    return (-1, comparisons)


def binary_search(items, target):
    low = 0
    high = len(items) - 1
    comparisons = 0
    while low <= high:
        mid = (low + high) // 2
        comparisons += 1
        if items[mid] == target:
            return (mid, comparisons)
        elif target < items[mid]:
            high = mid - 1
        else:
            low = mid + 1
    return (-1, comparisons)
