"""Raise the current split-base crossbeam connection without changing assembly datums."""
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_treadmill as cad
from sw_assembly import add_component,get_interference_detection
from sw_connect import get_com_member,save_document
from sw_documents import open_owned
from sw_export import export_to_step
from sw_inspect import snapshot,failing_features
from sw_part import sketch_circle,sketch_corner_rectangle
from sw_review import run_review,save_preview
from sw_runtime import no_dimension_input_dialog,place_component

ROOT=cad.OUT
PARTS=ROOT/'parts'
STAGE=ROOT/os.environ.get('TM_CAD_STAGE','.raise-crossbeams-work')
NEW=STAGE/'parts'
EVID=STAGE/'evidence'
PREV=STAGE/'previews'
for path in (NEW,EVID,PREV):
    path.mkdir(parents=True,exist_ok=True)
cad.PARTS,cad.EVID=NEW,EVID
STATIONS=(-300,0,300)
FRAMES=('01_SideFrame_Left','01_SideFrame_Right')
BEAMS=('01_T1_FixedCrossbeam','01_T2_CenterCrossbeam','01_T3_TensionCrossbeam')
SCREWS='REF_Crossbeam_M4_Screws'

def drill(part,x,z,radius,top,depth,label):
    def profile(model):
        manager=model.SketchManager
        previous=manager.AddToDB
        manager.AddToDB=True
        try:
            sketch_circle(model,cad.mm(x),cad.mm(-z),cad.mm(radius))
        finally:
            manager.AddToDB=previous
    part.topcut(profile,top,depth,label)

def frame(side,name):
    part=cad.Part.__new__(cad.Part)
    part.name,part.color,part.expected_bodies,part.n=name,'#87969e',1,0
    part.model,_=open_owned(cad.APP,cad.OWN,str(PARTS/(name+'.SLDPRT')),1)
    def trim(model):
        sketch_corner_rectangle(model,cad.mm(-340),cad.mm(29),cad.mm(340),cad.mm(34))
    part.frontcut(trim,60 if side>0 else -78,18,'Flush_Crossbeam_Lands_Y34')
    for x in STATIONS:
        a,b=(60,79) if side>0 else (-79,-60)
        part.box(x-6,x+6,34,40,a,b,f'Crossbeam_Raised_Seat_{x}')
        drill(part,x,70*side,2.30,49,16,f'M4_Through_Clearance_Raised_{x}')
    part.done()

def beam(x,name):
    part=cad.Part(name,'#7da99d')
    part.box(x-6,x+6,34,46,-59.9,59.9,'Central_Span_Y34')
    part.box(x-6,x+6,40,46,-77.95,-59.8,'Left_Raised_Seat_Overlap')
    part.box(x-6,x+6,40,46,59.8,77.95,'Right_Raised_Seat_Overlap')
    for z in (-70,70):
        drill(part,x,z,2.2,46.1,6.2,f'M4_Clearance_{z:+d}')
    part.done()

def screws():
    part=cad.Part(SCREWS,'#b6bec5',bodies=6)
    for x in STATIONS:
        for z in (-70,70):
            for label,radius,start,length in (('Shank',2,35,11),('Head',3.5,46,3)):
                def profile(model):
                    manager=model.SketchManager
                    previous=manager.AddToDB
                    manager.AddToDB=True
                    try:
                        sketch_circle(model,cad.mm(x),cad.mm(-z),cad.mm(radius))
                    finally:
                        manager.AddToDB=previous
                part.op('Top Plane',profile,f'M4_{label}_{x}_{z}',start,length)
    bounds=snapshot(part.model)['bounds_m']
    assert len(bounds)==6
    assert all(abs(b[3]-b[0]-.007)<1e-6 and abs(b[5]-b[2]-.007)<1e-6 for b in bounds),bounds
    part.done()

def generate():
    for side,name in zip((-1,1),FRAMES):
        if not (NEW/(name+'.SLDPRT')).exists(): frame(side,name)
    for x,name in zip(STATIONS,BEAMS):
        if not (NEW/(name+'.SLDPRT')).exists(): beam(x,name)
    if not (NEW/(SCREWS+'.SLDPRT')).exists(): screws()

def install(recheck_screws=False, expected_count=6, reopen_name='raised-crossbeam-reopen.json', expected_refs=30, extra_views=()):
    updates=sorted(NEW.glob('*.SLDPRT'))
    if recheck_screws:
        updates=[f for f in updates if f.stem==SCREWS]
    assert len(updates)==(1 if recheck_screws else expected_count)
    asm=ROOT/'TM-120-500.SLDASM'
    step=ROOT/'TM-120-500.step'
    files=[asm,step,*[PARTS/f.name for f in updates]]
    backup=STAGE/('rollback-screws' if recheck_screws else 'rollback')
    backup.mkdir(exist_ok=False)
    for f in files:shutil.copy2(f,backup/f.name)
    try:
        for f in updates:shutil.copy2(f,PARTS/f.name)
        model,_=open_owned(cad.APP,cad.OWN,str(asm),2)
        assert get_com_member(model,'ForceRebuild3',False)
        state=snapshot(model)
        assert not failing_features(state['features'])
        result=get_interference_detection(model,detailed=True)
        cad.writejson(EVID/'interference.json',result)
        assert not result['skipped'] and result['count']==0,result
        assert export_to_step(model,str(STAGE/step.name))
        report,_=run_review(model,str(PREV),basename='TM-120-500',views=('isometric','front','top','right'),expected_outputs=[str(asm)])
        assert report['evaluation']['status']!='fail'
        for name,orientation in extra_views:
            save_preview(model,PREV/f'TM-120-500_{name}.bmp',orientation)
        assert save_document(model,str(asm))
        cad.OWN.close_all()
        reopened,_=open_owned(cad.APP,cad.OWN,str(asm),2)
        assert not failing_features(snapshot(reopened)['features'])
        refs={Path(get_com_member(c,'GetPathName')).resolve() for c in get_com_member(reopened,'GetComponents',True)}
        assert len(refs)==expected_refs and refs=={p.resolve() for p in PARTS.glob('*.SLDPRT') if not p.name.startswith('~$')}
        cad.OWN.close_all()
        cad.writejson(EVID/'assembly-state.json',state)
        cad.writejson(EVID/reopen_name,{'rebuilt':True,'references':sorted(map(str,refs))})
        shutil.copy2(STAGE/step.name,step)
        shutil.copytree(EVID,ROOT/'evidence',dirs_exist_ok=True)
        shutil.copytree(PREV,ROOT/'previews',dirs_exist_ok=True)
    except BaseException:
        cad.OWN.close_all()
        for f in files:shutil.copy2(backup/f.name,f)
        raise

def check_tools():
    probe=cad.Part('Tool_Access_Probe','#e3af5a',bodies=6)
    for x in STATIONS:
        for side in (-1,1):
            z=70*side
            probe.box(x-3,x+3,49,66,z-3,z+3,f'BitTip_{x}_{side}')
            a,b=(15,71) if side>0 else (-71,-15)
            probe.box(x-3,x+3,60,66,a,b,f'Offset_Handle_{x}_{side}')
    tool=probe.done()
    scratch=STAGE/'Tool_Access_Check.SLDASM'
    shutil.copy2(ROOT/'TM-120-500.SLDASM',scratch)
    model,_=open_owned(cad.APP,cad.OWN,str(scratch),2)
    part,_=open_owned(cad.APP,cad.OWN,str(tool),1)
    import pythoncom
    from win32com.client import VARIANT
    error=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
    assert cad.APP.ActivateDoc3(get_com_member(model,'GetTitle'),False,0,error) is not None
    added=add_component(model,str(tool))
    assert added is not None and place_component(cad.APP,added,(0,0,0)) is not False
    assert get_com_member(model,'ForceRebuild3',False)
    result=get_interference_detection(model,detailed=True)
    assert not result['skipped']
    hits=[]
    frame_hits=[]
    for record in result['interferences']:
        paths=[Path(comp['path']).stem for comp in record['components']]
        if tool.stem in paths:
            others=[n for n in paths if n!=tool.stem]
            hits.extend(others)
            frame_hits.extend(n for n in others if n in (*FRAMES,*BEAMS,SCREWS))
    assert not frame_hits,frame_hits
    cad.writejson(ROOT/'evidence/raised-crossbeam-tool-check.json',{
        'six_screw_working_poses_checked':True,'frame_only_static_collisions':frame_hits,
        'collisions_with_installed_nonframe_parts':hits,
        'probe':{'bit_cross_section_mm':[6,6],'tip_y_mm':49,'handle_y_mm':[60,66],
                 'handle_runs_toward_inboard_z_mm':15},
        'scope':'SolidWorks static probe at engagement pose; no entry or turning sweep; before-belt assembly workflow'})

if __name__=='__main__':
    try:
        with no_dimension_input_dialog(cad.APP):
            {'parts':generate,'install':install,'screws':screws,
             'install-screws':lambda:install(recheck_screws=True),'tool-check':check_tools}[sys.argv[1]]()
    finally:
        cad.OWN.close_all()
