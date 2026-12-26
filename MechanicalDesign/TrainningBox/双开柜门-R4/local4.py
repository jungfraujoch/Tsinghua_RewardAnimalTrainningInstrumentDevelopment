from upgrade import *
def shot(d,n):
 a=.56;b=.21
 ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
 r=(ca,-sa*sb,sa*cb,0,cb,sb,-sa,-ca*sb,ca*cb)
 d.ActiveView.Orientation3=math_transform(app,r)
 g(d,'ViewZoomtofit2')
 g(d,'GraphicsRedraw2')
 assert d.SaveBMP(str(root/(n+'.bmp')),1250,1200)
def test():
 path=file('R4_2525x100')
 if not path.exists():shutil.copyfile(root.parent/'双开柜门-R3'/'TB_R3_2525x100.SLDPRT',path)
 preload()
 n='R4_下插销局部'
 d=make(n)
 add(d,'R4_2525x100',(0,0,-12.5),Y)
 add(d,'R4_2525x100',(-50,-18.7,-12.5),X)
 add(d,'R4_导轨',(0,2,0))
 add(d,'R4_扣座',(0,-28.7,0))
 for y in (13,69,-18.7):
  add(d,'R2_M4x8',(0,y,-5))
  add(d,'T母M4',(0,y,-4.9),I if y>0 else rot(1))
 t=add(d,'R4_滑舌',(0,2,0))
 k=add(d,'R4_手拧钮',(0,70,7.6))
 assert g(d,'EditRebuild3')
 shot(d,'退回')
 assert save_document(d,str(file(n,True)))
 for i in range(-18,19):
  for c,y,z in [(t,2,0),(k,70,7.6)]:
   p=(0,y-i,z)
   setfix(d,c,False)
   match(place_component(app,c,mm(p),I),p,I)
   setfix(d,c,True)
  assert g(d,'EditRebuild3')
  match(component_transform(t),(0,2-i,0),I)
  match(component_transform(k),(0,70-i,7.6),I)
  detect(d,'局部'+str(i))
  if i==-18:shot(d,'退到底')
 shot(d,'锁入')
 assert save_document(d)
 review(d,n)
 shot(d,'锁入')
 assert save_document(d)
app.CommandInProgress=True
try:test()
finally:app.CommandInProgress=False


