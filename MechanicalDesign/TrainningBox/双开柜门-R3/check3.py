from pathlib import Path
import hashlib,collections,json,datetime
def get(n):return json.loads(Path(n+'.json').read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
original=Path(get('基准')['source'])
assert sha(original)==get('../双开柜门-R1/基准')['sha']==get('基准')['sha']
r1='../双开柜门-R1/'
refs=get('R3_固定五金引用')+get('R3_左门扇引用')+get(r1+'右门扇引用')
parts=sorted(set(map(Path,refs)))
print(len(parts),len(refs),collections.Counter(Path(i).stem for i in refs))
for a in [[(i['path'],i['sha256']) for i in get(r1+'交付校验')],[(i[0],i[-1]) for i in get('../双开柜门-R2/校验')]]:
 old=[p for p,h in a if Path(p).suffix.lower() in ['.sldasm','.sldprt'] and sha(p)!=h]
 print('changed',old)
 assert not old
w='R3_整机试装'
def compare(n):
 v=get(n)
 assert v['status']=='completed' and v['count']==len(v['interferences']) and not v['skipped']
 return collections.Counter((tuple(sorted(c['name'] for c in x['components'])),round(x['volume_m3']*1e9,4)) for x in v['interferences'])
base=compare('R2装门前')
closed=compare(w+'静态明细')
assert sum(base.values())==66 and not base-closed and sum((closed-base).values())==24
print(closed-base)
def counts(e):
 h=e['door']
 return [e['L'],e['R'],e['total'],sum('M6滑块' in str(p) for p in h),sum('20M4滑块' in str(p) for p in h),sum('固定五金' not in str(p) for p in h)]
a=get(w+'运动')
print(len(a),counts(a[-1]))
for e in a:
 assert counts(e)[2:]==[90,16,8,0]
 assert collections.Counter((tuple(sorted(names)),round(vol,4)) for names,vol in e['door'])==closed-base
doors=get('R3_双开柜门总成运动')
assert len(doors)==5 and all(e['total']==0 for e in doors)
for n in ['R3_左门扇自检','R3_固定五金自检','移除检测件后']:assert not compare(n)
assert len(a)==20
for n,b in [('整机伸销叠加',closed),('伸销极限叠加',collections.Counter())]:
 c=compare(n)
 print(c-b)
 assert not b-c and sum((c-b).values())==2 and all(all('自锁销及旋钮' in t for t in names) for names,v in c-b)
for j in range(13):assert not compare('局部行程'+str(j))
print('OK',sha(original))
