"""`math.log(x, base)`: the two-argument form is `log(x) / log(base)`.

Entropy sums, int and float bases, and int arguments. Values that depend on the last bit of the
platform's `log` are printed through `round(..., 9)`; `log(x, x)` and `log(1, base)` are exact.
"""
import math
from typing import List


def entropy(ps: List[float]) -> float:
    e = 0.0
    for p in ps:
        if p > 0:
            e = e - p * math.log(p, 2)
    return e


def entropy_in_base(ps: List[float], base: int) -> float:
    e = 0.0
    for p in ps:
        if p > 0:
            e = e - p * math.log(p, base)
    return e


def log_ten(x: float) -> float:
    return math.log(x, 10)


def log_two(x: float) -> float:
    return math.log(x, 2.0)


def log_int(x: int, b: int) -> float:
    return math.log(x, b)


def log_float(x: float, b: float) -> float:
    return math.log(x, b)


def main():
    ps: List[float] = [0.5, 0.25, 0.25]
    print(round(entropy(ps), 9))
    print(round(entropy_in_base(ps, 2), 9))
    print(round(entropy_in_base(ps, 4), 9))
    for x in [1000.0, 100.0, 1.0, 0.5]:
        print(x, round(log_ten(x), 9))
    for x in [8.0, 0.25, 1.0]:
        print(x, round(log_two(x), 9))
    xs: List[int] = [8, 1024, 1, 81]
    bs: List[int] = [2, 2, 3, 3]
    for i in range(len(xs)):
        print(xs[i], bs[i], round(log_int(xs[i], bs[i]), 9))
    print(log_float(7.0, 7.0), log_int(9, 9), log_int(1, 10), log_float(1.0, 3.0))


if __name__ == "__main__":
    main()
