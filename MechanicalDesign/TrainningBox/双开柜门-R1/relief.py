from adjust import *
from sw_part import _ensure_sketch_selected
def trim(tag):
 old=file('4847A'+tag+'片90度')
 p=file('4847A'+tag+'片成品')
 if p.exists():return
 shutil.copyfile(old,p)
 d,w=open_owned(app,own,p,1)
 assert Path(g(d,'GetPathName'))==p
 with sketch(d,'Top Plane') as k:assert d.SketchManager.CreateCircleByRadius(0,-.0058,0,.0053)
 _ensure_sketch_selected(d,k)
 assert d.FeatureManager.FeatureCut4(False,False,False,0,0,.05,.05,False,False,False,False,0.,0.,False,False,False,False,False,True,True,True,True,False,0,0.,False,False)
 st=snapshot(d)
 prev=json.loads(Path(old.stem[3:]+'.json').read_text('utf8'))
 print('removed',(prev['mass']['volume_m3']-st['mass']['volume_m3'])*1e9)
 assert st['bodies']==1 and prev['mass']['volume_m3']>st['mass']['volume_m3']
 dump(p.stem[3:],st)
 assert save_document(d)
def revise(n,tag):
 p=file(n+'C',True)
 if p.exists():return
 shutil.copyfile(file(n+'B',True),p)
 old=file('4847A'+tag+'片90度')
 q=file('4847A'+tag+'片成品')
 assert app.ReplaceReferencedDocument(str(p),str(old),str(q))
 d,w=open_owned(app,own,p,2)
 assert Path(g(d,'GetPathName'))==p
 paths=[g(c,'GetPathName') for c in d.GetComponents(True)]
 assert str(q) in paths and str(old) not in paths
 dump(n+'C引用',paths)
 assert g(d,'EditRebuild3')
 assert save_document(d)
 detect(d,n+'终检')
 resources()
app.CommandInProgress=True
try:
 for t in '定动':trim(t)
 for n in ['左门','右门','固定五金']:revise(n,'定' if n=='固定五金' else '动')
finally:app.CommandInProgress=False
