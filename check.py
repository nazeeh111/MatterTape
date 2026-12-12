"""Independent post-export audit. Python 3.10+, no geometry library or compiler."""
from pathlib import Path
from itertools import combinations,product
from collections import Counter
import csv, json, hashlib, struct, re, sys

def dist(a,b):
    assert len(a)==len(b)
    return sum(x!=y for x,y in zip(a,b))

def decode(mapping,bits):
    if set(bits)-set('01') or len(bits)!=len(next(iter(mapping))): return None
    candidates=[v for k,v in mapping.items() if dist(k,bits)<=1]
    return candidates[0] if len(candidates)==1 else None

def audit(mapping):
    seen=set()
    for bits,value in mapping.items():
        for i in range(-1,len(bits)):
            w=''.join(str(int(c)^(j==i)) for j,c in enumerate(bits))
            assert w not in seen and decode(mapping,w)==value
            seen.add(w)
    return len(seen)

def mesh(d,name):
    raw=(d/(name+'.stl')).read_bytes()
    n=struct.unpack_from('<I',raw,80)[0]
    assert len(raw)==84+50*n
    edges=Counter(); points=set();tris=[]
    for i in range(n):
        p=[struct.unpack_from('<3f',raw,96+i*50+j*12) for j in range(3)]
        assert len(set(p))==3
        edges.update(zip(p,p[1:]+p[:1]))
        points.update(p);tris.append(p)
    assert all(n==edges[b,a]==1 for (a,b),n in edges.items())
    low=[min(col) for col in zip(*points)]
    return [[tuple(round(a-b,4) for a,b in zip(q,low)) for q in p] for p in tris]

def rack_geometry(d):
    # Top land's outer corners and slope vertices, and pit floors, from STL.
    tris=mesh(d,'rack')
    pts=set(q for t in tris for q in t)
    faces={}
    for k,y in [('A',64),('B',0)]:
        xs=sorted(x for x,r,z in pts if r==y and z==5.6)
        faces[k]=xs[::2]
        assert all(abs(x+0.8-u)<1e-4 for x,u in zip(xs[::2],xs[1::2]))
        assert all((x+4.4,abs(y-3),5.6) in pts or (round(x+4.4,4),abs(y-3),5.6) in pts for x in faces[k])
    pits={}
    for t in tris:
        if all(z==2 for x,y,z in t):
            xs,ys,_=zip(*t)
            assert abs(max(xs)-min(xs)-5)<.001 and abs(max(ys)-min(ys)-3.4)<.001
            pits.setdefault((max(xs)+min(xs))/2,set()).add(round((min(ys)+max(ys))/2-32,3))
    return faces,pits

def verify_table(path, rows):
    """The actual decoder consumes CSV. Check it independently of the layout."""
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == list(rows[0]), "lookup table header mismatch"
        assert list(reader) == [
            {key: str(value) for key, value in row.items()} for row in rows
        ], "lookup table differs from geometry program"


def check(name):
    d=Path('builds')/name
    data=json.loads((d/'tape.json').read_text())
    m=json.loads((d/'manifest.json').read_text())
    for k,v in m['sha256'].items():
        assert hashlib.sha256((Path(k) if k.endswith('.py') else d/k).read_bytes()).hexdigest()==v,k
    R=data['rows']; words=[r['bits'] for r in R]; n=len(words[0])
    verify_table(d/'decode.csv', R)
    assert set(m['sha256']) == {'compiler.py', 'tape_model.py', 'tape.json', 'assembly.step'} | {
        part+'.stl' for part in m['parts']
    }
    assert {p.stem for p in d.glob('*.stl')} == set(m['parts'])
    H=[''.join(p) or '-' for l in range(data['spec']['depth']+1) for p in product('AB',repeat=l)]
    assert H==[r['history'] for r in R]
    expected=json.loads(Path('specs/expected.json').read_text()) if name=='holdout' else {h:h for h in H}
    assert expected=={r['history']:r['output'] for r in R}
    expected_h=[expected[h] for h in H]
    mapping=dict(zip(words,expected_h))
    assert len(mapping)==len(set(expected_h)) and all(mapping[w]==v for w,v in zip(words,expected_h))
    reads=audit(mapping)
    faces,pits=rack_geometry(d)
    assert faces=={k:sorted(v) for k,v in data['teeth'].items()}
    assert all(len(faces[k]) == (len(H)-1)//2 for k in 'AB')
    mask={round(y-60,3) for t in mesh(d,'mask') for x,y,z in t if abs(x-3.8)<.001}
    lanes=[round((i-(n-1)/2)*4.4,3) for i in range(n)]
    assert mask=={round(y+v,3) for y in lanes for v in (-1,1)}
    assert {r['at']:{y for y,v in zip(lanes,r['bits']) if v=='1'} for r in R if '1' in r['bits']}==pits
    # Infer pad stroke from guide cavity and key length. Hook front is at x=65 from rear.
    for k in 'AB':
        key=[q for t in mesh(d,'key'+k) for q in t]
        rail=[q for t in mesh(d,'rail'+k) for q in t]
        assert max(x for x,y,z in key if y==(0 if k=='A' else 23.35))==65
        stroke=max(x for x,y,z in rail)-8-max(x for x,y,z in key)
        assert stroke==data['stroke']
        stop=m['parts']['rail'+k]['min'][0]+4+65+stroke
        assert abs(stop-data['stop'])<.001
    results=[]
    for j in range(1,len(H)):
        i=(j-1)//2; k=H[j][-1]; x=R[i]['x']
        # Reinitialize from each parent. Signed uncertainty is composite
        # face-to-hook error, including prior placement and dimensional error.
        gaps=[f+x-(stop-stroke) for f in faces[k]]
        for errors in product((-.7,.7),repeat=len(gaps)):
            contacts=[g+e for g,e in zip(gaps,errors)]
            assert all(u>0 or u< -4.8 for u in contacts)
            first=min(u for u in contacts if u>0)
            assert first<stroke
            index=contacts.index(first)
            assert abs(stop-faces[k][index]-R[j]['x'])<1e-5
        pickup=min(g for g in gaps if g>0)
        dx=stroke-pickup
        assert abs(x+dx-R[j]['x'])<.001 and abs(stop-(x+dx)-R[j]['at'])<.001
        endpoint=dist(words[i],words[j])
        adjacent=sum(dist(words[u],words[u+1]) for u in range(i,j))
        flashes=sum(words[u].count('1')+words[u+1].count('1') for u in range(i,j))
        results.append([H[i],k,H[j],x,pickup,dx,x+dx,words[j],endpoint,adjacent,flashes,2**len(gaps)])
    with (d/'edges.csv').open('w') as f:
        w=csv.writer(f); w.writerow('parent key child start_mm free_mm drive_mm held_mm word endpoint adjacent blank_gap corners'.split())
        w.writerows(results)
    stats=dict(positions=len(R),outputs=len(mapping),radius_one=reads,edges=len(results),
        changes=sum(r[8] for r in results),row_crossing_changes=sum(r[9] for r in results),
        blank_gap_changes=sum(r[10] for r in results),corners=sum(r[11] for r in results),
        travel_mm=sum(r[5] for r in results),pits=sum(map(len,pits.values())),parts=len(m['parts']),
        cm3=round(m['volume_cm3'],3),bbox_mm=m['bbox_mm'])
    if name in ('exact','repeat'):
        assert stats['changes']==(43 if name=='exact' else 45)
        for a,b in [('A','AA'),('ABA','BAA')]: assert words[H.index(a)]!=words[H.index(b)]
    print(name,stats)
    return stats

def native():
    pairs=re.findall(r'^ +([0-9]+)\s+(\w+)\s+([01]{7})\s+',Path('review/native.md').read_text(),re.M)
    assert len(pairs)==15
    assert audit({w:h for _,h,w in pairs})==120
    assert sum(dist(w,pairs[(i-1)//2][2]) for i,(_,h,w) in enumerate(pairs) if i)==43
    assert [h for _,h,_ in pairs]==['empty']+[''.join(p) for l in range(1,4) for p in product('AB',repeat=l)]

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Audit all builds or decode a settled word.")
    parser.add_argument("arm", nargs="?", choices=("fixture", "exact", "repeat", "holdout", "hand", "native"))
    parser.add_argument("bits", nargs="?", help="binary reading, first aperture on the left")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O. The audit requires assertions.")
    if args.arm and args.bits is None:
        parser.error("Supply both the arm and bits, or neither to audit all builds.")
    if args.arm:
        with (Path("builds") / args.arm / "decode.csv").open() as f:
            book = {r["bits"]: r["output"] for r in csv.DictReader(f)}
        print(decode(book, args.bits) or "REJECT")
        return
    native()
    stats = {name: check(name) for name in ("fixture", "exact", "holdout", "repeat")}
    Path("builds/summary.json").write_text(json.dumps(stats, indent=2)+"\n")


if __name__ == "__main__":
    main()
