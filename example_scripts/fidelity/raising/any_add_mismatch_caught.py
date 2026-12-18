# Adding an int to a str raises TypeError, so the handler must run; matching operands add.
def combine(a, b):
    try:
        return a + b
    except TypeError:
        return "mismatch"


def main():
    print(combine(1, 2))
    print(combine("x", "y"))
    print(combine(1, "y"))


if __name__ == "__main__":
    main()
