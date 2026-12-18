"""A parameter rebound to a value of another type inside an `if`, an `else` or a loop body keeps
that value after the block, as in Python. The rebind used to bind a fresh name that ended with the
block, so a read after the block, or on the next pass of the loop, saw the old value."""


def count(a):
    if isinstance(a, str):
        a = [a]
    return len(a)


def wrap_count(a):
    seen = 0
    if isinstance(a, list):
        seen = 1
    else:
        a = [a]
    return seen + len(a)


def total_len(a, n):
    total = 0
    for _ in range(n):
        if isinstance(a, str):
            a = [a]
        total += len(a)
    return [total, len(a)]


# Every read of the rebound value is inside the block that rebinds it.
def pair_size(a):
    out = 0
    if isinstance(a, str):
        a = [a, a]
        out = len(a)
    return out


def main():
    print(count("abc"))
    print(count(["x", "y"]))
    print(wrap_count([7, 8, 9]))
    print(wrap_count("abc"))
    print(total_len("abc", 2))
    print(total_len(["x", "y"], 2))
    print(pair_size("abc"))
    print(pair_size([1, 2, 3]))


if __name__ == "__main__":
    main()
