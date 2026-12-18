# Subtracting a str from an int, or an int from a str, raises TypeError; two ints subtract.
def difference(a, b):
    try:
        return a - b
    except TypeError:
        return "mismatch"


def main():
    print(difference(7, 2))
    print(difference(7, "x"))
    print(difference("x", 7))


if __name__ == "__main__":
    main()
