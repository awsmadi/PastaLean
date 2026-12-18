"""A parameter rebound to a value of another type in a `try` body keeps that value in the handler
and after the `try`, as in Python. The rebind used to bind a fresh name that ended with the `try`
body, so the handler and the `return` named a variable that was no longer in scope."""


def wrap(a, fail):
    try:
        a = [a, a]
        if fail:
            raise ValueError("fail")
    except ValueError:
        a = [a]
    return len(a)


def main():
    print(wrap("abc", False))
    print(wrap("abc", True))


if __name__ == "__main__":
    main()
