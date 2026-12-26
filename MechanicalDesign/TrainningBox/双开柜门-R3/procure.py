import json,zipfile,hashlib,datetime,collections
from pathlib import Path
def get(n):return json.loads(Path(n+'.json').read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def info(p):return [str(p.resolve()),p.stat().st_size,datetime.datetime.fromtimestamp(p.stat().st_mtime).isoformat(),sha(p)]
r1=Path('../双开柜门-R1')
def item(i,s):return f'https://item.taobao.com/item.htm?id={i}&skuId={s}'
rows=[('维奇 VCN232-C-6-6 自锁型','1只','15.00','5',571006015951,3722425864010),('304 板坯 100×100×2','1片，切两件','7.28','0',741793918144,5118221149196),('欧标 20 M4 预置滑块','100只装，用4只','2.40','0',745331101766,5138695816966),('M4×8 内六角沉头','50只装，用4只','1.97','3',691233972707,4911299964168),('M4×6 内六角沉头','50只装，用2只','1.97','同店合寄估算',691233972707,4911299964166)]
def table():
 return '<table><tr><th>点击商品进淘宝</th><th>数量</th><th>页面价 / 元</th><th>配送 / 元</th></tr>'+''.join(f'<tr><td><a href="{item(i,s)}">{n}</a></td><td>{q}</td><td>{v}</td><td>{f}</td></tr>' for n,q,v,f,i,s in rows)+'</table>'
def plate(m):
 s='<svg viewBox="0 0 320 358" width="47%"><text x="12" y="20">'+('门侧托板 · 俯视' if m else '接收板 · 仰视')+'</text><g transform="translate(42,45) scale(4.4)"><rect width="46" height="60" fill="#e5eff1" stroke="#214b61" stroke-width=".4"/>'
 for x,y,r in [(8,12.5,2.15),(38,12.5,2.15),(23,48,5.3 if m else 4)]+([(8,48,1.65),(38,48,1.65)] if m else []):
  s+=f'<circle cx="{x}" cy="{y}" r="{r}" fill="white" stroke="#214b61" stroke-width=".4"/>'
  if y==12.5:s+=f'<circle cx="{x}" cy="{y}" r="4.15" fill="none" stroke="#c16b2f" stroke-width=".4"/>'
 s+='</g><text x="48" y="38" font-size="12">靠柜外　46 mm</text><text x="256" y="104">12.5</text><text x="256" y="260">48</text><text x="256" y="310">60</text><text x="48" y="332">向柜内　'+('Ø10.6 + 2×M4' if m else 'Ø8 接收孔')+'</text></svg>'
 return s
p='R2_双开柜门总成';w='R2_整机试装'
refs=[Path(f) for a in ['R2_固定五金引用','R2_左门扇引用','../双开柜门-R1/右门扇引用'] for f in get(a)]
parts=sorted(set(refs))
asm=[Path('TB_'+n+'.SLDASM') for n in [p,'R2_固定五金','R2_左门扇']]+[r1/'TB_右门扇.SLDASM']
src=Path(get('基准')['source'])
assert sha(src)==get('../双开柜门-R1/基准')['sha']
for a in get('../双开柜门-R1/交付校验'):
 if a['path'].lower().endswith(('sldasm','sldprt')):assert sha(Path(a['path']))==a['sha256']
print('R1 unchanged',len(parts),len(refs))
pack=Path('R2独立柜门.zip')
with zipfile.ZipFile(pack,'w',zipfile.ZIP_DEFLATED) as z:
 for f in parts+asm+[Path('下槽接收板.dxf'),Path('门侧托板.dxf')]:z.write(f,f.name)
with zipfile.ZipFile(pack) as z:assert not z.testzip()
q=get(p+'运动')
print('independent',[(x['L'],x['R'],x['total']) for x in q])
assert all(x['total']==0 for x in q)
print('overlay',get('伸销极限叠加'))
a=get(w+'运动')
def norm(k):return collections.Counter((tuple(sorted(c['name'] for c in r['components'])),round(r['volume_m3']*1e9,3)) for r in k['interferences'] if not any('TB_' in c['name'] for c in r['components']))
assert norm(get(w+'静态明细'))==norm(get('../双开柜门-R1/原有干涉'))
def counts(r):
 hits=r['door']
 return [r['L'],r['R'],r['total'],sum('M6滑块' in str(s) for s in hits),sum('20M4滑块' in str(s) for s in hits),sum('左门扇' in str(s) or '右门扇' in str(s) for s in hits),sum('顶板' in str(s) for s in hits)]
print(list(map(counts,a)))

s=f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>上插销改版 R2 · 采购与试装</title>
<style>body{{max-width:1020px;margin:30px auto;padding:0 24px;font:15px/1.7 'Microsoft YaHei',sans-serif;color:#183447}}h1,h2{{line-height:1.4}}h2{{border-top:2px solid #127970;padding-top:16px;margin-top:28px}}b,a,small{{color:#076d67}}table{{width:100%;border-collapse:collapse}}td,th{{padding:5px 9px;border-bottom:1px solid #dce5e6;text-align:left}}th{{background:#15384b;color:white}}tr:nth-child(odd){{background:#f2f8f8}}aside{{padding:14px;background:#fff4dd;border-left:4px solid #d18a23}}img{{width:49%}}@media print{{tr,h2{{break-inside:avoid}}h2{{break-after:avoid}}}}</style>
<small>TRAINNINGBOX　 /　 上插销 R2　 /　 SOLIDWORKS 2024 SP3.1　 /　 mm</small>
<h1>上横梁下槽接收板与自锁分度销</h1>
<aside>上插销用维奇 VCN232-C-6-6。两块薄板均需加工，淘宝显示有货的是板坯、分度销和紧固件。下插销保留 R1 模型，原飞机插销的实际退销量与行程仍待实测。</aside>
<p><a href="TB_{p}.SLDASM">双开门总成</a>　<a href="TB_{w}.SLDASM">整机副本</a>　<a href="R2独立柜门.zip">独立装配包</a>　<a href="校验.json">文件核验</a></p>
<h2>01　实购规格与预算</h2>
{table()}
<p>淘宝页面均显示有货，可配送北京海淀。物料按页面优惠约 28.62 元，计入两店运费约 36.62 元。未下单，优惠和运费以结算为准，切割、攻牙和沉孔另计。较 R1 取消上方飞机插销与原配座，保留下方一套。</p>
<p><b>尺寸依据</b>　<a href="https://www.skijola.lt/katalogai/fiksavimo-kaisciai-ir-varztai.pdf#page=58">维奇型号目录</a> 与 <a href="https://rochehardware.com/vcn232-c-indexing-plunger/">VCN232-C 行程表</a> 对照淘宝自锁短款。销径名义 6，行程 6，导向凸台 Ø10 × 2.5，旋钮 Ø25，法兰 40 × 18 × 4.5，总长 37。法兰孔距 30，通孔 Ø4.3，沉孔 Ø8.3 × 90°。本次用商品图及目录核验标称尺寸，未拿到实物。导套外形、旋钮厚度、退回销头与凸台齐平为模型假设。</p>
<h2>02　加工及装配</h2>
{plate(False)}{plate(True)}
<p><a href="下槽接收板.dxf">固定接收板 DXF</a>　<a href="门侧托板.dxf">门侧托板 DXF</a>　图中尺寸单位为 mm，DXF 的 Y 正向指向柜内，矩形原点为前沿左角。两件均为 46 × 60 × 2，单张 100 × 100 可并排下料。前沿与型材正面齐平，板中心距左门中缝边 110。坐标从图中左上角向右、向柜内量取。注意 DXF 只含轮廓及孔，不含沉孔锥面和牙型。</p>
<p>在 (8,12.5)、(38,12.5) 开 Ø4.3，面向门缝一侧加工 90° 沉孔至 Ø8.3。固定板从下面沉，门侧从上面沉。接收孔 (23,48) Ø8。门侧同位置 Ø10.6 让凸台穿过，(8,48)、(38,48) 钻 Ø3.3 攻 M4 通牙。两块板各用两颗 M4×8 沉头螺钉与预置滑块固定，分度销由下方用两颗 M4×6 固定在门侧托板。</p>
<aside>板厚存在负偏差，先试加工。2 mm 板的沉孔已接近贯穿，须核实螺钉头径和齐平度。法兰螺钉名义啮合仅 1.5 mm，须核验有效牙数、抗拔与防松。若强度不足，应改用带螺纹加强的托板并重新复核。滑块须从端部预装，现有横梁端部可能要拆开。</aside>
<p>柜门顶部间隙 6.2。退销时凸台至接收板 6.2 − 2.5 − 2 = 1.7。接收孔单边余量 1。伸销后穿出接收板 2.5 + 6 − 6.2 = 2.3。销轴位于前表面后 48，避开原背槽。先开右门，向下拉出旋钮并旋转保持退回，再开左门。模型以退回状态保存，锁止端另做叠加检查。</p>"""
def compare(v):
 return collections.Counter((tuple(sorted(i['name'] for i in x['components'])),round(x['volume_m3']*1e9,4)) for x in v['interferences'])
before=get('R2装门前')
closed=get(w+'静态明细')
ext=get('整机伸销叠加')
delta=compare(ext)-compare(closed)
print('EXT',delta)
assert len(delta)==1 and all('自锁销及旋钮' in i for i in next(iter(delta))[0])
assert not compare(closed)-compare(ext)
assert len(a)==19 and all(counts(e)[2:]==[86,16,4,0,0] for e in a)
assert norm(before)==norm(closed)
assert all(get('局部行程'+str(j))['count']==0 for j in range(13))
assert all(get(z)['count']==0 for z in ['R2_左门扇自检','R2_固定五金自检','移除检测件后'])
photos=[w+'闭合',w+'开启','退销局部','伸销局部','退销侧面','伸销侧面']
def gallery(ns):return ''.join(f'<a href="{i}.png"><img src="{i}.png" alt="{i}"></a>' for i in ns)
s+=f"""<h2>03　SolidWorks 实体复测</h2>
<p>整机副本装门前为 66 个重叠区域，与装门后原有组件按名称、体积逐项对照。19 个姿态均未检出活动扇与其他零件相交。上版顶板的 9 个重叠区域已全部消除。原 CAD 将型材简化为 6.5 直槽，柜柱 8 只 M6 滑块产生 16 处重叠，上横梁新增 2 只 M4 滑块产生 4 处重叠。原 CAD 中仍有 86 个区域，不能写作整机零干涉。</p>
{gallery(photos[:2])}
<p><b>按原购截面复核</b>　另用两段 100 mm 型材按 <a href="{item(861228940075,5676505784303)}">原购 NSGB06-2525</a> 采购图的槽口 6.4、内宽 10.3、深 8.4 及唇厚 1.7 建模。M4 预置块按宽 10、颈宽 6、总高 4.5、颈高 1.2。槽口与滑块颈部名义总差 0.4，槽腔与滑块名义总差 0.3。滑块底角及型材斜面简化。0 至 6 mm 每 0.5 mm 检查一次，共 13 个位置，局部未检出实体干涉。仅适用于采购图 T 槽，实际直槽不能安装。</p>
{gallery(photos[2:])}
<p>上图左为退销、右为伸销。<a href="TB_R2_下槽局部验证.SLDASM">局部总成</a> 保存为伸出。整机与独立双门保存为退销，门扇可拖动。整机闭合时临时叠加伸销状态，唯一新增重叠为同一销的两个位置，随后移除检测件。未验证锁止机构内部、弹簧力、操作手指空间、柜门下垂、加工公差和连续扫掠。下插销外露量沿用 R1 的 7.5 mm 模型假设。</p>
<h2>04　逐姿态记录</h2><p>角度自闭合位向外，按正对柜门方向。统计为重叠区域数。<a href="{w}运动.json">原始变换及碰撞明细</a>　<a href="R2装门前.json">基线</a>　<a href="整机伸销叠加.json">伸销端点</a></p>
<table><tr><th>左°</th><th>右°</th><th>整机</th><th>M6 滑块</th><th>M4 滑块</th><th>活动扇</th><th>新增顶板</th></tr>"""
for e in a:s+='<tr>'+''.join(f'<td>{v}</td>' for v in counts(e))+'</tr>'
s+=f"""</table><p>独立柜门 5 个姿态均为 0 项。共 {len(parts)} 种零件、{len(refs)} 个实例。整机和独立柜门共享右扇及部分 R1 零件，勿移走原目录或在副本中编辑原零件。独立包可解压至空目录打开 TB_R2_双开柜门总成.SLDASM。原整机与 R1 交付的原生 CAD 文件哈希均未变化。</p></html>"""
Path('上插销复核.html').write_text(s,'utf8')
files=parts+asm+[Path('TB_'+w+'.SLDASM'),Path('TB_R2_下槽局部验证.SLDASM'),Path('TB_2525x100.SLDPRT'),Path('上插销复核.html'),Path('下槽接收板.dxf'),Path('门侧托板.dxf')]+[Path(i+'.png') for i in photos]
with zipfile.ZipFile(pack,'a',zipfile.ZIP_DEFLATED) as z:
 for f in files[len(parts)+len(asm)+1:]:
  if f.suffix=='.html':continue
  if f.name not in z.namelist():z.write(f,f.name)
 for f in [w+'运动.json','R2装门前.json','整机伸销叠加.json']:z.write(f)
 z.writestr('上插销复核.html',s.replace('<a href="TB_R2_整机试装.SLDASM">整机副本</a>','整机副本保存在原项目').replace('<a href="R2独立柜门.zip">独立装配包</a>','').replace('<a href="校验.json">文件核验</a>',''))
with zipfile.ZipFile(pack) as z:assert not z.testzip()
Path('校验.json').write_text(json.dumps([info(i) for i in files+[pack]],ensure_ascii=False,indent=1),'utf8')
for f in [asm[0],Path('TB_'+w+'.SLDASM'),Path('TB_R2_下槽局部验证.SLDASM'),pack,Path('上插销复核.html')]:print(info(f))
