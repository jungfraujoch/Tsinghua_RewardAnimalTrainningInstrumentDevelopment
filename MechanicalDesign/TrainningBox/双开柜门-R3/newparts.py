from manage import *
from sw_part import _ensure_sketch_selected
class Current(DocumentOwnership):
 def validate(self):return [v for v in self.inventory() if self._owns(v)]
def makepart(n,features,sinks=None,col='silver'):
 p=file('R3_'+n)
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
app.CommandInProgress=True
try:
 resources()
 makepart('阶梯托板',[([rect(-23,0,23,30),(-15,12.5,2.15),(15,12.5,2.15)],0,2),([rect(-23,30,23,60),(0,48,5.3),(-15,48,2.01),(15,48,2.01)],-1.3,4.5)],[(-15,12.5),(15,12.5)])
 makepart('M4x8.9',[([(0,0,2)],0,6.9)],col='#93A0A6')
 resources()
finally:app.CommandInProgress=False
