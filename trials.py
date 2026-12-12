"""Generate private operator and shuffled reader sheets, score joined records."""
from pathlib import Path
from itertools import product
import csv,random,sys,json
from check import dist,decode

def save(path,fields,rows):
    with path.open('x') as f:
        w=csv.DictWriter(f,fieldnames=fields.split());w.writeheader();w.writerows(rows)
def schedule(folder,seed):
    rng=random.Random(seed)
    folder.mkdir(parents=True,exist_ok=False)
    jobs=[]; reader=[]
    def add(phase,build,wear,mount,rate,h,key='-',pct=100):
        token=f'{rng.getrandbits(64):016x}'
        jobs.append(dict(id=token,phase=phase,build=build,wear=wear,mount=mount,rate=rate,
                        history=h or '-',probe=key,percent=pct))
        for delay in [2,60,3600] if phase=='full' and rate=='slow' and mount==2 and h in ('A','AA','ABA','BAA') else [2,60]:
            reader.append(dict(crop=f'{rng.getrandbits(64):016x}',id=token,seconds=delay))
    histories=[''.join(p) for i in range(4) for p in product('AB',repeat=i)]
    for build in (1,2,3):
        for wear in (0,504):
            for mount in (1,2):
                block=list(product(['slow','fast'],histories));rng.shuffle(block)
                for rate,h in block:add('full',build,wear,mount,rate,h)
            block=list(product(histories[:7],'AB',[1,50,90]));rng.shuffle(block)
            for h,k,p in block:add('partial',build,wear,2,'slow',h,k,p)
    assert len(jobs)==len({j['id'] for j in jobs})==612
    rng.shuffle(reader)
    assert len({r['crop'] for r in reader})==len(reader)
    save(folder/'operator.csv','id phase build wear mount rate history probe percent',jobs)
    save(folder/'link.csv','crop id seconds',reader)
    save(folder/'reader.csv','crop bits',[dict(crop=r['crop']) for r in reader])
    save(folder/'metrology.csv','crop x_mm optical_bits video notes',[dict(crop=r['crop']) for r in reader])
    save(folder/'strokes.csv','id step key start_mm peak_pct held_mm released_mm peak_N pickups home_s video notes',[])
    save(folder/'reset.csv','id work_mJ zero_mm notes',[])
    print('planned',len(jobs),'runs',len(reader),'crops')
def load(path):
    with path.open() as f:return list(csv.DictReader(f))
def classify(row,word_by_x,meaning,book,limit):
    # Compare actual coordinate, independently adjudicated optics and blind read.
    nearest=min(word_by_x,key=lambda x:abs(x-float(row['x_mm'])))
    landed=nearest if abs(nearest-float(row['x_mm']))<=limit else None
    target,truth=meaning[row['history']]
    optical=row['optical_bits']; read=row['bits']
    valid=lambda s:len(s)==len(next(iter(book))) and set(s)<=set('01')
    errors=dist(optical,read) if valid(optical) and valid(read) else None
    return dict(actual_mm=landed,wrong_position=landed!=target,
        display_fault=landed is not None and optical!=word_by_x[landed],
        read_errors=errors,multiple=errors is not None and errors>=2,
        decoded=decode(book,read),correct=decode(book,read)==truth)
def score(folder,arm):
    rows=load(Path('builds')/arm/'decode.csv')
    byx={float(r['x']):r['bits'] for r in rows}
    meaning={r['history']:(float(r['x']),r['output']) for r in rows}
    book={r['bits']:r['output'] for r in rows}
    def index(name,key):
        data=load(folder/(name+'.csv'))
        result={r[key]:r for r in data}
        assert len(result)==len(data)
        return result
    jobs=index('operator','id'); reads=index('reader','crop'); met=index('metrology','crop')
    records=[]
    for crop,r in index('link','crop').items():
        row={**jobs[r['id']],**r,**reads[crop],**met[crop]}
        if not row['x_mm'] or not row['optical_bits'] or not row['bits']:
            records.append(dict(**row,status='missing'));continue
        records.append(dict(**row,status='scored',**classify(row,byx,meaning,book,.15 if arm=='native' else .5)))
    return records

if __name__=='__main__':
    if sys.argv[1]=='plan':schedule(Path(sys.argv[2]),int(sys.argv[3]))
    elif sys.argv[1]=='score':print(json.dumps(score(Path(sys.argv[2]),sys.argv[3]),indent=1))
    else:raise SystemExit('plan NEW_DIRECTORY SEED or score DIRECTORY ARM')
