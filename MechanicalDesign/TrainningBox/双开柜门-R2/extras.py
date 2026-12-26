from sw_part import _ensure_sketch_selected
from detail import *
def extra():
 for n,r,h,R,H in [('M6x30',3,30,5,6),('M5x8',2.5,8,4.6,2.7),('M5x10',2.5,10,4.6,2.7),('拉手M5x14',2.5,14,4.6,2.7)]:
  part(n,[([(0,0,r)],0,h),([(0,0,R)],h,H)],'#7F8B96')
 for m,r in [(5,2.52),(4,2.02)]:
  part('T母M'+str(m),[([rect(-5,-3,5,3),(0,0,r)],0,3.2)],'#758087')
 part('M4x8',[([(0,0,2)],0,8)],'#768490')
def rails():
 for L in (563,378):
  name='精切'+str(L)
  if file(name).exists():continue
  d=new()
  v=[]
  for i in range(4):
   for x,y in [(-12.5,-12.5),(-3.2,-12.5),(-3.2,-10.8),(-5.15,-10.8),(-5.15,-6.2),(-3.05,-4.1),(3.05,-4.1),(5.15,-6.2),(5.15,-10.8),(3.2,-10.8),(3.2,-12.5)]:
    for j in range(i):x,y=-y,x
    v.append((x,y))
  boss(d,[v,(0,0,2.6)],0,L)
  if L==563:
   for r,offset in [(.0033,0),(.0051,.0035)]:
    with sketch(d,'Right Plane') as k:
     for u in [-.0125,-.5505]:assert d.SketchManager.CreateCircleByRadius(u,0,0,r)
    _ensure_sketch_selected(d,k)
    assert d.FeatureManager.FeatureCut4(bool(offset),False,False,0,0,.018,.018,False,False,False,False,0.,0.,False,False,False,False,False,True,True,True,True,False,3 if offset else 0,offset,True,False)
  else:
   for off in [0.,.362]:
    with sketch(d) as k:assert d.SketchManager.CreateCircleByRadius(0,0,0,.00301)
    _ensure_sketch_selected(d,k)
    assert d.FeatureManager.FeatureCut4(True,False,True,0,0,.016,0.,False,False,False,False,0.,0.,False,False,False,False,False,True,True,True,True,False,3 if off else 0,off,False,False)
  d.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,material_values('silver'))
  for face in model_faces(d):
   sf=g(face,'GetSurface')
   if g(sf,'IsCylinder'):print('cyl',g(sf,'CylinderParams'),g(face,'GetBox'))
  finish(d,name)
app.CommandInProgress=True
try:
 extra()
 rails()
finally:app.CommandInProgress=False
