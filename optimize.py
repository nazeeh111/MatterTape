"""Certify the minimum row-center cost among endpoint-optimal BFS tapes.

This is a separate analytical variant. The frozen experiment is unchanged.
"""
import csv
from pathlib import Path
from compiler import hamming_words
from check import audit

EDGES = [(i // 2, i + 1) for i in range(14)]
CROSSINGS = [sum(i < k <= j for i, j in EDGES) for k in range(1, 15)]


def lower_bounds():
    for exceptional in range(1, 15):
        parity = [0]
        for i, j in EDGES:
            parity.append(parity[i] ^ int(j != exceptional))
        # A parity class has pairwise distance >=4 in length seven,
        # hence at most eight elements by the pair-count bound.
        if 7 <= sum(parity) <= 8:
            yield sum(m * (3 + (p == q))
                      for m, p, q in zip(CROSSINGS, parity, parity[1:])), exceptional


def witness(exceptional):
    pool = hamming_words()
    words = [0]

    def extend():
        j = len(words)
        if j == 15:
            return True
        parent = words[(j - 1) // 2]
        for w in pool:
            if w in words or (w ^ parent).bit_count() != 3 + (j == exceptional):
                continue
            if (w ^ words[-1]).bit_count() > 4:
                continue
            words.append(w)
            if extend():
                return True
            words.pop()
        return False

    if not extend():
        raise RuntimeError("No tight Hamming witness found")
    return words


def costs(words):
    direct = sum((words[i] ^ words[j]).bit_count() for i, j in EDGES)
    crossed = sum((words[k] ^ words[k + 1]).bit_count()
                  for i, j in EDGES for k in range(i, j))
    return direct, crossed


def main():
    lower, edge = min(lower_bounds())
    words = witness(edge)
    with Path("builds/exact/decode.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert costs([int(r["bits"], 2) for r in rows]) == (43, 239)
    assert costs(words) == (43, lower)
    assert audit({f"{w:07b}": r["history"] for w, r in zip(words, rows)}) == 120
    print("Parent edge ending at", rows[edge]["history"], "has cost four.")
    print("Settled changes: 43. Minimum row-center changes:", lower)
    for r, w in zip(rows, words):
        print(f"{r['history']:>3}   {w:07b}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
