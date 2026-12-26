from manage import *
from sw_part import _ensure_sketch_selected
class Current(DocumentOwnership):
 def validate(self):return [v for v in self.inventory() if self._owns(v)]
def makepart(n,features,sinks=None,col='silver'):
 p=file('R2_'+n)
 if p.exists():return
 print(n)
 o=Current(app)
 d=new_owned(app,o,Path('C:/ProgramData/SOLIDWORKS/SOLIDWORKS 2024/templates/gb_part.prtdot'))
 for f in features:boss(d,*f)
 if sinks:
  with sketch(d) as k:
   for x,y in sinks:assert d.SketchManager.CreateCircleByRadius(x/1000,y/1000,0,.00215)
  _ensure_sketch_selected(d,k)
  assert d.FeatureManager.FeatureCut4(True,False,True,0,0,.002,0,True,False,True,False,math.pi/4,0.,False,False,False,False,False,True,True,True,True,False,3 if n.startswith('VCN') else 0,.0025 if n.startswith('VCN') else 0.,False,False)
 if n.startswith('M4x'):
  h=float(n[3:])
  with sketch(d) as k:assert d.SketchManager.CreateCircleByRadius(0,0,0,.002)
  _ensure_sketch_selected(d,k)
  assert d.FeatureManager.FeatureExtrusion3(True,False,False,0,0,.002,0,True,False,True,False,math.pi/4,0.,False,False,False,False,True,True,True,3,(h-2)/1000,False)
 d.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,material_values(col))
 st=snapshot(d);assert st['bodies']==1
 print(st['bounds_m'])
 dump(n,st)
 g(d,'ViewZoomtofit2')
 assert save_document(d,str(p))
 assert Path(g(d,'GetPathName'))==p and not g(d,'GetSaveFlag')
 o.close(d)
def run():
 resources()
 for moving in [False,True]:
  holes=[(x,12.5 if moving else -12.5) for x in (-15,15)]
  extra=[(0,48,5.3),(-15,48,2.01),(15,48,2.01)] if moving else [(0,-48,4)]
  makepart('门侧托板' if moving else '下槽接收板',[([rect(-23,0 if moving else -60,23,60 if moving else 0)]+[(x,y,2.15) for x,y in holes]+extra,0,2)],holes)
 for h in (6,8):makepart('M4x'+str(h),[([(0,0,2)],0,h-2)],col='#93A0A6')
 makepart('20M4滑块',[([rect(-5,-5,5,5),(0,0,2.01)],0,3.3),([rect(-5,-3,5,3),(0,0,2.01)],3.3,1.2)])
 makepart('VCN232法兰座',[([rect(-20,-9,20,9),(0,0,3.03),(-15,0,2.15),(15,0,2.15)],0,4.5),([(0,0,5),(0,0,3.03)],-2.5,2.5)], [(-15,0),(15,0)])
 makepart('导套',[([(0,0,7),(0,0,3.03)],0,18)],col='#43484D')
 makepart('自锁销及旋钮',[([(0,0,2.99)],0,31),([(0,0,12.5)],31,6)],col='#35373D')
 resources()
app.CommandInProgress=True
try:run()
finally:app.CommandInProgress=False
