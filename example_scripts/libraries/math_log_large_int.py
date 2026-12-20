"""`math.log`, `math.log2` and `math.log10` of ints too large for a float.

CPython takes the log of an int from its leading bits and its bit length, so these calls do not
overflow the way `float(n)` does. Values that are not exact are printed through `round(..., 9)`,
so they do not depend on the last bit of the platform's `log`.
"""
import math


def int_power(base: int, k: int) -> int:
    n = 1
    for i in range(k):
        n = n * base
    return n


def main():
    print(math.log(int_power(2, 100), 2))
    print(round(math.log(int_power(2, 1024)), 9))
    print(math.log(int_power(2, 1024), 2))
    print(math.log2(int_power(2, 1024)))
    print(round(math.log10(int_power(2, 1024)), 9))
    print(round(math.log(int_power(10, 400)), 9))
    print(round(math.log(int_power(10, 400), 10), 9))
    print(round(math.log10(int_power(10, 400)), 9))
    print(round(math.log(int_power(7, 400)), 9))
    # A base too large for a float as well.
    print(math.log(int_power(7, 400), int_power(7, 400)))
    # Rounds up to 2**1024, so its 53-bit mantissa is renormalized from 1.0 to 0.5.
    print(round(math.log(int_power(2, 1024) - int_power(2, 970)), 9))
    # The largest int that still converts to a float.
    print(round(math.log(int_power(2, 1024) - int_power(2, 970) - 1), 9))


if __name__ == "__main__":
    main()
