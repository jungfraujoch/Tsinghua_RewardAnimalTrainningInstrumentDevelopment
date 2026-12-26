import json,hashlib,datetime,zipfile,collections,html,csv
from pathlib import Path
def read(n):return json.loads(Path(n+'.json').read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def info(p):return dict(path=str(p.resolve()),bytes=p.stat().st_size,modified=datetime.datetime.fromtimestamp(p.stat().st_mtime).isoformat(),sha256=sha(p))
source=Path(read('基准')['source'])
assert sha(source)==read('基准')['sha']
p='双开柜门总成'
w='整机_柜门试装'
a,b=read(p+'运动'),read(w+'运动')
def count(r):
 return sum(any('左门扇' in c or '右门扇' in c for c in x) for x,v in r['door'])
def table(records):
 t='<table><tr><th>左扇角度</th><th>右扇角度</th><th>全部记录</th><th>含柜门组件</th><th>涉及活动门扇</th></tr>'
 for r in records:t+=f"<tr><td>{r['L']}°</td><td>{r['R']}°</td><td>{r['total']}</td><td>{len(r['door'])}</td><td>{count(r)}</td></tr>"
 return t+'</table>'
def groups(r):
 t='<table><tr><th>零件对</th><th>重叠区域数</th><th>合计体积 mm³</th></tr>'
 g=collections.defaultdict(list)
 for x,v in r['door']:g[' × '.join(sorted(x))].append(v)
 for k,v in sorted(g.items()):t+=f'<tr><td>{html.escape(k)}</td><td>{len(v)}</td><td>{sum(v):.3f}</td></tr>'
 return t+'</table>'
def old(r):
 return collections.Counter((tuple(sorted(i['name'] for i in z['components'])),round(z['volume_m3']*1e9,3)) for z in r['interferences'] if not any('TB_' in i['name'] for i in z['components']))
assert old(read('原有干涉'))==old(read(w+'静态明细'))
print('moves',[(r['L'],r['R'],r['total'],count(r)) for r in b])
assert all(r['total']==0 for r in a)
assert not any(count(r) for r in b)
assert all(len(r['door'])==25 for r in b)
assert len(b)==14 and len(a)==5
assert all(not v['error'] for v in read(p)['features'])
assert len([v for v in read(p)['features'] if v['type'] in ['MateCoincident','MateConcentric']])==4
refs=[Path(j) for name in ('左门扇','右门扇','固定五金C') for j in read(name+'引用')]
parts=sorted(set(refs))
assemblies=[Path('TB_'+i+'.SLDASM') for i in (p,'左门扇','右门扇','固定五金C',w)]
assert all(f.is_file() for f in parts+assemblies)
print(len(parts),len(refs))
photos=[p+'闭合',p+'开启',w+'闭合',w+'开启']
s=f"""<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><title>双开柜门｜试装复核</title>
<style>body{{max-width:1060px;margin:38px auto;padding:0 24px;color:#203647;font:15px/1.7 'Microsoft YaHei',sans-serif}}h2{{margin:28px 0 12px;border-top:2px solid #157769;padding-top:12px}}h1{{margin:4px 0 12px}}b,a,small{{color:#086d67}}aside{{background:#fff3df;border-left:4px solid #c57527;padding:15px}}img{{width:49%}}table{{width:100%;border-collapse:collapse;font-size:14px}}td,th{{text-align:left;border-bottom:1px solid #d5dfe4;padding:5px 10px}}th{{background:#173849;color:white}}tr:nth-child(odd){{background:#f3f7f8}}code{{overflow-wrap:anywhere}}@media print{{h2{{break-after:avoid}}tr{{break-inside:avoid}}}}</style>
<small>TRAINNINGBOX　 /　 SOLIDWORKS 2024 SP3.1　 /　 尺寸单位 mm</small>
<h1>双开柜门 · 整机试装复核</h1>
<aside><strong>暂缓加工上插销安装位。</strong> 退销、解扣状态下，14 个整机姿态均未发现门扇运动件重叠。固定侧仍有 25 个重叠区域，涉及上插销座和柜柱滑块。不可据此认定整机无干涉。</aside>
<p><a href="TB_{p}.SLDASM">独立双门</a>　<a href="TB_{w}.SLDASM">整机副本</a>　<a href="柜门总成_独立包.zip">独立包</a>　<a href="交付校验.json">文件校验</a>　<a href="../柜门采购核验/下料与采购.html">采购规格及链接</a></p>
<p>以正对柜门为准，左扇带上下插销，右扇先开。每扇用同心和端面重合配合保留一个转动自由度。拖动时选门框，固定侧五金不动。未设角度限位。整机副本直接引用相同的三个子装配体，便于独立拖动。副本仍共享原柜体零件，勿在副本里编辑原零件。</p>
{''.join(f'<a href="{n}.png"><img src="{n}.png"></a>' for n in photos)}
<h2>01　试装发现</h2>
<p><b>上插销座</b>　对应亚克力顶板1-4-5 与 TB_插销座-2。顶板厚 5，前边缘到 Y = −343.5，伸入上横梁背槽 6。顶板 Z = −628.4 至 −623.4，与槽中线 −625.9 重合。座体、两颗 M5×10 和两只螺母合计 9 个重叠区域。建议改为从横梁下槽固定的薄接收板，另核沉头、销孔及手指空间。该替代方案尚未建模。顶板和横梁均未开孔或切除。</p>
<svg viewBox="0 0 960 450" style="width:100%;background:#f4f7f8" aria-label="上插销中心剖面，红色表示干涉">
<text x="26" y="30" font-weight="bold">上插销中心剖面　｜　左为柜外，右为柜内，省略无关槽口</text>
<path d="M100 55H350V138.25H265V196.75H350V280H100Z" fill="#c4d0d8" stroke="#536e7b"/>
<rect x="290" y="145" width="630" height="45" fill="#a2d9d9" stroke="#408987"/>
<rect x="350" y="104.5" width="30" height="126" fill="#e5af50" stroke="#a27529"/>
<rect x="510" y="104.5" width="20" height="126" fill="#e5af50" stroke="#a27529"/>
<path d="M350 145h30v45h-30Z M510 145h20v45h-20Z" fill="#c4372f"/>
<path d="M365 166L450 74H605" stroke="#c4372f" stroke-width="2" fill="none"/>
<text x="613" y="79" fill="#ac2621">座体穿过顶板，红色为重叠区</text>
<text x="121" y="96">上横梁 25 × 25</text><text x="621" y="174">5 mm 亚克力顶板</text>
<path d="M290 198v42m60-7h-60" stroke="#173849"/><text x="126" y="240">顶板入槽 6 mm</text>
<rect x="100" y="335.8" width="250" height="95" fill="#c4d0d8" stroke="#536e7b"/>
<text x="130" y="392">门扇上横梁</text>
<rect x="405" y="299.8" width="80" height="67.5" fill="#788995"/>
<rect x="350" y="367.3" width="160" height="62.7" fill="#e5af50" stroke="#a27529"/>
<path d="M346 280H580M485 299.8H580M570 280V299.8" stroke="#173849" fill="none"/>
<text x="594" y="296">销头与横梁高度差 2.2 mm</text>
<text x="594" y="335">退回外露量按 7.5 mm 估算</text>
<text x="594" y="391">黄色为插销本体与接收座</text>
<text x="594" y="415">两侧安装螺钉位于剖面外</text></svg>
<p><b>合页滑块</b>　8 只固定侧 M6 滑块在原 6.5 直槽两唇产生 16 个区域。若实物为直槽则不能使用。原购 T 槽图口宽 6.4、腔宽 10.3、深 8.4，10 宽滑块名义总余量 0.3。门扇侧滑块贴合槽唇后无重叠，原柜柱还须核实槽型和端部装入路径。直槽中 M5 螺母即使不碰也不能据此认定可以夹紧。</p>
<p><b>退销空间</b>　首轮按外露 11 模拟，上下销头均在约 1° 至 5° 碰横梁。现以外露 7.5 作为实物验收目标，销头距门边越出 4，距横梁尚余 2.2。按本体孔线至销头 16.5、伸出后至少 29.2 测算，有效行程至少 12.7，前提是仍采用原接收座。实物未确认。下单前需确认实际销头直径、收回及伸出长度、锁座孔尺寸，并按到货实测复核。<a href="开合记录.json">初轮记录（按建模轴标识左右）</a></p>
<h2>02　安全间隙及核验边界</h2>
<p>门洞 875 × 575.4。门框 428 × 563 两扇，竖梁 563、横梁 378 各 4 根，亚克力 390 × 525 × 6 两片。边缝 6，中缝 7，裸框上下 6.2。假设端盖厚 2、软角修边后外伸 2，端部剩 2.2。按转轴前伸 5.8 和软角包络，双开 1.69° 附近中间保守余量约 2.62。未计公差、下垂或弹性变形。</p>
<p>合页按亮银 4847A 商品图建模，外形 47.5 × 47，厚 3.8，孔距 31 × 30，通孔 Ø6.5，90° 沉孔 Ø12.8，轴套 Ø10.6。五节分配、轴芯直径和连接片轮廓简化。银拉手孔距 90，外宽 18、高 36，脚形及 M5×14 为估算。搭扣按 48 × 48、孔距 37、两槽中心距 32 建安装包络，拨片以解扣状态固定。背板 65 × 65 × 2.8，臂宽 18。回弹插销、弹簧、扣座、端盖、软角、型材内腔过渡及紧固件局部均有简化，螺纹按光孔包络。未模拟锁止行程、弹簧、载荷和装配工具。不得据此作为加工图或使用默认密度核算承载。</p>
<h2>03　整机副本 · 分角度检测</h2>
<p>SolidWorks 干涉检查排除重合面。原始副本装门前有 66 个区域。最终副本加载提示 32（NeedsRegen），已执行重建，未发现未加载且未压缩的组件。闭合时原有区域按零件名和体积（取至 0.001 mm³）逐项匹配。以下计数按体积区域，同一零件对可能有多个区域。离散姿态取样不覆盖连续扫掠。原整机中机械臂上方可见的悬空件未调整。<a href="{w}运动.json">逐姿态变换与新增明细</a>　<a href="原有干涉.json">原有干涉</a></p>
{table(b)}<h2>04　闭合时新增重叠明细</h2>{groups(b[0])}
<h2>05　独立双门 · 分角度检测</h2>{table(a)}
<p>独立包包含 {len(parts)} 种零件、{len(refs)} 个零件实例和 4 个装配文件。单独解压至空目录打开 TB_双开柜门总成.SLDASM。整机试装副本保留在项目目录。</p>
<p>本次交付文件以本页及独立包为准。目录中左门、右门、B、C 和早期试装文件为中间验证版本，固定五金C仍为最终引用，不能删除。原整机 SHA-256 前后一致　<code>{sha(source)}</code></p></html>"""
Path('试装复核.html').write_text(s,'utf8')
pack=Path('柜门总成_独立包.zip')
with zipfile.ZipFile(pack,'w',zipfile.ZIP_DEFLATED) as z:
 for f in parts+assemblies[:-1]:z.write(f,f.name)
with zipfile.ZipFile(pack) as z:assert z.testzip() is None
artifacts=parts+assemblies+[pack,Path('试装复核.html')]+[Path(x+'.png') for x in photos]
Path('交付校验.json').write_text(json.dumps([info(f) for f in artifacts],ensure_ascii=False,indent=1),'utf8')
for f in [assemblies[0],assemblies[-1],pack,Path('试装复核.html')]:print(info(f))
