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
 fixture=file('R3_2525x100')
 source=root.parent/'双开柜门-R2'/'TB_2525x100.SLDPRT'
 if not fixture.exists():shutil.copyfile(source,fixture)
 assert sha(source)==sha(fixture)
 preload()
 name='R3_下槽局部验证'
 d=make(name)
 pins=[]
 for m in [False,True]:
  add(d,'R3_2525x100',(-50,-12.5 if m else 18.7,-12.5),X)
  def a(tag,y,z,rot,x0=0):
   prefix='R3_' if tag in ['阶梯托板','M4x8.9'] else 'R2_'
   c=add(d,prefix+tag,(x0,y,z),rot)
   if '自锁' in tag:pins.append(c)
   return c
  hardware(a,m)
 pin=pins[0]
 assert g(d,'EditRebuild3')
 shot(d,'退销局部',.58,.29)
 assert save_document(d,str(file(name,True)))
 for j in range(13):
  y=1.2+.5*j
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
