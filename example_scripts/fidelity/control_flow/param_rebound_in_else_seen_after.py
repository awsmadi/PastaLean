# A parameter rebound to another type in the else arm of an if keeps that value after the if.


def wrap_count(a):
    seen = 0
    if isinstance(a, list):
        seen = 1
    else:
        a = [a]
    return seen + len(a)


def main():
    print(wrap_count([7, 8, 9]))
    print(wrap_count("abc"))


if __name__ == "__main__":
    main()
