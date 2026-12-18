# A parameter rebound to another type inside a loop is seen by the next pass and after the loop.


def total_len(a, n):
    total = 0
    for _ in range(n):
        if isinstance(a, str):
            a = [a]
        total += len(a)
    return [total, len(a)]


def main():
    print(total_len("abc", 2))
    print(total_len(["x", "y"], 2))


if __name__ == "__main__":
    main()
