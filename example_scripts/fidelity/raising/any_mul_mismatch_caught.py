# A str times a str raises TypeError, so the handler must run; a str or a list times an int repeats it.
def product(a, b):
    try:
        return a * b
    except TypeError:
        return "mismatch"


def main():
    print(product(6, 7))
    print(product("ab", 3))
    print(product("ab", "cd"))
    print(product([1, 2], 2))


if __name__ == "__main__":
    main()
