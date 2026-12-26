from R5B import *
for z in docs:
 p=Path(z['path'])
 if '双开柜门-R' in str(p):
  d=app.GetOpenDocumentByName(str(p))
  if g(d,'GetSaveFlag') or g(d,'Visible'):print(p.name,g(d,'GetSaveFlag'),g(d,'Visible'))
  if p.stem in ['TB_R5C_右门扇','TB_R5C_左门扇','TB_R5B_固定五金']:
   dump(p.stem+'位姿',[[c.Name2,values(component_transform(c)[9:12]),values(c.GetBox(False,False))] for c in d.GetComponents(True)])
