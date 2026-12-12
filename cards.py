"""Generate a paper lookup using all 128 possible observations in bit order."""
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET
import csv
from check import decode

def card(folder):
    with (folder/'decode.csv').open() as f:
        book = {r['bits']: r['output'] for r in csv.DictReader(f)}
    assert all(len(k) == 7 for k in book)
    title = {'exact': 'Exact history', 'fixture': 'Order fixture', 'ring': 'Five-lamp ring',
             'holdout': 'Modulo three'}[folder.name]
    ink, green, gray = '#122f39', '#086957', '#e8f1ed'
    rows = ['<svg xmlns="http://www.w3.org/2000/svg" width="190mm" height="233mm" viewBox="0 0 950 1165">',
            '<rect width="950" height="1165" fill="white"/>',
            '<g font-family="Arial,sans-serif">']
    def label(x,y,s,size=20,color=ink,heavy=400,align='start',mono=False,tag=''):
        font='monospace' if mono else 'Arial,sans-serif'
        rows.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-family="{font}" fill="{color}" font-weight="{heavy}" font-size="{size}" {tag}>{s}</text>')
    label(32,48,'MatterTape   /   '+title,30,ink,700)
    label(32,91,'Read from the printed 1 on the B side toward A. Black is 1. Read only after release.')
    label(32,122,'Find bits 1–4 down the left and bits 5–7 across the top. Use the intersecting cell.')
    label(32,169,'1–4',19,green,700)
    label(917,169,'5–7',19,green,700,'end')
    rows.append(f'<rect x="30" y="186" width="890" height="50" fill="{ink}"/>')
    label(90,219,'Bits',19,'white',700,'middle')
    for c in range(8):
        label(198+c*96,220,f'{c:03b}',24,'white',700,'middle',True)
    for r in range(16):
        top=236+r*49
        rows.append(f'<rect x="30" y="{top}" width="890" height="49" fill="{gray if r%2==0 else "#fff"}"/>')
        label(90,top+32,f'{r:04b}',23,green,700,'middle',True)
        for c in range(8):
            value=f'{r:04b}{c:03b}'
            ans=decode(book,value)
            txt='Empty' if ans=='-' else ans if ans else '×'
            label(198+c*96,top+32,txt,20,ink if ans else '#99452e',400,'middle',False,
                  f'data-input="{value}"')
    for j in range(8):
        x=150+j*96
        rows.append(f'<path d="M{x} 236V1020" stroke="#afc5bf" stroke-width="1"/>')
    rows.append(f'<path d="M30 1020H920" stroke="{ink}" stroke-width="2"/>')
    label(32,1063,'×  Reject this word. Record the first reading before looking again.',20,'#99452e',700)
    label(32,1103,'Corrects at most one reading error after a correct write. A slipped rack can give a valid answer.',18)
    label(32,1136,'During a blind test, keep this card with the coordinator until the raw bits are locked.',18)
    rows.append('</g></svg>')
    path=folder/'card.svg'
    path.write_text('\n'.join(rows)+'\n')
    # Check every printed entry by its physical row and column independently.
    tree=ET.parse(path)
    cells=[e for e in tree.iter() if 'data-input' in e.attrib]
    assert len(cells)==128
    for i,cell in enumerate(cells):
        row,col=divmod(i,8)
        bits=f'{i:07b}'
        assert cell.get('data-input')==bits
        assert int(cell.get('x'))==198+96*col and int(cell.get('y'))==268+49*row
        near=[v for b,v in book.items() if (int(bits,2)^int(b,2)).bit_count()<=1]
        assert len(near)<=1
        assert cell.text==('×' if not near else 'Empty' if near[0]=='-' else near[0])
    print(title, len(cells), 'paper cells checked')

if __name__ == '__main__':
    for name in ('exact','fixture','holdout','ring'):
        card(Path('builds',name))
