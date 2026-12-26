from pair import *
from manage import resources
def setfix(d,c,fix):
 d.ClearSelection2(True)
 assert c.Select4(False,g(g(d,'SelectionManager'),'CreateSelectData'),False)
 g(d,'FixComponent' if fix else 'UnfixComponent')
 d.ClearSelection2(True)
 assert is_component_fixed(c)==fix
def correct(n):
 p=file(n+'B',True)
 if p.exists():return
 shutil.copyfile(file(n,True),p)
 d,w=open_owned(app,own,p,2)
 print(n,w)
 assert Path(g(d,'GetPathName'))==p
 detect(d,n+'初检')
 sliders=[c for c in d.GetComponents(True) if 'M6滑块' in c.Name2]
 assert len(sliders)==(8 if n=='固定五金' else 4)
 for c in sliders:
  t=component_transform(c)
  assert abs(t[11]+.0065)<1e-6
  setfix(d,c,False)
  place_component(app,c,[t[9],t[10],-.0062])
  setfix(d,c,True)
 assert g(d,'EditRebuild3')
 for c in sliders:assert abs(component_transform(c)[11]+.0062)<1e-7
 assert save_document(d)
 detect(d,n+'复检')
 dump(n+'B',dict(comp=[dict(name=c.Name2,path=g(c,'GetPathName'),fixed=is_component_fixed(c)) for c in d.GetComponents(True)]))
 resources()
if __name__=='__main__':
 app.CommandInProgress=True
 try:
  for n in ['左门','右门','固定五金']:correct(n)
 finally:app.CommandInProgress=False
