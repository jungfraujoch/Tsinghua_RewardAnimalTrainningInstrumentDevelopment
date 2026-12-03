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
from sw_review import run_review, save_preview

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'TM-120-500'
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
CONTRACT={'revision':'TM-120-500 engineering model','source':'R0 dimensional design plus confirmed chat constraints',
 'units':'mm; SolidWorks API uses m','axes':'SW X=travel; SW Y=height above board; SW Z=roller axis',
 'working_coordinate_system':'Common datum; component geometry authored in assembly coordinates. Three real coincident datum-plane mates per non-datum component; static design assembly, not a motion simulation.',
 'requirements':['effective running area 120x500','one-piece plastic base','4 slotted M6 mounting points on 25 mm grid','no waste tray','no integral cable channel','encoder cable outside board'],
 'assumptions':{'base_envelope':[645,240,100],'running_height':101,'belt_thickness':1,'roller_diameter':40,'mount_slots':[20,8],'roller_centres':[-275,275],'animal_mass':None,'maximum_speed':None},
 'materials':'plastic geometry prioritized; metal shafts/bearings/fasteners retained. Appearance colors only; certified material/density and strength not assigned.',
 'outputs':['SLDPRT editable feature trees','SLDASM with real mates','STEP','isometric/front/top/right previews','rebuild/body/volume/feature/mate/interference evidence'],
 'manufacturing':'Draft only; base exceeds H2D envelope. External one-piece manufacture required. Load, tolerances, printing processes, nip guard clearances and belt procurement remain unqualified.'}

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
 ap=OUT/'TM-120-500.SLDASM';assert save_document(asm,str(ap))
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
 assert export_to_step(asm,str(OUT/'TM-120-500.step'))
 report,rpath=run_review(asm,str(PREV),basename='TM-120-500',views=('isometric','front','top','right'),expected_outputs=[str(ap),str(OUT/'TM-120-500.step')])
 if report['evaluation']['status']=='fail':raise RuntimeError(f'Preview hygiene failure {rpath}')
 writejson(EVID/'session.json',{'revision':REV,'owned_document_count':len(OWN.inventory()),'native_components':len(comps),'mates':len(mate_results)})
 log('COMPLETE_NATIVE',str(ap))


# R5 adds positive bearing retention to the integrated base and both sliders.
import shutil
from sw_part import chamfer
CONTRACT.update(source='R4 native baseline; approved independent two-way axial retention for both roller shafts',revision='TM-120-500 engineering model')
CONTRACT['approved_changes_mm']={'end_wall':20,'root_fillet':3,'base_chamfer':1,'slider_chamfer':0.5,'encoder_mount_land_height':4,'encoder_hole_pitch':46}
CONTRACT['axial_retention']={'fixed_axis':'two bore rings in M01','tension_axis':'one bore ring in each M03 slider','encoder_axial_load':False,'material_and_proof_load':None}
CONTRACT['tension_geometry_mm']={'inner_wall_x':305.2,'outer_wall_x':325.2,'adjuster_under_head_length':50,'washer_thickness':1,'travel':[0,10]}
CONTRACT['assumptions']['base_envelope']=[654,240,100]
CONTRACT['requirements']+=['no cover above running belt','one mounting slot per leg','chamfered feet','direct encoder mounting on integrated side plate','two independent screw tensioners with locking slots']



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

BASELINE=ROOT/'output/treadmill/solidworks-R4/parts'
GROOVE_INNER=91.15
GROOVE_WIDTH=1.10
GROOVE_RADIUS=11.5
RING_THICKNESS=1.0

def add_outer_race_grooves(original, target, x, sides):
 p=Part.__new__(Part)
 p.name=target.stem
 p.color='#87969e' if x<0 else '#697d87'
 p.expected_bodies=1
 p.n=0
 p.model,_=open_owned(APP,OWN,str(original),1)
 m=p.model
 initial_volume=snapshot(m)['mass']['volume_m3']
 m.ClearSelection2(True)
 empty=VARIANT(pythoncom.VT_DISPATCH,None)
 assert m.Extension.SelectByID2('上视基准面','PLANE',0,0,0,False,0,empty,0)
 reference=m.FeatureManager.InsertRefPlane(8,mm(80),0,0,0,0)
 assert reference is not None
 reference.Name='BearingCenterHeight'
 for side in sides:
    z0,z1=(GROOVE_INNER,GROOVE_INNER+GROOVE_WIDTH) if side>0 else (-(GROOVE_INNER+GROOVE_WIDTH),-GROOVE_INNER)
    with sketch(m,'BearingCenterHeight') as profile:
        transform=get_com_member(get_com_member(m.SketchManager,'ActiveSketch'),'ModelToSketchTransform')
        inverse=get_com_member(transform,'Inverse')
        coords=get_com_member(inverse,'ArrayData')
        assert abs(coords[10]-mm(80))<1e-7,coords
        sketch_corner_rectangle(m,mm(x+10.8),mm(-z1),mm(x+GROOVE_RADIUS),mm(-z0))
        axis=m.SketchManager.CreateCenterLine(mm(x),mm(-z1-2),0,mm(x),mm(-z0+2),0)
        assert axis is not None
        assert fully_define_active_sketch(m,datum='Point1@原点')['status']==3
    _ensure_sketch_selected(m,profile)
    data=get_com_member(m.SelectionManager,'CreateSelectData')
    data.Mark=4
    assert axis.Select4(True,data)
    feature=m.FeatureManager.FeatureRevolve2(True,True,False,True,False,False,
         0,0,2*math.pi,0,False,False,0,0,0,0,0,True,True,True)
    if feature is None:
        raise RuntimeError(f'Revolved groove failed: {original.name} {side:+d}')
    feature.Name=f'OuterRace_Retainer_Groove_22_{side:+d}'
    m.ClearSelection2(True)
    state=snapshot(m)
    assert state['bodies']==1 and not failing_features(state['features'])
    log('GROOVE',p.name,side)
 expected=len(sides)*math.pi*(GROOVE_RADIUS**2-11.1**2)*GROOVE_WIDTH
 removed=(initial_volume-state['mass']['volume_m3'])*1e9
 assert abs(removed-expected)<0.5,(p.name,removed,expected)
 return p.done()

def make_outer_retainer(x,side):
 p=Part(f'12_OuterRaceRetainer_{x}_{side:+d}','#c69952')
 start=GROOVE_INNER if side>0 else -(GROOVE_INNER+RING_THICKNESS)
 # Simplified installed envelope. The purchased part has a split and plier lugs.
 p.cyl(x,80,11.49,start,start+RING_THICKNESS,'BoreRing22_InstalledEnvelope',inner=9)
 return p.done()

def build_parts():
 writejson(OUT/'design-contract.json',CONTRACT)
 for original in sorted(BASELINE.glob('R4_*.SLDPRT')):
    target=PARTS/original.name.removeprefix('R4_')
    if target.exists():
        PARTLIST.append(target)
    elif original.stem=='R4_01_IntegratedBase':
        add_outer_race_grooves(original,target,-275,(-1,1))
    elif 'ClosedSlider' in original.stem:
        side=-1 if original.stem.endswith('_-87.5') else 1
        add_outer_race_grooves(original,target,275,(side,))
    else:
        shutil.copy2(original,target)
        PARTLIST.append(target)
 for x in (-275,275):
    for side in (-1,1):
        path=PARTS/f'12_OuterRaceRetainer_{x}_{side:+d}.SLDPRT'
        if path.exists():
            PARTLIST.append(path)
        else:
            make_outer_retainer(x,side)
 assert len(PARTLIST)==25,len(PARTLIST)
 writejson(OUT/'part-list.json',[str(p) for p in PARTLIST])
 writejson(OUT/'design-changes.json',{'baseline':'R4','components':25,
  'changes':{'M01':'Two captive, removable bore retaining rings independently retain the fixed roller bearings',
             'M03':'One bore retaining ring per tension slider travels with the slider',
             'M06':'Opposed shaft circlips retained for both axles; bearing outer rings have an inboard seat step and outboard removable stop',
             'M07':'Encoder is not part of the axial load path'},
  'groove_diameter_mm':23,'groove_width_mm':1.10,'ring_thickness_mm':1.0,
  'real_hardware_and_proof_load':'pending physical check; ring CAD is a simplified installed envelope'})

def verify_saved_assembly():
 ap=OUT/'TM-120-500.SLDASM'
 model,warnings=open_owned(APP,OWN,str(ap),2)
 state=snapshot(model)
 assert not failing_features(state['features'])
 components=get_com_member(model,'GetComponents',True)
 paths=[Path(get_com_member(c,'GetPathName')).resolve() for c in components]
 expected=set(PARTS.resolve().glob('[0-9R]*.SLDPRT'))
 assert len(paths)==32 and len(expected)==32 and set(paths)==expected,(len(paths), len(expected), list(set(paths)-expected), list(expected-set(paths)))
 save_preview(model,PREV/'TM-120-500_encoder_side.bmp','back')
 bounds=json.loads((EVID/'01_IntegratedBase.json').read_text('utf-8'))['bounds_m']
 assert [round((bounds[0][i+3]-bounds[0][i])*1000,2) for i in range(3)]==[654,100,240]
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
   if len(sys.argv)<2 or sys.argv[1]=='parts':build_parts()
   elif sys.argv[1]=='assembly':assembly()
   elif sys.argv[1]=='verify':verify_saved_assembly()
 finally:OWN.close_all()
