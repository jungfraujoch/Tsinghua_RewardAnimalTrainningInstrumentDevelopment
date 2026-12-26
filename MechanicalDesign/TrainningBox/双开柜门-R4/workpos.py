from upgrade import *
def reorient(m):
 old='R4_'+('左门扇' if m else '固定五金')
 n=old.replace('R4_', 'R4B_')
 if Path(n+'引用.json').exists():return
 p=file(n,True)
 assert not p.exists()
 shutil.copyfile(file(old,True),p)
 d,w=open_owned(app,own,p,2)
 assert Path(g(d,'GetPathName'))==p
 fixes=[]
 for c in d.GetComponents(True):
  if 'T母M4' not in c.Name2:continue
  a=component_transform(c)
  x,y,z=pos=[round(1000*v,5) for v in a[9:12]]
  if m and 69.1<y<493.9:continue
  assert x==(415.5 if m else 421.5) and abs(z+4.9)<.001
  setfix(d,c,False)
  r=I if m else rot(1)
  match(place_component(app,c,mm(pos),r),pos,r)
  setfix(d,c,True)
  fixes.append([c.Name2,a,component_transform(c)])
 assert len(fixes)==(4 if m else 2)
 assert g(d,'EditRebuild3')
 dump(n+'螺母方向',fixes)
 view(d,n,True)
 assert not detect(d,n+'自检')['count']
 assert save_document(d)
 dump(n+'引用',[g(c,'GetPathName') for c in d.GetComponents(True)])
 resources()
if __name__=='__main__':
 app.CommandInProgress=True
 try:
  resources()
  reorient(False);reorient(True)
 finally:app.CommandInProgress=False
