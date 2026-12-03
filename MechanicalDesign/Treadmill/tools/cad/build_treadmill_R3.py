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
OUT=ROOT/'output/treadmill/solidworks-R3'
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
CONTRACT={'revision':'R3 native 3D design draft','source':'R0 dimensional design plus confirmed chat constraints',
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
 ap=OUT/'TM-120-500_R3.SLDASM';assert save_document(asm,str(ap))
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
 if interference['count'] != 0: raise RuntimeError('Interferences present; see evidence/interference.json')
 assert save_document(asm,str(ap))
 assert export_to_step(asm,str(OUT/'TM-120-500_R3.step'))
 report,rpath=run_review(asm,str(PREV),basename='TM-120-500_R3',views=('isometric','front','top','right'),expected_outputs=[str(ap),str(OUT/'TM-120-500_R3.step')])
 if report['evaluation']['status']=='fail':raise RuntimeError(f'Preview hygiene failure {rpath}')
 writejson(EVID/'session.json',{'revision':REV,'owned_document_count':len(OWN.inventory()),'native_components':len(comps),'mates':len(mate_results)})
 log('COMPLETE_NATIVE',str(ap))


# R3 uses the qualified Part/assembly implementation above, but replaces the BOM.
import shutil
from sw_part import chamfer
SRC=ROOT/'tools/cad/inputs'
CONTRACT.update(source='R2 baseline and approved CR-01 to CR-03',revision='R3 native 3D design draft')
CONTRACT['approved_changes_mm']={'end_wall':20,'root_fillet':3,'base_chamfer':1,'slider_chamfer':0.5}
CONTRACT['tension_geometry_mm']={'inner_wall_x':305.2,'outer_wall_x':325.2,'adjuster_under_head_length':50,'washer_thickness':1,'travel':[0,10]}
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

def straight_edges(model, predicate):
    result=[]
    for body in model.GetBodies2(0,False):
        for edge in body.GetEdges():
            a=get_com_member(edge,'GetStartVertex')
            b=get_com_member(edge,'GetEndVertex')
            if a is None or b is None:
                continue
            bounds=[tuple(round(v*1000,3) for v in get_com_member(vertex,'GetPoint')) for vertex in (a,b)]
            if predicate(*bounds) and get_com_member(get_com_member(edge,'GetCurve'),'IsLine'):
                result.append(edge)
    return result

def apply_edge_finish(part, edges, label, size, round_edge=False):
    if not edges:
        raise RuntimeError(f'No eligible edges for {label}')
    model=part.model
    model.ClearSelection2(True)
    data=get_com_member(model.SelectionManager,'CreateSelectData')
    data.Mark=1
    for edge in edges:
        assert edge.Select4(True,data)
    if round_edge:
        empty=VARIANT(pythoncom.VT_EMPTY,None)
        feature=model.FeatureManager.FeatureFillet(3,mm(size),0,0,empty,empty,empty)
    else:
        feature=chamfer(model,mm(size))
    if feature is None:
        raise RuntimeError(f'{label} failed')
    feature.Name=label
    model.ClearSelection2(True)
    state=snapshot(model)
    assert state['bodies']==1 and not failing_features(state['features'])
    log('EDGE_FINISH',label,len(edges),size)

BASELINE=ROOT/'output/treadmill/solidworks-R2/deliverable/parts'

def inherited_part(name,color='#87969e'):
 p=Part.__new__(Part)
 p.name=name
 p.color=color
 p.expected_bodies=1
 p.n=0
 p.model,_=open_owned(APP,OWN,str(BASELINE/(name.replace('R3_','R2_')+'.SLDPRT')),1)
 return p

def base_R3():
 p=inherited_part('R3_01_IntegratedBase')
 def endholes(m):
  for z in [-87.5,87.5]:sketch_circle(m,mm(-z),mm(65),mm(2.7))
 for z in [-96,78]:
  p.box(309.5,325.2,50,80,z,z+18,f'M03_EndWall20_{z}')
 roots=straight_edges(p.model,lambda a,b: a[0]==b[0]==310 and a[1]==b[1] and a[1] in (50,80) and abs(a[2]-b[2])==18)
 assert len(roots)==4,len(roots)
 apply_edge_finish(p,roots,'M03_R3_EndWallRoot',3,round_edge=True)
 rightcut(p,endholes,309.8,16,'M03_Extended_M5_Clearance')
 edges=straight_edges(p.model,lambda a,b: a[1]==b[1]==94 and a[2]==b[2] and abs(a[2])==96 and abs(a[0]-b[0])>100)
 apply_edge_finish(p,edges,'M01_C1_ExposedTopRails',1)
 return p.done()

def shaft_R3(x):
 p=Part(f'R3_05_Shaft_{x}','#b6bec5')
 # Insert from +Z with leading negative end; the only shoulder stays on the trailing side.
 p.cyl(x,80,4,-91,91,'MainShaft_D8')
 p.cyl(x,80,3.8,-91.9,-91,'Negative_CirclipGroove_D7p6_W0p9')
 p.cyl(x,80,3.8,91,91.9,'Positive_CirclipGroove_D7p6_W0p9')
 p.cyl(x,80,4,-100,-91.9,'NegativeEnd')
 p.cyl(x,80,4,91.9,96,'PositiveEnd')
 p.cyl(x,80,5,82,84,'Integral_LocatingShoulder_D10')
 if x<0:p.cyl(x,80,2.5,-109,-100,'Encoder_D5_Length9')
 return p.done()

def slider_R3(z):
 p=inherited_part(f'R3_06_ClosedSlider_{z}','#697d87')
 edges=straight_edges(p.model,lambda a,b: a[0]==b[0] and a[0] in (255,295) and a[2]==b[2] and abs(a[2]-z)==7 and abs(a[1]-b[1])==42)
 assert len(edges)==4,len(edges)
 apply_edge_finish(p,edges,'M03_C0p5_SliderCorners',0.5)
 return p.done()

def tensionbolt_R3(z):
 p=Part(f'R3_10_M5_Adjuster_{z}','#b6bec5')
 def axis(m):sketch_circle(m,mm(-z),mm(65),mm(2.5))
 p.op('Right Plane',axis,'M5_ThreadEnvelope_Length50',276.2,50)
 def head(m):sketch_circle(m,mm(-z),mm(65),mm(4.25))
 p.op('Right Plane',head,'SocketHead_D8p5',326.2,5)
 def socket(m):
  polygon(m,[(-z+(4/math.sqrt(3))*math.cos(math.pi/6+i*math.pi/3),65+(4/math.sqrt(3))*math.sin(math.pi/6+i*math.pi/3)) for i in range(6)])
 rightcut(p,socket,329.2,3,'HexSocket_AF4')
 return p.done()

def nut_R3(z):
 p=Part(f'R3_11_M5_CaptiveNut_{z}','#b6bec5')
 def hexp(m):
  polygon(m,[(-z+(8/math.sqrt(3))*math.cos(math.pi/6+i*math.pi/3),65+(8/math.sqrt(3))*math.sin(math.pi/6+i*math.pi/3)) for i in range(6)])
 p.op('Right Plane',hexp,'M5_HexNut_AF8_Thickness4',286,4)
 def bore(m):sketch_circle(m,mm(-z),mm(65),mm(2.55))
 rightcut(p,bore,285,6,'Symbolic_M5_ThreadBore')
 return p.done()

def washers_R3():
 p=Part('R3_REF_AdjusterWashers','#b6bec5',bodies=2)
 def draw(m):
  for z in [-87.5,87.5]:
   sketch_circle(m,mm(-z),mm(65),mm(5));sketch_circle(m,mm(-z),mm(65),mm(2.7))
 p.op('Right Plane',draw,'Two_ThrustWashers',325.2,1)
 return p.done()

def clips_R3():
 p=Part('R3_REF_RetainingClips','#b6bec5',bodies=4)
 for z0 in [-91.8,91]:
  def clips(m):
   for x in [-275,275]:
    # Open retaining rings with a radial opening, not separate shaft collars.
    # Full closed envelope with matching 7.4 groove is used for static interference.
    sketch_circle(m,mm(x),mm(80),mm(6));sketch_circle(m,mm(x),mm(80),mm(3.8))
  p.op('Front Plane',clips,'DIN471_8_EnvelopePair_'+str(z0),z0,.8)
 return p.done()

def mount_R3():
 p=Part('R3_REF_Four_M6_Fasteners','#b6bec5',bodies=4)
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

def build_parts_R3():
 edits={
    'R2_01_IntegratedBase':base_R3,
    'R2_REF_AdjusterWashers':washers_R3,
 }
 for z in [-87.5,87.5]:
    edits[f'R2_06_ClosedSlider_{z}']=lambda z=z:slider_R3(z)
    edits[f'R2_10_M5_Adjuster_{z}']=lambda z=z:tensionbolt_R3(z)
 old_parts=sorted(BASELINE.glob('*.SLDPRT'))
 for original in old_parts:
    target=PARTS/original.name.replace('R2_','R3_',1)
    if target.exists():
        PARTLIST.append(target)
    elif original.stem in edits:
        edits[original.stem]()
    else:
        shutil.copy2(original,target)
        PARTLIST.append(target)
 assert len(PARTLIST)==21,len(PARTLIST)
 writejson(OUT/'part-list.json',[str(p) for p in PARTLIST])
 writejson(OUT/'R3-changes.json',{'baseline':'R2','components':21,'custom_parts':6,
  'changes':{'CR-01':'M07 retained the integral direct mounting face',
             'CR-02':'M03 two 20 mm screw-bearing wall regions, four R3 root edges and M5 x 50 adjustment screw envelopes',
             'CR-03':'M01 C1 top outer rails and M03 C0.5 on four vertical corners per slider'},
  'tension_travel_mm':[0,10],'nominal_centres':[-275,275],'running_height_assumed_mm':101,
  'installation':'Drop belt/deck/rollers first; insert shafts from +Z before bearings, then slide bearings inward from outer side to stops, fit retaining clips and encoder. No fixed bridge penetrates belt loop.',
  'threads':'M5 thread geometry is symbolic; standard purchased M5 screws/nuts required. Per-side adjust followed by M3 clamp locking.',
  'max_animal_mass_kg':None,'final_running_height_mm':None})


def verify_saved_assembly():
 ap=OUT/'TM-120-500_R3.SLDASM'
 model,warnings=open_owned(APP,OWN,str(ap),2)
 state=snapshot(model)
 assert not failing_features(state['features'])
 components=get_com_member(model,'GetComponents',True)
 paths=[Path(get_com_member(c,'GetPathName')).resolve() for c in components]
 expected=set(PARTS.resolve().glob('R3_*.SLDPRT'))
 assert len(paths)==21 and set(paths)==expected,(len(paths), list(set(paths)-expected), list(expected-set(paths)))
 bounds=json.loads((EVID/'R3_01_IntegratedBase.json').read_text('utf-8'))['bounds_m']
 assert [round((bounds[0][i+3]-bounds[0][i])*1000,2) for i in range(3)]==[654,104,240]
 travel=[]
 for shift in (0,10):
    nut_start,nut_end=286+shift,290+shift
    engagement=min(326.2,nut_end)-max(276.2,nut_start)
    slider_clearance=305.2-(295+shift)
    assert engagement==4 and slider_clearance>0
    travel.append({'travel_mm':shift,'nominal_symbolic_thread_overlap_mm':engagement,
                   'slider_to_wall_clearance_mm':round(slider_clearance,2)})
 writejson(EVID/'reopen-check.json',{'rebuilt':True,'warnings':warnings,'references':[str(p) for p in paths],
              'static_dimension_check_only':True,'travel_endpoints':travel})

if __name__=='__main__':
 try:
  with no_dimension_input_dialog(APP):
   if len(sys.argv)<2 or sys.argv[1]=='parts':build_parts_R3()
   elif sys.argv[1]=='assembly':assembly()
   elif sys.argv[1]=='verify':verify_saved_assembly()
 finally:OWN.close_all()
