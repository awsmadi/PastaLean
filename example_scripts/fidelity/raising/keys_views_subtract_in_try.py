# Dict keys views held in names subtract as sets inside a try body that also catches TypeError.
def missing(a: dict[str, int], c: dict[str, int]) -> int:
    try:
        ka = a.keys()
        kc = c.keys()
        left = ka - kc
        return len(left)
    except TypeError:
        return -1


def main():
    print(missing({"m": 1, "n": 2}, {"m": 1}))
    print(missing({"m": 1}, {"m": 2, "n": 3}))


if __name__ == "__main__":
    main()
