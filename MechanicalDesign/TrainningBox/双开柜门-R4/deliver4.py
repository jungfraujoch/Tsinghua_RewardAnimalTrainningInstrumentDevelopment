from check4 import *
from bom4 import rows,cost,ship
from html import escape
import zipfile
def link(url,title):return f'<a href="{escape(url)}">{escape(title)}</a>'
def table(cols,data):
 return '<table><thead><tr>'+''.join('<th>'+v+'</th>' for v in cols)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>' for row in data)+'</tbody></table>'
def gallery(*names):
 return '<div class="grid">'+''.join(f'<a href="{n}.png"><img src="{n}.png">{n.replace("R4B_","")}</a>' for n in names)+'</div>'

photos=[w+'闭合',w+'开启','R4B_双开柜门总成正视','R4B_双开柜门总成开启','退回','锁入','退到底']
html="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>外置定位插销 R4 · 试装与采购</title>
<style>body{max-width:1120px;margin:30px auto;padding:0 3%;font:16px/1.75 "Microsoft YaHei",sans-serif;color:#183247}header{padding-top:16px;border-top:7px solid #087562;letter-spacing:2px}a{color:#026891}h2{margin-top:38px;border-bottom:1px solid #acbdc7}aside{background:#fff4df;padding:14px 20px;border-left:6px solid #bd661b}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:8px;text-align:left;vertical-align:top}th{background:#183247;color:white}tr:nth-child(even){background:#edf4f7}.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;text-align:center}img,svg{display:block;width:100%}code{overflow-wrap:anywhere}b{color:#096f60}@media print{tr,svg,.grid{break-inside:avoid}body{font-size:12px}th{color:black}}</style>
<header>TRAINNINGBOX　 /　 R4　 /　 SOLIDWORKS 2024　 /　 mm</header>
<h1>双开柜门　外置定位插销</h1>
<p><a href="TB_R4B_整机试装.SLDASM">整机副本</a>　<a href="TB_R4B_双开柜门总成.SLDASM">独立双门</a>　<a href="TB_R4_下插销局部.SLDASM">下插销局部</a>　<a href="#buy">淘宝采购</a>　<a href="R4采购BOM.csv">CSV</a>　<a href="#verify">干涉记录</a></p>
<aside>按银白欧标20弹片定位插销试装。实物放行条件为竖装退回能锁住、松手不滑落、上下都能顺利进退。卖家确认弧形金属片定位，前后各可伸出 18，总行程 36。门扇开启检查以滑舌与导轨端面齐平为退销位。</aside>
<h2>01　选型依据</h2>
<p><a href="https://item.taobao.com/item.htm?id=962583574486&amp;skuId=5898413712191">杭州誉华原飞机插销</a>　商品图标注本体 44、高 45、孔距 30、安装孔 Ø5、拉环孔 Ø14、扣座 44 × 14，附 M5×10 与欧标20 T母。图中 12 标注未明确为轴向行程。两安装槽中心距 31.2。若扣座居中，入口距本体孔线 24.2，销头伸出须越过入口，退回须完全脱离。2026-12-22 22:06、22:08，杭州誉华在旺旺回复松手会回弹，未测试行程。本次排除该款。原 R1 中的退回外露 7.5 为假设，不作为订货依据。</p>
<p><a href="https://item.taobao.com/item.htm?id=1019553707123&amp;skuId=6197004351051">华达五金店 · YHT 宇昊通银白款</a>　6063-T5 铝，导轨 78 × 18 × 7.5，孔距 56，端距 11，M4 沉孔。图示扣座尺寸 20，滑舌延伸 18。商品称用于 2020，本机 2525 按槽型及孔位试配。华达五金店旺旺 22:06 确认背面弧形铁片保持位置，需用手推动，无需拧紧。22:07 确认滑片 78、总行程 36、扣座沿滑动方向长 20，22:08 补充孔中心距端面 10。以上为店铺答复，未实测。</p>
<p>模型假设扣座宽 18，轨底厚 3，滑舌最大宽 11，推钮 Ø14、高 10、距滑舌尾端 10。导槽、限位、螺纹、推钮及 T 母均有简化。推钮在尾端，沿导轨滑动。模型树中“手拧钮”是早期文件名，按推钮操作，无旋拧动作。未模拟锁紧力、弹簧、疲劳和磨损。</p>
<h2>02　安装尺寸与动作</h2>
<p>门洞 875 × 575.4。每扇 428 × 563 × 25，横料夹于通长竖料之间。左右侧缝各 6、中缝 7、上下裸框缝各 6.2。框料 563 × 4、378 × 4，净长 3764。6 厚透明亚克力 390 × 525 共两片。</p>
<p>面对柜门，以左扇靠中缝的竖料正面槽为轴线，距左门自由边 12.5。上、下导轨分别从裸铝端面向门内退 2，螺孔距相应端面 13 和 69。扣座装在柜体上、下横梁的正面槽，孔中心距门扇相应端面向外 18.7，与导轨对中。保留原把手、合页、背角板、护角和中间搭扣。装配时先确认端盖与软角不高出滑舌通道，移开滑舌露出沉孔后装螺丝，头部不得凸出。</p>
<svg viewBox="0 0 980 354" xmlns="http://www.w3.org/2000/svg" style="background:#eff5f7">
<text x="25" y="31" font-weight="bold">下插销正视示意　上销镜像安装　尺寸以裸铝端面为基准</text>
<path fill="#c0ced6" d="M105 49h62.5v200H105z M20 264.5h270V327H20z"/>
<rect x="114" y="49" width="45" height="195" fill="#17675e"/><rect x="114" y="270.75" width="45" height="50" fill="#17675e"/>
<rect x="123" y="94" width="27" height="195" fill="#eda935"/>
<g fill="#263c51"><circle cx="136.5" cy="119" r="17.5"/><circle cx="136.5" cy="76.5" r="5"/><circle cx="136.5" cy="216.5" r="5"/><circle cx="136.5" cy="295.75" r="5"/></g>
<path fill="none" stroke="#546e81" d="M143 76.5H338 M155 119H338 M143 216.5H338 M168 249H338 M160 270.75H338 M143 295.75H338"/>
<text x="350" y="82">上孔 69</text><text x="350" y="124">锁入位推钮中心 52（估算）</text><text x="350" y="222">下孔 13</text><text x="350" y="253">裸门下端 0</text><text x="350" y="277">扣座入口 −8.7</text><text x="350" y="302">扣座中心 −18.7</text>
<g fill="#15334a"><text x="650" y="80">裸框缝　6.2</text><text x="650" y="113">扣座内缩　2.5</text><text x="650" y="146">导轨退让　2.0</text><text x="650" y="179">两件端面距离　10.7</text><text x="650" y="212">滑舌伸出　18.0</text><text x="650" y="245" font-weight="bold">名义扣入　7.3</text></g></svg>
<p>若扣座实际入口到孔中心的距离为 b，则导轨至入口距离 D = 2 + 18.7 − b。两端实测均以导轨端面为基准。退回残留必须小于 D，伸出必须大于 D。建议样件留至少 2 退让和 5 扣入，按 b = 10 时即退回 ≤ 8.7、伸出 ≥ 15.7，二者均须满足。该余量为本方案试配目标。双门总成与整机保存为退回，局部保存为伸出。先解搭扣，开右门，上销下推、下销上推至滑舌与轨端齐平，确认停止后保持，开左门。关闭时按反序操作。</p>"""
html+=gallery(*photos[2:4])+gallery(*photos[4:6])

html+="""<h2 id="verify">03　试装与操作空间</h2>
<p>交付版 R4B 的插销 6 只 T 母均转至夹持方向，10 长边横跨槽。导轨端与柜框扣座分别用两颗和一颗 M4×8，先核实螺母能在实物槽中旋转或从端部预置。柜体原简化 CAD 槽口 6.5、无槽肩，T 母不能按此截面实际夹紧。按原购 25×25 槽口 6.4、腔宽 10.3、唇厚 1.7、深 8.4 重建两段型材，名义 10 宽 T 母总余量 0.3，每侧可压住槽唇 1.8。实物螺母外形、转入过程及锁紧力待验。</p>
<p>独立双门 5 姿态无干涉。整机装门前 66 处原有重叠在闭合位按零件名称和体积逐项保留。整机 10 个姿态的新增项全部一致，为 8 只 M6 合页滑块的 16 个区域和 2 只 M4 扣座 T 母的 4 个区域。活动门扇在各采样点均未与其他零件重叠。检查为离散取样，未验证连续扫掠、受力变形或操作工具。</p>"""
html+=gallery(*photos[:2])
html+=table(['左扇 °','右扇 °','整机区域','M6 滑块','M4 扣座螺母','活动扇'],map(counts,a))
html+="""
<p>局部按下销实际方向从完全后退 −18 到完全伸出 +18，每 1 mm 检查一处，37 处均无实体相交。整机闭门时将上下销在 +18 与 −18 的位置分别叠加检查，增加的重叠仅来自同一滑片的两个位置。移除临时件后恢复原计数。<a href="退到底.png">查看退到底</a>。局部只表示两段正交槽和插销，端盖、加强板、护角、把手与搭扣见整机。</p>
<p><b>下销操作空间</b>　推钮中心假定在舌尾向内 10。以门框下端为零，锁入、齐平、退到底分别为 52、70、88。两次使用 44 宽 × 62 高 × 55 深的检查块，中心分别高出门下端 61、79，覆盖推钮整个移动区及四周 22 的指尖半径。从门正面外 8 到 63 检查，除目标推钮外，未碰到其他零件。检查块按轴向直进模拟，不代表手掌、手套、捏持力度或两扇任意角度下的手势。PLATFORM</p>
<p><a href="R4B_整机试装运动.json">整机角度和变换</a>　<a href="R4B装门前.json">装门前</a>　<a href="下插销手指前段.json">手指前段</a>　<a href="下插销手指后段.json">手指后段</a>　<a href="B下方零件.json">下方包围盒</a></p>"""
html+=f"""<h2 id="buy">04　采购与用量</h2><p>共 13 项，物料 ¥{cost:.2f}，预估运费 ¥{ship:.2f}，合计 <b>¥{cost+ship:.2f}</b>。新插销 2026-12-22 选择 2 套显示有货，江苏苏州至北京海淀免运费。另 12 项沿用当日 R3 核验。未下单，实际优惠、运费及库存以结算为准。未含型材切割、钻孔攻丝和面板加工。无需 R3 阶梯托板、接收板、分度销及其单购紧固件。</p>"""
html+=table(['位置','点击规格打开淘宝','采购量','单价','小计','运费','用量与适配'],[[r[0],link(r[8],r[1]),str(r[2])+r[3],*r[4:8]] for r in rows[1:]])
html+=f"""<h2>05　文件与版本</h2><p>独立双门含 {len(parts)} 种零件、{len(refs)} 个实例。独立包解压至空目录后打开 TB_R4B_双开柜门总成.SLDASM。使用 R4B 总成，未带 B 的 R4 整机和双门为装入方向检查用的中间版本。局部总成以伸出位保存。项目内整机副本共享柜体和以往版本的部分零件，勿修改共享件或移走原目录。R1 至 R3 清单内原生模型及原整机哈希已比较。原整机 SHA-256</p><code>{sha(original)}</code></html>"""
report=Path('R4试装与采购.html')
html=html.replace('PLATFORM',Path('平台.txt').read_text('utf-8-sig'))
html=html.replace('<h2 id="verify">',Path('实测.html').read_text('utf-8-sig')+'<h2 id="verify">')
report.write_text(html,'utf8')
pack=Path('R4B独立柜门.zip')
asm=[Path('TB_R4B_'+i+'.SLDASM') for i in ['双开柜门总成','固定五金','左门扇']]+[Path(r1+'TB_右门扇.SLDASM'),Path('TB_R4_下插销局部.SLDASM')]
evidence=[w+'运动',w+'静态明细',w+'伸出18',w+'伸出-18',w+'复位','R4B装门前','下插销手指前段','下插销手指后段','B下方零件','R4B_双开柜门总成运动','R4B_固定五金螺母方向','R4B_左门扇螺母方向']+['局部'+str(j) for j in range(-18,19)]
files=parts+asm+[Path('TB_R4_2525x100.SLDPRT'),Path('R4采购BOM.csv')]+[Path(n+'.png') for n in photos]+[Path(n+'.json') for n in evidence]

assert len(set(x.name for x in files))==len(files)
with zipfile.ZipFile(pack,'w',zipfile.ZIP_DEFLATED) as z:
 for p in files:z.write(p,p.name)
 z.writestr(report.name,html.replace('<a href="TB_R4B_整机试装.SLDASM">整机副本</a>','整机副本另存于项目目录'))
with zipfile.ZipFile(pack) as z:
 assert not z.testzip()
 for p in files:assert hashlib.sha256(z.read(p.name)).hexdigest()==sha(p)
allfiles=files+[report,pack,Path('TB_R4B_整机试装.SLDASM')]
Path('校验.json').write_text(json.dumps([[str(p.resolve()),p.stat().st_size,datetime.datetime.fromtimestamp(p.stat().st_mtime).isoformat(),sha(p)] for p in allfiles],ensure_ascii=False,indent=1),'utf8')
print('verified',len(allfiles),pack.stat().st_size)



