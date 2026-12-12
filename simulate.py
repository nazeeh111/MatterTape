"""Deterministic fault injections and stroke corners. No physical observations."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import csv
import json

from check import decode, histories
from inspection import rack_geometry, drive, inventory


def read_rows(folder):
    with (folder / 'decode.csv').open() as f:
        return list(csv.DictReader(f))


def double_reads(book):
    results = Counter()
    adjacent = Counter()
    for word, h in book.items():
        n = len(word)
        for a, b in combinations(range(n), 2):
            received = ''.join(str(int(c) ^ (j in (a, b))) for j, c in enumerate(word))
            value = decode(book, received)
            label = 'reject' if value is None else 'correct' if h == value else 'miscorrection'
            results[label] += 1
            if b == a+1:
                adjacent[label] += 1
    return dict(two_flips=dict(results), adjacent_pairs_subset=dict(adjacent))


def chain_corners(faces, stop, stroke, ref):
    """At each prefix continue from all distinct released offsets.

    Allow a new 0.1 mm error at each local face and each stop or home. Independent
    signs here include correlated subsets. A loaded tip may lose up to 0.15 mm
    of travel and release may move the rack either way up to 0.10 mm. Contact
    identity for all other faces comes from the 0.7 mm interval check in check.py.
    """
    offsets = {'-': {-.1, .1}}
    n = 0
    max_held = max_released = max_gap_error = 0
    for h in histories(3)[1:]:
        p, key = h[:-1] or '-', h[-1]
        offsets[h] = set()
        target = stop - ref[h]
        for prev, home, tip, face, lag, slip in product(
                sorted(offsets[p]), (-.1, .1), (-.1, .1), (-.1, .1), (0., .15), (-.1, .1)):
            x = ref[p]+prev
            gaps = [(f+x+(face if f == target else 0)-(stop-stroke+home), f)
                    for f in faces[key]]
            gap, hit = min((g, f) for g, f in gaps if g > 0)
            assert hit == target and gap < stroke+tip-home-lag
            held = x + stroke+tip-home-lag-gap
            after = held + slip
            offsets[h].add(round(after-ref[h], 5))
            max_held = max(max_held, abs(held-ref[h]))
            max_released = max(max_released, abs(after-ref[h]))
            max_gap_error = max(max_gap_error, abs(prev+face-home))
            n += 1
    assert max_gap_error < .7 and max_released < .5
    return dict(continued_corners=n, max_held_mm=round(max_held, 4),
                max_released_mm=round(max_released, 4), max_gap_mm=round(max_gap_error, 4))


def run():
    folder = Path('builds/exact')
    rows = read_rows(folder)
    book = {r['bits']: r['history'] for r in rows}
    ref = {r['history']: float(r['x']) for r in rows}
    solids, _ = inventory(folder, json.loads((folder/'manifest.json').read_text()), False)
    stop, stroke = drive(solids, False)
    faces, pits = rack_geometry(folder)
    lanes = [round((i-3)*4.4, 4) for i in range(7)]

    def read(x):
        # Normal ray through each aperture center; no optical noise or blur.
        dark = [ys for center, ys in pits.items() if abs(center+x-stop) < 2.5]
        return ''.join(str(int(any(y in ys for ys in dark))) for y in lanes)

    partial = []
    aliases = []
    for h in histories(3)[1:]:
        p, key = h[:-1] or '-', h[-1]
        x = ref[p]
        free = min(f+x-(stop-stroke) for f in faces[key] if f+x > stop-stroke)
        assert x+stroke-free == ref[h]
        assert decode(book, read(ref[h])) == h
        for pct in (1, 50, 90):
            y = x + max(0., stroke*pct/100-free)
            bits = read(y)
            seen = decode(book, bits)
            if pct == 1:
                assert y == x
            partial.append((p, key, pct, round(y, 5), bits, seen, y != x, seen != p))
        # A wrong but perfectly aligned write remains a valid code. Demonstrate
        # a common displacement large enough to expose a different complete row.
        other = p.strip('-') + ('A' if key == 'B' else 'B')
        assert decode(book, read(ref[other])) == other != h
        aliases.append((h, other))

    with (folder/'partial-model.csv').open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow('parent key percent ideal_retained_x_mm center_bits result moved changed_decoding'.split())
        w.writerows(partial)
    stress = {}
    for arm in ['exact', 'repeat']:
        words = {r['bits']: r['history'] for r in read_rows(Path('builds', arm))}
        stress[arm] = double_reads(words)
    assert stress['exact']['two_flips'] == {'reject': 21, 'miscorrection': 294}
    return dict(evidence='synthetic scenarios only; no hardware measurements',
                tracking=chain_corners(faces, stop, stroke, ref),
                partial={str(p): dict(moved=sum(a[6] for a in partial if a[2] == p),
                                     changed_decoding=sum(a[7] for a in partial if a[2] == p))
                         for p in (1, 50, 90)}, sibling_aliases=len(aliases), read_stress=stress)


if __name__ == '__main__':
    report = json.dumps(run(), indent=2) + '\n'
    Path('builds/simulation.json').write_text(report)
    print(report, end='')
