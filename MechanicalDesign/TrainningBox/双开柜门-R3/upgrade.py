from finalfit import *
from manage import preload
r1=root.parent/'双开柜门-R1'
class Current(DocumentOwnership):
 def validate(self):return [v for v in self.inventory() if self._owns(v)]
 def claim_returned(self,v):self._owned.append(self.identity(v))
N=(1,0,0,0,0,1,0,-1,0)
def hardware(a,m):
 a('阶梯托板' if m else '下槽接收板',0 if m else 6.2,0,Y if m else N)
 for k in [-15,15]:
  a('M4x8',-6 if m else 12.2,-12.5,Y if m else N,k)
  a('20M4滑块',-5 if m else 11.2,-12.5,Y if m else N,k)
 if m:
  a('VCN232法兰座',-1.3,-48,N)
  a('导套',-5.8,-48,N)
  a('自锁销及旋钮',1.2,-48,N)
  for k in [-15,15]:a('M4x8.9',3.1,-48,N,k)
def update(m):
 name='R3_左门扇' if m else 'R3_固定五金'
 old=r1/('TB_左门扇.SLDASM' if m else 'TB_固定五金C.SLDASM')
 p=file(name,True)
 if (root/(name+'引用.json')).exists():return
 assert not p.exists()
 shutil.copyfile(old,p)
 o=Current(app)
 d,w=open_owned(app,o,p,2)
 assert Path(g(d,'GetPathName'))==p
 targets=[]
 for c in d.GetComponents(True):
  if any(x in c.Name2 for x in ['插杆','回弹插销','插销座','M5x10','T母M5']):
   t=component_transform(c)
   if (t[10]>.54 or t[10]<.025) and t[11]<-.015 and .29<t[9]<.35:targets.append(c)
 print('remove in copy',[c.Name2 for c in targets])
 assert len(targets)==(12 if m else 10)
 d.ClearSelection2(True)
 for c in targets:assert c.Select4(True,g(g(d,'SelectionManager'),'CreateSelectData'),False)
 assert g(d,'SelectionManager').GetSelectedObjectCount2(-1)==len(targets)
 assert d.Extension.DeleteSelection2(1)
 x=318 if m else 324
 for side in (1,-1):
  def a(tag,y,z,rot,x0=0):
   r=tuple(t*(-1 if i%3!=2 else 1) for i,t in enumerate(rot)) if side<0 else rot
   prefix='R3_' if tag in ['阶梯托板','M4x8.9'] else 'R2_'
   return add(d,prefix+tag,(x+side*x0,(563 if side>0 else 0)+side*y,z),r)
  hardware(a,m)
 assert g(d,'EditRebuild3')
 view(d,name,True)
 assert save_document(d)
 z=detect(d,name+'自检')
 assert not z['count']
 dump(name+'引用',[g(c,'GetPathName') for c in d.GetComponents(True)])
 if not g(d,'GetSaveFlag'):o.close(d)
 resources()
if __name__=='__main__':
 app.CommandInProgress=True
 try:
  preload()
  app.DocumentVisible(False,1)
  try:
   for tag in ('下槽接收板','M4x8','20M4滑块','VCN232法兰座','导套','自锁销及旋钮'):
    path=file('R2_'+tag)
    if not app.GetOpenDocumentByName(str(path)):open_owned(app,own,path,1)
  finally:app.DocumentVisible(True,1)
  update(False);update(True)
 finally:app.CommandInProgress=False
