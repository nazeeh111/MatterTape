"""Independent metrology of the distributed, bed-oriented STL files.

No CAD kernel or compiler input. Derive contact datums from *sections* of the
printed solids, including both keys and both channel stops. Units are mm.
"""
from collections import Counter
from math import fsum, isfinite
from struct import unpack_from
from xml.etree import ElementTree


def points(tris):
    return {p for t in tris for p in t}


def mesh(folder, name):
    raw = (folder / (name + ".stl")).read_bytes()
    n = unpack_from("<I", raw, 80)[0]
    assert n > 0 and len(raw) == 84 + 50*n, name
    edges = Counter()
    tris = []
    for i in range(n):
        tri = [unpack_from("<3f", raw, 96+50*i+12*j) for j in range(3)]
        assert len(set(tri)) == 3 and all(isfinite(x) for p in tri for x in p)
        edges.update(zip(tri, tri[1:] + tri[:1]))
        tris.append(tri)
    assert all(v == edges[b, a] == 1 for (a, b), v in edges.items()), name
    low = [min(col) for col in zip(*points(tris))]
    assert abs(low[2]) < .0001, (name, "not on bed")
    return [[tuple(round(x-y, 4) for x, y in zip(p, low)) for p in t] for t in tris]


def signed_volume(tris):
    def det(a, b, c):
        return sum(a[i]*(b[(i+1)%3]*c[(i+2)%3] - b[(i+2)%3]*c[(i+1)%3])
                   for i in range(3))
    return fsum(det(*tri) for tri in tris) / 6


def close(actual, expected, tol=.0002):
    assert len(actual) == len(expected) and all(abs(a-b) < tol for a, b in zip(actual, expected)), (
        "section or datum differs", actual, expected)


def section(tris, y, z):
    """Intersections of a probe line parallel to x. Use off-edge y and z."""
    cuts = set()
    for a, b, c in tris:
        u, v = b[1]-a[1], b[2]-a[2]
        s, t = c[1]-a[1], c[2]-a[2]
        den = u*t - s*v
        if abs(den) < 1e-10:
            continue
        p, q = y-a[1], z-a[2]
        i, j = (p*t-q*s)/den, (u*q-v*p)/den
        if i >= -1e-8 and j >= -1e-8 and i+j <= 1+1e-8:
            cuts.add(round(a[0] + i*(b[0]-a[0]) + j*(c[0]-a[0]), 5))
    xs = sorted(cuts)
    assert len(xs) % 2 == 0, ("ambiguous section", y, z, xs)
    return xs


def rack_geometry(folder):
    tris = mesh(folder, 'rack')
    faces = {}
    for key, sign in [('A', 1), ('B', -1)]:
        # At penetration d the land and back slope span .8 + 1.2d.
        for depth in (.25, 1.35, 2.65):
            cuts = section(tris, 32 + sign*(32-depth), 4.1)
            assert cuts and all(abs(b-a-.8-1.2*depth) < .0002
                                for a, b in zip(cuts[::2], cuts[1::2]))
            close(cuts[::2], faces.setdefault(key, cuts[::2]))
        close(section(tris, 32 + sign*28.8, 4.1), [])
    pits = {}
    for t in tris:
        if all(z == 2 for x, y, z in t):
            xs, ys, _ = zip(*t)
            close([max(xs)-min(xs), max(ys)-min(ys)], [5, 3.4])
            x = round((min(xs)+max(xs))/2, 4)
            pits.setdefault(x, set()).add(round((min(ys)+max(ys))/2-32, 4))
    return faces, pits


def world(tris, low):
    return [[tuple(round(a+b, 4) for a, b in zip(q, low)) for q in t] for t in tris]


def inventory(folder, manifest, short):
    parts = manifest['parts']
    names = {'zero', 'rack', 'mask'} | {p+k for k in 'AB' for p in
             (['key', 'rail', 'keeper'] if short else ['key', 'rail', 'keeper', 'in', 'out'])}
    assert names == set(parts) == {p.stem for p in folder.glob('*.stl')}, 'part set'
    solids = {}
    volumes = []
    for name in sorted(names):
        info = parts[name]
        tris = mesh(folder, name)
        assert len(tris) == info['triangles']
        size = list(map(max, zip(*points(tris))))
        close(size, info['size'])
        assert max(size) <= 200
        v = signed_volume(tris)
        assert v > 0 and abs(v-info['mm3']) < .01, (name, v, info['mm3'])
        volumes.append(v)
        # The mask is printed upside down and turned over around its x axis.
        if name == 'mask':
            tris = [[(x, size[1]-y, size[2]-z) for x, y, z in tri] for tri in tris]
        solids[name] = world(tris, info['min'])
    all_xyz = set().union(*(points(t) for t in solids.values()))
    close([max(c)-min(c) for c in zip(*all_xyz)], manifest['bbox_mm'])
    volume = fsum(volumes)/1000
    assert volume <= 300 and abs(volume - manifest['volume_cm3']) < .0001
    return solids, volume


def drive(solids, short):
    """Infer the available stroke twice and ensure the tips reach the same stop."""
    stops = []
    for k, sign in [('A', 1), ('B', -1)]:
        key, rail = solids['key'+k], solids['rail'+k]
        rear, front = section(key, sign*49, 4)
        left, home, far, right = section(rail, sign*49, 4)
        back_tip, tip = section(key, sign*31, 4)
        close([home-rear, home-left, right-far, tip-back_tip, tip-rear, front-tip],
              [0, 4, 4, 1.2, 65, 62])
        stroke = far-front
        stop = tip + stroke
        close([stop, stroke], [66, 31.75] if short else [186, 61.75])
        for y in (33.8, 36.8):
            close(section(key, sign*y, 4), [tip-1.2, tip+60])
        close(section(key, sign*35.3, 4), [tip-1.2, tip, tip+56, tip+60])
        close(section(key, sign*39, 4), [tip+56, tip+60])
        close(section(key, sign*49, 12.5), [tip-61, tip-51])
        close(section(rail, sign*41, 4), [left, tip+54])
        close(section(rail, sign*39.7, 4), [])
        close(section(rail, sign*56.7, 4), [left, right])
        keeper = solids['keeper'+k]
        close(section(keeper, sign*49, 6.3), [left, tip-63, stop-49, right])
        for shoulder in (43, 55):
            close(section(keeper, sign*shoulder, 6.3), [left, right])
            close(section(key, sign*shoulder, 4), [rear, front])
            close(section(key, sign*shoulder, 6.3), [])
        close(sorted({z for x, y, z in points(keeper)}), [5.6, 7.6])
        close(sorted({z for x, y, z in points(key)}), [2.8, 5.2, 15.2])
        close(sorted({abs(y) for x, y, z in points(key) if z == 15.2}), [45, 53])
        close(sorted({abs(y) for x, y, z in points(keeper)}), [40.4, 44, 54, 57.6])
        close(section(rail, sign*59, 7), [left, right])
        close(section(rail, sign*57, 7), [])
        # The rib ends before the anchor at home. The gap increases on drive.
        # The widened slot is checked separately against the swept pads.
        close(section(rail, sign*32.7, 1), [left, right])
        close(section(rail, sign*32.1, 1), [])
        if not short:
            close(section(solids['in'+k], sign*33, 1), [0, left])
            close(section(solids['out'+k], sign*33, 1), [right, 372])
        stops.append((stop, stroke))
    close(stops[0], stops[1])
    close(section(solids['zero'], 0, 1), [-4, 0])
    close(section(solids['rack'], 0, 1), [0, stops[0][0]+6])
    return stops[0]


def optical(solids, stop, width, at, pits):
    mask = solids['mask']
    rack = solids['rack']
    lanes = [round((i-(width-1)/2)*4.4, 4) for i in range(width)]
    # Infer the aperture edges from the mesh in its assembled orientation.
    close(sorted({y for x, y, z in points(mask) if abs(x-(stop-1.2)) < .001}),
          sorted(y+v for y in lanes for v in (-1, 1)))
    known = set(at)
    assert set(pits) <= known and all(set(ys) <= set(lanes) for ys in pits.values())
    for y in lanes:
        for z in (3.8, 7, 10.9):
            close(section(mask, y, z), [stop-5, stop-1.2, stop+1.2, stop+5])
            close(section(mask, y+1.1, z), [stop-5, stop+5])
        expected = [0] + [v for x in sorted(at) if y in pits.get(x, ())
                          for v in (x-2.5, x+2.5)] + [stop+6]
        for dy in (-1.6, 0, 1.6):
            close(section(rack, y+dy, 2.2), expected)
        close(section(rack, y, 1.9), [0, stop+6])
    return [''.join('1' if y in pits.get(x, ()) else '0' for y in lanes) for x in at]


def cover(path, stop, stroke, short):
    """Read the SVG cut drawing, including coordinate signs. Normal view only."""
    svg = ElementTree.parse(path).getroot()
    g = svg.find('{*}g')
    assert g.attrib['transform'] == 'translate(12 12)'
    rects = [[float(r.attrib[v]) for v in ('x', 'y', 'width', 'height')]
             for r in g.findall('{*}rect')]
    left, right = (-130, 150) if short else (-50, 390)
    assert len(rects) == 4
    close(rects[0], [0, 0, right-left, 126])
    assert svg.attrib['width'] == f'{right-left+24}mm'
    assert svg.attrib['height'] == '150mm'
    for sign, (x, y, w, h) in zip((1, -1), rects[1:3]):
        close([x+left, x+left+w, 63-y-h/2, h],
              [stop-stroke-63, stop-49, sign*49, 16])
        assert min(abs(63-y), abs(63-y-h)) > 32.5
    x, y, w, h = rects[-1]
    close([x+left, y, w, h], [stop-2, 36, 4, 54])
    # Entire viewing slit falls within the mask, away from the moving teeth.
    assert left < -4 and right > 2*stop and w < 10 and h/2 <= 27
