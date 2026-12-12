"""Flat PETG FDM 0.4/0.2, all mm. Custom interfaces in design*.md and guided.md.
No vendor interfaces. Source of truth for build123d solids; re-open STEP for tests.
"""
import build123d as b
from pathlib import Path
import json, hashlib, struct
from collections import Counter

# INTERFACE: internal sliding and optical datums
sole_mm=2.4
floor_mm=2.8
half_mm=32
side_mm=0.4
tooth_mm=3
land_mm=0.8
ramp_mm=3.6
engage_mm=1.35
beam_mm=1.2
span_mm=56
lane_mm=4.4
pit_mm=(5,3.4,0.4)
window_mm=(2.4,2)
# DESIGN
tail_mm=65
nose_mm=62
wall_mm=4
outer_mm=60
inner_mm=42
body_mm=14
spring_y_mm=33.2
leaf_pitch_mm=3.0
deck_mm=8
web_mm=2.4
rack_top_mm=5.6
bridge_low_mm=3.6
bridge_half_mm=5
bridge_core_mm=27
pad_mm=10
pad_h_mm=10
pad_x_mm=-61
rail_cap_mm=3
end_mm=6
extension_width_mm=5
guide_end_mm=2
keeper_clear_mm=0.4
keeper_mm=2
keeper_spine_mm=2
pad_shoulder_mm=3
slot_side_mm=1
slot_end_mm=2

def interfaces(): return []

def box(x,y,z,X,Y,Z):
    return b.Pos(x,y,z)*b.Box(X-x,Y-y,Z-z,align=(b.Align.MIN,)*3)

def prism(points,height,z=0):
    return b.Pos(0,0,z)*b.extrude(b.Polygon(*points,align=None),amount=height,dir=(0,0,1))

def lanes(ir):
    n=len(ir['rows'][0]['bits'])
    return [(i-(n-1)/2)*lane_mm for i in range(n)]

def rack(ir):
    t=box(0,-half_mm,0,ir['stop']+end_mm,half_mm,sole_mm)
    for sign,k in [(1,'A'),(-1,'B')]:
        for x in ir['teeth'][k]:
            y=sign*half_mm; root=y-sign*tooth_mm
            t+=prism([(x,root),(x,y),(x+land_mm,y),(x+land_mm+ramp_mm,root)],rack_top_mm-sole_mm,sole_mm)
    w,d,h=pit_mm
    cuts=[box(r['at']-w/2,y-d/2,sole_mm-h,r['at']+w/2,y+d/2,sole_mm+1)
          for r in ir['rows'] for y,v in zip(lanes(ir),r['bits']) if v=='1']
    return t.cut(*cuts) if cuts else t

def key():
    lo=inner_mm; hi=lo+body_mm; a=spring_y_mm; t=half_mm-engage_mm
    # Two parallel leaves tied by the hook and a common forward anchor.
    # The cut between them goes completely through the bed-oriented part.
    q=a+leaf_pitch_mm+beam_mm
    pts=[(-tail_mm,lo),(span_mm,lo),(span_mm,q),(-beam_mm,q),
         (-beam_mm,t),(0,t),(0,a),(span_mm+wall_mm,a),(span_mm+wall_mm,lo),
         (nose_mm,lo),(nose_mm,hi),(-tail_mm,hi)]
    web=prism(pts,web_mm)
    gap=box(0,a+beam_mm,-1,span_mm,a+leaf_pitch_mm,web_mm+1)
    return web.cut(gap)+box(pad_x_mm,lo+pad_shoulder_mm,web_mm,pad_x_mm+pad_mm,hi-pad_shoulder_mm,web_mm+pad_h_mm)

def ledge():
    return floor_mm+web_mm+keeper_clear_mm

def rail(ir):
    L=-tail_mm; R=ir['stroke']+nose_mm
    a=inner_mm-side_mm; c=inner_mm+body_mm+side_mm
    z=ledge()
    return (box(L-wall_mm,half_mm+side_mm,0,R+wall_mm,outer_mm,floor_mm)
            +box(L-wall_mm,c,floor_mm,R+wall_mm,outer_mm,z)
            +box(L-wall_mm,outer_mm-keeper_spine_mm,z,R+wall_mm,outer_mm,deck_mm)
            +box(L-wall_mm,a-beam_mm,floor_mm,span_mm-guide_end_mm,a,z)
            +box(L-wall_mm,a,floor_mm,L,c,z)
            +box(R,a,floor_mm,R+wall_mm,c,z))

def keeper(ir):
    # A single flat slotted plate seats on the lowered shoulder of each rail.
    S=ir['stroke']
    frame=box(-tail_mm-wall_mm,inner_mm-side_mm-beam_mm,0,
              S+nose_mm+wall_mm,outer_mm-keeper_spine_mm-side_mm,keeper_mm)
    gap=pad_shoulder_mm-slot_side_mm
    return frame.cut(box(pad_x_mm-slot_end_mm,inner_mm+gap,-1,
                         pad_x_mm+pad_mm+S+slot_end_mm,inner_mm+body_mm-gap,keeper_mm+1))

def mask(ir):
    m=bridge_half_mm; c=bridge_core_mm; z=deck_mm-bridge_low_mm
    p=box(-m,-outer_mm,0,m,outer_mm,rail_cap_mm)+box(-m,-c,rail_cap_mm,m,c,rail_cap_mm+z)
    w,d=window_mm
    return p.cut(*(box(-w/2,y-d/2,-1,w/2,y+d/2,z+rail_cap_mm+1) for y in lanes(ir)))

def parts(ir):
    e=ir['stop']; h=e-ir['stroke']
    P={'rack':(rack(ir),(0,0,0)),'mask':(b.Rot(180,0,0)*mask(ir),(e,0,deck_mm+rail_cap_mm)),
       'zero':(box(-wall_mm,-half_mm,0,0,half_mm,floor_mm),(0,0,0))}
    for k,sign in [('A',1),('B',-1)]:
        for name,solid,z in [('rail',rail(ir),0),('key',key(),floor_mm),('keeper',keeper(ir),ledge())]:
            P[name+k]=(solid if sign==1 else solid.mirror(b.Plane.XZ),(h,0,z))
        for name,x,u in [('in',0,h-tail_mm-wall_mm),('out',e+nose_mm+wall_mm,2*e)]:
            if u-x>1:
                y=half_mm+side_mm
                s=box(x,y,0,u,y+extension_width_mm,floor_mm)
                P[name+k]=(s if sign==1 else s.mirror(b.Plane.XZ),(0,0,0))
    return P

def placed(P):
    return {k:b.Pos(*p)*s for k,(s,p) in P.items()}

def build():
    import compiler
    return b.Compound(children=list(placed(parts(compiler.compile_rule({'depth':2,'rule':'history'}))).values()))

def mesh_check(path):
    raw=path.read_bytes()
    n=struct.unpack_from('<I',raw,80)[0]
    assert len(raw)==84+50*n
    E=Counter()
    for i in range(n):
        p=[struct.unpack_from('<3f',raw,96+i*50+j*12) for j in range(3)]
        assert len(set(p))==3
        E.update(zip(p,p[1:]+p[:1]))
    assert all(n==E[b,a]==1 for (a,b),n in E.items()),path
    return n

def checks(Q,ir):
    for i,(k,s) in enumerate(Q.items()):
        for other in list(Q)[:i]:
            cross=s.intersect(Q[other])
            assert not cross or sum(x.volume for x in cross.solids())<1e-5,(k,other)
    # Go/no-go measurements from the exported assembly.
    for row in ir['rows']:
        for v,y in zip(row['bits'],lanes(ir)):
            assert Q['rack'].is_inside((row['at'],y,2.2))==(v=='0')
            assert Q['rack'].is_inside((row['at'],y,1.8))
            assert not Q['mask'].is_inside((ir['stop'],y,7))
    for k,sign in [('A',1),('B',-1)]:
        for x in ir['teeth'][k]:
            assert Q['rack'].is_inside((x+0.4,sign*31.5,4))
            assert not Q['rack'].is_inside((x-0.4,sign*31.5,4))
        h=ir['stop']-ir['stroke']
        assert Q['key'+k].is_inside((h-0.6,sign*31,4))
        for x in (h-60,ir['stop']-52):
            assert not Q['keeper'+k].is_inside((x,sign*49,6.3))
            for y in (43,55):
                assert Q['keeper'+k].is_inside((x,sign*y,6.3))
        for y in (33.8,36.8):
            assert Q['key'+k].is_inside((h+28,sign*y,4))
        assert not Q['key'+k].is_inside((h+28,sign*35.3,4))
        assert Q['rail'+k].is_inside((h+20,sign*41,4))
        for x in (h-65.3,ir['stop']+62.3):
            assert Q['rail'+k].is_inside((x,sign*49,4))

def fabricate(ir,dest):
    if not __debug__:
        raise RuntimeError("CAD verification requires assertions")
    P=parts(ir); Q=placed(P); records={}
    stale={p.stem for p in dest.glob("*.stl")} - P.keys()
    if stale:
        raise ValueError(f"Use a fresh output directory. Found extra parts {stale}")
    for k,s in Q.items():
        s.label=k
        assert s.is_valid and len(s.solids())==1,k
        # The assembly uses global coordinates. Put each individual STL flat with 1 mm XY margin to avoid numerical seams at zero.
        flat=mask(ir) if k=='mask' else P[k][0]
        low=flat.bounding_box().min
        path=dest/(k+'.stl')
        b.export_stl(b.Pos(1-low.X,1-low.Y,-low.Z)*flat,str(path))
        records[k]=dict(size=list(s.bounding_box().size),min=list(s.bounding_box().min),
                        mm3=round(s.volume,4),triangles=mesh_check(path))
        assert max(records[k]['size'])<200.001
    scene=b.Compound(children=list(Q.values()))
    path=dest/'assembly.step'
    # Reference timestamp for deterministic CAD files, not a measurement date.
    b.export_step(scene,str(path),timestamp="2026-12-11T00:00:00")
    opened=b.import_step(str(path))
    assert opened.is_valid and len(opened.solids())==len(Q)
    actual={s.label:s for s in opened.children}
    assert actual.keys()==Q.keys(),actual.keys()
    checks(actual,ir)
    volume=sum(r['mm3'] for r in records.values())/1000
    assert volume<=300
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in [Path(__file__),Path(__file__).with_name('compiler.py'),*sorted(dest.glob('*.stl')),path,dest/'tape.json']}
    manifest=dict(build123d=b.__version__,sha256=hashes,interfaces=interfaces(),parts=records,
                  volume_cm3=volume,bbox_mm=list(scene.bounding_box().size),valid=True)
    (dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(dest,len(Q),volume)
