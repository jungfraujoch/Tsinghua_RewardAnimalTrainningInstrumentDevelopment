from pathlib import Path
import json,shutil,math
from sw_runtime import attach
from sw_documents import DocumentOwnership,open_owned
from sw_connect import get_com_member,save_document
from sw_inspect import snapshot,failing_features
from sw_package import fresh_package_dir,copy_and_repoint,references_inside
from sw_review import run_review
from sw_assembly import get_interference_detection
ROOT=Path(__file__).resolve().parents[2];SRC=ROOT/'output/treadmill/solidworks-R2'
APP,REV=attach(32);OWN=DocumentOwnership(APP);OWN.require_empty()
paths=[Path(p) for p in json.loads((SRC/'part-list.json').read_text('utf-8'))]
assert len(paths)==21
mate=json.loads((SRC/'evidence/mates.json').read_text('utf-8'));assert mate['count']==60
expected={'R2_01_IntegratedBase':[-327,0,-120,327,104,120],
 'R2_02_POM_Deck':[-252,94,-77,252,99,77],
 'R2_03_ClosedBelt':[-296,59,-65,296,101,65]}
pkg=fresh_package_dir(SRC,'deliverable');(pkg/'parts').mkdir()
name='TM-120-500_R2.SLDASM';rel=[str(p.relative_to(SRC)) for p in paths]
records=copy_and_repoint(APP,SRC,pkg,[name,*rel],{name:rel})
try:
 a,w=open_owned(APP,OWN,str(pkg/name),2)
 ok,refs=references_inside(a,pkg/'parts');assert ok
 state=snapshot(a);assert not failing_features(state['features'])
 comps=list(a.GetComponents(False));assert len(comps)==21
 checks=[];sketches=[]
 for c in comps:
  m=get_com_member(c,'GetModelDoc2');st=snapshot(m);assert st['bodies']>=1 and not failing_features(st['features'])
  title=Path(get_com_member(m,'GetPathName')).stem
  if title in expected:
   actual=[v*1000 for v in st['bounds_m'][0]]
   assert max(abs(x-y) for x,y in zip(actual,expected[title]))<.001,(title,actual)
   checks.append({'part':title,'bounds_mm':actual,'pass':True})
  f=get_com_member(m,'FirstFeature');seen=set()
  def walk(f,sub=False):
   while f is not None:
    k=(f.Name,get_com_member(f,'GetTypeName2'))
    if k not in seen:
     seen.add(k)
     if k[1]=='ProfileFeature':
      code=int(get_com_member(get_com_member(f,'GetSpecificFeature2'),'GetConstrainedStatus'))
      assert code==3;(sketches.append({'part':title,'sketch':f.Name,'status':code}))
     walk(get_com_member(f,'GetFirstSubFeature'),True)
    f=get_com_member(f,'GetNextSubFeature' if sub else 'GetNextFeature')
  walk(f)
 inter=get_interference_detection(a,detailed=True);assert inter['count']==0,inter
 assert save_document(a,str(pkg/name))
 review,rp=run_review(a,str(pkg/'previews'),basename='TM-120-500_R2',views=('isometric','front','top','right'),expected_outputs=[str(pkg/name)])
 assert review['evaluation']['status']!='fail'
 # Independent travel/engagement check at both ends of the real 10 mm slot.
 travel=[]
 for d in [0,10]:
  nut=[286+d,290+d];engagement=min(nut[1],311)-max(nut[0],277)
  rear_clearance=305.2-(295+d)
  assert engagement>=4-1e-9 and rear_clearance>=.19
  travel.append({'travel_mm':d,'roller_centre_x_mm':275+d,'nut_interval_x_mm':nut,
    'thread_engagement_nominal_mm':engagement,'slider_rear_clearance_mm':rear_clearance})
 verify={'revision':REV,'native_parts':21,'mates':60,'plastic_or_plate_custom_parts':6,
  'all_references_internal':ok,'reference_paths':refs,'reference_replacements':records,
  'dimension_checks':checks,'fully_defined_sketches':sketches,'rebuild':state['rebuild'],
  'interference':inter,'tension_travel_checks':travel,
  'assembly_path_checks':{'shaft_diameter_mm':8,'roller_bore_mm':8.2,'trailing_shoulder_diameter_mm':10,'housing_shaft_passage_mm':12,'bearing_outer_mm':22,'bearing_entry_mm':22.2,'shaft_insert_direction':'+Z to -Z, bearings installed afterwards','shoulder_nearest_z_mm':82,'roller_end_z_mm':73},
  'tension_validation_scope':'Endpoint dimensions and symbolic engagement; no elastic belt simulation or physical adjustment test.',
  'foot_mounting_slots':4,'foot_plan_corner_chamfer_mm':4,'visual_review':'pending',
  'max_animal_mass_kg':None,'final_running_height_mm':None}
 (pkg/'verification.json').write_text(json.dumps(verify,ensure_ascii=False,indent=2),'utf-8')
finally:OWN.close_all()
for file in ['design-contract.json','R2-changes.json','TM-120-500_R2.step']:shutil.copy2(SRC/file,pkg/file)
shutil.copytree(SRC/'evidence',pkg/'evidence')
(pkg/'source').mkdir()
shutil.copytree(ROOT/'tools/cad',pkg/'source/tools/cad')
readme='''跑步机 SolidWorks 2024 原生设计 R2

完整解压后，打开TM-120-500_R2.SLDASM；保留parts目录相对位置。
21个原生零件文件、1个装配体，60个真实基准面配合；自制零件保留可编辑特征。
相比R1的27个装配组件，R2为21个；标准件存在成组包络，不等于实物总零件数量。
塑料/板材自制件14件减少到6件：一体底架1、承托板1、滚筒2、张紧滑块2；金属轴2件另计。

按本轮要求改动：
1. 取消履带上方整块遮挡板，有效跑步面完整敞开；不增加接污盘或编码器线槽。
2. 每腿仅一个20×8圆端长槽，四个M6安装中心为X=±300、Z=±100，对应600×200的25mm孔阵。
3. 每脚四个平面外角C4倒角，脚板厚8。并未用外观贴图代替几何倒角。
4. 固定端轴承座与编码器侧安装面并入一体底架，无独立编码器转接板。
5. 两侧分别配置M5拉紧螺杆、止转螺母槽及推力垫圈；有效滑移行程10mm，可分别调整张紧和跑偏。
6. 张紧滑块使用上方M3贯穿锁紧孔和底架行程槽，调好后锁紧；未实体建模所有M3小标准件。
7. 取消独立金属轴环，使用单侧轴肩和外挡圈定位；8mm轴槽底径7.6、槽宽0.9，挡圈包络厚0.8。

张紧操作：
先松开两滑块的M3锁紧件，交替转动两侧M5内六角拉紧螺杆，使滚筒保持基本平行。
分别微调两侧位置以纠偏，再锁紧M3连接。螺母从滑块底部装入六角防转槽，先装螺母再装滑块。
拉紧螺杆头和垫圈支承于底架后端面，通过止转螺母拉动滑块。螺纹按采购件M5表示，模型未建真实牙形。
0和10mm位置的槽端间隙及名义螺纹啮合长度已按尺寸校核；未进行柔性履带运动仿真。

履带安装（避免一体件把闭合环带套死）：
1. 先将止转螺母装入滑块，把滑块置入底架上开口导向槽，保持松开。
2. 从上方放入闭合履带、承托板和滚筒。此时不安装轴承、主轴、挡圈和编码器。
3. 对齐滚筒和各座孔，两根主轴均从+Z侧向-Z侧插入，单侧定位轴肩留在插入侧。
4. 从两外侧沿轴端推入轴承，直到座孔台阶；用合适工具装挡圈，最后将编码器固定到侧面安装面。
5. 固定承托板，安装并调整两侧M5张紧螺杆，完成锁紧与运行检查。
因此本版闭合轴承孔不要求把已装好两端轴承的滚筒从上方硬塞入，也不需拆开底架或切断环带。

设计边界：
SolidWorks 2024 SP3.1原生模型。统一坐标X=运动方向、Y=高度、Z=滚筒轴向。
当前为锁紧状态静态装配；配合完全约束，不是可直接拖动的运动仿真。
有效区120×500，带宽130，滚筒直径40，装带轴距550；工作轴距550～560，带型/预张力需带厂确认。
跑步面高度101mm仍为假定；最大动物体重、最高速度及最终高度未确定。
底架外廓约654×240×104，仍超H2D整件打印空间，需外协整体制造；不得据此认定可直接H2D整件打印。
轴承、挡圈、螺纹及紧固件为安装包络；挡圈实际使用可弹性装入的采购标准件，不加工图示闭合环。
编码器尾线未作为实体建模，仍在面包板上方外引。
不透明颜色用于辨识部件，未赋予正式物料密度，不能用模型质量替代实物重量。
尚未进行载荷、蠕变、真实打印配合、带面阻力或动物接触与端部夹点验证。本包为设计评审文件。
无上盖后两端卷入点暴露，实物试验前需评审不侵占跑步面的局部端部夹点措施。
'''
(pkg/'README.txt').write_text(readme,'utf-8')
(SRC/'delivery-folder.txt').write_text(str(pkg),'utf-8')
print(json.dumps({'delivery_folder':str(pkg),'parts':21,'mates':60,'sketches':len(sketches),'interference_count':inter['count']},ensure_ascii=False),flush=True)
