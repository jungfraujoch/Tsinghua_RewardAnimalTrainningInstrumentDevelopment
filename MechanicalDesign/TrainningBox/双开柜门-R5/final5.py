from assemble import *
from sw_assembly import _select_entity,_add_mate5
from collections import Counter
import rig
def bias(d):
 f=g(d,'FirstFeature')
 while f and g(f,'GetTypeName2')!='MateGroup':f=g(f,'GetNextFeature')
 s=g(f,'GetFirstSubFeature'); jobs=[]
 while s:
  if 'Width' in g(s,'GetTypeName2'):
   m=g(s,'GetSpecificFeature2')
   e=[m.MateEntity(i) for i in range(4)]
   if '侧板_玻璃' in e[2].ReferenceComponent.Name2:
    j=sorted(e,key=lambda a:abs(a.EntityParams[0]))
    print(s.Name,[a.EntityParams[0] for a in j])
    jobs.append((s,j[2].Reference,j[3].Reference))
  s=g(s,'GetNextSubFeature')
 assert len(jobs)==2
 for s,a,b in jobs:
  assert s.Select2(False,0)
  assert g(d,'EditSuppress2')
  d.ClearSelection2(True)
  for i,face in enumerate([a,b]):
   data=g(d.SelectionManager,'CreateSelectData');data.Mark=1
   assert _select_entity(face,bool(i),data)
  _add_mate5(d,5,alignment=0,distance=.0093,distance_upper=.0093,distance_lower=.0093)
  d.ClearSelection2(True)
  assert g(d,'EditRebuild3')
 d.ForceRebuild3(False)
 for c in d.GetComponents(True):
  if '侧板_玻璃' in c.Name2:
   b=values(c.GetBox(False,False));print(c.Name2,b)
   assert abs(abs((b[0]+b[3])/2)-450.2)<.001
def counts(rec):return Counter((tuple(sorted(i['name'] for i in j['components'])),round(j['volume_m3']*1e9,3)) for j in rec['interferences'])
def main(n,whole):
 p=file(n,True)
 cp(file('R5_整机试装' if whole else 'R5_双开柜门总成',True),p,[])
 d,w=open_owned(app,own,p,2)
 assert Path(g(d,'GetPathName'))==p
 assert g(d,'EditRebuild3')
 if whole:bias(d)
 scan(d,n)
 view(d,n+'闭合',True)
 assert save_document(d)
 doors=[next(c for c in d.GetComponents(True) if s in c.Name2) for s in ('左门扇','右门扇')]
 results=[]
 for l,r in [(0,0),(0,1.693),(0,4),(0,90),(.25,90),(1.693,90),(4,90),(90,90),(1.693,1.693),(4,4),(45,45),(90,0)]:
  move(d,doors,l,r)
  if l==r==45:view(d,n+'开启',True)
  if l==r==0:
   view(d,n+'正视')
   if not whole:
    d.ActiveView.Orientation3=math_transform(app,W)
    g(d,'ViewZoomtofit2');g(d,'GraphicsRedraw2')
    assert d.SaveBMP(str(root/(n+'背面.bmp')),1600,1000)
  rec=get_interference_detection(d,detailed=True)
  if l==r==0:dump(n+'静态',rec);base=counts(rec)
  extra=list((counts(rec)-base).items())
  print(n,l,r,rec['count'],extra[:2])
  results.append(dict(L=l,R=r,total=rec['count'],extra=extra,poses=[component_transform(c) for c in doors]))
  dump(n+'运动',results)
 move(d,doors,0,0)
 if whole:
  rig.file=lambda name,asm=False:old/('TB_'+name+'.SLDPRT')
  for t in [18,-18]:
   temp=[add(d,'R4_滑舌',(16,-337.5,-46.2+t),Y),add(d,'R4_手拧钮',(16,-329.9,-114.2+t),Y)]
   assert g(d,'EditRebuild3')
   print('bolt',list((counts(detect(d,n+'行程'+str(t)))-base).items())[:5])
   d.ClearSelection2(True)
   for c in temp:assert c.Select4(True,g(d.SelectionManager,'CreateSelectData'),False)
   assert d.SelectionManager.GetSelectedObjectCount2(-1)==2
   assert d.Extension.DeleteSelection2(1) and g(d,'EditRebuild3')
 assert counts(detect(d,n+'复位'))==base
 dump(n+'树',snapshot(d))
 review(d,n)
 view(d,n+'闭合',True)
 assert save_document(d)
 print('saved',p)
if __name__=='__main__':
 app.CommandInProgress=True
 try:
  main('R5_整机副本',True)
  main('R5_双开柜门',False)
 finally:app.CommandInProgress=False
