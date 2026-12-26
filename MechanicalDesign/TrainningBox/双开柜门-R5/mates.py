from assemble import *
d=app.GetOpenDocumentByName(str(file('R5_整机试装',True)))
for c in d.GetComponents(True):
 if '侧板_玻璃' in c.Name2:
  print(c.Name2,is_component_fixed(c))
  for m in g(c,'GetMates') or []:
   print(m.Type,[(e.ReferenceComponent.Name2 if e.ReferenceComponent else '',values(e.EntityParams[:6])) for e in [m.MateEntity(i) for i in range(g(m,'GetMateEntityCount'))]])
