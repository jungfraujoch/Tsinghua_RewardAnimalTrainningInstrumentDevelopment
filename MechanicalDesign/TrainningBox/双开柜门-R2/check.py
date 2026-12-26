from manage import *
resources()
d=app.GetOpenDocumentByName(str(file('整机试装',True)))
assert d
data={}
for c in d.GetComponents(True):
 n=c.Name2
 if not any(s in n for s in ['顶板','875铝','600铝','光学板']):continue
 m=g(c,'GetModelDoc2')
 if not m or g(m,'GetType')!=1:continue
 t=c.Transform2.ArrayData
 if '光学板' in n:
  print(n,c.GetBox(False,False));continue
 points=[]
 for b in m.GetBodies2(0,True):
  for v in g(b,'GetVertices'):
   q=g(v,'GetPoint')
   points.append([round((sum(q[k]*t[3*k+i] for k in range(3))+t[i+9])*1000,4) for i in range(3)])
 if points:
  data[n]=[sorted(set(x)) for x in zip(*points)]
  print(n,[v if len(v)<12 else [min(v),max(v)] for v in data[n]])
dump('顶板边界',data)
print('original',g(app.GetOpenDocumentByName(str(src)),'GetSaveFlag'))
