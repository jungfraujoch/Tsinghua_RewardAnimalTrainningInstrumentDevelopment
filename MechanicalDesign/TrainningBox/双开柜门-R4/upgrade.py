from finalfit import *
from manage import preload
r1=root.parent/'双开柜门-R1'
class Current(DocumentOwnership):
 def validate(self):return [v for v in self.inventory() if self._owns(v)]
 def claim_returned(self,v):self._owned.append(self.identity(v))
N=(1,0,0,0,0,1,0,-1,0)
def update(m):
 name='R4_左门扇' if m else 'R4_固定五金'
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
 x=415.5 if m else 421.5
 for side in (1,-1):
  edge=0 if side==1 else 563
  r=I if side==1 else diag(-1,-1)
  def ins(t,dy,z=0,rr=r):
   return add(d,t,(x,edge+side*dy,z),rr)
  if m:
   ins('R4_导轨',2)
   ins('R4_滑舌',2)
   ins('R4_手拧钮',70,7.6)
  else:ins('R4_扣座',-28.7)
  for y in ([13,69] if m else [-18.7]):
   ins('R2_M4x8',y,-5)
   ins('T母M4',y,-4.9,rot(1) if m else I)
 assert g(d,'EditRebuild3')
 view(d,name,True)
 assert save_document(d)
 z=detect(d,name+'自检')
 assert not z['count']
 dump(name+'引用',[g(c,'GetPathName') for c in d.GetComponents(True)])
 if g(d,'GetSaveFlag'):assert save_document(d)
 resources()
if __name__=='__main__':
 app.CommandInProgress=True
 try:
  preload()
  app.DocumentVisible(False,1)
  try:
   for tag in ('M4x8',):
    path=file('R2_'+tag)
    if not app.GetOpenDocumentByName(str(path)):open_owned(app,own,path,1)
  finally:app.DocumentVisible(True,1)
  if not app.GetOpenDocumentByName(str(file('T母M4'))):open_owned(app,own,file('T母M4'),1)
  update(False);update(True)
 finally:app.CommandInProgress=False

