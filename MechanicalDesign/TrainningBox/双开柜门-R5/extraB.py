from pathlib import Path
p=Path('R5B.py')
s=p.read_text('utf8').replace("  for t in [18,-18]:", """  finger=rig.file('R4_手指空间')
  if not app.GetOpenDocumentByName(str(finger)):
   app.DocumentVisible(False,1)
   try:open_owned(app,own,finger,1)
   finally:app.DocumentVisible(True,1)
  for t in [18,-18,9,-9]:""").replace('   temp=[add(d,','   temp=[add(d,').replace('-114.2+t),A)]',"""-114.2+t),A)] if abs(t)==18 else [add(d,'R4_手指空间',(16,-370.5,-114.2+t),A)]""").replace("Count2(-1)==2","Count2(-1)==len(temp)").replace("n+'行程'+str(t)","n+('行程' if abs(t)==18 else '手指')+str(t)")
s=s.replace(" scan(d,n)",""" scan(d,n)
 dump(n+'引用',[g(c,'GetPathName') for c in d.GetComponents(False) if not g(c,'IsSuppressed')])
 for c in d.GetComponents(False):
  if '背角板65-2' in c.Name2 or '侧板_玻璃' in c.Name2:print(c.Name2,values(c.GetBox(False,False)))""")
p.write_text(s,'utf8')
