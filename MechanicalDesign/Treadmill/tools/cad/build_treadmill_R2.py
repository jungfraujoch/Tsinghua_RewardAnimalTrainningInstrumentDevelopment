"""Build editable, native SolidWorks 2024 parts and a common-datum mated assembly.
Run only through cad_bootstrap.py. Units at public boundary: millimetres.
"""
from pathlib import Path
import json, math, sys, traceback, time
import pythoncom
from win32com.client import VARIANT
from sw_runtime import attach,no_dimension_input_dialog,place_component,component_transform,transform_and_solve
from sw_documents import DocumentOwnership,new_owned,open_owned,open_document_report
from sw_part import sketch,sketch_corner_rectangle,sketch_circle,sketch_slot,sketch_line,sketch_arc,_ensure_sketch_selected
from sw_inspect import snapshot,fully_define_active_sketch,add_named_dimension,failing_features
from sw_connect import save_document,get_com_member
from sw_export import export_to_step
from sw_appearance import material_values
from sw_assembly import add_component,fix_component,add_mate_coincident,get_interference_detection,is_component_fully_constrained
from sw_review import run_review

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'output/treadmill/solidworks-R2'
PARTS=OUT/'parts'; EVID=OUT/'evidence'; PREV=OUT/'previews'
for d in [OUT,PARTS,EVID,PREV]:d.mkdir(parents=True,exist_ok=True)
TEMPLATE=Path(r'C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates')
APP,REV=attach(32)
OWN=DocumentOwnership(APP)
print('SESSION',REV,json.dumps(open_document_report(APP),ensure_ascii=False),flush=True)
OWN.require_empty()
STATES=[]; PARTLIST=[]
def log(*v):print(*v,flush=True)
def mm(v):return float(v)/1000
def writejson(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str),'utf-8')
CONTRACT={'revision':'R2 native 3D design draft','source':'R0 dimensional design plus confirmed chat constraints',
 'units':'mm; SolidWorks API uses m','axes':'SW X=travel; SW Y=height above board; SW Z=roller axis',
 'working_coordinate_system':'Common datum; component geometry authored in assembly coordinates. Three real coincident datum-plane mates per non-datum component; static design assembly, not a motion simulation.',
 'requirements':['effective running area 120x500','one-piece plastic base','4 slotted M6 mounting points on 25 mm grid','no waste tray','no integral cable channel','encoder cable outside board'],
 'assumptions':{'base_envelope':[645,240,100],'running_height':101,'belt_thickness':1,'roller_diameter':40,'mount_slots':[20,8],'roller_centres':[-275,275],'animal_mass':None,'maximum_speed':None},
 'materials':'plastic geometry prioritized; metal shafts/bearings/fasteners retained. Appearance colors only; certified material/density and strength not assigned.',
 'outputs':['SLDPRT editable feature trees','SLDASM with real mates','STEP','isometric/front/top/right previews','rebuild/body/volume/feature/mate/interference evidence'],
 'manufacturing':'Draft only; base exceeds H2D envelope. External one-piece manufacture required. Load, tolerances, printing processes, nip guard clearances and belt procurement remain unqualified.'}
writejson(OUT/'design-contract.json',CONTRACT)

class Part:
 def __init__(self,name,color='#87969e',bodies=1):
    self.name=name;self.color=color;self.expected_bodies=bodies;self.n=0
    self.model=new_owned(APP,OWN,str(TEMPLATE/'gb_part.prtdot'))
 def profile(self,plane,draw,label):
    m=self.model
    with sketch(m,plane) as sn:
      draw(m)
      result=fully_define_active_sketch(m,datum='Point1@原点')
      assert result['status']==3
    return sn
 def op(self,plane,draw,label,start,depth,cut=False,cut_direction=True):
    m=self.model;sn=self.profile(plane,draw,label)
    _ensure_sketch_selected(m,sn)
    # Front plane normal +Z; Top plane normal +Y. Offset signed along normal.
    if cut:
      f=m.FeatureManager.FeatureCut4(True,False,cut_direction,0,0,mm(depth),0,False,False,False,False,0,0,False,False,False,False,False,True,True,True,True,False,3,mm(abs(start)),start<0,False)
    else:
      f=m.FeatureManager.FeatureExtrusion3(True,False,False,0,0,mm(depth),0,False,False,False,False,0,0,False,False,False,False,True,False,True,3,mm(abs(start)),start<0)
    if f is None:raise RuntimeError(f'{self.name}: {label} returned null')
    f.Name=label; m.ClearSelection2(True)
    state=snapshot(m)
    bad=failing_features(state['features'])
    if bad:raise RuntimeError(f'{self.name}/{label}: {bad}')
    self.n+=1
    log('FEATURE',self.name,label,'bodies',state['bodies'])
    return state
 def box(self,x0,x1,y0,y1,z0,z1,label):
    def draw(m):
      segs=sketch_corner_rectangle(m,mm(x0),mm(y0),mm(x1),mm(y1))
      if not segs:raise RuntimeError('rectangle failed')
    return self.op('Front Plane',draw,label,z0,z1-z0)
 def cyl(self,x,y,r,z0,z1,label,inner=None):
    def draw(m):
      e=sketch_circle(m,mm(x),mm(y),mm(r))
      if e is None:raise RuntimeError('circle failed')
      add_named_dimension(m,e,mm(2*r),'Diameter',mm(x+r+3),mm(y+r+3))
      if inner:sketch_circle(m,mm(x),mm(y),mm(inner))
    return self.op('Front Plane',draw,label,z0,z1-z0)
 def frontcut(self,draw,start,depth,label):return self.op('Front Plane',draw,label,start,depth,True)
 def topcut(self,draw,yhigh,depth,label):
    # Top normal +Y; cut False proceeds -Y from +yhigh.
    return self.op('Top Plane',draw,label,yhigh,depth,True,cut_direction=False)
 def done(self):
    m=self.model;state=snapshot(m)
    assert state['bodies']==self.expected_bodies,(self.name,state['bodies'],self.expected_bodies)
    assert state['mass']['volume_m3']>0
    assert not failing_features(state['features'])
    values=material_values(self.color)
    m.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,values)
    actual=list(m.MaterialPropertyValues)
    assert max(abs(a-b) for a,b in zip(actual,values))<1e-6
    m.ShowNamedView2('*Isometric',7);get_com_member(m,'ViewZoomtofit2')
    path=PARTS/(self.name+'.SLDPRT')
    assert save_document(m,str(path))
    writejson(EVID/(self.name+'.json'),state)
    PARTLIST.append(path);STATES.append({'part':self.name,'state':state})
    log('SAVED',path.name,path.stat().st_size)
    OWN.close(m)
    return path














def assembly():
 paths=[Path(p) for p in json.loads((OUT/'part-list.json').read_text('utf-8'))]
 asm=new_owned(APP,OWN,str(TEMPLATE/'gb_assembly.asmdot'))
 ap=OUT/'TM-120-500_R2.SLDASM';assert save_document(asm,str(ap))
 comps=[];mate_results=[]
 for i,path in enumerate(paths):
  log('LOADING_FOR_INSERT',i+1,path.name)
  model,warn=open_owned(APP,OWN,str(path),1)
  # Activate only our own assembly; parts have been loaded for AddComponent4.
  errors=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
  active=APP.ActivateDoc3(get_com_member(asm,'GetTitle'),False,0,errors)
  assert active is not None and errors.value==0
  comp=add_component(asm,str(path));assert comp is not None
  assert place_component(APP,comp,(0,0,0)) is not False
  if i==0:
   # The first component is fixed by SolidWorks. Avoid Component2.Select4's
   # version-dependent extra argument; use a validated named component selection if needed.
   if not bool(get_com_member(comp,'IsFixed')):
    assert asm.Extension.SelectByID2(comp.Name2+'@'+ap.stem,'COMPONENT',0,0,0,False,0,VARIANT(pythoncom.VT_DISPATCH,None),0)
    get_com_member(asm,'FixComponent');asm.ClearSelection2(True)
   assert bool(get_com_member(comp,'IsFixed'))
   datum=comp
  else:
   for plane in ['前视基准面','上视基准面','右视基准面']:
    n1=f'{plane}@{datum.Name2}@{ap.stem}'
    n2=f'{plane}@{comp.Name2}@{ap.stem}'
    mate=add_mate_coincident(asm,n1,'PLANE',n2,'PLANE',alignment=0)
    mate_results.append({'component':comp.Name2,'plane':plane,'result':'created'})
  comps.append(comp)
  assert get_com_member(asm,'EditRebuild3') is True
  OWN.close(model)
  assert save_document(asm,str(ap))
  log('ASSEMBLED',i+1,len(paths),path.name)
 state=snapshot(asm)
 bad=failing_features(state['features'])
 if bad:raise RuntimeError(f'Assembly feature errors: {bad}')
 statuses=[{'name':c.Name2,'fixed':bool(get_com_member(c,'IsFixed')),'status':int(get_com_member(c,'GetConstrainedStatus')),'transform':component_transform(c)} for c in comps]
 if any((not r['fixed']) and r['status']!=3 for r in statuses):raise RuntimeError(f'Underconstrained: {statuses}')
 for r in statuses:
  a=r['transform']
  if isinstance(a,list) and len(a)>=12:assert max(abs(v) for v in a[9:12])<1e-7
 solved,actual=transform_and_solve(APP,comps[1],(.001,0,0))
 assert max(abs(v) for v in actual[9:12])<1e-7
 writejson(EVID/'mate-motion-check.json',{'component':comps[1].Name2,'requested_translation_m':[.001,0,0],'solver_return':bool(solved),'actual_transform':actual,'result':'fully constrained deck retained its datum pose'})
 writejson(EVID/'assembly-state.json',state)
 writejson(EVID/'mates.json',{'count':len(mate_results),'mates':mate_results,'components':statuses})
 log('INTERFERENCE_START')
 interference=get_interference_detection(asm,detailed=True)
 writejson(EVID/'interference.json',interference)
 log('INTERFERENCE_COUNT',interference['count'])
 assert save_document(asm,str(ap))
 assert export_to_step(asm,str(OUT/'TM-120-500_R2.step'))
 report,rpath=run_review(asm,str(PREV),basename='TM-120-500_R2',views=('isometric','front','top','right'),expected_outputs=[str(ap),str(OUT/'TM-120-500_R2.step')])
 if report['evaluation']['status']=='fail':raise RuntimeError(f'Preview hygiene failure {rpath}')
 writejson(EVID/'session.json',{'revision':REV,'owned_document_count':len(OWN.inventory()),'native_components':len(comps),'mates':len(mate_results)})
 log('COMPLETE_NATIVE',str(ap))


# R2 uses the qualified Part/assembly implementation above, but replaces the BOM.
import shutil
from sw_part import _select_entities,chamfer
SRC=ROOT/'tools/cad/inputs'
CONTRACT.update(source='R1 native CAD plus confirmed R2 user changes',revision='R2 native 3D design draft')
CONTRACT['assumptions']['base_envelope']=[654,240,104]
CONTRACT['requirements']+=['no cover above running belt','one mounting slot per leg','chamfered feet','direct encoder mounting on integrated side plate','two independent screw tensioners with locking slots']
writejson(OUT/'design-contract.json',CONTRACT)
def cloned(oldname,newname):
 path=PARTS/(newname+'.SLDPRT')
 if not path.exists():shutil.copy2(SRC/(oldname+'.SLDPRT'),path)
 PARTLIST.append(path)
 log('COPIED_NATIVE',newname)

def polygon(m,pts):
 for i in range(len(pts)):sketch_line(m,*map(mm,pts[i]),*map(mm,pts[(i+1)%len(pts)]))

def rightcut(p,draw,xstart,depth,label):
 return p.op('Right Plane',draw,label,xstart,depth,True,cut_direction=True)

def base_R2():
 p=Part('R2_01_IntegratedBase')
 for z in [-96,78]:p.box(-310,310,34,94,z,z+18,'ContinuousRail_'+str(z))
 for x in [-300,0,300]:p.box(x-6,x+6,30,42,-78,78,'LowCrossTie_'+str(x))
 # Four printed feet, each with one long slot. Plan corners are clipped by 4 mm.
 for a in [-1,1]:
  for b in [-1,1]:
   x=a*300;u=-b*100
   pts=[(x-23,u-20),(x+23,u-20),(x+27,u-16),(x+27,u+16),(x+23,u+20),(x-23,u+20),(x-27,u+16),(x-27,u-16)]
   p.op('Top Plane',lambda m,pts=pts:polygon(m,pts),f'ChamferedFoot_{a}_{b}',0,8)
 # The eight-sided outline above provides C4 corner chamfers, retained as driving sketches.
 for a in [-1,1]:
  for b in [-1,1]:
   x=a*287.5
   p.box(x-10,x+10,8,42,b*84-6,b*84+6,f'Leg_{a}_{b}')
   p.op('Front Plane',lambda m,x=x:polygon(m,[(x-26,8),(x-10,8),(x-10,38)]),f'Gusset_{a}_{b}',b*84-2,4)
 for z in [-78,68]:p.box(-252,252,88,94,z,z+10,'DeckLedge_'+str(z))
 # Fixed bearing holders and encoder mounting plate belong to the SAME base solid.
 for z in [-96,78]:p.box(-295.2,-254.8,58,100,z,z+18,'IntegratedFixedBearingBoss_'+str(z))
 p.box(-305,-245,50,104,-100,-96,'IntegralEncoderSideMount')
 def pocket(m):sketch_corner_rectangle(m,mm(254.8),mm(58),mm(305.2),mm(102))
 p.frontcut(pocket,-121,242,'TensionSlidingPockets_10mmTravel')
 def shaftclear(m):sketch_circle(m,mm(-275),mm(80),mm(6))
 p.frontcut(shaftclear,-101,202,'FixedBearingShaftPassage_D12')
 def race(m):sketch_circle(m,mm(-275),mm(80),mm(11.1))
 p.frontcut(race,-101,17,'FixedBearingSeat_NegZ')
 p.frontcut(race,84,13,'FixedBearingSeat_PosZ')
 def ears(m):
  for x in [-298,-252]:sketch_circle(m,mm(x),mm(80),mm(1.35))
 p.frontcut(ears,-101,24,'EncoderDirectMount_46mmPitch')
 def slots(m):
  for x in [-300,300]:
   for z in [-100,100]:sketch_slot(m,mm(x-6),mm(-z),mm(x+6),mm(-z),mm(4))
 p.topcut(slots,9,10,'Four_M6_20x8_Slots_OnePerLeg')
 def decks(m):
  for x in [-200,0,200]:
   for z in [-72,72]:sketch_circle(m,mm(x),mm(-z),mm(1.7))
 p.topcut(decks,95,8,'DeckFixingHoles')
 def clamps(m):
  for z in [-87.5,87.5]:
   for x in [260,290]:sketch_slot(m,mm(x),mm(-z),mm(x+10),mm(-z),mm(1.7))
 p.topcut(clamps,59,26,'TensionBlockLockSlots_10mm')
 def endholes(m):
  for z in [-87.5,87.5]:sketch_circle(m,mm(-z),mm(65),mm(2.7))
 rightcut(p,endholes,304,8,'Two_M5_PullScrew_EndWallHoles')
 return p.done()

def shaft_R2(x):
 p=Part(f'R2_05_Shaft_{x}','#b6bec5')
 # Insert from +Z with leading negative end; the only shoulder stays on the trailing side.
 p.cyl(x,80,4,-91,91,'MainShaft_D8')
 p.cyl(x,80,3.8,-91.9,-91,'Negative_CirclipGroove_D7p6_W0p9')
 p.cyl(x,80,3.8,91,91.9,'Positive_CirclipGroove_D7p6_W0p9')
 p.cyl(x,80,4,-100,-91.9,'NegativeEnd')
 p.cyl(x,80,4,91.9,96,'PositiveEnd')
 p.cyl(x,80,5,82,84,'Integral_LocatingShoulder_D10')
 if x<0:p.cyl(x,80,2.5,-109,-100,'Encoder_D5_Length9')
 return p.done()

def slider_R2(z):
 p=Part(f'R2_06_ClosedSlider_{z}','#697d87')
 p.box(255,295,58,100,z-7,z+7,'OnePieceSlider_NoCap')
 def axis(m):sketch_circle(m,mm(275),mm(80),mm(6))
 p.frontcut(axis,z-8,16,'Shaft_Clearance_D12')
 def race(m):sketch_circle(m,mm(275),mm(80),mm(11.1))
 if z<0:p.frontcut(race,z-8,11.5,'BearingSeat_OuterToInnerStop')
 else:p.frontcut(race,z-3.5,11.5,'BearingSeat_InnerStopToOuter')
 def locks(m):
  for x in [260,290]:sketch_circle(m,mm(x),mm(-z),mm(1.7))
 p.topcut(locks,101,44,'M3_LockBoltHoles')
 def screw(m):sketch_circle(m,mm(-z),mm(65),mm(2.7))
 rightcut(p,screw,254,42,'M5_AdjusterAxis')
 def hexp(m):
  pts=[(-z+4.85*math.cos(math.pi/6+i*math.pi/3),65+4.85*math.sin(math.pi/6+i*math.pi/3)) for i in range(6)]
  polygon(m,pts)
 rightcut(p,hexp,285.8,4.4,'Captive_M5_NutPocket_AF8p4')
 def load(m):sketch_corner_rectangle(m,mm(285.8),mm(-z-4.2),mm(290.2),mm(-z+4.2))
 p.topcut(load,65,8,'NutInsertion_FromUnderside')
 return p.done()

def tensionbolt_R2(z):
 p=Part(f'R2_10_M5_Adjuster_{z}','#b6bec5')
 def axis(m):sketch_circle(m,mm(-z),mm(65),mm(2.5))
 p.op('Right Plane',axis,'M5_ThreadEnvelope_Length34',277,34)
 def head(m):sketch_circle(m,mm(-z),mm(65),mm(4.25))
 p.op('Right Plane',head,'SocketHead_D8p5',311,5)
 def socket(m):
  polygon(m,[(-z+(4/math.sqrt(3))*math.cos(math.pi/6+i*math.pi/3),65+(4/math.sqrt(3))*math.sin(math.pi/6+i*math.pi/3)) for i in range(6)])
 rightcut(p,socket,314,3,'HexSocket_AF4')
 return p.done()

def nut_R2(z):
 p=Part(f'R2_11_M5_CaptiveNut_{z}','#b6bec5')
 def hexp(m):
  polygon(m,[(-z+(8/math.sqrt(3))*math.cos(math.pi/6+i*math.pi/3),65+(8/math.sqrt(3))*math.sin(math.pi/6+i*math.pi/3)) for i in range(6)])
 p.op('Right Plane',hexp,'M5_HexNut_AF8_Thickness4',286,4)
 def bore(m):sketch_circle(m,mm(-z),mm(65),mm(2.55))
 rightcut(p,bore,285,6,'Symbolic_M5_ThreadBore')
 return p.done()

def washers_R2():
 p=Part('R2_REF_AdjusterWashers','#b6bec5',bodies=2)
 def draw(m):
  for z in [-87.5,87.5]:
   sketch_circle(m,mm(-z),mm(65),mm(5));sketch_circle(m,mm(-z),mm(65),mm(2.7))
 p.op('Right Plane',draw,'Two_ThrustWashers',310,1)
 return p.done()

def clips_R2():
 p=Part('R2_REF_RetainingClips','#b6bec5',bodies=4)
 for z0 in [-91.8,91]:
  def clips(m):
   for x in [-275,275]:
    # Open retaining rings with a radial opening, not separate shaft collars.
    # Full closed envelope with matching 7.4 groove is used for static interference.
    sketch_circle(m,mm(x),mm(80),mm(6));sketch_circle(m,mm(x),mm(80),mm(3.8))
  p.op('Front Plane',clips,'DIN471_8_EnvelopePair_'+str(z0),z0,.8)
 return p.done()

def mount_R2():
 p=Part('R2_REF_Four_M6_Fasteners','#b6bec5',bodies=4)
 for x in [-300,300]:
  for z in [-100,100]:
   def sh(m,x=x,z=z):sketch_circle(m,mm(x),mm(-z),mm(3))
   p.op('Top Plane',sh,f'Shank_{x}_{z}',-8,16)
   def wa(m,x=x,z=z):
    sketch_circle(m,mm(x),mm(-z),mm(9));sketch_circle(m,mm(x),mm(-z),mm(3.2))
   p.op('Top Plane',wa,f'Washer_{x}_{z}',8,1.5)
   def he(m,x=x,z=z):sketch_circle(m,mm(x),mm(-z),mm(5))
   p.op('Top Plane',he,f'Head_{x}_{z}',8,7)
 return p.done()

def build_parts_R2():
 def job(name,fn):
  path=PARTS/(name+'.SLDPRT')
  if path.exists():PARTLIST.append(path);log('RESUME',name)
  else:fn()
 job('R2_01_IntegratedBase',base_R2)
 cloned('TM02_POM_Deck','R2_02_POM_Deck')
 cloned('TM03_ClosedBelt_Envelope','R2_03_ClosedBelt')
 for x,side in [(-275,'Fixed'),(275,'Tension')]:
  cloned('TM04_Roller_'+side,'R2_04_Roller_'+side)
  job(f'R2_05_Shaft_{x}',lambda x=x:shaft_R2(x))
  for z in [-87.5,87.5]:cloned(f'REF608_{x}_{z}',f'R2_REF608_{x}_{z}')
 for z in [-87.5,87.5]:
  job(f'R2_06_ClosedSlider_{z}',lambda z=z:slider_R2(z))
  job(f'R2_10_M5_Adjuster_{z}',lambda z=z:tensionbolt_R2(z))
  job(f'R2_11_M5_CaptiveNut_{z}',lambda z=z:nut_R2(z))
 cloned('REF_HEDR5420_ES214_Envelope','R2_REF_HEDR5420_ES214')
 job('R2_REF_AdjusterWashers',washers_R2)
 job('R2_REF_RetainingClips',clips_R2)
 job('R2_REF_Four_M6_Fasteners',mount_R2)
 assert len(PARTLIST)==21,len(PARTLIST)
 writejson(OUT/'part-list.json',[str(p) for p in PARTLIST])
 writejson(OUT/'R2-changes.json',{'components':21,'R1_components':27,'custom_parts':6,'R1_custom_parts':14,
  'removed':['top guard','four bearing caps','two separate fixed bearing seats','encoder adapter plate','four separate shaft collars'],
  'new':['integrated fixed bearing seats and direct encoder side mount','four single-slot chamfered feet','two captive-nut M5 pull-screw tensioners','shouldered shafts and retaining-ring grooves'],
  'tension_travel_mm':[0,10],'nominal_centres':[-275,275],'running_height_assumed_mm':101,
  'installation':'Drop belt/deck/rollers first; insert shafts from +Z before bearings, then slide bearings inward from outer side to stops, fit retaining clips and encoder. No fixed bridge penetrates belt loop.',
  'threads':'M5 thread geometry is symbolic; standard purchased M5 screws/nuts required. Per-side adjust followed by M3 clamp locking.',
  'max_animal_mass_kg':None,'final_running_height_mm':None})


if __name__=='__main__':
 try:
  with no_dimension_input_dialog(APP):
   if len(sys.argv)<2 or sys.argv[1]=='parts':build_parts_R2()
   elif sys.argv[1]=='assembly':assembly()
 finally:OWN.close_all()
