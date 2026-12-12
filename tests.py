import json
from unittest.mock import patch
from pathlib import Path
import compiler,check,trials
from itertools import product

for n in (1,2,3):
    for mode in (False,True):
        ir=compiler.compile_rule(dict(rule='history',depth=n),mode)
        assert len(ir['rows'])==2**(n+1)-1
for n in [0,4,True]:
    try: compiler.compile_rule(dict(rule='history',depth=n))
    except ValueError:pass
    else: raise AssertionError(n)
ir=compiler.compile_rule(dict(rule='history',depth=3))
ir['teeth']['A'].append(125)
try:compiler.validate(ir)
except ValueError:pass
else:raise AssertionError('shadow tooth accepted')
for arm in ('fixture','exact','holdout','repeat'):
    saved=json.loads(Path('builds',arm,'tape.json').read_text())
    assert compiler.compile_rule(saved['spec'],arm=='repeat')==saved
    B={r['bits']:r['output'] for r in saved['rows']}
    misses=sum(check.decode(B,''.join(p)) is None for p in product('01',repeat=len(next(iter(B)))))
    assert misses==2**len(next(iter(B)))-check.audit(B)
root=Path('protocol/example')
assert all(r['status']=='missing' for r in trials.score(root,'exact'))
def simulated(path):
    rows=list(original(path))
    for row in rows:
        if path.stem=='reader':row['bits']='0000001'
        if path.stem=='metrology':row.update(x_mm='0',optical_bits='0000000')
    return rows
original=trials.load
with patch.object(trials,'load',simulated):
    result=trials.score(root,'exact')
    assert len(result)==1248
    assert all(r['read_errors']==1 and r['wrong_position']==(r['history']!='-') for r in result)
    row=result[0];row.update(bits='1100000',optical_bits='0000000')
    assert trials.classify(row,{0:'0000000'},{row['history']:(0,'-')},{'0000000':'-'},.5)['multiple']
print('PASS • bounds, corruption, rebuilds, rejection and synthetic joins')

from optimize import lower_bounds, costs, witness
assert sorted(lower_bounds()) == [(237, 2), (239, 1)]
assert costs(witness(2)) == (43, 237)
table = Path("builds/exact/decode.csv")
rows = json.loads(table.with_name("tape.json").read_text())["rows"]
check.verify_table(table, rows)
rows[0]["bits"] = "1111111"
try:
    check.verify_table(table, rows)
except AssertionError as error:
    assert "differs" in str(error)
else:
    raise AssertionError("accepted mismatched decoder table")
print("PASS • transient bound and mismatched readout rejection")
