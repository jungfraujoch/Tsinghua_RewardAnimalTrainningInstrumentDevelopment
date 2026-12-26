from rig import *
from sw_review import save_preview
def pose(left,angle):
 s=1 if left else -1
 a=math.radians(angle)*s
 c,t=math.cos(a),math.sin(a)
 x=-434.5*s;dx=3 if left else -431
 return (x+dx*c+5.8*t,-368.3-dx*t+5.8*c,-607.2),(c,-t,0,0,0,1,-t,-c,0)
def sleeve(c,x,z):
 v=[j for j in g(c,'GetChildren') if '4847A轴套' in j.Name2]
 f=min(v,key=lambda j:abs(component_transform(j)[9]*1000-x)+abs(component_transform(j)[11]*1000-z))
 tr=component_transform(f)
 assert abs(tr[9]*1000-x)+abs(tr[11]*1000-z)<.01,tr
 return f
def faces(c,top):
 cy=pl=None
 for f in model_faces(g(c,'GetModelDoc2')):
  sf=g(f,'GetSurface')
  if g(sf,'IsCylinder') and abs(g(sf,'CylinderParams')[-1]-.0053)<1e-6:cy=c.GetCorresponding(f)
  if g(sf,'IsPlane') and abs(g(f,'GetBox')[2]-(.0094 if top else 0))<1e-5:pl=c.GetCorresponding(f)
 assert cy and pl
 return cy,pl
def fit(d):
 base=add(d,'固定五金C',(-437.5,-362.5,-607.2),W,True,True)
 doors=[]
 for left in [True,False]:
  c=add(d,'左门C' if left else '右门C',*pose(left,0),False,True)
  doors.append(c)
  x=-434.5 if left else 434.5
  a,b=faces(sleeve(base,x,-530.7),True)
  u,v=faces(sleeve(c,x,-521.3),False)
  print('mate',x)
  add_mate_entities(d,a,u,1)
  add_mate_entities(d,b,v,0)
  assert g(d,'EditRebuild3')
  match(component_transform(c),*pose(left,0))
 return doors
def move(d,doors,l,r):
 for c,left,ang in zip(doors,[True,False],[l,r]):
  p,R=pose(left,ang)
  ok,t=transform_and_solve(app,c,mm(p),R)
  assert ok
  match(t,p,R)
 assert g(d,'EditRebuild3')
 for c,left,ang in zip(doors,[True,False],[l,r]):match(component_transform(c),*pose(left,ang))
def detect(d,n):
 z=get_interference_detection(d,detailed=True)
 dump(n,z)
 print(n,z['count'],[[i['name'] for i in j['components']] for j in z['interferences'][:2]])
 return z
def review(d,n):
 report,_=run_review(d,str(root/'预览'),basename=n,views=('isometric','front'),expected_outputs=[str(file(n,True))])
 print('review',report['evaluation']['status'])
def pair(n):
 d=make(n)
 doors=fit(d)
 saveasm(d,n)
 detect(d,n+'-闭')
 move(d,doors,60,90)
 detect(d,n+'-开')
 g(d,'ViewZoomtofit2')
 save_preview(d,root/'打开.bmp','isometric')
 move(d,doors,0,0)
 review(d,n)
 assert save_document(d)
if __name__=='__main__':
 app.CommandInProgress=True
 try:pair(sys.argv[1])
 finally:app.CommandInProgress=False
