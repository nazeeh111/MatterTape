"""Independent post-export audit and decoder. Standard library, no compiler."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re

from inspection import rack_geometry, optical, inventory, drive, cover, close

BUILDS = ('fixture', 'exact', 'holdout', 'ring', 'repeat')
CONTROLS = ('hand', 'native', 'native2')
EXPECTED = {'holdout': 'expected.json', 'ring': 'ring-expected.json'}
EPSILON = .7
TAIL = 4.8


def dist(a, b):
    assert len(a) == len(b)
    return sum(x != y for x, y in zip(a, b))


def decode(mapping, bits):
    """Look only at observed bits. Reject malformed or ambiguous words."""
    if not mapping or set(bits)-set('01') or len(bits) != len(next(iter(mapping))):
        return None
    candidates = [label for word, label in mapping.items() if dist(word, bits) <= 1]
    return candidates[0] if len(candidates) == 1 else None


def reread(candidates, unknown):
    """Find a smallest nonadaptive set separating the remaining radius-one balls."""
    constraints = []
    for a, b in combinations(candidates, 2):
        differing = {i for i in unknown if a['word'][i-1] != b['word'][i-1]}
        budget = 2 - len(a['differs']) - len(b['differs'])
        constraints.append((differing, budget))
    for size in range(len(unknown)+1):
        for positions in combinations(unknown, size):
            if all(len(d.intersection(positions)) > budget for d, budget in constraints):
                return list(positions)
    raise ValueError('The lookup does not separate single errors.')


def explain(mapping, bits):
    """Study possible outputs. Never use partial observations as trial evidence."""
    width = len(next(iter(mapping)))
    if len(bits) != width or set(bits) - set('01?'):
        raise ValueError(f'Enter {width} windows in order using 0, 1 or ?. Quote the word in your shell.')
    candidates = []
    unknown = [i for i, bit in enumerate(bits, 1) if bit == '?']
    for word, output in mapping.items():
        differs = [i for i, (a, b) in enumerate(zip(word, bits, strict=True), 1) if b != '?' and a != b]
        if len(differs) <= 1:
            candidates.append(dict(output=output, word=word, differs=differs))
    value = candidates[0]['output'] if len(candidates) == 1 else None
    return dict(observed=bits, output=value, candidates=candidates,
                status='unique' if value else 'ambiguous' if candidates else 'reject',
                reread=reread(candidates, unknown),
                assumption='Valid settled word and at most one read error in total. Window numbers start at 1.')


def describe(result):
    lines = [result['assumption'], f"{result['observed']}  /  {result['status'].upper()}"]
    for item in result['candidates']:
        positions = ', '.join(map(str, item['differs'])) or 'none'
        lines.append(f"{item['word']}  {item['output']}  ·  known differences {positions}")
    if result['reread']:
        lines.append('Recheck windows ' + ', '.join(map(str, result['reread'])))
    elif not result['candidates']:
        lines.append('No valid match. Check orientation and record the complete word again.')
    return '\n'.join(lines)


def read_cases(mapping):
    width = len(next(iter(mapping)))
    for w, value in mapping.items():
        assert len(w) == width and not set(w)-set('01')
        for flip in range(width+1):
            seen = f'{int(w, 2) ^ (1 << (width-flip) if flip else 0):0{width}b}'
            result = decode(mapping, seen)
            assert result == value, (w, flip, seen, value, result)
            yield (value, w, flip, seen, result)


def audit(mapping):
    seen = [row[3] for row in read_cases(mapping)]
    assert len(seen) == len(set(seen)), "overlapping balls"
    return len(seen)


def verify_table(path, rows):
    with path.open(newline='') as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == list(rows[0]), "lookup table header mismatch"
        assert list(reader) == [{k: str(v) for k, v in r.items()} for r in rows], (
            "lookup table differs from geometry program")


def histories(depth):
    return [''.join(p) or '-' for level in range(depth+1)
            for p in product('AB', repeat=level)]


def truth(name, embedded):
    spec_name = 'exact' if name == 'repeat' else name
    spec = json.loads(Path('specs', spec_name+'.json').read_text())
    assert embedded == spec, 'compiled specification drift'
    assert spec['depth'] == (2 if name == 'fixture' else 3)
    H = histories(spec['depth'])
    if name not in EXPECTED:
        assert spec['rule'] == 'history'
        return dict(zip(H, H))
    expected = json.loads(Path('specs', EXPECTED[name]).read_text())
    # Check the supplied key by a second evaluation, including the empty word.
    states = {'-': spec['start']}
    for h in H[1:]:
        states[h] = spec['states'][states[h[:-1] or '-']][h[-1]]
    assert expected == {h: spec['states'][states[h]]['out'] for h in H}
    if name == 'ring':
        assert [expected[h] for h in H] == ['white', 'red', 'blue', 'green', 'blue']*3
        assert expected['B'] == expected['AB'] and expected['BA'] != expected['ABA']
    else:
        for h in H:
            i = int(h.translate(str.maketrans('AB-', '010')), 2)
            assert expected[h] == ('clear', 'amber', 'violet')[i % 3]
    return {h: expected[h] for h in H}


def first_contact(faces, start, end, stroke, stop):
    """Test the requested landing independently of tooth metadata."""
    gaps = [f + start - (stop-stroke) for f in faces]
    assert all(g > EPSILON or g < -TAIL-EPSILON for g in gaps), ('tail', gaps)
    choice = min(i for i, g in enumerate(gaps) if g > 0)
    g = gaps[choice]
    assert g < stroke-EPSILON
    assert all(t-g > 2*EPSILON for t in gaps[choice+1:]), 'order uncertainty'
    wanted = stop - faces[choice]
    close([wanted, start+stroke-g], [end, end])
    # This proves pickup identity under the interval model. Held and unloaded
    # travel errors are separate quantities and are not set to these signs.
    for errors in product((-EPSILON, EPSILON), repeat=len(gaps)):
        trial = [t+v for t, v in zip(gaps, errors)]
        candidates = [(t, i) for i, t in enumerate(trial) if 0 < t < stroke]
        assert candidates and min(candidates)[1] == choice, (start, end, trial)
        assert all(t > 0 or t < -TAIL for t in trial)
    return g, wanted, 2**len(gaps)


def layout(folder, data, manifest, name):
    short = name == 'fixture'
    objects, volume = inventory(folder, manifest, short)
    stop, stroke = drive(objects, short)
    close((data['stop'], data['stroke']), (stop, stroke))
    cover(folder/'shroud.svg', stop, stroke, short)
    faces, pits = rack_geometry(folder)
    rows = data['rows']
    n = 12 if name == 'repeat' else 7
    assert data['mode'] == ('repeat' if name == 'repeat' else 'sec')
    assert faces == {k: sorted(v) for k, v in data['teeth'].items()}
    assert all(len(faces[k]) == (len(rows)-1)//2 for k in 'AB')
    at = [row['at'] for row in rows]
    xs = [row['x'] for row in rows]
    close(at, [stop-x for x in xs])
    assert xs[0] == 0 and all(b-a >= 7.5 for a, b in zip(xs, xs[1:]))
    measured = optical(objects, stop, n, at, pits)
    assert measured == [row['bits'] for row in rows], 'optical marks differ'
    if name == 'repeat':
        assert all(all(w[i:i+3] == w[i]*3 for i in range(0, 12, 3)) for w in measured)
    return stop, stroke, faces, measured, volume


def evidence(path, header, rows, write):
    if write:
        with path.open('w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header.split())
            writer.writerows(rows)
    with path.open(newline='') as f:
        assert list(csv.reader(f)) == [header.split()] + [
            list(map(str, row)) for row in rows], f'stale log {path}'


def program(name):
    """Verify the released lookup without loading the meshes."""
    folder = Path('builds', name)
    source = (folder/'tape.json').read_bytes()
    m = json.loads((folder/'manifest.json').read_text())
    assert hashlib.sha256(source).hexdigest() == m['sha256']['tape.json']
    data = json.loads(source)
    rows = data['rows']
    verify_table(folder/'decode.csv', rows)
    expected = truth(name, data['spec'])
    assert list(expected) == [row['history'] for row in rows]
    assert list(expected.values()) == [row['output'] for row in rows]
    return data, m, expected


def check(name, write=False):
    folder = Path('builds', name)
    data, m, expected = program(name)
    assert set(m['sha256']) == {'compiler.py', 'tape_model.py', 'tape.json', 'assembly.step'} | {
        part+'.stl' for part in m['parts']}
    for key, digest in m['sha256'].items():
        path = Path(key) if key.endswith('.py') else folder/key
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path
    H = list(expected)
    rows = data['rows']
    stop, stroke, faces, words, volume = layout(folder, data, m, name)
    n = len(words[0])
    mapping = dict(zip(words, expected.values()))
    assert len(mapping) == len(set(expected.values()))
    assert all(mapping[w] == expected[h] for w, h in zip(words, H))
    reads = audit(mapping)
    assert min(dist(a, b) for a, b in combinations(mapping, 2)) >= 3
    rejected = [s for s in map(''.join, product('01', repeat=n)) if decode(mapping, s) is None]
    assert len(rejected) + reads == 2**n
    evidence(folder/'readouts.csv', 'output word flip_1_based_0_clean received decoded',
             list(read_cases(mapping)), write)
    results = []
    for j, h in enumerate(H[1:], start=1):
        parent, key = h[:-1] or '-', h[-1]
        i = H.index(parent)
        start = rows[i]['x']
        pickup, end, corners = first_contact(faces[key], start, rows[j]['x'], stroke, stop)
        # Reconstruct the word again by *position*, independent of the child index.
        assert rows[j]['at'] == stop - end
        word = words[[r['at'] for r in rows].index(stop-end)]
        assert decode(mapping, word) == expected[h]
        adjacent = sum(dist(words[u], words[u+1]) for u in range(i, j))
        blank = sum(words[u].count('1')+words[u+1].count('1') for u in range(i, j))
        results.append([parent, key, h, start, pickup, end-start, end, word,
                        dist(words[i], word), adjacent, blank, corners])
    evidence(folder/'edges.csv',
             'parent key child start_mm free_mm drive_mm held_mm word endpoint adjacent blank_gap corners',
             results, write)
    stats = dict(positions=len(rows), outputs=len(mapping), indicators=n,
                 radius_one=reads, rejected=len(rejected), edges=len(results),
                 changes=sum(r[8] for r in results), row_crossing_changes=sum(r[9] for r in results),
                 blank_gap_changes=sum(r[10] for r in results), corners=sum(r[11] for r in results),
                 travel_mm=sum(r[5] for r in results), pits=sum(w.count('1') for w in words),
                 parts=len(m['parts']), cm3=round(volume, 3), bbox_mm=m['bbox_mm'])
    if name in ('exact', 'repeat'):
        assert len(H) == 15 and len(results) == 14
        assert stats['changes'] == (43 if name == 'exact' else 45)
        for a, b in [('A', 'AA'), ('ABA', 'BAA')]:
            assert words[H.index(a)] != words[H.index(b)]
    if name == 'exact':
        assert reads == 120 and len(rejected) == 8
        assert Counter(r[8] for r in results) == {3: 13, 4: 1}
        stats['unused_inputs'] = rejected
    print(name, stats)
    return stats


def control(name):
    table = Path('builds', name, 'decode.csv')
    if name == 'hand':
        # Unlike the native controls, this manual layout has no separate proposal.
        assert hashlib.sha256(table.read_bytes()).hexdigest() == (
            '7fefe5317e04b183e93a5b4b357c68c112e78e71626fedfd88d4da0e76b46380')
    with table.open(newline='') as f:
        rows = list(csv.DictReader(f))
    H = histories(3)
    assert [r['history'] for r in rows] == [r['output'] for r in rows] == H
    words = [r['bits'] for r in rows]
    total = sum(dist(words[i], words[(i-1)//2]) for i in range(1, 15))
    assert len(set(words)) == 15 and audit(dict(zip(words, H))) == 120
    assert total == (49 if name == 'hand' else 43)
    if name == 'native':
        pairs = re.findall(r'^ +([0-9]+)\s+(\w+)\s+([01]{7})\s+', Path('review/native.md').read_text(), re.M)
        assert [(h, w) for _, h, w in pairs] == list(zip(['empty'] + H[1:], words))
    if name == 'native2':
        source = Path('comparisons/opposed/proposal.md').read_text()
        pairs = re.findall(r'^\| (\d+) \| (\w+) \| ([01]{7}) \|', source, re.M)
        assert [(h, w) for _, h, w in pairs] == list(zip(['empty'] + H[1:], words))
    for i, row in enumerate(rows):
        if name == 'hand':
            assert float(row['x']) + float(row['at']) == 186
        else:
            pitch, origin = (5, 10) if name == 'native' else (6, 9)
            close([float(row['x']), float(row['at'])], [pitch*i, origin+pitch*i])
    return rows, total


def published_rows(name):
    if not __debug__:
        raise ValueError('Run without -O. The lookup requires assertions.')
    try:
        if name in CONTROLS:
            return control(name)[0]
        if name in BUILDS:
            return program(name)[0]['rows']
    except (AssertionError, OSError, ValueError, KeyError, TypeError, IndexError, csv.Error) as exc:
        raise ValueError(f'Cannot verify {name} lookup. Restore the release files and run check.py.') from exc
    raise ValueError('Unknown build')


def main():
    parser = argparse.ArgumentParser(description="Verify all builds or decode one settled word.")
    parser.add_argument('arm', nargs='?', choices=BUILDS+CONTROLS)
    parser.add_argument('bits', nargs='?', help='type bit 1 first (tape: from the marked B end toward A)')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true', help='regenerate derived evidence, then check it')
    mode.add_argument('--explain', action='store_true', help='show matches and windows to reread. Use ? for unknown bits')
    mode.add_argument('--json', action='store_true', help='emit the same diagnosis as JSON')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run without -O. The audit requires assertions.')
    if args.arm and (args.bits is None or args.write):
        parser.error('Supply both the arm and bits, or neither to audit all builds.')
    if not args.arm and (args.explain or args.json):
        parser.error('Specify the build and observed word.')
    if args.arm:
        try:
            book = {r['bits']: r['output'] for r in published_rows(args.arm)}
            if args.explain or args.json:
                result = explain(book, args.bits)
                print(json.dumps(dict(build=args.arm, **result), indent=2) if args.json else describe(result))
            else:
                print(decode(book, args.bits) or 'REJECT')
        except ValueError as error:
            parser.error(str(error))
        return
    stats = {name: check(name, args.write) for name in BUILDS}
    for name in CONTROLS:
        _, total = control(name)
        print(name, 'code verified', total, 'changes')
    summary = Path('builds/summary.json')
    if args.write:
        summary.write_text(json.dumps(stats, indent=2)+'\n')
    assert stats == json.loads(summary.read_text()), 'stale summary'


if __name__ == '__main__':
    main()
