"""Generate a tree and readout card from the emitted rows."""
import csv
from pathlib import Path
for arm in ['fixture','exact','holdout','ring']:
    d=Path('builds')/arm
    rows=list(csv.DictReader((d/'decode.csv').open()))
    height=220+150*(len(rows).bit_length()-1)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 {height}" width="1280" height="{height}"><rect width="100%" height="100%" fill="#faf9f3"/>',
         '<g font-family="Arial, sans-serif" fill="#142e3e">',
         f'<text x="38" y="48" font-size="28" font-weight="700">MatterTape   /   {arm}</text>',
         '<text x="1240" y="46" font-size="17" text-anchor="end">Left branch A    ·    Right branch B    ·    Filled = 1</text>']
    def center(i):
        level=(i+1).bit_length()-1
        return ((i+1.5-2**level)*1280/(2**level),125+150*level)
    for i in range(1,len(rows)):
        x,y=center(i);u,v=center((i-1)//2)
        col='#19796f' if i%2 else '#c35223'
        out.append(f'<path d="M{u} {v+37} L{x} {y-39}" stroke="{col}" stroke-width="2.5"/>')
    for i,r in enumerate(rows):
        x,y=center(i)
        title=r['history'] if i else 'empty'
        if arm in ('holdout','ring'): title+=' / '+r['output']
        out.append(f'<g transform="translate({x} {y})"><rect x="-70" y="-40" width="140" height="85" rx="8" fill="white" stroke="#a6b3b7"/><text text-anchor="middle" y="-18" font-size="16" font-weight="bold">{title}</text>')
        for j,c in enumerate(r['bits']):
            fill='#142e3e' if c=='1' else 'white'
            out.append(f'<rect x="{(j-3)*16-5.5}" y="-5" width="11" height="14" stroke="#142e3e" fill="{fill}"/>')
        out.append(f'<text text-anchor="middle" y="32" font-size="15">{float(r["x"]):g} mm</text></g>')
    out.append('</g></svg>')
    (d/'tree.svg').write_text('\n'.join(out))
