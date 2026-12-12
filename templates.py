"""Full-scale templates, in mm, viewed from +z. Use the scale bar before cutting."""
from pathlib import Path
import csv
import json
from xml.etree import ElementTree as ET


def start(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">',
            '<g fill="none" stroke="#133545" stroke-width=".15" font-family="sans-serif">']


def rect(x, y, w, h, attrs=''):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" {attrs}/>'


def label(x, y, text, size=3, align='start'):
    return (f'<text x="{x:g}" y="{y:g}" fill="#133545" text-anchor="{align}" '
            f'stroke="none" font-size="{size}">{text}</text>')


def scale(x, y):
    return [f'<path d="M{x} {y}h50m-50 -1v2m50 -2v2" stroke-width=".35"/>',
            label(x+25, y-2, '50 mm', 2.7, 'middle')]


def finish(drawing, target):
    drawing.append('</g></svg>')
    target.write_text('\n'.join(drawing)+'\n')
    ET.parse(target)


def base(name):
    folder = Path('builds', name)
    small = name == 'fixture'
    left, right, post = (-130, 150, -120) if small else (-50, 390, -30)
    width = right-left
    parts = json.loads((folder/'manifest.json').read_text())['parts']
    page = start(width+12, 155)
    page += [rect(6, 6, width, 130), label(6, 144, 'Base • upper face • A above • arrows point in the pressing direction'),
             label(6, 150, 'Solid = fixed footprint     Dashes = rack at reset and removable mask')]
    for k, info in parts.items():
        if k.startswith(('key', 'keeper')):
            continue
        x, y, _ = info['min']
        w, h, _ = info['size']
        attr = 'stroke="#a04424" stroke-dasharray="1,1"' if k in ('mask', 'rack') else ''
        page.append(rect(6+x-left, 71-y-h, w, h, attr))
        if k.startswith('rail'):
            page.append(label(6+x-left+w/2, 71-y-h/2+1, k[-1]+'   →', 4, 'middle'))
    for y in (22, 120):
        u = 6 + post-left
        page += [f'<path d="M{u-2} {y}h4m-2 -2v4"/>', label(u+4, y+1, 'post')]
    page += scale(width-45, 149)
    finish(page, folder/'board.svg')


def manual():
    page = start(206, 87)
    folder = Path('builds/hand')
    page += [rect(7, 8, 192, 64), label(7, 5, 'A side   /   vertical faces left   /   rack pushes right →'),
             label(7, 79, 'B side   /   1:1 marking and tooth template'),
             label(7, 84, 'Check the bar before transferring marks.')]
    face_x = {'A': [156, 111, 81, 58.5, 43.5, 28.5, 13.5], 'B': [126, 96, 66, 51, 36, 21, 6]}
    with (folder/'decode.csv').open() as f:
        rows = list(csv.DictReader(f))
    for k, xs in face_x.items():
        assert xs == [float(r['at']) for r in rows if r['history'].endswith(k)]
        for a in xs:
            x, y, s = a+7, 8 if k == 'A' else 72, 1 if k == 'A' else -1
            page.append(f'<path d="M{x} {y}h.8l3.6 {3*s}h-4.4Z" fill="#cb6c36"/>')
    for r in rows:
        for i, char in enumerate(r['bits']):
            if char == '1':
                page.append(rect(7+float(r['at'])-2.5, 40-4.4*(i-3)-1.7, 5, 3.4,
                                 'stroke="none" fill="#000"'))
    page += scale(145, 83)
    finish(page, folder/'transfer.svg')
    # Read the actual drawn rectangles independently of their order.
    root = ET.parse(folder/'transfer.svg').getroot()
    marks = root.findall('.//{*}rect')[1:]
    for r in rows:
        x = 7+float(r['at'])
        bits = ''.join(str(int(any(abs(float(a.get('x'))+2.5-x) < .01 and
                                   abs(float(a.get('y'))+1.7-(40-4.4*(i-3))) < .01
                                   for a in marks))) for i in range(7))
        assert bits == r['bits']


if __name__ == '__main__':
    for build in ('fixture', 'exact', 'holdout', 'ring', 'repeat'):
        base(build)
    manual()
