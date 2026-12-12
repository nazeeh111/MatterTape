"""Piecewise-linear forced horizontal motion. No spring or contact-force solution."""
import csv
from pathlib import Path
from check import rack_geometry
for name in ['fixture','exact','repeat','holdout','ring']:
    d=Path('builds')/name
    teeth,_=rack_geometry(d)
    E,S=(66,31.75) if name=='fixture' else (186,61.75)
    def lift(u):
        # Distance of tip front to left face. Oncoming ramp is on right.
        # Ignore bearing at u=0 when separating to left after drive.
        return 0 if u<=0 else max(0,1.35-max(0,u-1.2-.8)*3/3.6)
    totals=[0,0]
    with (d/'sweep.csv').open('w') as f:
        w=csv.writer(f); w.writerow(['parent','key','phase','key_at_risk','crossed_faces','steps','max_lift_mm','end_lift_mm'])
        for edge in csv.DictReader((d/'edges.csv').open()):
            k=edge['key']; p=edge['parent']
            start=float(edge['start_mm']);end=float(edge['held_mm'])
            other='B' if k=='A' else 'A'
            # Decreasing relative x of hook front. Idle sees the drive.
            # Returning hook departs target face, overtakes intermediate lands.
            for i,(phase,side,a,b) in enumerate([('drive',other,E-S-start,E-S-end),('return',k,E-end,E-S-end)]):
                steps=round((a-b)/.025)
                heights=[max(lift(a-t*.025-x) for x in teeth[side]) for t in range(steps+1)]
                assert heights[0]==heights[-1]==0
                peaks=sum(u==0 and v>0 for u,v in zip(heights,heights[1:]))
                assert peaks==sum(b<=x<a for x in teeth[side])
                assert max(heights)+37.4<40.4
                w.writerow([p,k,phase,side,peaks,steps,max(heights),heights[-1]])
                totals[i]+=peaks
    print(name,totals)
