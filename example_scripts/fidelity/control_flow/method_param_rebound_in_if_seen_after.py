# A method parameter rebound to another type inside an if keeps that value after the if.
from typing import Any


class Tally:
    def __init__(self) -> None:
        self.n: int = 0

    def feed(self, a: Any) -> None:
        if isinstance(a, str):
            a = [a]
        self.n += len(a)


def main():
    t = Tally()
    t.feed("abc")
    t.feed(["x", "y"])
    print(t.n)


if __name__ == "__main__":
    main()
