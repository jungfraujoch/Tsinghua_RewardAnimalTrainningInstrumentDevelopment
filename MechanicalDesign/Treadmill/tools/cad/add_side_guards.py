"""Add integral trapezoidal side guards to the current two side-frame parts."""
import math
import os
import sys
from pathlib import Path

os.environ['TM_CAD_STAGE'] = '.side-guards-work'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import raise_crossbeams as work
from sw_documents import open_owned
from sw_part import sketch_arc, sketch_line
from sw_runtime import no_dimension_input_dialog

cad = work.cad
RUNNING_Y = 101
GUARD_TOP = RUNNING_Y + 100
SECTION = [(-248,90),(248,90),(248,107),(162,GUARD_TOP),
           (-162,GUARD_TOP),(-248,107)]
RADIUS = 8

def tangent(vertex, prev, nxt):
    def unit(p):
        a,b = p[0]-vertex[0],p[1]-vertex[1]
        scale=math.hypot(a,b)
        return a/scale,b/scale
    u,v=unit(prev),unit(nxt)
    half=math.acos(u[0]*v[0]+u[1]*v[1])/2
    length=RADIUS/math.tan(half)
    bisector=(u[0]+v[0],u[1]+v[1])
    scale=RADIUS/(math.sin(half)*math.hypot(*bisector))
    def point(vector,distance):
        return tuple(a+b*distance for a,b in zip(vertex,vector))
    return point(u,length),point(v,length),point(bisector,scale)

def draw_profile(model):
    corners=[(v,v,None) if i<2 else tangent(v,SECTION[i-1],SECTION[(i+1)%len(SECTION)])
             for i,v in enumerate(SECTION)]
    manager=model.SketchManager
    saved=manager.AddToDB
    manager.AddToDB=True
    try:
        for i,(start,end,center) in enumerate(corners):
            prior=corners[i-1][1]
            assert sketch_line(model,*map(cad.mm,(*prior,*start))) is not None
            if center:
                assert sketch_arc(model,*map(cad.mm,(*center,*start,*end)),direction=1) is not None
    finally:
        manager.AddToDB=saved

def build():
    for side,name in zip((-1,1),work.FRAMES):
        f=work.NEW/(name+'.SLDPRT')
        if f.exists():
            continue
        part=cad.Part.__new__(cad.Part)
        part.name,part.color,part.expected_bodies,part.n=name,'#87969e',1,0
        part.model,_=open_owned(cad.APP,cad.OWN,str(work.PARTS/f.name),1)
        state=part.op('Front Plane',draw_profile,'M01_Integral_Trapezoid_Guard_R8',
                      -86 if side<0 else 78,8)
        low,high=(-86,-78) if side<0 else (78,86)
        assert low<high and state['bodies']==1
        assert abs(state['bounds_m'][0][4]-cad.mm(GUARD_TOP))<1e-7
        part.done()

if __name__=='__main__':
    try:
        with no_dimension_input_dialog(cad.APP):
            if sys.argv[1]=='parts':
                build()
            elif sys.argv[1]=='install':
                work.install(expected_count=2,reopen_name='side-guards-reopen.json')
    finally:
        cad.OWN.close_all()
