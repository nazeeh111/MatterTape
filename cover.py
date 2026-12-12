"""Cut drawings in mm for opaque removable folded shrouds. No scaling."""
from pathlib import Path
import json
for arm in ['exact','fixture','holdout','ring','repeat']:
    d=Path('builds')/arm
    data=json.loads((d/'tape.json').read_text())
    E,S=data['stop'],data['stroke']
    left,right=(-130,150) if arm=='fixture' else (-50,390)
    width=right-left
    # y coordinates on page have opposite sign. Upper side is A.
    x=E-S-61-left
    cuts=[(x-2,6,S+14,16),(x-2,104,S+14,16),(E-left-2,36,4,54)]
    assert x-2+S+14<E-left-5 and 63-22>32
    xml=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width+24}mm" height="150mm" viewBox="0 0 {width+24} 150">',
         '<g transform="translate(12 12)" fill="none" stroke="black" stroke-width="0.18">',
         f'<path d="M0 0V-12H{width}V0h12v126h-12v12H0v-12h-12V0Z"/>',
         f'<rect x="0" y="0" width="{width}" height="126" stroke="#2775a1" stroke-dasharray="3,2"/>']
    for a,b,c,e in cuts: xml.append(f'<rect x="{a}" y="{b}" width="{c}" height="{e}"/>')
    first=75+(len(data['rows'][0]['bits'])-1)*2.2
    last=150-first
    xml+=['</g>','<g font-family="sans-serif" font-size="4">',
          f'<text x="{x+13}" y="43">A   →</text><text x="{x+13}" y="109">B   →</text>',
          f'<text x="{E-left+18}" y="{first+1.4}">1</text>',
          f'<text x="{E-left+18}" y="{last+1.4}">{len(data["rows"][0]["bits"])}</text>',
          f'<path d="M{E-left+19} {first-3}V{last+4}l-1.5 2m1.5 -2l1.5 2" fill="none" stroke="black" stroke-width=".35"/>',
          '<text x="20" y="70">MatterTape</text><path d="M20 80h50" stroke="black" stroke-width=".35"/>',
          '<text x="20" y="86">50 mm</text></g></svg>']
    (d/'shroud.svg').write_text('\n'.join(xml))
