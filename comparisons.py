"""Independent manual layout control using ascending parity-check words.
Also export the read-only code lists for scoring the native proposal."""
from pathlib import Path
import re,csv,json
from check import audit,dist

W='0000000 0000111 0011001 0011110 0101010 0101101 0110011 0110100 1001011 1001100 1010010 1010101 1100001 1100110 1111000'.split()
R=json.loads(Path('builds/exact/tape.json').read_text())['rows']
for arm,words in [('hand',W),('native',re.findall(r'^ +[0-9]+\s+\w+\s+([01]{7})\s+',Path('review/native.md').read_text(),re.M))]:
    assert len(words)==15 and audit(dict(zip(words,range(15))))==120
    print(arm,sum(dist(words[i],words[(i-1)//2]) for i in range(1,15)))
    folder=Path('builds')/arm;folder.mkdir(exist_ok=True)
    with (folder/'decode.csv').open('w') as f:
        writer=csv.writer(f);writer.writerow(['history','x','at','output','bits'])
        for i,(r,w) in enumerate(zip(R,words)):
            x,u=(r['x'],r['at']) if arm=='hand' else (5*i,10+5*i)
            writer.writerow([r['history'],x,u,r['output'],w])
