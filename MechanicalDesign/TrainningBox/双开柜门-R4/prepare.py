from pathlib import Path
import json
def mod(n,*pairs):
 p=Path(n+'.py');s=p.read_text('utf-8-sig')
 for k,v in pairs:
  assert k in s,k
  s=s.replace(k,v)
 p.write_text(s,'utf8')
s=json.loads(Path('../双开柜门-R1/基准.json').read_text('utf8'))
s.update(outputs='R4 independent, fitted copy, bom, evidence',unknown=dict(retention=None,travel=None,knob=None,keeperChannel=None),assumptions='YHT 78x18x7.5 pitch56 screw inset11 throw envelope18. assumed tongue 78x11x3.8 knob D14x10 center68 keeper20x18 floor3. M4x8. setback2. front probe44x62x55')
Path('基准.json').write_text(json.dumps(s,ensure_ascii=False,indent=1),'utf8')
mod('model',("n=='右门扇'","n in ('右门扇','T母M4')"))
mod('finalfit',('R3_','R4_'))
p=Path('upgrade.py')
s=p.read_text('utf8').replace('R3_','R4_')
s=s[:s.index('def hardware')]+s[s.index('def update'):]
s=s[:s.index(' x=318')]+""" x=415.5 if m else 421.5
 for side in (1,-1):
  edge=0 if side==1 else 563
  r=I if side==1 else diag(-1,-1)
  def ins(t,dy,z=0,rr=r):
   return add(d,t,(x,edge+side*dy,z),rr)
  if m:
   ins('R4_导轨',2)
   ins('R4_滑舌',2)
   ins('R4_手拧钮',70,7.6)
  else:ins('R4_扣座',-28.7)
  for y in ([13,69] if m else [-18.7]):
   ins('R2_M4x8',y,-5)
   ins('T母M4',y,-4.9,rot(1) if m else I)
"""+s[s.index(" assert g(d,'EditRebuild3')"):]
s=s.replace("if not g(d,'GetSaveFlag'):o.close(d)","assert not g(d,'GetSaveFlag')").replace("for tag in ('下槽接收板','M4x8','20M4滑块','VCN232法兰座','导套','自锁销及旋钮'):", "for tag in ('M4x8',):")
s=s.replace("  update(False);update(True)","  if not app.GetOpenDocumentByName(str(file('T母M4'))):open_owned(app,own,file('T母M4'),1)\n  update(False);update(True)")
p.write_text(s,'utf8')

