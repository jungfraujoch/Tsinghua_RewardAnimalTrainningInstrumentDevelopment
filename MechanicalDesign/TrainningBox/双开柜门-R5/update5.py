from pathlib import Path
p=Path('package5.py')
s=p.read_text('utf-8-sig').replace(" for n in [a,b]:"," final='R5B_整机定版'\n for n in [a,b]:\n  y=final if n==b else n").replace("read(n+'树')","read(y+'树')").replace("'预览/'+n","'预览/'+y").replace("read(n+'复位')","read(y+'复位')").replace(",'手指9','手指-9'","").replace("'TB_'+b+","'TB_'+final+")
p.write_text(s,'utf8')
p=Path('R5B说明.txt')
s=p.read_text('utf-8-sig').replace('TB_R5B_整机副本.SLDASM','TB_R5B_整机定版.SLDASM').replace('用 44×62×55 操作空间块分两段检查，手指与推钮接触为预期。临时件检查后已移除。','临时块插入失败，改用覆盖全行程的 44×80×55 操作空间与各零件外包框比较，含推钮。未做真人试握。定版由已保存的整机副本复制，核对全部未压缩引用、复位干涉后保存。')
p.write_text(s,'utf-8-sig')
