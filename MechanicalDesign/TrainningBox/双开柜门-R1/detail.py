from model import *
from sw_part import _ensure_sketch_selected
def finish(d,n):
 st=snapshot(d)
 print(n,st['mass']['volume_m3']*1e9,st['bounds_m'])
 dump(n,st)
 assert st['bodies']==1
 g(d,'ViewZoomtofit2')
 assert save_document(d,str(file(n)))
def plates():
 for tag,seg in [('定',[(0,9.4),(18.8,28.2),(37.6,47)]),('动',[(9.4,18.8),(28.2,37.6)])]:
  n='4847A'+tag+'片90度'
  if file(n).exists():continue
  d=new()
  holes=[(15.5,y,3.25) for y in (8.5,38.5)]
  boss(d,[rect(6,0,23.75,47)]+holes,0,3.8)
  boss(d,[rect(0,a,6,b) for a,b in seg],1.8,2)
  with sketch(d) as k:
   for x,y,r in holes:assert d.SketchManager.CreateCircleByRadius(x/1000,y/1000,0,.0026)
  _ensure_sketch_selected(d,k)
  f=d.FeatureManager.FeatureCut4(True,False,True,0,0,.0038,0,True,False,True,False,math.pi/4,0.,False,False,False,False,False,True,True,True,True,False,0,0.,False,False)
  assert f
  old=json.loads(Path('4847A'+tag+'片.json').read_text('utf8'))['mass']['volume_m3']
  delta=(old-snapshot(d)['mass']['volume_m3'])*1e9
  print('sink',delta)
  assert abs(delta-2*math.pi*3.15*((6.4**2+6.4*3.25+3.25**2)/3-3.25**2))<.1
  d.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,material_values('#D9DEE3'))
  finish(d,n)
 n='M6x10沉头'
 if not file(n).exists():
  d=new()
  boss(d,[(0,0,3)],0,7)
  with sketch(d) as k:assert d.SketchManager.CreateCircleByRadius(0,0,0,.003)
  _ensure_sketch_selected(d,k)
  assert d.FeatureManager.FeatureExtrusion3(True,False,False,0,0,.003,0,True,False,True,False,math.pi/4,0.,False,False,False,False,True,True,True,3,.007,False)
  assert abs(snapshot(d)['mass']['volume_m3']*1e9-126*math.pi)<.05
  finish(d,n)
if __name__=='__main__':
 app.CommandInProgress=True
 try:plates()
 finally:app.CommandInProgress=False
