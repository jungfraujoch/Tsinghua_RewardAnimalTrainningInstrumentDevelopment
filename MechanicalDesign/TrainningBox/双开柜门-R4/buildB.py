from pathlib import Path
s=Path('fit4.py').read_text('utf8')
for k in ['双开柜门总成','整机试装','固定五金','左门扇']:
 s=s.replace('R4_'+k,'R4B_'+k)
s=s.replace("R4装门前","R4B装门前").replace("dump('下方零件'","dump('B下方零件'").replace("  checkprobes([('R4_手指空间',(16,-370.5,-105.2),A)],'下插销手指')","  checkprobes([('R4_手指空间',(16,-370.5,-123.2),A)],'下插销手指后段')").replace("([18] if whole else [3,6,9,12,15,18])","([18,-18] if whole else [])")
s=s.replace('(0,45),','').replace('(1,90),','').replace('(10,90),','').replace('(45,90),','')
s=s.replace('  preload()','  preload()')
Path('fitB.py').write_text(s,'utf8')

