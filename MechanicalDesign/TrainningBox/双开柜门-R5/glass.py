from manage import *
def read(n):return json.loads(Path(n+'.json').read_text('utf-8-sig'))
def values(v):return [round(x*1000,4) for x in v]
old=root.parent/'双开柜门-R4'
r1=root.parent/'双开柜门-R1'
def gp(p):return root/('TB_R5_'+p.stem.replace('亚克力','').replace('TB_PMMA','门板')+'_玻璃6.SLDPRT')
panes=sorted(set(Path(r[1]) for r in read('面板') if '钢化玻璃' not in r[0]))
def build():
 if not Path('合同.json').exists():
  inputs=[src]+panes+[Path(i[0]) for i in read(str(old/'校验')) if Path(i[0]).suffix.lower() in ['.sldasm','.sldprt']]+[src.parent/'钢化玻璃.SLDPRT']
  dump('合同',dict(inputs={str(f):sha(f) for f in inputs},units='mm',out='new R5 SLDPRT/SLDASM; source read only',glass=6,screen='unchanged 5',handle=281.5,catch=405,bolt='inside lower left',tolerance=None,checks='bounds, volume, material, mates, collision, reference paths'))
 for p in panes:
  q=gp(p)
  if Path(q.stem+'.json').exists():continue
  if not q.exists():shutil.copyfile(p,q)
  assert sha(q)==sha(p)
  d,w=open_owned(app,own,q,1)
  assert Path(g(d,'GetPathName'))==q
  st=snapshot(d);before=values(d.GetPartBox(True));print(q.name,before,st['mass']['volume_m3'])
  if before[-1]==5:
   dim=d.Parameter('D1@凸台-拉伸1')
   assert dim and abs(dim.SystemValue-.005)<1e-7
   assert dim.SetSystemValue3(.006,1,None)==0
   assert g(d,'EditRebuild3')
  db='C:/Program Files/SOLIDWORKS Corp/SOLIDWORKS/lang/chinese-simplified/sldmaterials/solidworks materials.sldmat'
  d.SetMaterialPropertyName2('',db,'玻璃')
  d.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,material_values('#A0CEDE',transparency=.84))
  assert g(d,'EditRebuild3')
  a=snapshot(d);b=values(d.GetPartBox(True))
  print(b,a['bodies'],a['mass']['density_kg_m3'],a['mass']['volume_m3']/st['mass']['volume_m3'],g(d,'MaterialIdName'))
  assert b[-1]==6 and a['bodies']==1 and abs(a['mass']['volume_m3']/st['mass']['volume_m3']-6/before[-1])<1e-6
  assert a['mass']['density_kg_m3']>2000
  g(d,'ViewZoomtofit2')
  assert save_document(d)
  a['material']=g(d,'MaterialIdName');a['source']=str(p)
  dump(q.stem,a)
if __name__=='__main__':
 app.CommandInProgress=True
 try:build()
 finally:app.CommandInProgress=False
