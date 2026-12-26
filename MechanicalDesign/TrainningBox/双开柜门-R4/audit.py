from pathlib import Path
import json,csv,re,zipfile,hashlib,html
p=Path('R4试装与采购.html')
s=p.read_text('utf8')
with zipfile.ZipFile('R4B独立柜门.zip') as z:
 for body,packed in [(s,False),(z.read(p.name).decode('utf8'),True)]:
  for x in re.findall(r'(?:href|src)="([^"]+)"',body):
   if not x.startswith(('https://','#')):assert (x in z.namelist() if packed else Path(x).is_file()),x
  assert not any(x in body for x in ('STATUS','PLATFORM','分度销 2'))
  assert 'id="form"' in body
 print('zip count',len(z.namelist()))
rows=list(csv.reader(open('R4采购BOM.csv',encoding='utf-8-sig')))[1:]
assert len(rows)==13 and all(r[8] in html.unescape(s) and len(r)==10 for r in rows)
assert round(sum(float(r[2])*float(r[4])+float(r[6]) for r in rows),2)==283.88
for name,size,t,digest in json.loads(Path('校验.json').read_text('utf8')):
 f=Path(name)
 assert f.is_absolute() and size==f.stat().st_size and size and hashlib.sha256(f.read_bytes()).hexdigest()==digest
 if f.suffix in ['.html','.zip','.csv'] or ('R4' in f.name and f.suffix=='.SLDASM'):print(f,size,t)
for f in Path('预览').glob('*review_report.json'):
 print(f,json.loads(f.read_text('utf-8-sig'))['evaluation']['status'])
print('validated')
