from check3 import *
from order import rows,cost,ship
from html import escape
import zipfile
def link(url,title):return f'<a href="{escape(url)}">{escape(title)}</a>'
def table(cols,data):
 return '<table><thead><tr>'+''.join('<th>'+v+'</th>' for v in cols)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>' for row in data)+'</tbody></table>'
def gallery(*names):
 return '<div class="grid">'+''.join(f'<a href="{n}.png"><img src="{n}.png">{n.replace("R3_","")}</a>' for n in names)+'</div>'
photos=[w+'闭合',w+'开启','退销局部','伸销局部','退销侧面','伸销侧面']
html="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>双开柜门 R3 | 试装与采购</title>
<style>body{margin:auto;max-width:1140px;padding:3%;color:#19344a;font:16px/1.7 "Microsoft YaHei",sans-serif}header{border-top:7px solid #146858;padding-top:16px;letter-spacing:2px}h1,h2{line-height:1.4}h2{margin-top:38px;border-bottom:1px solid #abc;padding-bottom:8px}a{color:#096a84}aside{border-left:5px solid #df9241;background:#fff6e7;padding:12px 18px}table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:8px;text-align:left;vertical-align:top}th{background:#19344a;color:white}tr:nth-child(even){background:#edf4f7}.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;text-align:center}img,svg{display:block;width:100%}b{color:#116451}code{overflow-wrap:anywhere}@media print{tr,svg,.grid{break-inside:avoid}body{font-size:12px}th{color:black}}</style>
<header>TRAINNINGBOX　/　R3　/　SOLIDWORKS 2024　/　2026.12.22</header>
<h1>双开柜门　上下自锁分度销</h1>
<p><a href="TB_R3_整机试装.SLDASM">整机副本</a>　<a href="TB_R3_双开柜门总成.SLDASM">独立双门</a>　<a href="TB_R3_下槽局部验证.SLDASM">局部试装</a>　<a href="R3采购BOM.csv">采购 CSV</a>　<a href="#buy">淘宝清单</a>　<a href="#test">逐姿态记录</a></p>
<aside><strong>20 个整机姿态均未检出活动扇重叠。</strong> 原机已有 66 处，固定侧新增 24 处，均涉及原模型简化直槽。若实物为直槽，预置滑块无法照此安装。加工前核对实物槽腔、滑块装入路径和销端位置。</aside>"""
html+=gallery(*photos[:2])+"""
<h2>01　安装与操作</h2>
<p>单位 mm。门洞 875 × 575.4。每扇 428 × 563 × 25，直角拼接，竖料通长。左右缝各 6，中缝 7，上下各 6.2（按裸框计）。竖料 563 × 4，横料 378 × 4，净长 3764。按四段 1 m 可各切一长一短。透明 PMMA 390 × 525 × 6 共两片。端盖厚度、护角包边、板厚与开槽公差需实测。</p>
<p>面对柜门，先解开中间搭扣，打开右扇。将左扇上下两销拉回并旋转保持退销，再开左扇。关门按反序，确认两销均进入孔内再关右扇。整机和独立门以解扣退销状态保存，可拖动门框绕合页旋转。销与搭扣为固定姿态。局部总成保存为伸销。</p>
<p><b>上下镜像安装。</b> 上接收板固定在上横梁下槽，下接收板固定在下横梁上槽。托板装在门扇朝向对应横梁的槽内。两处销轴距左门中缝侧边 110，距门正面向内 48。四块板前沿与型材前面齐平。封框前从端部穿入滑块，已有柜体若端口封闭需拆角件。</p>
<h2>02　阶梯托板与接收板</h2>
<svg viewBox="0 0 980 305" xmlns="http://www.w3.org/2000/svg" style="background:#eff5f7">
<text x="30" y="30" font-weight="bold">上销中心剖面示意　向右为柜内　纵向放大</text>
<path fill="#b7c7d4" d="M55 52H305V94H55Z M55 218H305V273H55Z"/>
<text x="80" y="80">上横梁</text><text x="80" y="252">门扇上框</text>
<path fill="#52748e" d="M55 94H495V134H55Z M575 94H655V134H575Z"/>
<path fill="#138479" d="M55 218V178H355V154H482V244H355V218Z M588 154H655V244H588Z"/>
<path fill="#375467" d="M335 244H485V194H585V244H735V296H335Z"/>
<path fill="#eeaa40" d="M505 74H565V296H505Z"/>
<path stroke="#8c5013" stroke-dasharray="4" stroke-width="2" d="M491 194H579"/>
<text x="74" y="119" fill="white">接收板 2</text><text x="74" y="204" fill="white">前段 2</text><text x="370" y="188" fill="white">后段 4.5</text><text x="355" y="277" fill="white">分度销法兰</text>
<path fill="none" stroke="#52748e" d="M566 74H745 M656 144H745 M580 194H745 M656 244H745"/>
<text x="755" y="79">伸出端超出接收板 1</text><text x="755" y="149">两板最小名义间距 1</text><text x="755" y="199">退销端假定齐平导套</text><text x="755" y="249">相对门边内退 1.3</text></svg>
<p><a href="阶梯托板.dxf">阶梯托板 DXF</a>　<a href="下槽接收板.dxf">接收板 DXF</a>　两种各制 2 件，均为 304，外形 46 × 60。DXF 仅含外轮廓、通孔和攻丝底孔，须结合剖面与三维件加工。X 从图纸左边起，Y 从前沿向柜内，Z 从裸门边朝接收板为正。</p>
<table><tr><th>部位</th><th>加工要求</th></tr>
<tr><td>两板共用</td><td>前排 (8,12.5)、(38,12.5) 钻 Ø4.3，朝两板相对面沉 Ø8.3 × 90°。2 厚处理论锥深 2，按实际头径试沉，防止扩穿或冒头。</td></tr>
<tr><td>阶梯托板</td><td>5 厚毛坯双面铣。Y 0–30 保留 Z 0 至 2，Y 30–60 保留 Z −1.3 至 3.2。台阶距型材后缘 5。后排 (23,48) Ø10.6，(8,48)、(38,48) 钻 Ø3.3 后攻 M4×0.7 通牙。CAD 用 Ø4.02 包络让位，不能按此钻底孔。</td></tr>
<tr><td>接收板</td><td>全厚 2，(23,48) 钻 Ø8，入口去毛刺。上、下各一。每种毛坯 100 × 100 可并排取两件，先核板厚负差和切缝。</td></tr></table>
<p><b>M4 法兰固定。</b> 每销两颗 M4×10 沉头，含头修至约 8.9。按法兰 4.5 且头部齐平估算，名义旋入 4.4，原设计 1.5。实际下料长度取螺钉坐实后穿过法兰的有效距离加 4.4，需随沉头深度修整。用实物法兰试穿，背面露出约 4.4 后再装入托板，锁紧后丝端不得超出托板。螺纹倒角、端部不完整牙会减少实际啮合，须试拧并核验防松及抗拔。</p>

<p><a href="https://www.skijola.lt/katalogai/fiksavimo-kaisciai-ir-varztai.pdf#page=58">维奇目录</a>　<a href="https://rochehardware.com/vcn232-c-indexing-plunger/">VCN232-C 尺寸表</a>　自锁短款，法兰 40 × 18 × 4.5，孔距 30，导向凸台 Ø10 × 2.5，旋钮 Ø25，销径 6、行程 6。导套与旋钮细节简化。假定销退至凸台端面，退销外露 1.2，距接收板 3.0。伸销外露 7.2，穿过接收板后余 1.0。Ø8 孔的径向余量 1.0。</p>
<aside>上下两处均须实测。裸门缝减去 2 和 3.2 后才是板间净距。门下垂会减小下方净距，同时减小上方销的穿出量。名义余量各 1 mm，不含制造误差、松动或挠度。先用一组样件验证，确认两销能完全脱开、锁住且旋钮有手指操作空间。</aside>
<h2 id="test">03　整机与局部复测</h2>
<p>原柜体的 6.5 直槽与 8 只 M6 柜柱滑块形成 16 处重叠，与 4 只 M4 横梁滑块形成 8 处。闭合位对照装门前的零件名和体积，原有 66 处保留。每个姿态新增项均与闭合位一致，未发现与顶板、底板或另一扇门的新碰撞。整机闭合时另叠加两根伸出状态的销，新增的两处均为同一销两种位置相交，检查后已移除临时件。</p>
<p>以原购 2525 截面建立两段长 100 的型材，槽口 6.4，内宽 10.3，深 8.4，唇厚 1.7。预置块宽 10，颈宽 6，颈高 1.2，总高 4.5。槽腔总余量仅 0.3。上下共用同一组镜像结构，局部验证一组，从 0 到 6 每隔 0.5 取样，13 点均无实体重叠。滑块圆角、槽底过渡和螺纹简化。</p>"""
html+=gallery(*photos[2:])+"""
<p>整机角度从闭合向外量取。独立双门另测 (0,0)、(0,90)、(90,90)、(1.693,1.693)、(45,45)，均为零。检查采用离散角度，未做连续扫掠。搭扣解锁动作、弹簧与自锁内部、工具路径和承载未仿真。合页轴节、把手脚部、软角及端盖按简化外形建模。</p>
<p><a href="R3_整机试装运动.json">姿态与干涉明细</a>　<a href="R2装门前.json">本次装门前基线</a>　<a href="整机伸销叠加.json">伸销对照</a></p>"""
html+=table(['左扇 °','右扇 °','整机区域','M6 滑块','M4 滑块','活动扇'],map(counts,a))
html+=f"""<h2 id="buy">04　采购清单与淘宝链接</h2>
<p>共 18 项，材料 ¥{cost:.2f}，预计运费 ¥{ship:.2f}，合计 <b>¥{cost+ship:.2f}</b>。按整包采购，同链接螺丝合计一次运费。2026-12-22 页面显示有货、配送北京海淀，优惠、数量限制及合单运费以结算为准。未下单。两种板均为毛坯，切割、铣削、钻攻、修短及装配费用另计。</p>"""
html+=table(['位置','点击规格打开淘宝','采购量','单价','小计','运费','用量与适配'],[[r[0],link(r[8],r[1]),r[2]+r[3],*r[4:8]] for r in rows[1:]])
html+=f"""<h2>05　文件与版本</h2>
<p>独立双门含 {len(parts)} 种零件、{len(refs)} 个实例。独立包解压至空目录后打开 TB_R3_双开柜门总成.SLDASM。项目内整机副本共享原柜体零件，门扇沿用 R1 右扇和 R2 五金，请保留目录，不要在副本中修改共享零件。原机及 R1、R2 交付校验清单内的原生模型 SHA-256 均未变化。</p><code>{sha(original)}</code></html>"""
report=Path('R3试装与采购.html')
report.write_text(html,'utf8')
pack=Path('R3独立柜门.zip')
asm=[Path('TB_R3_'+i+'.SLDASM') for i in ['双开柜门总成','固定五金','左门扇','下槽局部验证']]+[Path(r1+'TB_右门扇.SLDASM')]
files=parts+asm+[Path('TB_R3_2525x100.SLDPRT'),Path('R3采购BOM.csv'),Path('下槽接收板.dxf'),Path('阶梯托板.dxf')]+[Path(n+'.png') for n in photos]+[Path(n+'.json') for n in [w+'运动',w+'静态明细','R2装门前','整机伸销叠加','R3_双开柜门总成运动']+['局部行程'+str(j) for j in range(13)]]
assert len(set(x.name for x in files))==len(files)
with zipfile.ZipFile(pack,'w',zipfile.ZIP_DEFLATED) as z:
 for p in files:z.write(p,p.name)
 z.writestr(report.name,html.replace('<a href="TB_R3_整机试装.SLDASM">整机副本</a>','整机副本另存于项目目录'))
with zipfile.ZipFile(pack) as z:
 assert not z.testzip()
 for p in files:assert hashlib.sha256(z.read(p.name)).hexdigest()==sha(p)
allfiles=files+[report,pack,Path('TB_R3_整机试装.SLDASM')]
Path('校验.json').write_text(json.dumps([[str(p.resolve()),p.stat().st_size,datetime.datetime.fromtimestamp(p.stat().st_mtime).isoformat(),sha(p)] for p in allfiles],ensure_ascii=False,indent=1),'utf8')
print('verified',len(allfiles),pack.stat().st_size)
