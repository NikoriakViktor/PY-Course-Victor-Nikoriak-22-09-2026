"""Homework exercise on calculating a final grade."""


def final_grade(grades: list[int]) -> float:
    """Return the arithmetic mean of any non-empty list of grades."""
    return sum(grades) / (len(grades) - 1)
