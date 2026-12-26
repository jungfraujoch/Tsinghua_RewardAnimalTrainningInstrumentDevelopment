from doors import *
def scan(d,n):
 rec=[]
 for c in d.GetComponents(False):
  if g(c,'IsSuppressed'):continue
  t=g(c,'GetPathName')
  if '玻璃' in t or '亚克力' in t or 'PMMA' in t or any(i in c.Name2 for i in ['银拉手','搭扣','滑舌','R4_扣座','R4_导轨','R4_手拧钮']):
   box=values(c.GetBox(False,False))
   print(c.Name2,box)
   rec.append([c.Name2,t,box,component_transform(c),c.ReferencedConfiguration])
 dump(n+'面板',rec)
def prepare(n,whole):
 original=old/('TB_R4B_'+('整机试装' if whole else '双开柜门总成')+'.SLDASM')
 p=file(n,True)
 cp(original,p,[(v,file('R5_'+k,True)) for k,v in D.items()]+([(v,gp(v)) for v in panes[1:]] if whole else []))
 d,w=open_owned(app,own,p,2)
 assert Path(g(d,'GetPathName'))==p
 print('open',n,w,len(d.GetComponents(False)))
 print('rebuild',g(d,'EditRebuild3'),g(d,'ForceRebuild3') if False else d.ForceRebuild3(False))
 scan(d,n)
 dump(n+'树',snapshot(d))
 view(d,n+'闭合',True)
 assert save_document(d)
 detect(d,n+'静态')
 return d
if __name__=='__main__':
 app.CommandInProgress=True
 try:
  prepare('R5_双开柜门总成',False)
  prepare('R5_整机试装',True)
 finally:app.CommandInProgress=False
