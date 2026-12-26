from bom5 import *
from collections import Counter
from datetime import datetime
rows=list(csv.reader(open('R5B_BOM.csv',encoding='utf-8-sig')))
out=[r for r in rows if r[0]!='护角']
assert len(rows)==len(out)+1
with open('R5C_BOM.csv','w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(out)
a='R5C_双开柜门';b='R5C_整机定版'
for k,v in read('R5C合同')['readonly'].items():assert sha(k)==v
for n in [a,b]:
 refs=read(n+'引用')
 c=Counter(Path(p).stem for p in refs)
 print(n,len(refs),c['TB_端盖2525'],c['TB_背角板65'])
 assert c['TB_薄软角']==0 and c['TB_端盖2525']==c['TB_背角板65']==8
 assert read('预览/'+n+'_review_report')['evaluation']['status']=='pass'
files=set(Path(p) for p in read(a+'引用'))|set(Path.cwd().glob('TB*玻璃6.SLDPRT'))|{Path.cwd()/('TB_'+a+'.SLDASM')}
assert len({p.name for p in files})==len(files)
txt=Path('R5B说明.txt').read_text('utf-8-sig').replace('R5B','R5C').split('核查')[0]
txt+='R5C 取消两扇门共 8 个薄软角，保留端盖和连接板。闭门静态检查独立门总成 0 处，整机与 R5B 相同，共 84 处。未重跑动态开合。原整机 66 处含背板与 FX5 的两处重叠，18 处为五金与简化直槽重叠。侧板单侧名义余量最小 0.05 mm，电气孔侧板当前配置无贯通电气孔，采购前需复核。价格与库存为历史记录。'
Path('R5C说明.txt').write_text(txt,'utf-8-sig')
pack=Path('R5C_双开柜门及围板.zip')
with zipfile.ZipFile(pack,'w',zipfile.ZIP_DEFLATED) as z:
 for f in files:z.write(f,f.name)
 for f in ['R5C说明.txt','R5C_BOM.csv',a+'闭合.png',b+'闭合.png']:z.write(f)
 for f in Path.cwd().glob('R5C*.json'):z.write(f,'检查记录/'+f.name)
with zipfile.ZipFile(pack) as z:assert z.testzip() is None and not any('薄软角' in f for f in z.namelist())
for p in [*Path.cwd().glob('TB_R5C*.SLDASM'),Path('R5C_BOM.csv'),pack]:
 print(p.resolve(),p.stat().st_size,datetime.fromtimestamp(p.stat().st_mtime))
