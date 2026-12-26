from bom5 import *
from collections import Counter
def counts(rec):return Counter((tuple(sorted(i['name'].replace('亚克力背板-1','TB_R5_背板_玻璃6-1') for i in j['components'])),round(j['volume_m3']*1e9,3)) for j in rec['interferences'])
def verify():
 check()
 a='R5B_双开柜门';b='R5B_整机副本'
 final='R5B_整机定版'
 for n in [a,b]:
  y=final if n==b else n
  assert read(y+'树')['rebuild']
  assert read('预览/'+y+'_review_report')['evaluation']['status']=='pass'
  rows=read(n+'运动')
  print(n,len(rows),set(r['total'] for r in rows))
  assert len(rows)==12 and all(not r['extra'] and r['total']==(84 if n==b else 0) for r in rows)
  assert counts(read(y+'复位'))==counts(read(n+'静态'))
 base=counts(read(b+'静态'))
 orig=counts(read('../双开柜门-R4/R4B装门前'))
 print('missing',orig-base,'extra',sum((base-orig).values()))
 assert not orig-base and all(any('固定五金' in c for c in pair) for pair,v in base-orig)
 for i in ['行程18','行程-18']:
  e=counts(read(b+i))-base
  print(i,e)
  assert all(any('手拧钮' in c or '滑舌' in c for c in pair) for pair,v in e)
 refs=list(map(Path,read(a+'引用')))
 print(len(refs),len(set(refs)))
 assert sum('门板390x525_玻璃6' in f.name for f in refs)==2 and sum('滑舌' in f.name for f in refs)==1
 assert sum('玻璃6' in f for f in read(b+'引用'))==9
 files=set(refs)|set(Path.cwd().glob('TB*玻璃6.SLDPRT'))|{Path.cwd()/('TB_'+a+'.SLDASM')}
 assert len(set(f.name for f in files))==len(files)
 audit={str(p):sha(p) for p in files|{Path('TB_'+final+'.SLDASM')}}
 Path('R5B校验.json').write_text(json.dumps(audit,indent=1,ensure_ascii=False),'utf8')
 pack=Path('R5B_双开柜门及围板.zip')
 with zipfile.ZipFile(pack,'w',zipfile.ZIP_DEFLATED) as z:
  for p in files:z.write(p,p.name)
  for p in ['R5B_BOM.csv','R5B说明.txt',a+'正视.png',a+'背面.png',b+'开启.png',b+'闭合.png']:z.write(p)
  for p in Path.cwd().glob('R5B*.json'):z.write(p,'检查记录/'+p.name)
 with zipfile.ZipFile(pack) as z:assert z.testzip() is None
 print(pack.stat().st_size)
verify()
