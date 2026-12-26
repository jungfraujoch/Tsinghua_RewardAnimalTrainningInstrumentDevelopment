from manage import *
from rig import *
base=root.parent/'双开柜门-R4'
d=app.GetOpenDocumentByName(str(base/'TB_R4B_整机试装.SLDASM'))
assert d
resources()
print('dirty',g(d,'GetSaveFlag'))
def mm6(v):return [round(x*1000,3) for x in v]
def pose5(c):
 t=component_transform(c)
 return [c.Name2, g(c,'GetPathName'),mm6(t[9:12]),t[:9],mm6(c.GetBox(False,False)),is_component_fixed(c)]
rec=[]
for c in d.GetComponents(False):
 if g(c,'IsSuppressed'):continue
 name=c.Name2
 if any(k in name for k in ['亚克力','玻璃','PMMA','透明','面板','有机']):
  r=pose5(c);print(name,r[2],r[4],r[5]);rec.append(r)
  m=g(c,'GetModelDoc2')
  print('dirty',g(m,'GetSaveFlag'),'local',mm6(m.GetPartBox(True)),g(m,'GetPathName'))
  f=g(m,'FirstFeature');ff=[]
  while f:
   if g(f,'GetTypeName2') in ['Extrusion','Boss','Cut','Extrude','BaseBody','BossThin','Imported','Fillet','ICE']:
    ff.append((f.Name,g(f,'GetTypeName2')))
   f=g(f,'GetNextFeature')
  print(ff[:18])
 elif '/' not in name and 'TB_' in name:
  m=g(c,'GetModelDoc2');print(name,g(m,'GetSaveFlag'))
  dump('件'+name,[pose5(i) for i in m.GetComponents(True)])
dump('面板',rec)
