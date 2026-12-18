# Popping past either end of a list, or from an empty list, raises IndexError; in-range pops still work.
from typing import List


def pick_value(i: int) -> str:
    xs: List[int] = [10, 20, 30]
    try:
        v = xs.pop(i)
    except IndexError:
        v = -1
    return str(v) + " " + str(len(xs))


def pop_from_empty() -> int:
    xs: List[int] = []
    try:
        v = xs.pop()
    except IndexError:
        v = -1
    return v


def drop_index(i: int) -> int:
    xs: List[int] = [10, 20, 30]
    try:
        xs.pop(i)
    except IndexError:
        return -1
    return len(xs)


def main():
    for i in [0, 2, -1, -3, 3, -4, 5]:
        print(i, pick_value(i))
    print("empty", pop_from_empty())
    for i in [1, 9]:
        print(i, drop_index(i))


if __name__ == "__main__":
    main()
