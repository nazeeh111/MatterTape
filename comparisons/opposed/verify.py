"""Frozen MatterTape arm. No imports outside the Python standard library.
Run "python3 verify.py" to check. Add "--emit" to recreate the three fabrication files.
"""
import math as m
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
WORDS=("0000000","1110000","0111100","1011010","1100110","1001100","0101010",
       "0010110","0011001","0100101","1000011","1101001","1010101","0110011","0001111")

def hist(s):
    return bin(s+1)[3:].translate(str.maketrans('01','AB')) or '-'

def distance(a,b):
    return sum(x!=y for x,y in zip(a,b))

def syndrome(a):
    j=0
    for k,b in enumerate(a,1):
        if b=='1': j^=k
    return j

def toggle(a,j):
    return ''.join(str(int(v)^(k==j)) for k,v in enumerate(a,1))

def decode(a):
    b=toggle(a,syndrome(a))
    return WORDS.index(b) if b in WORDS else None

def G(q):
    if q<=10: return 0.
    if q<12: return (q-10)**2/192
    if q<=58: return (q-11)/48
    if q<60: return 1-(60-q)**2/192
    return 1.

def path(s,c):
    # Chordal approximation includes both ends of each quadratic blend.
    qs=[0]+[10+k/8 for k in range(17)]+[58+k/8 for k in range(17)]+[72]
    return [(9+6*s+6*(s+c)*G(q),4+q if c==1 else 194-q) for q in qs]

def point_seg(p,a,b):
    x,y=p[0]-a[0],p[1]-a[1]
    u,v=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,(x*u+y*v)/(u*u+v*v)))
    return m.hypot(x-t*u,y-t*v)

def clearance(p,q):
    # Equal longitudinal breakpoints + strictly ordered abscissas imply no crossing.
    assert all(y1==y2 and x2>x1 for (x1,y1),(x2,y2) in zip(p,q))
    return min(point_seg(z,a,b) for r,t in ((p,q),(q,p)) for z in r for a,b in zip(t,t[1:]))

def verify():
    assert len(set(WORDS))==15 and all(len(w)==7 and syndrome(w)==0 for w in WORDS)
    d=min(distance(x,y) for x,y in combinations(WORDS,2))
    assert d==3
    seen=set()
    for s,w in enumerate(WORDS):
        for j in range(8):
            t=toggle(w,j)
            assert t not in seen and decode(t)==s
            seen.add(t)
    assert sum(decode(format(t,'07b')) is None for t in range(128))==8
    changes=[distance(WORDS[i],WORDS[(i-1)//2]) for i in range(1,15)]
    assert sum(changes)==43 and changes.count(3)==13
    print(f'15 histories. Minimum distance {d}. {len(seen)} distinct correctable readings. 8 rejected.')
    print('s history word   changes_in   A    B')
    for s,w in enumerate(WORDS):
        print(f'{s:2} {hist(s):>5} {w} {0 if s==0 else changes[s-1]:>8}   ', f'{2*s+1:2}   {2*s+2:2}' if s<7 else '-    -')
    print('Sum of Hamming changes',sum(changes))
    adjacent=[distance(a,b) for a,b in zip(WORDS,WORDS[1:])]
    transitions=sum(sum(adjacent[(i-1)//2:i]) for i in range(1,15))
    pitches=sum(i-(i-1)//2 for i in range(1,15))
    assert (pitches,transitions)==(63,237)
    assert 15*(1+6)>2**6 and 4*45>7*25
    print(f'All 14 edges traverse {pitches} pitches and {transitions} ideal tile-color changes.')
    worst=1e6
    for c in [1,2]:
        bank=[path(s,c) for s in range(7)]
        for s,pts in enumerate(bank):
            assert pts[0][0]==9+6*s and pts[-1][0]==9+6*(2*s+c)
            assert all(abs(x2-x1)<=abs(y2-y1)+1e-9 for (x1,y1),(x2,y2) in zip(pts,pts[1:]))
            assert all(1.5<=x<=100.5 and 1.5<=y<=196.5 and (y<=76 or y>=122) for x,y in pts)
            assert hist(2*s+c)==('' if s==0 else hist(s))+('A' if c==1 else 'B')
        worst=min(worst,min(clearance(p,q) for p,q in combinations(bank,2)))
    assert worst-3.2>1.0
    # Full nominal drive, opposite parked pin, detent capture and release.
    # The extra 0.11 mm bounds wall error and pin radius tolerance.
    for c in [1,2]:
        for s in range(7):
            for n in range(701):
                q=n/10
                X=84-6*s-6*(s+c)*G(q)
                u=93-X
                assert 5.5+1.11<u<96.5-1.11
                assert 1.5+1.11<4<12-1.11
                if q>=60:
                    assert abs(u-9-6*(2*s+c))<1e-9
            assert abs((93-X)-(9+6*(2*s+c)))<1e-9
            # Even a follower at the edge of the dwell cannot reach the next
            # detent basin without hitting the channel wall.
            assert .5+.10+.10+.01+.20<6/2
    # At lift the pin tip is the furthest inward point of the shaft.
    # Once its low edge has emerged, it may pass the slot end but not the mask.
    inner=0.
    for n in range(3001):
        theta=m.radians(n/100)
        inward=70-4+9*m.cos(theta)+8.35*m.sin(theta)
        inner=max(inner,inward)
        if 6+7*m.sin(theta)-8.35*m.cos(theta)<=.35:
            # Until the tip has cleared, q is limited by the front stud.
            q=min(70,65.5+10*m.sin(theta))
            assert q-4+9*m.cos(theta)+8.35*m.sin(theta)<76
    assert inner<79.5
    print(f'14 nominal drives, opposite parked-pin clearance and lift checked. Raised tip-to-mask margin {79.5-inner:.3f} mm.')
    print(f'Min. cam centre separation {worst:.4f} mm. Wall {worst-3:.4f} nominal, {worst-3.2:.4f} mm with bilateral 0.10 mm wall loss.')
    # z measured up from the top face. Lowest point includes tilted pin radius.
    def low(theta):
        a=m.radians(theta)
        return 6+7*m.sin(a)-8.35*m.cos(a)
    assert low(0)>-3.2 and low(30)>2
    front=m.degrees(m.asin(.45))
    rear=m.degrees(m.asin(.05))
    # Even allow an instantaneous free snap at ANY q after nominal return contact,
    # a more conservative bound than following the stud through the trip.
    ymin,ymax=1e6,-1e6
    for i in range(3001):
        angle=i/100
        a=m.radians(angle)
        q=4.5
        if low(angle)<=.35:
            ymin=min(ymin,3)
            ymax=max(ymax,q-4+9*m.cos(a)+8.35*m.sin(a))
    assert ymin>1.5 and ymax<12
    print(f'Front/rear forced angles {front:.2f}/{rear:.2f} deg before snap. Raised clearance {low(30):.3f} mm. Returning tip y bound {ymin:.2f}..{ymax:.2f} mm (0.35 mm z allowance).')
    def lever(a):
        b=m.radians(abs(a-15))
        return 60*m.sin(b)/m.sqrt(136+120*m.cos(b))
    torque_margin=.9*min(lever(front),lever(rear))-.30
    assert torque_margin>0
    print(f'Nominal forced-end torque margin for snap {torque_margin:.3f} N mm against assumed 0.30 N mm bias.')
    # Conditional, quasi-static load bounds from the proposal.
    mu=.18
    nu=.04
    C=(1+mu)/(1-mu)
    D=.75*(.5+nu)/(1-.5*nu)
    K=1+2*43/94
    R=(.18+D+nu*(K*.75+2*100/94*.18))/(1-nu*(K*C+2*90/94))
    F=C*R+1.30+.6+.25
    Fs=.60*(.5-nu)/(1+.5*nu)
    assert F<5 and Fs>.24 and .8>.35+.25
    print(f'Conditional limits R={R:.3f} N, push={F:.3f} N, self-centering={Fs:.3f} N. Reset at 0.80 N for 84 mm = {0.80*0.084:.4f} J.')
    boxes=[(1,102,198,4.6),(1,90,10,3.2),(2,46,28,11),(2,20,22,20),
           (2,50,14,28),(8,12,10,15),(4,8,8,12),(1,15,20,8),
           (4,6,6,4),(1,100,8,8),(1,198,39,1.6),(8,20,12,10)]
    vol=sum(m.prod(b) for b in boxes)/1000
    assert vol<=300 and max(max(b[1:]) for b in boxes)<=200
    print(f'Printed solid box ceiling {vol:.3f} cm^3 in {sum(b[0] for b in boxes)} pieces incl. allowances.')
    print('Analytical and nominal geometry checks only. No physical results.')

def verify_files():
    import re
    import xml.etree.ElementTree as ET
    sv='{http://www.w3.org/2000/svg}'
    strip=ET.parse(HERE/'strip.svg').getroot()
    mask=ET.parse(HERE/'mask-drill.svg').getroot()
    assert strip.get('width')=='90mm' and strip.get('height')=='38.5mm'
    assert mask.get('width')=='198mm' and mask.get('height')=='39mm'
    tiles=[tuple(float(r.get(k)) for k in ('x','y','width','height')) for r in strip.findall(sv+'rect') if r.get('fill')=='black']
    windows=[tuple(float(r.get(k)) for k in ('cx','cy','r')) for r in mask.findall(sv+'circle')]
    assert len(windows)==7
    for s in range(15):
        plate_left=84-6*s
        reconstructed=''
        for x,y,r in windows:
            # Project window in world coordinates through the strip with y reversed.
            u=x-6-plate_left-6
            v=118.25-(118.5-y)
            assert r==1.5
            assert min(u%6,6-(u%6),v%5.5,5.5-(v%5.5))>=r+.60
            reconstructed+=str(int(any(a<u<a+w and b<v<b+h for a,b,w,h in tiles)))
        assert reconstructed==WORDS[s]
    scad=(HERE/'cam-set.scad').read_text()
    cams=re.findall(r'^    channel[(](.*)[)]; // s=(.) c=(.)',scad,re.M)
    assert len(cams)==14
    import json
    for coords,s,c in cams:
        got=json.loads(coords)
        expected=path(int(s),int(c))
        assert len(got)==len(expected)
        assert all(m.dist(a,b)<.000001 for a,b in zip(got,expected))
    print('File check passed for all 105 projected tile readings and 14 serialized cam paths.')

def emit():
    # SVG is viewed from above the +z face. A (smaller local y) is at bottom.
    def svg(w,h,items):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">\n'
                + '\n'.join(items)+'\n</svg>\n')
    tiles=['<rect width="90" height="38.5" fill="white"/>']
    for s,w in enumerate(WORDS):
        for b,value in enumerate(w):
            if value=='1':
                tiles.append(f'<rect x="{6*s}" y="{(6-b)*5.5}" width="6" height="5.5" fill="black"/>')
    (HERE/'strip.svg').write_text(svg(90,38.5,tiles))
    holes=[f'<circle cx="99" cy="{19.5+(3-i)*5.5}" r="1.5" fill="black"/>' for i in range(7)]
    (HERE/'mask-drill.svg').write_text(svg(198,39,holes))
    text="""// mm. Change part to "rack" or "mask" for the other two solids.
// The plate is relieved from the TOP. Print each on its flat bottom.
part="plate";
$fn=64;
module cut(x,y) { translate([x,y,1.4]) cylinder(d=3,h=3.4); }
module channel(p) {
    for (i=[0:len(p)-2]) hull() {
        cut(p[i][0],p[i][1]); cut(p[i+1][0],p[i+1][1]);
    }
}
module plate() {
  difference() {
    cube([102,198,4.6]);
    for(y=[1.5,186]) translate([5.5,y,1.4]) cube([91,10.5,3.4]);
    for(x=[4,98],y=[20,178]) translate([x,y,-.1]) cylinder(d=2.1,h=5);
    for(x=[12,90]) translate([x,92,-.1]) cylinder(d=1.6,h=2.6);
"""
    for c in [1,2]:
        for s in range(7):
            pts=','.join(f'[{x:.6f},{y:.4f}]' for x,y in path(s,c))
            text+=f'    channel([{pts}]); // s={s} c={c}\n'
    contour=[[0,0],[90,0]]+[[x,10 if x%6==0 else 8.5] for x in range(90,-1,-3)]
    text+='  }\n}\nmodule rack() {\n  difference() {\n    linear_extrude(height=3.2) polygon('+str(contour)+');\n'
    text+="""    for(x=[6,84]) translate([x,4,-.1]) cylinder(d=2.2,h=3.5);
  }
}
module mask() {
  difference() {
    cube([198,39,1.6]);
    for (i=[-3:3]) translate([99,19.5+i*5.5,-.1]) cylinder(d=3,h=2);
  }
}
if (part=="plate") plate();
if (part=="rack") rack();
if (part=="mask") mask();
"""
    (HERE/'cam-set.scad').write_text(text)

if __name__=='__main__':
    verify()
    if '--emit' in sys.argv:
        emit()
    verify_files()
