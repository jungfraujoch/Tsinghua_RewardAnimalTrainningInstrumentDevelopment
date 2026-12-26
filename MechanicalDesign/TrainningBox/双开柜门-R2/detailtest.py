from upgrade import *
def shot(d,name,a,b):
 ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
 r=(-ca,-sa*sb,sa*cb,0,cb,sb,-sa,ca*sb,-ca*cb)
 v=d.ActiveView
 v.Orientation3=math_transform(app,r)
 g(d,'ViewZoomtofit2')
 g(d,'GraphicsRedraw2')
 assert d.SaveBMP(str(root/(name+'.bmp')),1400,1000)
def test():
 preload()
 rail(100)
 name='R2_下槽局部验证'
 d=make(name)
 for m in [False,True]:
  add(d,'2525x100',(-50,-12.5 if m else 18.7,-12.5),X)
  def a(tag,y,z,rot,x0=0):return add(d,'R2_'+tag,(x0,y,z),rot)
  a('门侧托板' if m else '下槽接收板',0 if m else 6.2,0,Y if m else N)
  for k in [-15,15]:
   a('M4x8',-6 if m else 12.2,-12.5,Y if m else N,k)
   a('20M4滑块',-5 if m else 11.2,-12.5,Y if m else N,k)
 a('VCN232法兰座',0,-48,N)
 a('导套',-4.5,-48,N)
 pin=a('自锁销及旋钮',2.5,-48,N)
 for k in [-15,15]:a('M4x6',1.5,-48,N,k)
 assert g(d,'EditRebuild3')
 shot(d,'退销局部',.58,.29)
 assert save_document(d,str(file(name,True)))
 for j in range(13):
  y=2.5+.5*j
  setfix(d,pin,False)
  place_component(app,pin,mm((0,y,-48)),N)
  setfix(d,pin,True)
  assert g(d,'EditRebuild3')
  match(component_transform(pin),(0,y,-48),N)
  z=detect(d,'局部行程'+str(j))
  if j in (0,12):shot(d,'伸销侧面' if j else '退销侧面',1.42,.06)
 shot(d,'伸销局部',.58,.29)
 assert save_document(d)
 review(d,name)
 shot(d,'伸销局部',.58,.29)
 assert save_document(d)
app.CommandInProgress=True
try:test()
finally:app.CommandInProgress=False
