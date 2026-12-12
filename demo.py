"""Continuous console replay driven by exported rack meshes. No hardware input."""
from pathlib import Path
import csv
from check import rack_geometry,decode

for arm in ['fixture','exact','holdout','ring']:
    folder=Path('builds')/arm
    teeth,pits=rack_geometry(folder)
    E,S=(66,31.75) if arm=='fixture' else (186,61.75)
    rows=list(csv.DictReader((folder/'decode.csv').open()))
    book={r['bits']:r['output'] for r in rows}
    print(f'\nMatterTape  /  {arm}  /  IDEAL CONTACT REPLAY  /  hold and reset assumed')
    print('command    successive x (mm)                 true     flip    received    result')
    for i,r in enumerate(rows):
        x=0; trace=['0']
        for k in r['history'].strip('-'):
            first=min(f for f in teeth[k] if E-S < f+x < E)
            x=E-first
            trace.append(str(x))
        bits=''.join(str(int(round((j-3)*4.4,3) in pits.get(E-x,set()))) for j in range(7))
        j=i%7
        seen=bits[:j]+str(1-int(bits[j]))+bits[j+1:]
        result=decode(book,seen)
        print(f"{r['history']:10} {' > '.join(trace):33} {bits}    {j+1}     {seen}     {result}")
        assert result==r['output'] and x==float(r['x'])
