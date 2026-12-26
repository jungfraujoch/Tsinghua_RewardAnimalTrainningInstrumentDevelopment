from pathlib import Path
s=Path('finalfit.py').read_text('utf8')
s=s[:s.index(' if whole:\n  pins=')]+""" if not whole:dump(n,snapshot(d))
 if whole:
  bounds=[]
  for c in d.GetComponents(False):
   if g(c,'IsSuppressed'):continue
   v=c.GetBox(False,False)
   if v:
    b=[round(i*1000,4) for i in v]
    if b[0]<60 and b[3]>-25 and b[1]<-350 and b[2]<30 and b[5]>-150:bounds.append([c.Name2,b])
  dump('下方零件',bounds)
 def checkprobes(items,label):
  temp=[add(d,*it) for it in items]
  assert g(d,'EditRebuild3')
  detect(d,label)
  d.ClearSelection2(True)
  for c in temp:assert c.Select4(True,g(g(d,'SelectionManager'),'CreateSelectData'),False)
  assert g(d,'SelectionManager').GetSelectedObjectCount2(-1)==len(items)
  assert d.Extension.DeleteSelection2(1) and g(d,'EditRebuild3')
  assert not any('手指空间' in c.Name2 or '滑舌' in c.Name2 or '手拧钮' in c.Name2 for c in d.GetComponents(True))
 A=(-1,0,0,0,0,-1,0,-1,0)
 B=(1,0,0,0,0,1,0,-1,0)
 if whole:
  checkprobes([('R4_手指空间',(16,-370.5,-105.2),A)],'下插销手指')
 for t in ([18] if whole else [3,6,9,12,15,18]):
  items=[]
  for sign,edge,rot in [(1,-44.2,A),(-1,-607.2,B)]:
   items.extend([('R4_滑舌',(16,-362.5,edge-sign*(2-t)),rot),('R4_手拧钮',(16,-370.1,edge-sign*(70-t)),rot)])
  checkprobes(items,n+'伸出'+str(t))
 assert detect(d,n+'复位')['count']==results[0]['total']
"""+s[s.index(' review(d,n)'):]
s=s.replace(" if whole:detect(d,'R2装门前')"," if whole:detect(d,'R4装门前')").replace("  from manage import preload","  from manage import preload\n  preload()").replace('(0,4.088),','').replace('(0.5,90),','').replace('(3,90),','').replace('(7,90),','').replace('(20,90),','').replace('(70,90),','')
Path('fit4.py').write_text(s,'utf8')

