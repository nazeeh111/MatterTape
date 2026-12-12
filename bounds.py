"""Small certificates independent of compiler search and the CAD backend."""
from itertools import combinations
from pathlib import Path
import csv
from check import audit, histories

H = histories(3)
TREE = [(H.index(h[:-1] or '-'), j) for j, h in enumerate(H[1:], 1)]


def irreversible():
    # Symmetry choices are only for a short construction. The lower bound is
    # analytical. Each step chooses three fresh locations for the current path.
    used = [0, 7, 56]
    triples = [i for i in range(1 << 12) if i.bit_count() == 3]

    def extend():
        j = len(used)
        if j == 15:
            return True
        parent = used[(j-1)//2]
        for add in triples:
            word = parent | add
            if not (add & parent) and all((word ^ x).bit_count() >= 3 for x in used):
                used.append(word)
                if extend():
                    return True
                used.pop()
        return False

    if not extend():
        raise AssertionError('no construction')
    return [f'{w:012b}' for w in used]


def certify(words):
    width = len(words[0])
    assert len(set(words)) == len(words) == 15
    assert audit(dict(zip(words, H))) == 15*(width+1)
    values = list(map(lambda w: int(w, 2), words))
    assert min((a ^ b).bit_count() for a, b in combinations(values, 2)) >= 3
    costs = [(values[i] ^ values[j]).bit_count() for i, j in TREE]
    return sum(costs), all(values[i] & values[j] == values[i] for i, j in TREE)


def bounds():
    assert all(15*(n+1) > 2**n for n in range(7))
    # Even distances >=4 within one parity; pair sums per column <= floor(m²/4).
    assert all(4*m*(m-1)//2 > 7*(m*m//4) for m in range(9, 16))
    alternating = [0]
    for i, _ in TREE:
        alternating.append(1-alternating[i])
    assert sum(alternating) == 10 > 8
    with Path('builds/exact/decode.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert [r['history'] for r in rows] == H
    exact = [r['bits'] for r in rows]
    assert len(exact[0]) == 7 and certify(exact) == (43, False)

    # At n=11 the zero sets of eight leaves have size <=2, and must be
    # pairwise disjoint. At most one can have size <2. Even 7 pairs need 14.
    assert 11-3*3 == 2 and 7*2 > 11
    shared = irreversible()
    assert certify(shared) == (42, True)
    assert all(word.count('1') == 3*len(h.strip('-')) for h, word in zip(H, shared))

    # Disjoint level banks can use 00000, 11100 and 10011 per level.
    four = [x for x in range(16) if x.bit_count() >= 3]
    assert all((a ^ b).bit_count() < 3 for a, b in combinations(four, 2))
    banks = [''.join('11100' if c == 'A' else '10011' for c in h.strip('-')).ljust(15, '0')
             for h in H]
    assert certify(banks) == (42, True)
    return list(zip(H, exact, shared, banks))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions disabled')
    rows = bounds()
    path = Path('builds/constraints.csv')
    with path.open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['history', 'settled_7', 'irreversible_12', 'disjoint_banks_15'])
        writer.writerows(rows)
    print('Widths and edge sums: unconstrained 7/43, set-only 12/42, disjoint banks 15/42')
