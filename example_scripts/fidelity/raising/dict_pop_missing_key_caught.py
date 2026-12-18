# Popping a missing dict key raises KeyError, so the handler runs and the dict keeps its keys.
from typing import Dict


def take_value(k: str) -> str:
    d: Dict[str, int] = {"a": 1, "b": 2}
    try:
        v = d.pop(k)
    except KeyError:
        v = -1
    return str(v) + " " + str(len(d))


def drop_key(k: str) -> int:
    d: Dict[str, int] = {"a": 1, "b": 2}
    try:
        d.pop(k)
    except KeyError:
        return -1
    return len(d)


def main():
    for k in ["a", "b", "zz", ""]:
        print(k, take_value(k))
    for k in ["a", "zz"]:
        print(k, drop_key(k))


if __name__ == "__main__":
    main()
