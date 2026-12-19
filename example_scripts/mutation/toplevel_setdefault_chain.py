"""A TOP-LEVEL loop whose only change to `groups` is `groups.setdefault(w, []).append(w)`. The loop is
threaded as state only when that statement counts as a mutation of `groups`, so `main` must see
both keys."""

from typing import Dict, List

groups: Dict[str, List[str]] = {}
for w in ["red", "blue", "red"]:
    groups.setdefault(w, []).append(w)


def main():
    print(groups["red"])
    print(groups["blue"])
    print(len(groups))


if __name__ == "__main__":
    main()
