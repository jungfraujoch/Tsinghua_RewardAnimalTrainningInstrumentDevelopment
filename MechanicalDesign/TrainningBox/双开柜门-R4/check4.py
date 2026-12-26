from pathlib import Path
import hashlib,collections,json,datetime
def get(n):return json.loads(Path(n+'.json').read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
original=Path(get('基准')['source'])
assert sha(original)==get('../双开柜门-R1/基准')['sha']==get('基准')['sha']
r1='../双开柜门-R1/'
refs=get('R4B_固定五金引用')+get('R4B_左门扇引用')+get(r1+'右门扇引用')
parts=sorted(set(map(Path,refs)))
print(len(parts),len(refs),collections.Counter(Path(i).stem for i in refs))
for a in [[(i['path'],i['sha256']) for i in get(r1+'交付校验')],[(i[0],i[-1]) for i in get('../双开柜门-R2/校验')+get('../双开柜门-R3/校验')]]:
 old=[p for p,h in a if Path(p).suffix.lower() in ['.sldasm','.sldprt'] and sha(p)!=h]
 print('changed',old)
 assert not old
w='R4B_整机试装'
def compare(n):
 v=get(n)
 assert v['status']=='completed' and v['count']==len(v['interferences']) and not v['skipped']
 return collections.Counter((tuple(sorted(c['name'] for c in x['components'])),round(x['volume_m3']*1e9,4)) for x in v['interferences'])
base=compare('R4B装门前')
closed=compare(w+'静态明细')
assert sum(base.values())==66 and not base-closed and sum((closed-base).values())==20
print(closed-base)
def counts(e):
 h=e['door']
 return [e['L'],e['R'],e['total'],sum('M6滑块' in str(p) for p in h),sum('T母M4' in str(p) for p in h),sum('固定五金' not in str(p) for p in h)]
a=get(w+'运动')
print(len(a),counts(a[-1]))
for e in a:
 assert counts(e)[2:]==[86,16,4,0]
 assert collections.Counter((tuple(sorted(names)),round(vol,4)) for names,vol in e['door'])==closed-base
doors=get('R4B_双开柜门总成运动')
assert len(doors)==5 and all(e['total']==0 for e in doors)
for n in ['R4B_左门扇自检','R4B_固定五金自检','R4B_双开柜门总成复位']:assert not compare(n)

assert len(a)==10
assert compare(w+'复位')==closed
for prefix,b,angles in [(w,closed,[18,-18]),('R4_双开柜门总成',collections.Counter(),range(3,19,3))]:
 for t in angles:
  c=compare(prefix+'伸出'+str(t))
  print(prefix,t,c-b)
  assert not b-c and all(all(any(k in name for k in ['滑舌','手拧钮']) for name in names) for names,v in c-b)
for label,c0 in [('下插销手指前段',closed),('下插销手指后段',closed)]:
 probe=compare(label)
 print(probe-c0)
 assert not c0-probe and sum((probe-c0).values())==1 and all('手拧钮' in str(names) for names,v in probe-c0)
for j in range(-18,19):assert not compare('局部'+str(j))
print('OK',sha(original))

