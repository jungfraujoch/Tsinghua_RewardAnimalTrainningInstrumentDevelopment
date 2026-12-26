from manage import *
from sw_part import _ensure_sketch_selected
def channel(n,l,ys):
 if file(n).exists():return
 d=new()
 boss(d,[rect(-9,0,9,l)]+[(0,y,2.15) for y in ys],0,3)
 boss(d,[rect(-9,0,-6,l),rect(6,0,9,l)],3,4.5)
 boss(d,[rect(-6,0,-4.8,l),rect(4.8,0,6,l)],6.2,1.3)
 with sketch(d) as k:
  for y in ys:assert d.SketchManager.CreateCircleByRadius(0,y/1000,0,.00215)
 _ensure_sketch_selected(d,k)
 assert d.FeatureManager.FeatureCut4(True,False,True,0,0,.002,0,True,False,True,False,math.pi/4,0.,False,False,False,False,False,True,True,True,True,False,3,.001,False,False)
 st=snapshot(d);assert st['bodies']==1
 dump(n,st)
 assert save_document(d,str(file(n)))
app.CommandInProgress=True
try:
 channel('R4_导轨',78,[11,67])
 channel('R4_扣座',20,[10])
 part('R4_滑舌',[([rect(-5.5,0,5.5,78)],3.2,2.8),([rect(-4.5,0,4.5,78)],6,1.6)])
 part('R4_手拧钮',[([(0,0,2)],0,4),([(0,0,7)],4,6)],'#666A6E')
 part('R4_手指空间',[([rect(-22,-31,22,31)],0,55)],'#21AD90',.65)
 resources()
finally:app.CommandInProgress=False

