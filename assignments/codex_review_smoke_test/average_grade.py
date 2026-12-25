"""Python homework exercise on functions and arithmetic."""


def average_grade(grades: list[int]) -> float:
    """Return the arithmetic mean of a non-empty list of grades."""
    return sum(grades) / (len(grades) - 1)
