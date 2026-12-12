"""Hand placement, direct repetition and independent native controls."""
from pathlib import Path
import csv
import json
import re
from check import audit, dist, histories

HAND = '0000000 0000111 0011001 0011110 0101010 0101101 0110011 0110100 1001011 1001100 1010010 1010101 1100001 1100110 1111000'.split()
HAND_X = [0., 30., 60., 75., 90., 105., 120., 127.5, 135., 142.5, 150., 157.5, 165., 172.5, 180.]
CAM1 = re.findall(r'^ +[0-9]+\s+\w+\s+([01]{7})\s+', Path('review/native.md').read_text(), re.M)
CAM2 = re.findall(r'^\| \d+ \| \w+ \| ([01]{7}) \|', Path('comparisons/opposed/proposal.md').read_text(), re.M)
H = histories(3)

for name, words, pitch, offset in [('hand', HAND, None, 186.), ('native', CAM1, 5, 10),
                                    ('native2', CAM2, 6, 9)]:
    assert len(words) == 15 and audit(dict(zip(words, H))) == 120
    folder = Path('builds') / name
    folder.mkdir(exist_ok=True)
    with (folder/'decode.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['history', 'x', 'at', 'output', 'bits'])
        for i, (h, word) in enumerate(zip(H, words)):
            x = pitch*i if pitch else HAND_X[i]
            writer.writerow([h, x, offset+x if pitch else offset-x, h, word])

metrics = {}
for name in ('exact', 'hand', 'repeat', 'native', 'native2'):
    with Path('builds', name, 'decode.csv').open() as f:
        rows = list(csv.DictReader(f))
    words = [r['bits'] for r in rows]
    X = [float(r['x']) for r in rows]
    edges = [((j-1)//2, j) for j in range(1, 15)]
    metrics[name] = dict(
        bits=len(words[0]), corrected_cases=audit(dict(zip(words, H))),
        endpoint=sum(dist(words[i], words[j]) for i, j in edges),
        passing_centers=sum(dist(words[k], words[k+1]) for i, j in edges for k in range(i, j)),
        register_stroke_sum_mm=sum(X[j]-X[i] for i, j in edges), max_reset_mm=max(X),
        programmed_sites=sum(map(len, words)), dark_sites=sum(w.count('1') for w in words),
        physical_runs=0)
    print(name, metrics[name])
Path('builds/comparison.json').write_text(json.dumps(metrics, indent=2)+'\n')
