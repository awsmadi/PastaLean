# A heap of (int, int) pairs that is pushed a (float, int) pair holds (float, int) pairs from then on,
# and heappop returns them in tuple order.
from typing import List
from heapq import heappop, heappush


def widened_order(start: int) -> List[int]:
    pq = [(0, start)]
    heappush(pq, (2.5, 7))
    heappush(pq, (1 / 4, 9))
    order: List[int] = []
    while pq:
        d, n = heappop(pq)
        order.append(n)
    return order


def widened_total(start: int) -> float:
    pq = [(0, start)]
    heappush(pq, (2.5, 7))
    heappush(pq, (1 / 4, 9))
    total = 0.0
    while pq:
        d, n = heappop(pq)
        total = total + d
    return total


def main():
    print(widened_order(4))
    print(widened_total(4))


if __name__ == "__main__":
    main()
