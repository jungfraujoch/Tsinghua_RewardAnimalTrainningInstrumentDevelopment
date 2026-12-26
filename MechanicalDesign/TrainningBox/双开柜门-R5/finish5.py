from R5B import *
app.CommandInProgress=True
try:
 n='R5B_整机定版';p=file(n,True);q=file('R5B_整机副本',True)
 cp(q,p,[])
 assert sha(q)==sha(p)
 d,w=open_owned(app,own,p,2)
 assert Path(g(d,'GetPathName'))==p
 assert g(d,'EditRebuild3')
 resources()
 refs=[g(c,'GetPathName') for c in d.GetComponents(False) if not g(c,'IsSuppressed')]
 assert Counter(refs)==Counter(read('R5B_整机副本引用'))
 hits=[]
 for c in d.GetComponents(False):
  if g(c,'IsSuppressed') or g(c,'GetPathName').lower().endswith('sldasm') or g(c,'GetChildren'):continue
  box=c.GetBox(False,False)
  if not box:continue
  b=values(box)
  if all(b[i]<v and b[i+3]>u for i,(u,v) in enumerate([(-6,38),(-425.5,-370.5),(-154.2,-74.2)])):hits.append([c.Name2,b])
 print('bounds',hits);dump(n+'手指范围',hits)
 assert counts(detect(d,n+'复位'))==counts(read('R5B_整机副本静态'))
 dump(n+'树',snapshot(d))
 review(d,n)
 view(d,n+'闭合',True)
 assert save_document(d)
finally:app.CommandInProgress=False
