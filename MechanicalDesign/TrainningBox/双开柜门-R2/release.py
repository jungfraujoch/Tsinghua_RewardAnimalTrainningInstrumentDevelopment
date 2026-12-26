from manage import *
resources()
class Authorized(DocumentOwnership):
 def validate(self):
  return [v for v in self.inventory() if self._owns(v)]
o=Authorized(app)
allowed={p for p in root.glob('TB_*.SLDPRT') if (root/(p.stem[3:]+'.json')).exists()}
for v in list(o.inventory()):
 p=Path(g(v,'GetPathName'))
 if p not in allowed or not p.is_file() or g(v,'GetSaveFlag') or not v.Visible:continue
 title=g(v,'GetTitle')
 assert title.casefold() in (p.stem.casefold(),p.name.casefold())
 assert sum(i['title']==title for i in docs)==1
 o.claim_returned(v)
 if not g(v,'GetSaveFlag') and Path(g(v,'GetPathName'))==p:o.close(v);print(title)
resources()
