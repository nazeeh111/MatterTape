"""Compile a bounded two-symbol Moore rule to a sawtooth tape and SEC display."""
from itertools import product
from pathlib import Path
import json, csv, argparse

def histories(n):
    return [''.join(w) for d in range(n+1) for w in product('AB', repeat=d)]

def evaluate(spec,H):
    if spec.get('rule')=='history':
        return [h or '-' for h in H]
    if spec.get('rule')!='moore':
        raise ValueError('use history or moore')
    states=spec['states']
    for s,row in states.items():
        if not all(row[k] in states for k in 'AB') or not isinstance(row['out'],str) or not row['out']:
            raise ValueError(s)
    def out(h):
        s=spec['start']
        for k in h: s=states[s][k]
        return states[s]['out']
    return list(map(out,H))

def hamming_words():
    def syndrome(i):
        x=0
        for j in range(7):
            if i>>j&1: x^=j+1
        return x
    return [i for i in range(128) if not syndrome(i)]

def label_tree(N,repeat):
    # Construct at the parity lower bound. If needed, try the exceptional edge
    # in tree order. Zero at the root by XOR translation.
    words=list(range(16)) if repeat else hamming_words()
    base=1 if repeat else 3
    seq=[0]
    def visit(exception):
        i=len(seq)
        if i==N: return True
        parent=seq[(i-1)//2]
        choices=[w for w in words if w not in seq and (w^parent).bit_count()==base+(exception==i)]
        for w in sorted(choices,key=lambda w:(w^seq[-1]).bit_count()):
            seq.append(w)
            if visit(exception): return True
            seq.pop()
        return False
    if N<15 and visit(None) or N==15 and any(visit(i) for i in range(1,N)):
        return seq
    raise ValueError('no witness at this bound')

def code(outputs,repeat):
    labels=list(dict.fromkeys(outputs))
    words=(label_tree(len(labels),repeat) if len(labels)==len(outputs)
           else list(range(16)) if repeat else hamming_words())
    def format_word(i):
        return ''.join(c*3 for c in f'{i:04b}') if repeat else f'{i:07b}'
    mapping={k:format_word(v) for k,v in zip(labels,words)}
    return list(map(mapping.get,outputs))

def compile_rule(spec,repeat=False):
    n=spec['depth']
    if type(n)!=int or not 1<=n<=3: raise ValueError('depth must be 1..3')
    H=histories(n)
    outs=evaluate(spec,H)
    W=code(outs,repeat)
    pitch=7.5
    advance=pitch*2**n
    X=[len(h)*advance-sum(pitch*2**(n-i-1) for i,k in enumerate(h) if k=='A') for h in H]
    stop=max(X)+6
    rows=[dict(history=h or '-',x=x,at=stop-x,output=o,bits=w) for h,x,o,w in zip(H,X,outs,W)]
    teeth={k:[r['at'] for r in rows if r['history'].endswith(k)] for k in 'AB'}
    ir=dict(spec=spec,mode='repeat' if repeat else 'sec',stroke=advance+1.75,stop=stop,rows=rows,teeth=teeth)
    validate(ir)
    return ir

def validate(ir):
    # First-face test, including clearance behind the pawl at home.
    for r in ir['rows']:
        h=r['history'].strip('-')
        if len(h)==ir['spec']['depth']: continue
        for k,faces in ir['teeth'].items():
            wanted=next(s['at'] for s in ir['rows'] if s['history']==h+k)
            start=ir['stop']-ir['stroke']-r['x']
            ahead=[f for f in faces if start<f<ir['stop']-r['x']]
            if not ahead or min(ahead)!=wanted or wanted-start<=0.7:
                raise ValueError(('pickup',h,k))
            if any(f<=start and start-f<=4.8+0.7 for f in faces):
                raise ValueError(('tail',h,k))

def emit(spec,dest,repeat=False,cad=False):
    ir=compile_rule(spec,repeat)
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'tape.json').write_text(json.dumps(ir,indent=2)+'\n')
    with (dest/'decode.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=ir['rows'][0].keys())
        w.writeheader(); w.writerows(ir['rows'])
    if cad:
        from tape_model import fabricate
        fabricate(ir,dest)
    return ir

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('spec',type=Path); p.add_argument('dest',type=Path)
    p.add_argument('--repeat',action='store_true'); p.add_argument('--cad',action='store_true')
    a=p.parse_args()
    emit(json.loads(a.spec.read_text()),a.dest,a.repeat,a.cad)
