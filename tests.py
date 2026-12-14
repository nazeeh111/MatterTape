"""Regression tests. All measurement scenarios below are synthetic and in memory."""
if not __debug__:
    raise SystemExit("Run without -O")
import json
from unittest.mock import patch
from pathlib import Path
import compiler,check,trials
from itertools import product

for n in (1,2,3):
    for mode in (False,True):
        ir=compiler.compile_rule(dict(rule='history',depth=n),mode)
        assert len(ir['rows'])==2**(n+1)-1
for n in [0,4,True]:
    try: compiler.compile_rule(dict(rule='history',depth=n))
    except ValueError:pass
    else: raise AssertionError(n)
ir=compiler.compile_rule(dict(rule='history',depth=3))
ir['teeth']['A'].append(125)
try:compiler.validate(ir)
except ValueError:pass
else:raise AssertionError('shadow tooth accepted')
for arm in check.BUILDS:
    saved=json.loads(Path('builds',arm,'tape.json').read_text())
    assert compiler.compile_rule(saved['spec'],arm=='repeat')==saved
    B={r['bits']:r['output'] for r in saved['rows']}
    misses=sum(check.decode(B,''.join(p)) is None for p in product('01',repeat=len(next(iter(B)))))
    assert misses==2**len(next(iter(B)))-check.audit(B)
root=Path('protocol/example')
assert all(r['status']=='missing' for r in trials.score(root,'exact'))
def simulated(path):
    rows=list(original(path))
    for row in rows:
        if path.stem=='reader':row['bits']='0000001'
        if path.stem=='metrology':row.update(x_mm='0',optical_bits='0000000')
    return rows
original=trials.load
with patch.object(trials,'load',simulated):
    result=trials.score(root,'exact')
    assert len(result)==1248
    assert all(r['read_errors']==1 and r['wrong_position']==(r['history']!='-') for r in result)
    row=result[0];row.update(bits='1100000',optical_bits='0000000')
    assert trials.classify(row,{0:'0000000'},{row['history']:(0,'-')},{'0000000':'-'},.5)['multiple']
print('PASS • bounds, corruption, rebuilds, rejection and synthetic joins')

from optimize import lower_bounds, costs, witness
assert sorted(lower_bounds()) == [(237, 2), (239, 1)]
assert costs(witness(2)) == (43, 237)
table = Path("builds/exact/decode.csv")
rows = json.loads(table.with_name("tape.json").read_text())["rows"]
check.verify_table(table, rows)
rows[0]["bits"] = "1111111"
try:
    check.verify_table(table, rows)
except AssertionError as error:
    assert "differs" in str(error)
else:
    raise AssertionError("accepted mismatched decoder table")
print("PASS • transient bound and mismatched readout rejection")

from collections import Counter
from tempfile import TemporaryDirectory
from copy import deepcopy
from inspection import drive, inventory, optical, cover, rack_geometry
from bounds import bounds
from mechanics import contents
from simulate import run
import csv

assert len(bounds()) == 15
screen = contents()
assert screen['guided']['passing'] == 18 and screen['original']['passing'] == 0
assert [r['gates']['backdrag'] for r in screen['paired_sections']] == [True, False]
assert [r['gates']['return_force'] for r in screen['section_sensitivity']] == [True, False, False]
assert screen == json.loads(Path('builds/screen.json').read_text())
assert run() == json.loads(Path('builds/simulation.json').read_text())


def rejected(func, *args):
    try:
        func(*args)
    except (AssertionError, ValueError):
        return
    raise AssertionError(f'{func.__name__} accepted corrupted input')


# These mutations bypass the digest check. Require geometric detection too.
d = Path('builds/exact')
m = json.loads((d/'manifest.json').read_text())
parts, _ = inventory(d, m, False)
assert drive(parts, False) == (186, 61.75)
for name in ('railB', 'keyA'):
    bad = dict(parts)
    bad[name] = [[(x+.3, y, z) for x, y, z in tri] for tri in parts[name]]
    rejected(drive, bad, False)
_, pits = rack_geometry(d)
bad_pits = deepcopy(pits)
bad_pits.pop(next(iter(pits)))
at = [r['at'] for r in json.loads((d/'tape.json').read_text())['rows']]
rejected(optical, parts, 186, 7, at, bad_pits)
rejected(check.first_contact, [125, 156], 0, 30, 61.75, 186)
rejected(check.first_contact, [119, 156], 0, 30, 61.75, 186)
rejected(check.first_contact, [124.6, 156], 0, 30, 61.75, 186)
assert check.first_contact([156], 0, 30, 61.75, 186) == (31.75, 30, 2)
print('PASS • physical constraints, force sensitivity, independent geometric mutations')

# All comparisons share the same operator order but expose different blind labels.
def schedule_signature(root):
    jobs = trials.load(root/'operator.csv')
    ids = {r['crop'] for r in trials.load(root/'reader.csv')}
    return [[v for k, v in j.items() if k != 'id'] for j in jobs], ids


with TemporaryDirectory(dir='.', prefix='tmp-blind-', ignore_cleanup_errors=True) as tmp:
    root = Path(tmp)
    expected, used = schedule_signature(Path('protocol/example'))
    for arm in ('hand', 'repeat', 'native', 'native2', 'holdout', 'ring'):
        target = root/arm
        trials.schedule(target, 918315, arm)
        schedule, ids = schedule_signature(target)
        assert expected == schedule and not (used & ids)
        used.update(ids)
        assert all(r['status'] == 'missing' for r in trials.score(target, arm))
    rejected(trials.score, root/'hand', 'native')
    drawings = root/'wrong.svg'
    drawings.write_text((d/'shroud.svg').read_text().replace('width="4"','width="11"'))
    rejected(cover, drawings, 186, 61.75, False)

root = Path('protocol/fixture')
fixture = trials.score(root, 'fixture')
assert len(fixture) == 46 and not any(r['qualified'] for r in fixture)
assert Counter(r['history'] for r in fixture if r['phase'] == 'fixture') == {
    h: 6 for h in check.histories(2)}
rejected(trials.number, 'nan')
rejected(trials.indexed, [{'id': 'a'}, {'id': 'a'}], 'id')
print('PASS • blind budgets, isolated labels, fixture, incomplete forms, missing observations')


def example_measurements(root):
    data = {p.stem: original(p) for p in root.glob('*.csv')}
    rows = original(d/'decode.csv')
    word = {r['history']: r['bits'] for r in rows}
    x = {r['history']: r['x'] for r in rows}
    jobs = trials.indexed(data['operator'], 'id')
    bycrop = {r['crop']: jobs[r['id']] for r in data['link']}
    for r in data['reset']:
        r.update(zero_mm='0', zero_bits=word['-'], work_mJ='3', trace='synthetic')
    counts = Counter(jobs[r['id']]['build'] for r in data['strokes'] if jobs[r['id']]['wear'] == '0')
    for r in data['conditioning']:
        counts[r['build']] += 3
        r.update(completed_strokes='3', video='synthetic', actual_cumulative=str(counts[r['build']]))
    for r in data['strokes']:
        j = jobs[r['id']]
        h, step = j['history'].strip('-'), int(r['step'])
        end = x[h[:step] or '-']
        probe = step > len(h)
        r.update(start_mm=x[h[:step-1] or '-'], held_mm=end, released_mm=end, peak_N='2',
                 rate_mm_s='10' if j['rate'] == 'slow' else '50', pickups='0' if probe else '1',
                 peak_mm=str(61.75*(int(j['percent']) if probe else 100)/100),
                 home_s='.5', assisted='0', video='synthetic')
    for r in data['reader']:
        r.update(bits=word[bycrop[r['crop']]['history']])
    for r in data['metrology']:
        h = bycrop[r['crop']]['history']
        r.update(x_mm=x[h], optical_bits=word[h], video='synthetic')
    return data


root = Path('protocol/example')
data = example_measurements(root)
with patch.object(trials, 'load', lambda p: data[p.stem] if p.parent == root else original(p)):
    records = trials.score(root, 'exact')
    assert all(r['qualified'] for r in records)
    summary = trials.summary(records)
    assert summary['runs']['full']['qualified_runs'] == 360
    assert len(summary['last_edges']) == 14
    assert {x['pass'] for x in summary['last_edges'].values()} == {24}
    # A repeated count invalidates only post-conditioning paths on this build.
    invalid = data['conditioning'][1]
    for count in ('1', data['conditioning'][0]['actual_cumulative'], 'unknown', '3.5'):
        with patch.dict(invalid, actual_cumulative=count):
            changed = trials.score(root, 'exact')
            assert trials.summary(changed)['runs']['full']['qualified_runs'] == 300
            for r in changed:
                exposed = r['wear'] == '504' and r['build'] == invalid['build']
                assert ('conditioning_unverified' in r['path_faults']) == exposed
    with patch.dict(data['conditioning'][0], actual_cumulative='3'):
        assert trials.summary(trials.score(root, 'exact'))['runs']['full']['qualified_runs'] == 300
    # The 136 complete-history strokes and 60 prefix strokes before probes
    # count even when the 42 probes are omitted from this conservative bound.
    first = data['conditioning'][0]
    assert first['actual_cumulative'] == '241'
    for count, expected in (('139', 300), ('198', 300), ('199', 360), ('241', 360)):
        with patch.dict(first, actual_cumulative=count):
            changed = trials.score(root, 'exact')
            assert trials.summary(changed)['runs']['full']['qualified_runs'] == expected
            for r in changed:
                exposed = expected == 300 and r['wear'] == '504' and r['build'] == first['build']
                assert ('conditioning_unverified' in r['path_faults']) == exposed
    observed = next(r for r in records if r['phase'] == 'full')
    reading = next(r for r in data['reader'] if r['crop'] == observed['crop'])
    with patch.dict(reading, bits='?'):
        tally = trials.summary(trials.score(root, 'exact'))['runs']['full']
        assert tally['ambiguous_runs'] == 1 and tally['missing_runs'] == 0
        assert tally['qualified_runs'] == 359
    with patch.dict(reading, bits='01?0110'):
        rejected(trials.score, root, 'exact')
    selected = next(r for r in records if r['phase'] == 'full' and r['history'] == 'AA')
    run = selected['id']
    ids = {r['crop'] for r in records if r['id'] == run}
    second = next(r for r in data['strokes'] if r['id'] == run and r['step'] == '2')
    measurement = next(r for r in data['metrology'] if r['crop'] == selected['crop'])
    reset = next(r for r in data['reset'] if r['id'] == run)
    for item, field, value, source, reason in (
            (measurement, 'video', '', 'metrology', 'missing'),
            (measurement, 'video', '?', 'metrology', 'ambiguous'),
            (second, 'peak_N', '?', 'strokes', 'ambiguous'),
            (second, 'video', ' ', 'strokes', 'missing'),
            (reset, 'trace', ' ', 'reset', 'missing'),
            (reset, 'zero_bits', '?', 'reset', 'ambiguous')):
        with patch.dict(item, {field:value}):
            changed = trials.score(root, 'exact')
            bad = next(r for r in changed if r['crop'] == selected['crop'])
            tally = trials.summary(changed)
            runs = tally['runs']['full']
            assert bad['status'] == reason and not bad['qualified']
            assert runs['qualified_runs'] == 359 and runs[reason+'_runs'] == 1
            assert runs['missing_runs'] + runs['ambiguous_runs'] == 1
            assert tally['evidence_gaps'] == {f'full/{reason}/{source}.{field}':1}
    with patch.dict(measurement, video=''), patch.dict(second, peak_N='?'):
        tally = trials.summary(trials.score(root, 'exact'))
        assert tally['runs']['full']['missing_runs'] == tally['runs']['full']['ambiguous_runs'] == 1
        assert tally['runs']['full']['qualified_runs'] == 359
        assert tally['evidence_gaps'] == {'full/missing/metrology.video':1,
                                          'full/ambiguous/strokes.peak_N':1}
    print('PASS • conditioning lower bound, evidence locators and overlapping gaps by run')
    second.update(released_mm='30', peak_N='5.3')
    for r in data['reader']:
        if r['crop'] in ids:
            r['bits'] = '1111001'  # exactly two flips of AA
    corrupt = trials.score(root, 'exact')
    for r in corrupt:
        if r['id'] == run:
            assert r['multiple'] and r['flipped'] == [1, 2] and not r['qualified']
            assert 'backdrive_or_coast' in r['path_faults'] and 'force' in r['path_faults']
    summary = trials.summary(corrupt)
    assert summary['same_frame_pairs']['full/1+2'] == len(ids)
    assert summary['same_bit_across_delays']['full/bit2'] == 1
    assert summary['runs']['full']['qualified_runs'] == 359
    data['reader'].pop()
    rejected(trials.score, root, 'exact')
print('PASS • synthetic full paths, conditional edges, simultaneous faults and dropped rows')
