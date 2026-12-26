from pathlib import Path
import sys, json
sys.path.insert(0,str(Path.home()/'.codex/skills/solidworks/scripts'))
from sw_runtime import attach
from sw_documents import open_document_report
app,rev=attach(32)
from pathlib import Path
from sw_documents import DocumentOwnership,open_owned,get_com_member as g
path=str(Path(__file__).resolve().parent.parent/'整机'/'整机.SLDASM')
d=app.ActiveDoc
if not d or g(d,'GetPathName').lower()!=path.lower(): raise RuntimeError('请先在 SolidWorks 2024 激活指定整机')
cs={c.Name2:c for c in d.GetComponents(False)}
def body(n):return cs[n].GetModelDoc2.GetBodies2(0,True)[0]
def mm(a):a=a() if callable(a) and not hasattr(a,'_oleobj_') else a;return [round(x*1000,4) for x in a]

import json
out=Path(__file__).resolve().parent
data={}
for n in ['600铝型材-1','600铝型材-3','875铝型材-2','875铝型材-3','亚克力背板-1']:
 b=body(n);t=cs[n].Transform2.ArrayData
 vs=[mm(g(v,'GetPoint')) for v in g(b,'GetVertices')]
 ws=[[round(sum(v[k]*t[3*k+i] for k in range(3))+1000*t[i+9],4) for i in range(3)] for v in vs]
 box=[f(u) for f in [min,max] for u in zip(*ws)]
 print(n,box)
 data[n]=dict(bounds=box,transform=t,vertices=vs)
 if n.startswith('600铝型材-1'):
  print(sorted(set((x,z) for x,y,z in vs if x>=0 and z>=0)))
  cyl=set()
  for face in g(b,'GetFaces'):
   s=g(face,'GetSurface')
   if g(s,'IsCylinder'):
    a=mm(s.CylinderParams);cyl.add((a[0],a[2],a[-1]))
  print(sorted(cyl)[:35]);data[n]['cylinders']=sorted(cyl)
data.update(source=path,readonly=g(d,'IsOpenedReadOnly'),dirty=g(d,'GetSaveFlag'),rev=rev)
(out/'复测.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')


