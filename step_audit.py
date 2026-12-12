"""Second CAD reader. Reopen actual STEP and compare to the bed meshes.

Use ./run-cad step_audit.py. No compiler or CAD authoring code is imported.
All bodies are piecewise planar. Check vertices, volumes, placement, overlap
and material probes. This is not a contact or compliance calculation.
"""
import argparse
import csv
import json
from itertools import combinations
from pathlib import Path

import build123d as b

from check import BUILDS
from inspection import inventory, drive, points, close


def coords(point):
    return tuple(round(x, 3) for x in (point.X, point.Y, point.Z))


def compare(name):
    folder = Path('builds', name)
    assembly = b.import_step(str(folder/'assembly.step'))
    m = json.loads((folder/'manifest.json').read_text())
    stls, volume = inventory(folder, m, name == 'fixture')
    stop, stroke = drive(stls, name == 'fixture')
    solids = {s.label: s for s in assembly.children}
    assert assembly.is_valid and len(assembly.solids()) == len(stls)
    assert set(solids) == set(stls)
    for k, solid in solids.items():
        assert solid.is_valid and len(solid.solids()) == 1
        assert abs(solid.volume - m['parts'][k]['mm3']) < .01
        close(list(solid.bounding_box().min), m['parts'][k]['min'])
        close(list(solid.bounding_box().size), m['parts'][k]['size'])
        cad = {coords(v) for v in solid.vertices()}
        mesh = {tuple(round(x, 3) for x in p) for p in points(stls[k])}
        assert mesh == cad, (k, 'STEP/STL vertices', (cad ^ mesh).pop())
    for a, c in combinations(solids.values(), 2):
        shared = a.intersect(c)
        assert not shared or sum(x.volume for x in shared.solids()) < .00001, (a.label, c.label)
    with (folder/'decode.csv').open() as f:
        rows = list(csv.DictReader(f))
    rack, mask = solids['rack'], solids['mask']
    count = 0
    for row in rows:
        site = stop - float(row['x'])
        for j, symbol in enumerate(row['bits']):
            y = 4.4*(j-(len(row['bits'])-1)/2)
            assert not mask.is_inside((stop, y, 6))
            assert rack.is_inside((site, y, 1.8))
            assert rack.is_inside((site, y, 2.2)) == (symbol == '0')
            count += 1
        if row['history'] == '-':
            continue
        y = 31.4 if row['history'][-1] == 'A' else -31.4
        assert rack.is_inside((site+.3, y, 4)) and not rack.is_inside((site-.3, y, 4))
    print(f'{name}: {len(solids)} STEP bodies, {volume:.3f} cm3, {count} sites, '
          f'{len(rows)-1} faces, {stroke} mm stroke, no home overlap')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O')
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='*')
    for arm in parser.parse_args().names or BUILDS:
        if arm not in BUILDS:
            parser.error('Unknown mechanism')
        compare(arm)
