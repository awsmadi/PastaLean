# A pop whose value is returned, or added to a running sum, raises KeyError for a missing key.
from typing import Dict, List


def pop_or_minus_one(k: str) -> int:
    d: Dict[str, int] = {"a": 1}
    try:
        return d.pop(k)
    except KeyError:
        return -1


def sum_popped(keys: List[str]) -> int:
    d: Dict[str, int] = {"a": 1, "b": 2}
    t = 0
    for k in keys:
        try:
            t += d.pop(k)
        except KeyError:
            t += 100
    return t


def main():
    for k in ["a", "q"]:
        print(k, pop_or_minus_one(k))
    print(sum_popped(["a", "zz", "b", "a"]))


if __name__ == "__main__":
    main()
