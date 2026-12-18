# A parameter rebound to another type inside an if and read only inside that if sees its new value.


def pair_size(a):
    out = 0
    if isinstance(a, str):
        a = [a, a]
        out = len(a)
    return out


def main():
    print(pair_size("abc"))
    print(pair_size([1, 2, 3]))


if __name__ == "__main__":
    main()
