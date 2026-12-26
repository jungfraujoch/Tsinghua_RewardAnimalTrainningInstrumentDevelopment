from pathlib import Path
import csv,json,hashlib,zipfile
def read(n):return json.loads(Path(n+'.json').read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check():
 changed=[k for k,v in read('合同')['inputs'].items() if sha(k)!=v]
 print('inputs',len(read('合同')['inputs']),'changed',changed)
 assert not changed
def bom():
 data=list(csv.reader(open('../双开柜门-R4/R4采购BOM.csv',encoding='utf-8-sig')))
 rows=[data[0]]
 for r in data[1:]:
  if r[0]=='面板':continue
  if r[0]=='把手':r[7]=r[7].replace('上下错开','中心距门底281.5 mm，两侧同高，净距14 mm')
  if r[0]=='上下外置插销':
   r[0]='左门外侧下插销';r[2]='1';r[5]='9.90';r[7]=r[7].split('上下镜像')[0]+'仅左门下端外侧，扣座装下横梁外侧。'
  if r[0]=='角板':r[7]+=' 连接板均装背面。'
  if '4847A' in r[1]:r[7]+=' 更换玻璃后需复核承载和下垂。'
  r[9]='历史记录 '+r[9]
  rows.append(r)
 total=0
 for k,num in [('门板390x525',2),('顶板1-4',4),('背板',1),('侧板',1),('电气孔侧板',1)]:
  name='TB_R5_'+k+'_玻璃6'
  a=read(name);b=a['bounds_m'][0];m=a['mass']['mass_kg'];total+=num*m
  spec='×'.join('%g'%round((b[j+3]-b[j])*1000,3) for j in range(3))
  note='每片约%.3f kg，外包尺寸，轮廓按%s.SLDPRT。'%(m,name)
  if '侧板' in k:note+='最小名义槽边余量0.05 mm。电气孔侧板当前装配配置没有贯通电气孔，请确认开孔。'
  if '背板' in k:note+='与FX5原有两处重叠待解决。'
  rows.append([k,'玻璃 '+spec+' mm',num,'片','','','',note,'','定制待核，不可直接下单'])
 with open('R5B_BOM.csv','w',newline='',encoding='utf-8-sig') as f:csv.writer(f).writerows(rows)
 print('glass kg',total)
if __name__=='__main__':check();bom()
