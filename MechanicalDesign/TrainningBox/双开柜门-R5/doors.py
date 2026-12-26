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
 n='R5_'+k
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
   pos=(x,y,-25-z)
   r=tuple(-v if i%3!=1 else v for i,v in enumerate(r))
  elif l and tag=='TB_背角板65-2':
   pos=(x,y,0)
  elif l and x>350 and y<65 and z<-15 and ('T母M5' in tag or 'M5x8' in tag):
   if 'T母' in tag:
    pos=(x,y,-4.9);r=I if x>400 else rot(1)
   else:pos=(x,y,-5.2);r=I
  elif not fixed and ('银拉手' in tag or '拉手M5' in tag or ('T母M5' in tag and z>-10)):
   pos=(x,y+(-24.5 if l else 102.5),z)
  else:continue
  shift(d,c,pos,r);moves.append([tag,pos,r])
 print(n,'remove',len(remove),'move',len(moves),checks)
 assert len(remove)==(3 if fixed else 7 if l else 0)
 assert len(moves)==(3 if fixed else 21 if l else 5)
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
if __name__=='__main__':
 app.CommandInProgress=True
 try:
  for k in D:rebuild5(k)
 finally:app.CommandInProgress=False
