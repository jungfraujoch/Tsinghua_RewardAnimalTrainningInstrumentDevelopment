from assemble import *
d=app.GetOpenDocumentByName(str(file('R5_整机试装',True)))
for c in d.GetComponents(True):
 if '675铝' in c.Name2 or '侧板_玻璃' in c.Name2 or '电气孔' in c.Name2 or '背板_玻璃' in c.Name2 or 'FX5-4' in c.Name2:
  print(c.Name2,values(c.GetBox(False,False)))
  if c.Name2.startswith(('675铝型材 -1','675铝型材 -4')) or '侧板_玻璃' in c.Name2:
   t=component_transform(c)
   v=[]
   for f in model_faces(g(c,'GetModelDoc2')):
    b=values(g(f,'GetBox'))
    v.append(b)
   print(t[:12],len(v),v[:22])

