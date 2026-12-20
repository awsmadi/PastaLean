"""`math.log(x, base)` whose first argument is a call that can raise.

Such a call is lowered by its own path. The values are printed through `round(..., 9)`, so they
do not depend on the last bit of the platform's `log`.
"""
import math


def checked(x: float) -> float:
    if x <= 0.0:
        raise ValueError("not positive")
    return x


def bits(x: float) -> float:
    return math.log(checked(x), 2)


def main():
    for x in [8.0, 0.25, 1.0]:
        y = bits(x)
        print(x, round(y, 9))


if __name__ == "__main__":
    main()
