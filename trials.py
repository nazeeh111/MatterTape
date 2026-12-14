"""Plan blind trials and attribute failures. No empirical results are bundled."""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import isfinite
from pathlib import Path
import argparse
import csv
import json
import random
import re
from check import BUILDS, CONTROLS, histories, dist, decode, published_rows

STROKE = {'fixture': 31.75, 'native': 74., 'native2': 70.}
LIMIT = {'native': .15, 'native2': .20}
ARMS = BUILDS + CONTROLS


FIELDS = {
    'operator': 'id phase build wear mount rate history probe percent',
    'link': 'crop id seconds',
    'reader': 'crop bits',
    'metrology': 'crop x_mm optical_bits video notes',
    'strokes': 'id step key start_mm peak_mm rate_mm_s held_mm released_mm peak_N pickups home_s assisted video notes',
    'reset': 'id work_mJ zero_mm zero_bits trace notes',
    'conditioning': 'build round history completed_strokes actual_cumulative video notes',
}


def save(path, rows):
    with path.open('x', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS[path.stem].split())
        w.writeheader()
        w.writerows(rows)


def schedule(folder, seed, arm='exact'):
    # The command order uses only the study seed. Labels and reader shuffle use
    # an independent arm-specific stream. Never distribute a seed or crosswalk.
    rng = random.Random(seed)
    private = random.Random(f'{arm}/{seed}/crops')
    folder.mkdir(parents=True, exist_ok=False)
    jobs, reader, strokes, resets = [], [], [], []

    def token():
        return f'{private.getrandbits(96):024x}'

    def add(phase, build, wear, mount, rate, h, key='-', pct=100):
        run = token()
        jobs.append(dict(id=run, phase=phase, build=build, wear=wear, mount=mount,
                         rate=rate, history=h, probe=key, percent=pct))
        resets.append(dict(id=run))
        for j, symbol in enumerate(h.strip('-')+key.strip('-'), 1):
            strokes.append(dict(id=run, step=j, key=symbol))
        long = phase == 'full' and rate == 'slow' and mount == 2 and h in ('A', 'AA', 'ABA', 'BAA')
        for delay in ([2, 60, 3600] if long else [2, 60]):
            reader.append(dict(crop=token(), id=run, seconds=delay))

    if arm == 'fixture':
        block = histories(2)*3
        rng.shuffle(block)
        for h in block:
            add('fixture', 1, 0, 1, 'slow', h)
        for k in 'AB':
            add('partial', 1, 0, 1, 'slow', '-', k, 1)
    else:
        for build in (1, 2, 3):
            for wear in (0, 504):
                for mount in (1, 2):
                    block = list(product(['slow', 'fast'], histories(3)))
                    rng.shuffle(block)
                    for rate, h in block:
                        add('full', build, wear, mount, rate, h)
                block = list(product(histories(2), 'AB', [1, 50, 90]))
                rng.shuffle(block)
                for h, k, pct in block:
                    add('partial', build, wear, 2, 'slow', h, k, pct)
    private.shuffle(reader)
    assert len(jobs) == len({r['id'] for r in jobs}) == (23 if arm == 'fixture' else 612)
    assert len(reader) == len({r['crop'] for r in reader}) == (46 if arm == 'fixture' else 1248)
    save(folder/'operator.csv', jobs)
    save(folder/'link.csv', reader)
    save(folder/'reader.csv', [dict(crop=r['crop']) for r in reader])
    save(folder/'metrology.csv', [dict(crop=r['crop']) for r in reader])
    save(folder/'strokes.csv', strokes)
    save(folder/'reset.csv', resets)
    save(folder/'conditioning.csv',
         (dict(build=b, round=r, history=h) for b in range(1, 4) for r in range(1, 22)
          for h in histories(3)[7:]) if arm != 'fixture' else [])
    (folder/'arm.txt').write_text(arm+'\n')
    print('Planned', len(jobs), 'runs and', len(reader), 'crops for', arm)


def load(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, strict=True)
        expected = FIELDS.get(path.stem)
        if expected and sorted(reader.fieldnames or []) != sorted(expected.split()):
            raise ValueError(f'{path.name} columns differ from the plan. Restore the original header.')
        rows = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f'{path.name} line {reader.line_num} has the wrong number of fields.')
            rows.append(row)
        return rows


def number(text):
    if not text or text == '?':
        return None
    if not re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?', text.strip()):
        raise ValueError('Expected a decimal measurement, ? or a blank.')
    x = float(text)
    if not isfinite(x):
        raise ValueError('Non-finite measurement')
    return x


def indexed(rows, key):
    result = {}
    for r in rows:
        k = r[key]
        if not k or k in result:
            raise ValueError(f'Empty or repeated {key}')
        result[k] = r
    return result


def check_bits(value, width, field):
    if value not in ('', '?') and (len(value) != width or set(value)-set('01')):
        raise ValueError(f'{field} requires {width} binary digits, ? or a blank.')


def gaps(sheet, row, fields):
    """Report only the field and reason, without logging a value or locator."""
    result = set()
    for key in fields.split():
        value = row[key].strip()
        if value in ('', '?'):
            state = 'missing' if not value else 'ambiguous'
            result.add(f'{state}/{sheet}.{key}')
    return result


def classify(row, word_by_x, meaning, book, limit):
    """Separate wrong writes, wrong optics and blind read errors. Allow missing layers."""
    x = number(row['x_mm'])
    nearest = min(word_by_x, key=lambda v: abs(v-x)) if x is not None else None
    landed = nearest if x is not None and abs(nearest-x) <= limit+1e-8 else None
    target, truth = meaning[row['history']]
    optical, read = row['optical_bits'], row['bits']
    width = len(next(iter(book)))
    check_bits(optical, width, 'metrology.csv optical_bits')
    check_bits(read, width, 'reader.csv bits')
    known = optical not in ('', '?')
    measured = read not in ('', '?')
    errors = dist(optical, read) if known and measured else None
    flipped = [i for i, (a, b) in enumerate(zip(optical, read), 1) if a != b] if errors is not None else []
    result = decode(book, read)
    return dict(actual_mm=landed, wrong_position=(landed != target if x is not None else None),
                display_fault=(optical != word_by_x[landed] if landed is not None and known else None),
                read_errors=errors, flipped=flipped, multiple=errors is not None and errors >= 2,
                ambiguous='?' in (optical, read, row['x_mm']), decoded=result, correct=result == truth,
                rejected=measured and result is None,
                wrong_label=result is not None and result != truth,
                # A decoding error relative to the independently adjudicated displayed word.
                miscorrected=known and optical in book and result is not None and result != book[optical])


def present(locator):
    return (locator or '').strip() not in ('', '?')


def verified_conditioning(rows, previous):
    expected = [(str(r), h) for r in range(1, 22) for h in histories(3)[7:]]
    if [(r['round'], r['history']) for r in rows] != expected:
        return False
    for row in rows:
        count = row['actual_cumulative'].strip()
        if (row['completed_strokes'] != '3' or not present(row['video'])
                or not re.fullmatch('[0-9]+', count) or int(count) < previous+3):
            return False
        previous = int(count)
    return True


def assess_path(job, steps, reset, meaning, book, arm):
    """Return per-stroke observations even if a prefix failure prevents edge scoring."""
    limit = LIMIT.get(arm, .5)
    span = STROKE.get(arm, 61.75)
    desired_rate = 10 if job['rate'] == 'slow' else 50
    zero = number(reset.get('zero_mm'))
    zero_word = next(w for w, v in book.items() if v == meaning['-'][1])
    work = number(reset.get('work_mJ'))
    zero_ok = (zero is not None and abs(zero) <= min(limit, .10)+1e-8
               and reset.get('zero_bits') == zero_word)
    check_bits(reset['zero_bits'], len(zero_word), 'reset.csv zero_bits')
    incomplete = gaps('reset', reset, 'work_mJ zero_mm zero_bits trace')
    failures = []
    if not zero_ok:
        failures.append('reset_or_missing_zero')
    if work is not None and work < 0:
        failures.append('invalid_reset_work')
    for state in {key.split('/')[0] for key in incomplete}:
        failures.append(state+'_reset_evidence')
    h = ''
    observations = []
    keys = job['history'].strip('-')+job['probe'].strip('-')
    if len(steps) != len(keys):
        raise ValueError('Stroke plan changed; keep unused rows with blank measurements')
    parent_valid = zero_ok
    for j, (r, k) in enumerate(zip(steps, keys), 1):
        if (r['key'], int(r['step'])) != (k, j):
            raise ValueError('Changed stroke key or step')
        probe = job['phase'] == 'partial' and j == len(keys)
        p = h or '-'
        parent = meaning[p][0]
        if not probe:
            h += k
        expected = meaning[h or '-'][0]
        fail = []
        start, travel, rate, held, released, force, pickups, home = [
            number(r.get(f)) for f in
            ('start_mm', 'peak_mm', 'rate_mm_s', 'held_mm', 'released_mm', 'peak_N', 'pickups', 'home_s')]
        feasible = parent_valid and start is not None and abs(start-parent) <= limit+1e-8
        if not feasible:
            fail.append('upstream')
        if r['assisted'] not in ('0', '1', '', '?'):
            raise ValueError('strokes.csv assisted requires 0, 1, ? or a blank.')
        absent = gaps('strokes', r,
                      'start_mm peak_mm rate_mm_s held_mm released_mm peak_N pickups home_s assisted video')
        incomplete.update(absent)
        for state in sorted({key.split('/')[0] for key in absent}):
            fail.append(state+'_stroke_evidence')
        if travel is not None and abs(travel-span*(int(job['percent']) if probe else 100)/100) > .100001:
            fail.append('travel')
        if rate is not None and abs(rate-desired_rate) > desired_rate*.2:
            fail.append('rate')
        if force is not None and not 0 <= force <= 5:
            fail.append('force')
        if not probe and pickups is not None and pickups != 1:
            fail.append('pickup_count')
        if probe and pickups is not None and pickups != 0:
            fail.append('probe_contact')
        if r.get('assisted') != '0' or home is None or not 0 <= home <= 2:
            fail.append('return_or_missing')
        if held is not None and abs(held-expected) > limit+1e-8:
            fail.append('probe_motion' if probe else 'wrong_held')
        if released is not None and abs(released-expected) > limit+1e-8:
            if probe:
                fail.append('probe_motion')
            elif held is not None and abs(held-expected) <= limit+1e-8:
                fail.append('backdrive_or_coast')
            else:
                fail.append('wrong_release')
        if held is not None and released is not None and abs(held-released) > limit+1e-8:
            fail.append('release_slip')
        if probe and start is not None and released is not None and abs(start-released) > .1+1e-8:
            fail.append('probe_residual')
        observations.append(dict(parent=p, key=k, probe=probe, parent_reached=feasible,
                                 faults=sorted(set(fail)), conditional_pass=not fail if feasible else None))
        failures.extend(fail)
        parent_valid = feasible and released is not None and abs(released-expected) <= limit+1e-8
    return dict(zero_ok=zero_ok, reset_work_mJ=work, path=observations,
                path_faults=sorted(set(failures)), path_pass=not failures, path_gaps=sorted(incomplete))


def score(folder, arm):
    if (folder/'arm.txt').read_text().strip() != arm:
        raise ValueError('Use the assigned arm')
    rows = published_rows(arm)
    byx = {float(r['x']): r['bits'] for r in rows}
    meaning = {r['history']: (float(r['x']), r['output']) for r in rows}
    book = {r['bits']: r['output'] for r in rows}
    jobs = indexed(load(folder/'operator.csv'), 'id')
    links = indexed(load(folder/'link.csv'), 'crop')
    reads = indexed(load(folder/'reader.csv'), 'crop')
    met = indexed(load(folder/'metrology.csv'), 'crop')
    resets = indexed(load(folder/'reset.csv'), 'id')
    if set(reads) != set(met) or set(reads) != set(links) or set(resets) != set(jobs):
        raise ValueError('Mismatched IDs; leave missing observations blank')
    strokes = defaultdict(list)
    for r in load(folder/'strokes.csv'):
        if r['id'] not in jobs:
            raise ValueError('Unexpected stroke ID')
        if r['step'] not in ('1', '2', '3'):
            raise ValueError('Unexpected stroke step. Restore the numbered steps from the plan.')
        strokes[r['id']].append(r)
    planned = Counter((j['phase'], j['build'], j['wear'], j['mount'], j['rate'],
                       j['history'], j['probe'], j['percent']) for j in jobs.values())
    if arm == 'fixture':
        expected = Counter({('fixture', '1', '0', '1', 'slow', h, '-', '100'): 3 for h in histories(2)})
        expected.update(('partial', '1', '0', '1', 'slow', '-', k, '1') for k in 'AB')
    else:
        expected = Counter(('full', b, w, m, r, h, '-', '100') for b, w, m, r, h in
                           product('123', ('0', '504'), '12', ('slow', 'fast'), histories(3)))
        expected.update(('partial', b, w, '2', 'slow', h, k, pct) for b, w, h, k, pct in
                        product('123', ('0', '504'), histories(2), 'AB', ('1', '50', '90')))
    if planned != expected:
        raise ValueError('Scheduled attempts changed')
    delays = Counter((v['id'], v['seconds']) for v in links.values())
    expected_delays = Counter((i, t) for i in jobs for t in ('2', '60'))
    expected_delays.update((i, '3600') for i, j in jobs.items() if j['phase'] == 'full'
                           and j['mount'] == '2' and j['rate'] == 'slow'
                           and j['history'] in ('A', 'AA', 'ABA', 'BAA'))
    if delays != expected_delays:
        raise ValueError('Delay plan changed')
    conditioning = defaultdict(list)
    condition_gaps = defaultdict(set)
    for r in load(folder/'conditioning.csv'):
        if arm == 'fixture' or r['build'] not in ('1', '2', '3'):
            raise ValueError('Unexpected conditioning build')
        conditioning[r['build']].append(r)
        condition_gaps[r['build']].update(gaps('conditioning', r, 'completed_strokes actual_cumulative video'))
    paths, prior = {}, Counter()
    for i, job in jobs.items():
        steps = sorted(strokes[i], key=lambda s: int(s['step']))
        result = assess_path(job, steps, resets[i], meaning, book, arm)
        paths[i] = result
        # Complete prefix presses in a partial challenge count too. A probe
        # never adds to this lower bound, even when it elicits a pickup.
        if job['wear'] == '0':
            prior[job['build']] += sum(not s['probe'] and s['conditional_pass'] is True
                                       for s in result['path'])
    verified = {b for b, rows in conditioning.items() if verified_conditioning(rows, prior[b])}
    for i, job in jobs.items():
        if job['wear'] == '504' and job['build'] not in verified:
            paths[i]['path_faults'].append('conditioning_unverified')
            paths[i]['path_pass'] = False
            paths[i]['path_gaps'].extend(sorted(condition_gaps[job['build']]))
    records = []
    for crop, r in links.items():
        row = {**jobs[r['id']], **r, **reads[crop], **met[crop]}
        obs = classify(row, byx, meaning, book, LIMIT.get(arm, .5))
        path = paths[r['id']]
        incomplete = gaps('reader', row, 'bits') | gaps('metrology', row, 'x_mm optical_bits video')
        kinds = {item.split('/')[0] for item in incomplete.union(path['path_gaps'])}
        obs['ambiguous'] = 'ambiguous' in kinds
        status = 'missing' if 'missing' in kinds else 'ambiguous' if obs['ambiguous'] else 'scored'
        qualified = bool(status == 'scored' and path['path_pass'] and
                         obs['correct'] and not obs['wrong_position'] and obs['display_fault'] is False
                         and obs['read_errors'] is not None and obs['read_errors'] <= 1)
        records.append(dict(**row, status=status, crop_gaps=sorted(incomplete),
                            **obs, **path, qualified=qualified))
    return records


def summary(records):
    """Count run failures once. Repeated crops are descriptive, not replicates."""
    runs = defaultdict(list)
    for r in records:
        runs[r['id']].append(r)
    faults, pairs, repeated, edges = Counter(), Counter(), Counter(), defaultdict(Counter)
    groups = defaultdict(Counter)
    totals = defaultdict(Counter)
    evidence_gaps = Counter()
    for rows in runs.values():
        rows.sort(key=lambda r: int(r['seconds']))
        job = rows[0]
        phase = job['phase']
        totals[phase]['scheduled_runs'] += 1
        totals[phase]['missing_runs'] += any(r['status'] == 'missing' for r in rows)
        totals[phase]['ambiguous_runs'] += any(r['ambiguous'] for r in rows)
        totals[phase]['qualified_runs'] += all(r['qualified'] for r in rows)
        reasons = set(job.get('path_gaps', ())).union(*(r.get('crop_gaps', ()) for r in rows))
        evidence_gaps.update(phase+'/'+reason for reason in sorted(reasons))
        faults.update(phase+'/'+reason for reason in job['path_faults'])
        if job['path'] and phase != 'partial':
            last = job['path'][-1]
            result = last['conditional_pass']
            edges[last['parent']+'+'+last['key']][{None: 'upstream_or_unknown', True: 'pass', False: 'fail_or_incomplete'}[result]] += 1
        if job['wrong_position'] is False and any(r['wrong_position'] is True for r in rows[1:]):
            totals[phase]['late_position_loss'] += 1
        for bit, count in Counter(b for r in rows for b in r['flipped']).items():
            if count > 1:
                repeated[f'{phase}/bit{bit}'] += 1
        for r in rows:
            pairs.update(f'{phase}/{a}+{b}' for a, b in combinations(r['flipped'], 2))
            key = '/'.join(r[k] for k in ('phase', 'build', 'wear', 'mount', 'rate', 'seconds'))
            g = groups[key]
            g['scheduled_crops'] += 1
            g['missing'] += r['status'] == 'missing'
            g['qualified'] += r['qualified']
            g['one_read_error'] += r['read_errors'] == 1
            for k in ('wrong_position', 'display_fault', 'multiple', 'ambiguous', 'rejected',
                      'miscorrected', 'wrong_label'):
                g[k] += r[k] is True
    return dict(runs=totals, evidence_gaps=evidence_gaps, path_faults=faults, last_edges=edges, crops_by_condition=groups,
                same_frame_pairs=pairs, same_bit_across_delays=repeated)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest='cmd', required=True)
    plan = cmds.add_parser('plan')
    plan.add_argument('folder', type=Path)
    plan.add_argument('seed', type=int)
    plan.add_argument('--arm', choices=ARMS, default='exact')
    for cmd in ('score', 'summary'):
        sub = cmds.add_parser(cmd)
        sub.add_argument('folder', type=Path)
        sub.add_argument('arm', choices=ARMS)
    args = parser.parse_args()
    if args.cmd == 'plan':
        schedule(args.folder, args.seed, args.arm)
    else:
        try:
            records = score(args.folder, args.arm)
        except (OSError, csv.Error, UnicodeError):
            parser.error('Cannot read the trial sheets. Check the plan, encoding and CSV quoting.')
        except ValueError as error:
            parser.error(str(error))
        print(json.dumps(summary(records) if args.cmd == 'summary' else records, indent=1))
