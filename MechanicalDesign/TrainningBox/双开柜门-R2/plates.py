from pathlib import Path
for moving in [False,True]:
 n='门侧托板' if moving else '下槽接收板'
 s=['0','SECTION','2','HEADER','9','$ACADVER','1','AC1015','9','$INSUNITS','70','4','0','ENDSEC','0','SECTION','2','ENTITIES']
 def entity(*args):s.extend(map(str,args))
 v=[(0,0),(46,0),(46,60),(0,60)]
 for (x,y),(a,b) in zip(v,v[1:]+v[:1]):entity(0,'LINE',8,'CUT',10,x,20,y,30,0,11,a,21,b,31,0)
 for x,y,r in [(8,12.5,2.15),(38,12.5,2.15),(23,48,5.3 if moving else 4)]+([(8,48,1.65),(38,48,1.65)] if moving else []):
  entity(0,'CIRCLE',8,'TAP_M4_PILOT' if r==1.65 else 'CUT',10,x,20,y,30,0,40,r)
 entity(0,'ENDSEC',0,'EOF')
 Path(n+'.dxf').write_text('\n'.join(s)+'\n',encoding='ascii')
 print(n,len(s),s.count('CIRCLE'))
