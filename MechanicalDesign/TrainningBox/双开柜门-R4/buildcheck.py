from pathlib import Path
s=Path('check3.py').read_text('utf8').split('assert len(a)==20')[0].replace('R3_','R4_').replace('R2装门前','R4装门前').replace('==24','==20').replace('20M4滑块','T母M4').replace('90,16,8','86,16,4').replace('移除检测件后','R4_双开柜门总成复位').replace("get('../双开柜门-R2/校验')","get('../双开柜门-R2/校验')+get('../双开柜门-R3/校验')")
s+="""
assert len(a)==14
assert compare(w+'复位')==closed
for prefix,b,angles in [(w,closed,[18]),('R4_双开柜门总成',collections.Counter(),range(3,19,3))]:
 for t in angles:
  c=compare(prefix+'伸出'+str(t))
  print(prefix,t,c-b)
  assert not b-c and all(all(any(k in name for k in ['滑舌','手拧钮']) for name in names) for names,v in c-b)
probe=compare('下插销手指')
print(probe-closed)
assert not closed-probe and sum((probe-closed).values())==1 and all('手拧钮' in str(names) for names,v in probe-closed)
for j in range(19):assert not compare('局部'+str(j))
print('OK',sha(original))
"""
Path('check4.py').write_text(s,'utf8')

