# The TypeError raised for a str plus an int, or an int plus a str, carries CPython's message.
def add_message(a, b):
    try:
        return a + b
    except TypeError as err:
        return str(err)


def main():
    print(add_message("a", "b"))
    print(add_message("a", 1))
    print(add_message(2, "b"))


if __name__ == "__main__":
    main()
