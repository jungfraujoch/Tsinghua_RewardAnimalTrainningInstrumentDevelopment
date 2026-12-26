from model import *
from sw_runtime import component_transform
I=(1,0,0,0,1,0,0,0,1)
Y=(1,0,0,0,0,-1,0,1,0)
X=(0,1,0,0,0,1,1,0,0)
W=(1,0,0,0,0,1,0,-1,0)
def diag(x,y):return (x,0,0,0,y,0,0,0,x*y)
def rot(i):return [I,(0,1,0,-1,0,0,0,0,1),diag(-1,-1),(0,-1,0,1,0,0,0,0,1)][i%4]
def mm(v):return [a*.001 for a in v]
def match(t,p,r):
 err=max(abs(a-b) for a,b in zip(t,list(r)+mm(p)))
 assert err<1e-6,(err,t,p,r)
def add(d,n,p,r=I,fix=True,asm=False):
 path=file(n,asm)
 assert path.is_file(),path
 c=d.AddComponent4(str(path),'',0.,0.,0.)
 assert c,n
 match(place_component(app,c,mm(p),r),p,r)
 if fix and not is_component_fixed(c):
  d.ClearSelection2(True)
  assert c.Select4(False,g(g(d,'SelectionManager'),'CreateSelectData'),False)
  g(d,'FixComponent')
  d.ClearSelection2(True)
  assert is_component_fixed(c)
 if not asm and (c.Name2.endswith('-1')):print('insert',n)
 return c
def saveasm(d,n):
 print('save',n)
 g(d,'ViewZoomtofit2')
 assert g(d,'EditRebuild3')
 assert save_document(d,str(file(n,True)))
 from sw_inspect import mass_properties
 st=dict(rebuild=True,count=len(d.GetComponents(False)),mass=mass_properties(d))
 if '双开' in n:st=snapshot(d)
 dump(n,st)
def make(n):
 assert not file(n,True).exists()
 d=new(False)
 return d
def hinged(d,x,s,fixed):
 for y in [100,463]:
  a=y-23.5
  add(d,'4847A'+('定' if fixed else '动')+'片90度',(x,a if s==1 else a+47,0),diag(s,s))
  if fixed:add(d,'4847A销轴',(x,a,5.8),Y)
  for j in ([0,2,4] if fixed else [1,3]):add(d,'4847A轴套',(x,a+9.4*j,5.8),Y)
  for h in (y-15,y+15):
   add(d,'M6x10沉头',(x+s*15.5,h,-6.2))
   add(d,'M6滑块',(x+s*15.5,h,-6.5))
def bolt(d,x,y,n,h,t,back=True,m=5):
 add(d,n,(x,y,-25-t+h if back else t-h),diag(1,-1) if back else I)
 if m:add(d,'T母M'+str(m),(x,y,-23.3 if back else -4.9))
def leaf(left):
 n='左门' if left else '右门'
 if file(n,True).exists():return
 d=make(n)
 for x in [12.5,415.5]:
  a=1 if x<20 else -1
  add(d,'精切563',(x,0,-12.5),(a,0,0,0,0,-a,0,1,0))
  for y in [12.5,550.5]:add(d,'M6x30',(x+26.5*a,y,-12.5),(0,1,0,0,0,-a,-a,0,0))
 for y in [12.5,550.5]:add(d,'精切378',(25,y,-12.5),X)
 add(d,'PMMA390x525',(19,19,-15.5))
 for j,(x,y) in enumerate([(0,0),(428,0),(428,563),(0,563)]):
  a=1 if x==0 else -1;b=1 if y==0 else -1
  add(d,'背角板65',(x+3.5*a,y+3.5*b,-27.8),rot(j))
  for xx,yy in [(30,9),(55,9),(9,34),(9,54)]:
   i,jj=[(xx,yy),(-yy,xx),(-xx,-yy),(yy,-xx)][j]
   bolt(d,x+3.5*a+i,y+3.5*b+jj,'M5x8',8,2.8)
  add(d,'端盖2525',(x if a==1 else x-25,y-2*b,-25 if b==-1 else 0),(1,0,0,0,0,-b,0,b,0))
  add(d,'薄软角',(x,y-2*b,-7 if a*b==1 else 0),diag(a,b))
 u=415.5 if left else 12.5
 add(d,'银拉手90',(u,212 if left else 339,0))
 for y in [212,302] if left else [339,429]:bolt(d,u,y,'拉手M5x14',14,8,False)
 for y in [139.5,176.5]:bolt(d,u,y,'M4x8',8,2,False,4)
 add(d,'搭扣转座' if left else '搭扣扣座',(u,158,0))
 if left:
  add(d,'搭扣拨片',(u,158,4),rot(-1))
  for y,b in [(12.5,1),(550.5,-1)]:
   for xx in (303,333):bolt(d,xx,y,'M5x10',10,3)
   add(d,'回弹插销',(318,y,-25),diag(1,-1))
   add(d,'插杆退回',(318,y-20*b,-34.5),(1,0,0,0,0,-b,0,b,0))
 hinged(d,-3 if left else 431,1 if left else -1,False)
 saveasm(d,n)
def frame():
 n='固定五金'
 if file(n,True).exists():return
 d=make(n)
 hinged(d,3,-1,True);hinged(d,872,1,True)
 for y in [-18.7,581.7]:
  for xx in [309,339]:bolt(d,xx,y,'M5x10',10,3)
  add(d,'插销座',(324,y,-25),diag(1,-1))
 saveasm(d,n)
def build():
 from manage import preload
 preload()
 leaf(True);leaf(False);frame()
if __name__=='__main__':
 app.CommandInProgress=True
 try:build()
 finally:app.CommandInProgress=False
