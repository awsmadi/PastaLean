# A parameter rebound to another type in a try body or its handler keeps that value after the try.


def parse_or_wrap(a):
    try:
        n = int(a)
        a = [n, 0]
    except ValueError:
        a = [a]
    return len(a)


def main():
    print(parse_or_wrap("123"))
    print(parse_or_wrap("x"))


if __name__ == "__main__":
    main()
