from adjust import *
from sw_runtime import math_transform
import pair
import trial
# Cabinet front faces -Y, up is -Z. Correct operator left to machine +X.
oldpose=pose
def orient(p,r):
 return (-p[0],p[1],-651.4-p[2]),tuple(u if i%3==1 else -u for i,u in enumerate(r))
def installed(left,a):return orient(*oldpose(left,a))
def flip(n):
 p=file(n+'扇',True)
 if p.exists():return
 if n=='左门':
  part('插杆收回7_5',[([(0,0,4)],0,7.5)],'#7F8A93')
 shutil.copyfile(file(n+'C',True),p)
 if n=='左门':
  assert app.ReplaceReferencedDocument(str(p),str(file('插杆退回')),str(file('插杆收回7_5')))
 d,w=open_owned(app,own,p,2)
 assert Path(g(d,'GetPathName'))==p
 changes=[]
 for c in d.GetComponents(True):
  tag=c.Name2
  if not any(z in tag for z in ['插杆','搭扣','银拉手','拉手M5','M4x8','T母']):continue
  t=component_transform(c)
  x,y,z=[round(a*1000,5) for a in t[9:12]]
  if 'T母' in tag and z<-5:continue
  yy=563-y-(90 if '银拉手' in tag else 0)
  if '插杆' in tag:
   assert '收回7_5' in g(c,'GetPathName')
   yy=y+(3.5 if y<0 else -3.5)
  rr=rot(1) if '拨片' in tag else t[:9]
  setfix(d,c,False)
  match(place_component(app,c,mm([x,yy,z]),rr),[x,yy,z],rr)
  setfix(d,c,True)
  changes.append([tag,y,yy])
 print(n,changes)
 assert g(d,'EditRebuild3') and save_document(d)
 assert detect(d,n+'扇验证')['count']==0
 dump(n+'扇引用',[g(c,'GetPathName') for c in d.GetComponents(True)])
 resources()
def mount(d):
 base=add(d,'R4B_固定五金',*orient((-437.5,-362.5,-607.2),W),True,True)
 doors=[]
 for left in [True,False]:
  c=add(d,'R4B_左门扇' if left else '右门扇',*installed(left,0),False,True)
  doors.append(c)
  x=434.5 if left else -434.5
  a,b=faces(sleeve(base,x,-120.7),True)
  u,v=faces(sleeve(c,x,-130.1),False)
  add_mate_entities(d,a,u,1)
  add_mate_entities(d,b,v,0)
  assert g(d,'EditRebuild3')
  match(component_transform(c),*installed(left,0))
 return doors
pair.pose=installed
def view(d,name,oblique=False):
 # right=-X, up=-Z, front=-Y
 r=(-1,0,0,0,0,-1,0,-1,0)
 if oblique:
  a=math.radians(20);b=math.radians(16)
  ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
  r=(-ca,sa*sb,-sa*cb,sa,ca*sb,-ca*cb,0,-cb,-sb)
 v=d.ActiveView
 v.Orientation3=math_transform(app,r)
 g(d,'ViewZoomtofit2')
 g(d,'GraphicsRedraw2')
 assert d.SaveBMP(str(root/(name+'.bmp')),1600,1000)
def complete(n,whole):
 p=file(n,True)
 if whole:
  if not p.exists():shutil.copyfile(src,p)
  assert sha(p)==sha(src) and not app.GetOpenDocumentByName(str(p))
  d,w=open_owned(app,own,p,2)
  assert Path(g(d,'GetPathName'))==p
  print('base',w,len(d.GetComponents(False)))
  assert all(g(i,'GetModelDoc2') or g(i,'IsSuppressed') for i in d.GetComponents(False))
 else:d=make(n)
 if whole:detect(d,'R4B装门前')
 doors=mount(d)
 view(d,n+'闭合',True)
 assert save_document(d,None if whole else str(p))
 resources()
 results=[]
 angles=[(0,0),(0,1.693),(0,90),(0.25,90),(1.693,90),(5,90),(90,90),(1.693,1.693),(45,45),(90,0)] if whole else [(0,0),(0,90),(90,90),(1.693,1.693),(45,45)]
 for l,r in angles:
  move(d,doors,l,r)
  if (l,r)==(45,45):view(d,n+'开启',True)
  if (l,r)==(0,0):view(d,n+'正视')
  rec=get_interference_detection(d,detailed=True)
  hits=[[[c['name'] for c in z['components']],round(z['volume_m3']*1e9,6)] for z in rec['interferences'] if any('TB_' in c['name'] for c in z['components'])]
  print(n,l,r,rec['count'],len(hits),[z for z in hits if not any('固定五金' in t for t in z[0])][:2])
  results.append(dict(L=l,R=r,total=rec['count'],door=hits,poses=[component_transform(c) for c in doors]))
  dump(n+'运动',results)
  if not l and not r:dump(n+'静态明细',rec)
 move(d,doors,0,0)
 if not whole:dump(n,snapshot(d))
 if whole:
  bounds=[]
  for c in d.GetComponents(False):
   if g(c,'IsSuppressed'):continue
   v=c.GetBox(False,False)
   if v:
    b=[round(i*1000,4) for i in v]
    if b[0]<60 and b[3]>-25 and b[1]<-350 and b[2]<30 and b[5]>-150:bounds.append([c.Name2,b])
  dump('B下方零件',bounds)
 def checkprobes(items,label):
  temp=[add(d,*it) for it in items]
  assert g(d,'EditRebuild3')
  detect(d,label)
  d.ClearSelection2(True)
  for c in temp:assert c.Select4(True,g(g(d,'SelectionManager'),'CreateSelectData'),False)
  assert g(d,'SelectionManager').GetSelectedObjectCount2(-1)==len(items)
  assert d.Extension.DeleteSelection2(1) and g(d,'EditRebuild3')
  assert not any('手指空间' in c.Name2 or '滑舌' in c.Name2 or '手拧钮' in c.Name2 for c in d.GetComponents(True))
 A=(-1,0,0,0,0,-1,0,-1,0)
 B=(1,0,0,0,0,1,0,-1,0)
 if whole:
  checkprobes([('R4_手指空间',(16,-370.5,-105.2),A)],'下插销手指前段')
  checkprobes([('R4_手指空间',(16,-370.5,-123.2),A)],'下插销手指后段')
 for t in ([18,-18] if whole else []):
  items=[]
  for sign,edge,rot in [(1,-44.2,A),(-1,-607.2,B)]:
   items.extend([('R4_滑舌',(16,-362.5,edge-sign*(2-t)),rot),('R4_手拧钮',(16,-370.1,edge-sign*(70-t)),rot)])
  checkprobes(items,n+'伸出'+str(t))
 assert detect(d,n+'复位')['count']==results[0]['total']
 review(d,n)
 view(d,n+'闭合',True)
 assert save_document(d)
 assert sha(src)==json.loads(Path('基准.json').read_text('utf8'))['sha']
 print('source hash',sha(src))
if __name__=='__main__':
 app.CommandInProgress=True
 try:
  from manage import preload
  preload()
  print('initial',len(docs))
  app.DocumentVisible(False,2)
  try:
   for name in ['R4B_固定五金','R4B_左门扇','右门扇']:
    path=file(name,True)
    if not app.GetOpenDocumentByName(str(path)):open_owned(app,own,path,2)
  finally:app.DocumentVisible(True,2)
  if not file('R4B_双开柜门总成',True).exists():complete('R4B_双开柜门总成',False)
  complete('R4B_整机试装',True)
 finally:app.CommandInProgress=False

