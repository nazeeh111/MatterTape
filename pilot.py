"""Pre-compiler two-level contact pilot. No compiler imports."""
from random import Random
import csv
# Tooth left faces measured from the left of the rack. Manually laid out.
TEETH={'A':[51,28.5,13.5],'B':[36,21,6]}
POSITIONS=['','A','B','AA','AB','BA','BB']
X=[0,15,30,37.5,45,52.5,60]
def stroke(x,key):
    start=66-31.75
    faces=[x+f for f in TEETH[key]]
    assert all(f+4.8<start or f>start for f in faces)
    hits=[f for f in faces if start<f<66]
    return x+66-min(hits), min(hits)-start
def run():
    jobs=POSITIONS*3
    Random(301).shuffle(jobs)
    with open('protocol/pilot-model.csv','w') as out:
        w=csv.writer(out)
        w.writerow(['simulation_id','command','pickup_travels','held_x','unloaded_x_assumed','row_decode','reset_x_assumed'])
        for i,h in enumerate(jobs):
            x=0; travel=[]
            for key in h:
                x,t=stroke(x,key);travel.append(t)
            result=POSITIONS[X.index(x)]
            w.writerow([i,h or '-',travel,x,x,result or '-',0])
            assert h==result
if __name__=='__main__': run()
