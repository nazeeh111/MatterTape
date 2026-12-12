"""Orthographic assembly reference for the one frozen design."""
import math
from pathlib import Path
from verify import WORDS, path

out=['<svg xmlns="http://www.w3.org/2000/svg" width="1580" height="1270" viewBox="0 0 1580 1270">']
def add(s):
    out.append(s)
def rect(x,y,w,h,fill,stroke='none',sw=1):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def text(x,y,t,size=17,weight=400,fill='#1c3344',anchor='start'):
    add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" font-family="Arial, sans-serif" text-anchor="{anchor}">{t}</text>')
def line(x,y,X,Y,col='#597687',w=1,dash=''):
    add(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>')
def circle(x,y,r,fill,stroke='none',w=1):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')
def poly(pts,c,w=1,fill='none'):
    points=' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)
    add(f'<polyline points="{points}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
def dimension(x,X,y,label):
    line(x,y,X,y)
    for a in (x,X):
        line(a,y-6,a,y+6)
    text((x+X)/2,y-6,label,15,500,anchor='middle')
ink='#1c3344'; muted='#526e7a'; gold='#bf671f'; teal='#08766e'; paper='#f7f6f0'
rect(0,0,1580,1270,paper)
text(52,55,'Opposed cam banks',33,700)
text(52,85,'MatterTape   /   Fabrication reference   /   All dimensions in mm',18,500,muted)
line(52,108,1528,108)
text(52,145,'01    Moving plate, viewed from above',21,700)
u0=61
v0=215
k=4.5
def xy(x,y):
    return (u0+x*k,v0+(198-y)*k)
rect(u0,v0,102*k,198*k,'#b4c7cc',ink,2)
dimension(u0,u0+102*k,v0-16,'102')
for c in [1,2]:
    for s in range(7):
        pts=[xy(x,y) for x,y in path(s,c)]
        poly(pts,'#fff',3*k)
        poly(pts,teal if c==1 else gold,1.6)
    for v in ([1.5] if c==1 else [186]):
        rect(*xy(5.5,v+10.5),91*k,10.5*k,'white')
    for s in range(7):
        xx,yy=xy(9+6*s,4 if c==1 else 194)
        text(xx,yy+5,str(s),14,700,teal if c==1 else gold,'middle')
    for s in range(7):
        xx,yy=xy(9+6*(2*s+c),71 if c==1 else 127)
        text(xx+11,yy+4,str(2*s+c),12,600,ink)
for u in [4,98]:
    for y in [20,178]:
        circle(*xy(u,y),1.05*k,paper,ink,1)
rect(*xy(6,118.25),90*k,38.5*k,'white',muted)
for s,word in enumerate(WORDS):
    for i,b in enumerate(word):
        if b=='1':rect(*xy(6+6*s,85.25+i*5.5),6*k,5.5*k,ink)
    xx,yy=xy(9+s*6,118.25)
    text(xx,yy-4,str(s),11,500,ink,'middle')
for y in [82.5+5.5*i for i in range(7)]:
    circle(*xy(9,y),1.5*k,'none',gold,1.8)
text(538,245,'B',21,700,gold)
text(538,1098,'A',21,700,teal)
line(555,v0+55,555,v0+198*k-55)
text(548,661,'198',15,500,muted,'end')
text(60,1142,'White cuts are 3 wide, 3.2 deep. Plate thickness 4.6.',17)
text(60,1171,'Orange circles show the seven fixed holes at reset.',17)
text(60,1200,'The plate translates left by 6 per index.',17)
text(60,1229,'Groove labels give the entering and leaving indices.',17)
line(593,130,593,1235,'#c3d1d3')
text(632,145,'02    Rocker sequence, local inward travel to the right',21,700)
text(632,174,'Elevation along the pivot axis. Mirror this assembly at B. Guide rods and guard omitted.',16,400,muted)

def section(y0,q,deg,label,detail):
    text(632,y0,label,20,700,ink)
    text(632,y0+26,detail,16,400,muted)
    k=8.5
    x0=785
    z0=y0+220
    def pt(v,z): return (x0+v*k,z0-z*k)
    def box(v,z,w,h,fill,stroke='none',sw=1):
        rect(*pt(v,z+h),w*k,h*k,fill,stroke,sw)
    box(0,-4.6,79,4.6,'#bacbd1',ink,1.2)
    box(1.5,-3.2,76,3.2,'#e6edeb')
    line(*pt(-15,0),*pt(82,0),muted,1,'5 4')
    text(*pt(-16,-.7),'z = 0',14,400,muted)
    for v in [-5.5,62.5]:
        box(v-3 if v<0 else v,13.5,3,6.5,'#90a4ae',ink)
        text(*pt(v,21.1),str(v).replace('-','−'),14,500,muted,'middle')
    a=math.radians(deg)
    def R(v,z):
        return pt(q-4+v*math.cos(a)-z*math.sin(a),6+v*math.sin(a)+z*math.cos(a))
    poly([R(7,-8.35),R(9,-8.35),R(9,0),R(7,0),R(7,-8.35)],ink,1,ink)
    poly([R(8,0),R(0,0),R(0,9)],teal,3.0*k)
    poly([R(0,0),R(0,10)],teal,1.5*k)
    circle(*R(0,10),k,gold,ink,1)
    circle(*R(0,0),k*1.5,paper,ink,2)
    zeta=math.radians(deg-15)
    P=pt(q-4-6*math.cos(zeta),6-6*math.sin(zeta))
    Q=pt(q-4+10,6)
    line(*P,*Q,gold,2.2,'5 3')
    for pos in (P,Q):circle(*pos,3.6,gold)
    dimension(*[pt(v,0)[0] for v in (-4,66)],z0+60,'70    pivot travel')
    text(*pt(29,11.8),f'q = {q:g}     θ = {deg}°',18,600,ink,'middle')
    text(*pt(29,7.3),'Pivot at (q − 4, 6)',16,400,muted,'middle')
section(223,0,0,'Home  /  Ready to drive','Pin ends 2.35 below the plate surface. Both parked pins clear lateral motion in their recesses.')
section(539,70,30,'Full press  /  Lifted','The front trip acts after q = 65.5. The pin now clears the plate by at least 2.27.')
section(855,4.5,30,'Return  /  Rear trip makes contact','The spring crosses center near q = 2.09. The rocker drops into the recess before q = 0.')
line(632,1165,1528,1165)
circle(642,1192,7,gold)
text(660,1198,'Trip stud Ø2',16)
line(800,1192,845,1192,gold,2.5,'5 3')
text(856,1198,'Outboard spring',16)
rect(1030,1185,15,15,teal)
text(1057,1198,'Rocker',16)
rect(1160,1185,15,15,ink)
text(1186,1198,'Follower Ø2',16)
text(632,1230,'Plate section follows a channel for clarity. Use the model and dimensions for cutting.',16,400,muted)
add('</svg>')
Path(__file__).with_name('assembly.svg').write_text('\n'.join(out))
