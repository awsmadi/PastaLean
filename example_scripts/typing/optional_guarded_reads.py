#!/usr/bin/env python3
"""Reads of an `Optional` parameter where an `is not None` test has passed.

Local types come from one join over every assignment, so `enc = encoding` under
`if encoding is not None:` used to type `enc` as `Optional[str]`, and the later
`enc.upper()` did not elaborate. A read that sits under its own `is not None`
test is typed by the payload. The `else` side of an `is None` test is left as it
was: a name read there is still the `Optional`.
"""

from typing import Optional


# Reassigned from the parameter in the body of `if encoding is not None:`.
def pick(encoding: Optional[str]) -> str:
    enc = "utf-8"
    if encoding is not None:
        enc = encoding
    return enc.upper() + ":" + str(len(enc))


# The same read in the matching branch of a conditional expression.
def pick_ifexp(encoding: Optional[str]) -> str:
    enc = encoding if encoding is not None else "utf-8"
    return enc.upper() + ":" + str(len(enc))


# An `Optional` local read in the `elif` of an `is None` test and after it.
def label(n: int) -> str:
    found = None
    if n > 0:
        found = n
    if found is None:
        return "none"
    elif found > 100:
        return "big"
    return "small"


def main():
    print(pick(None))
    print(pick("latin-1"))
    print(pick(""))
    print(pick_ifexp(None))
    print(pick_ifexp("ascii"))
    print(label(0))
    print(label(5))
    print(label(500))


if __name__ == "__main__":
    main()
