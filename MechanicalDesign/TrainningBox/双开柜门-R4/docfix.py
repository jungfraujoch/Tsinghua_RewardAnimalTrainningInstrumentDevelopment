from pathlib import Path
p=Path('bom4.py')
s=p.read_text('utf8').replace('标注伸出18，退回余量及竖装保持待验，先试一套。','卖家确认弧形片定位，前后各18，总行程36。扣座长20孔居中。上下镜像装于左门中缝侧正面。')
p.write_text(s,'utf8')
p=Path('deliver4.py')
s=p.read_text('utf8').replace('手拧定位','弹片定位').replace('卖家资料仅标延伸 18，模型以齐平退回为起点。STATUS','卖家确认弧形金属片定位，前后各可伸出 18，总行程 36。门扇开启检查以滑舌与导轨端面齐平为退销位。').replace('原 R1 中的','2026-12-22 22:06、22:08，杭州誉华在旺旺回复松手会回弹，未测试行程。本次排除该款。原 R1 中的')
s=s[:s.index('<a href="https://item.taobao.com/item.htm?id=1021866620845')]+"""华达五金店旺旺 22:06 确认背面弧形铁片保持位置，需用手推动，无需拧紧。22:07 确认滑片 78、总行程 36、扣座沿滑动方向长 20，22:08 补充孔中心距端面 10。以上为店铺答复，未实测。</p>
<p>模型假设扣座宽 18，轨底厚 3，滑舌"""+s[s.index('最大宽 11'):]
s=s.replace('手拧件及','推钮及').replace('旋钮','推钮').replace('沿导轨滑动。','沿导轨滑动。模型树中“手拧钮”是早期文件名，按推钮操作，无旋拧动作。').replace('分别松钮退销再拧紧','上销下推、下销上推至滑舌与轨端齐平，确认停止后保持')
s=s.replace('R4_双开柜门总成','R4B_双开柜门总成').replace('R4_整机试装','R4B_整机试装').replace('R3_','R4B_').replace("'退回','锁入'","'退回','锁入','退到底'").replace('gallery(*photos[4:])','gallery(*photos[4:6])')
p.write_text(s,'utf8')
p=Path('check4.py')
s=p.read_text('utf8').replace('R4_','R4B_').replace('R4装门前','R4B装门前').replace('==14','==10')
s=s[:s.index('for prefix,b,angles')]+"""for prefix,b,angles in [(w,closed,[18,-18]),('R4_双开柜门总成',collections.Counter(),range(3,19,3))]:
 for t in angles:
  c=compare(prefix+'伸出'+str(t))
  print(prefix,t,c-b)
  assert not b-c and all(all(any(k in name for k in ['滑舌','手拧钮']) for name in names) for names,v in c-b)
for label,c0 in [('下插销手指',compare('R4_整机试装静态明细')),('下插销手指后段',closed)]:
 probe=compare(label)
 print(probe-c0)
 assert not c0-probe and sum((probe-c0).values())==1 and all('手拧钮' in str(names) for names,v in probe-c0)
for j in range(-18,19):assert not compare('局部'+str(j))
print('OK',sha(original))
"""
p.write_text(s,'utf8')

