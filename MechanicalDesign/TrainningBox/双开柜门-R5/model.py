from pathlib import Path
import json,sys,math,shutil,hashlib,pythoncom
from win32com.client import VARIANT
from sw_runtime import attach,place_component,transform_and_solve
from sw_documents import DocumentOwnership,new_owned,open_owned,open_document_report,get_com_member as g
from sw_part import sketch,_ensure_sketch_selected
from sw_connect import save_document
from sw_inspect import snapshot
from sw_assembly import *
from sw_appearance import material_values
from sw_review import run_review
root=Path.cwd()
src=root.parent/'整机'/'整机.SLDASM'
def dump(n,o):(root/(n+'.json')).write_text(json.dumps(o,ensure_ascii=False,indent=1,default=str),'utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if not Path('基准.json').exists():dump('基准',dict(source=str(src),sha=sha(src),units='mm',width=875,height=575.4,door=[428,563,25],gap=[6,7,6],tolerance=.2,material='Al/PMMA',check='rebuild, mates, interference closed and opening; original read-only',unknown=dict(pinStroke=None,capThickness=None,handleScrews=None,hingeKnuckles=None)))
assert sha(src)==json.loads(Path('基准.json').read_text('utf8'))['sha']
app,rev=attach(32)
docs=open_document_report(app)
print(rev,len(docs))
# Mixed session: no closing or claiming existing dependencies
class OnlyNew(DocumentOwnership):
 def validate(self):return []
 def claim_returned(self,d):
  assert d is not None
  self._owned.append(self.identity(d))
 def close(self,*a):raise RuntimeError()
 def close_all(self):raise RuntimeError()
own=OnlyNew(app)
def new(part=True):
 t='gb_part.prtdot' if part else 'gb_assembly.asmdot'
 return new_owned(app,own,Path('C:/ProgramData/SOLIDWORKS/SOLIDWORKS 2024/templates')/t)
def rect(a,b,c,d):return [(a,b),(c,b),(c,d),(a,d)]
def boss(d,loops,z,h,merge=True):
 with sketch(d) as n:
  sm=d.SketchManager
  sm.AddToDB=True
  try:
   for l in loops:
    if isinstance(l,tuple):
     x,y,r=l
     assert sm.CreateCircleByRadius(x/1000,y/1000,0,r/1000)
    else:
     for (x,y),(a,b) in zip(l,l[1:]+l[:1]):
      assert sm.CreateLine(x/1000,y/1000,0,a/1000,b/1000,0)
  finally:sm.AddToDB=False
 _ensure_sketch_selected(d,n)
 f=d.FeatureManager.FeatureExtrusion3(True,False,False,0,0,h/1000,0,False,False,False,False,0.,0.,False,False,False,False,merge,True,True,3 if z else 0,abs(z)/1000,z<0)
 assert f,(loops,z,h)
 assert g(d,'EditRebuild3')
def file(n,a=False):return (root.parent/'双开柜门-R1' if n in ('右门扇','T母M4') else root.parent/'双开柜门-R2' if n.startswith('R2_') else root)/('TB_'+n+('.SLDASM' if a else '.SLDPRT'))
def part(n,features,col='silver',alpha=0):
 p=file(n)
 if p.exists():return
 print(n)
 d=new()
 for f in features:boss(d,*f)
 d.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,material_values(col,transparency=alpha))
 st=snapshot(d);assert st['bodies']
 print(st['bodies'],st['bounds_m'][0])
 dump(n,st)
 g(d,'ViewZoomtofit2')
 assert save_document(d,str(p))
def rail(L):
 v=[]
 for i in range(4):
  for x,y in [(-12.5,-12.5),(-3.2,-12.5),(-3.2,-10.8),(-5.15,-10.8),(-5.15,-6.2),(-3.05,-4.1),(3.05,-4.1),(5.15,-6.2),(5.15,-10.8),(3.2,-10.8),(3.2,-12.5)]:
   for j in range(i):x,y=-y,x
   v.append((x,y))
 part('2525x'+str(L),[([v,(0,0,2.6)],0,L)])
if __name__=='__main__':
 rail(563);rail(378)
 part('PMMA390x525',[([rect(0,0,390,525)],0,6)],'#99D5DD',.78)
 part('银拉手90',[([rect(-9,-10,9,10),(0,0,3.25),rect(-9,80,9,100),(0,90,3.25)],0,8),([rect(-9,6,9,15),rect(-9,75,9,84)],8,20),([rect(-9,6,9,84)],28,8)],'#D4D8DB')
