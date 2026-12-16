# A parameter rebound to another type inside an if keeps that value after the if.


def count(a):
    if isinstance(a, str):
        a = [a]
    return len(a)


def main():
    print(count("abc"))
    print(count(["x", "y"]))


if __name__ == "__main__":
    main()
