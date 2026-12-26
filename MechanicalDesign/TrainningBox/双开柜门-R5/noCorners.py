from R5B import *
from pathlib import Path
names=['左门扇','右门扇','双开柜门','整机定版']
sources=[file(('R5_' if i==1 else 'R5B_')+k,True) for i,k in enumerate(names)]
targets=[file('R5C_'+k,True) for k in names]
inputs={str(f):sha(f) for f in [src,*sources]}
dump('R5C合同',dict(readonly=inputs,units='mm',tolerance=None,changes='remove 8 TB_薄软角 only; preserve geometry materials mates and fasteners',checks='reference delta, rebuild, interference, preview',outputs=targets))
app.CommandInProgress=True
try:
 resources()
 for i,(s,p) in enumerate(zip(sources,targets)):
  n=p.stem[3:]
  cp(s,p,[] if i<2 else list(zip(sources[:2],targets[:2])))
  d,w=open_owned(app,own,p,2)
  assert Path(g(d,'GetPathName'))==p
  def paths():return [g(c,'GetPathName') for c in d.GetComponents(False) if not g(c,'IsSuppressed')]
  if i<2:
   before=paths()
   rem=[c for c in d.GetComponents(True) if Path(g(c,'GetPathName')).stem=='TB_薄软角']
   assert len(rem)==4
   d.ClearSelection2(True)
   for c in rem:assert c.Select4(True,g(d.SelectionManager,'CreateSelectData'),False)
   assert d.SelectionManager.GetSelectedObjectCount2(-1)==4
   assert d.Extension.DeleteSelection2(1)
  else:before=read('R5B_'+('双开柜门' if i==2 else '整机副本')+'引用')
  assert g(d,'EditRebuild3')
  after=paths()
  swaps=dict(zip(sources[:2],targets[:2]))
  expected=[str(swaps.get(Path(a),a)) if a else a for a in before if Path(a).stem!='TB_薄软角']
  assert Counter(after)==Counter(expected),(Counter(after)-Counter(expected),Counter(expected)-Counter(after))
  assert len(before)-len(after)==(4 if i<2 else 8)
  print(n,len(before),len(after))
  dump(n+'引用',after)
  snap=snapshot(d);dump(n+'树',snap)
  assert snap['rebuild'] and not [x for x in snap['features'] if x['error']]
  view(d,n+'闭合',True)
  assert save_document(d)
  if i>=2:
   rec=detect(d,n+'静态')
   assert counts(rec)==counts(read('R5B_'+names[i]+('复位' if i==3 else '静态')))
   review(d,n)
   view(d,n+'闭合',True)
   assert save_document(d)
  resources()
 assert all(sha(Path(k))==v for k,v in inputs.items())
 print('unchanged',inputs)
finally:app.CommandInProgress=False
