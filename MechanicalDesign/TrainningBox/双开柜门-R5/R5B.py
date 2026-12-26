from glass import *
from fitB import *
D={'固定五金':old/'TB_R4B_固定五金.SLDASM','左门扇':old/'TB_R4B_左门扇.SLDASM','右门扇':r1/'TB_右门扇.SLDASM'}
def cp(p,q,subs):
 assert not q.exists() and not app.GetOpenDocumentByName(str(q))
 shutil.copyfile(p,q)
 for a,b in subs:
  assert b.exists()
  assert app.ReplaceReferencedDocument(str(q),str(a),str(b)),(q,a,b)
def shift(d,c,pos,r):
 setfix(d,c,False)
 match(place_component(app,c,mm(pos),r),pos,r)
 setfix(d,c,True)
def rebuild5(k):
 n='R5B_'+k
 if Path(n+'引用.json').exists():return
 p=D[k];q=file(n,True)
 l=k=='左门扇';fixed=k=='固定五金'
 cp(p,q,[] if fixed else [(panes[0],gp(panes[0]))])
 d,w=open_owned(app,own,q,2)
 assert Path(g(d,'GetPathName'))==q
 remove=[];moves=[];checks=[]
 for c in d.GetComponents(True):
  tag=c.Name2
  t=component_transform(c);x,y,z=values(t[9:12]);r=t[:9]
  if '玻璃6' in g(c,'GetPathName'):
   checks.append(c.Name2);continue
  if (l or fixed) and ('R4_' in tag or 'R2_M4x8' in tag or ('T母M4' in tag and (fixed or y<80 or y>480))):
   if y>280:remove.append(c);continue
   continue
  elif not fixed and ('银拉手' in tag or '拉手M5' in tag or ('T母M5' in tag and z>-10)):
   pos=(x,y+(-24.5 if l else 102.5),z)
  else:continue
  shift(d,c,pos,r);moves.append([tag,pos,r])
 print(n,'remove',len(remove),'move',len(moves),checks)
 assert len(remove)==(3 if fixed else 7 if l else 0)
 assert len(moves)==(0 if fixed else 5)
 if remove:
  d.ClearSelection2(True)
  for c in remove:assert c.Select4(True,g(g(d,'SelectionManager'),'CreateSelectData'),False)
  assert g(d,'SelectionManager').GetSelectedObjectCount2(-1)==len(remove)
  assert d.Extension.DeleteSelection2(1)
 assert g(d,'EditRebuild3')
 assert len(checks)==int(not fixed)
 dump(n+'变更',moves)
 view(d,n,True)
 assert save_document(d)
 z=detect(d,n+'自检')
 assert not z['count']
 dump(n+'引用',[g(c,'GetPathName') for c in d.GetComponents(True)])
 assert save_document(d)

from assemble import scan
from sw_assembly import _select_entity,_add_mate5
from collections import Counter
import rig
def counts(rec):return Counter((tuple(sorted(i['name'] for i in j['components'])),round(j['volume_m3']*1e9,3)) for j in rec['interferences'])
def main(n,whole):
 p=file(n,True)
 cp(file('R5_整机副本' if whole else 'R5_双开柜门总成',True),p,[(file('R5_'+k,True),file('R5B_'+k,True)) for k in ['固定五金','左门扇']])
 d,w=open_owned(app,own,p,2)
 assert Path(g(d,'GetPathName'))==p
 assert g(d,'EditRebuild3')
 resources()
 scan(d,n)
 dump(n+'引用',[g(c,'GetPathName') for c in d.GetComponents(False) if not g(c,'IsSuppressed')])
 for c in d.GetComponents(False):
  if '背角板65-2' in c.Name2 or '侧板_玻璃' in c.Name2:print(c.Name2,values(c.GetBox(False,False)))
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
  A=(-1,0,0,0,0,-1,0,-1,0)
  finger=rig.file('R4_手指空间')
  if not app.GetOpenDocumentByName(str(finger)):
   app.DocumentVisible(False,1)
   try:open_owned(app,own,finger,1)
   finally:app.DocumentVisible(True,1)
  for t in [18,-18,9,-9]:
   temp=[add(d,'R4_滑舌',(16,-362.5,-46.2+t),A),add(d,'R4_手拧钮',(16,-370.1,-114.2+t),A)] if abs(t)==18 else [add(d,'R4_手指空间',(16,-370.5,-114.2+t),A)]
   assert g(d,'EditRebuild3')
   print('bolt',list((counts(detect(d,n+('行程' if abs(t)==18 else '手指')+str(t)))-base).items())[:5])
   d.ClearSelection2(True)
   for c in temp:assert c.Select4(True,g(d.SelectionManager,'CreateSelectData'),False)
   assert d.SelectionManager.GetSelectedObjectCount2(-1)==len(temp)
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
  resources()
  for k in ['左门扇','固定五金']:rebuild5(k)
  main('R5B_双开柜门',False)
  main('R5B_整机副本',True)
 finally:app.CommandInProgress=False
