"""Split the current TM-120-500 base without editing any roller parts."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_treadmill as cad

from sw_connect import get_com_member
from sw_connect import save_document
from sw_assembly import get_interference_detection
from sw_documents import open_owned
from sw_export import export_to_step
from sw_inspect import failing_features, snapshot
from sw_part import sketch_circle, sketch_corner_rectangle
from sw_review import run_review
from sw_runtime import no_dimension_input_dialog

LIVE = cad.OUT
LIVE_PARTS = LIVE / 'parts'
BASE = LIVE_PARTS / '01_IntegratedBase.SLDPRT'
STAGE = LIVE / '.split-base-work'
NEW = STAGE / 'parts'
EVIDENCE = STAGE / 'evidence'
PREVIEWS = STAGE / 'previews'
for folder in (NEW, EVIDENCE, PREVIEWS):
    folder.mkdir(parents=True, exist_ok=True)
cad.OUT, cad.PARTS, cad.EVID, cad.PREV = STAGE, NEW, EVIDENCE, PREVIEWS

STATIONS = (-300, 0, 300)
SIDE_FILES = ('01_SideFrame_Left', '01_SideFrame_Right')
BEAM_FILES = ('01_T1_FixedCrossbeam','01_T2_CenterCrossbeam','01_T3_TensionCrossbeam')
SCREWS = 'REF_Crossbeam_M4_Screws'
NEW_FILENAMES = tuple(f'{name}.SLDPRT' for name in (*SIDE_FILES,*BEAM_FILES,SCREWS))

def frame(side, name):
    part = cad.Part.__new__(cad.Part)
    part.name, part.color, part.expected_bodies, part.n = name, '#87969e', 1, 0
    part.model, _ = open_owned(cad.APP, cad.OWN, str(BASE), 1)
    def half(model):
        sketch_corner_rectangle(model,cad.mm(-345),cad.mm(-8),cad.mm(345),cad.mm(120))
    z_start = -130 if side > 0 else -60
    part.frontcut(half,z_start,190,'Separate_Side_And_Expose_Three_Lands')
    def shelf_profile(model):
        sketch_corner_rectangle(model,cad.mm(-340),cad.mm(36),cad.mm(340),cad.mm(43))
    part.frontcut(shelf_profile,60 if side > 0 else -78,18,'Crossbeam_Landing_Shelves')
    for x in STATIONS:
        def pilot(model):
            sketch_circle(model,cad.mm(x),cad.mm(-70*side),cad.mm(2.1))
        part.topcut(pilot,36.1,6.2,f'M4_Clamp_Hole_{x}')
    part.done()

def crossbeam(x, name):
    part = cad.Part(name,'#7da99d')
    part.box(x-6,x+6,30,42,-59.9,59.9,'Central_Span')
    part.box(x-6,x+6,36,42,-77.95,-59.8,'Left_Seat_Overlap')
    part.box(x-6,x+6,36,42,59.8,77.95,'Right_Seat_Overlap')
    for z in (-70,70):
        def clearance(model):
            sketch_circle(model,cad.mm(x),cad.mm(-z),cad.mm(2.2))
        part.topcut(clearance,42.1,6.2,f'Clamp_Clearance_{z:+d}')
    part.done()

def screw_reference():
    part = cad.Part(SCREWS,'#b6bec5',bodies=6)
    for x in STATIONS:
        for z in (-70,70):
            def shank(model):
                sketch_circle(model,cad.mm(x),cad.mm(-z),cad.mm(2))
            def head(model):
                sketch_circle(model,cad.mm(x),cad.mm(-z),cad.mm(3.5))
            part.op('Top Plane',shank,f'M4_Shank_{x}_{z}',31,11)
            part.op('Top Plane',head,f'M4_Head_{x}_{z}',42,3)
    part.done()

def generate():
    for side, name in zip((-1,1),SIDE_FILES):
        if not (NEW/(name+'.SLDPRT')).exists():
            frame(side,name)
    for x, name in zip(STATIONS,BEAM_FILES):
        if not (NEW/(name+'.SLDPRT')).exists():
            crossbeam(x,name)
    if not (NEW/(SCREWS+'.SLDPRT')).exists():
        screw_reference()

def assemble():
    for name in NEW_FILENAMES:
        shutil.copy2(NEW/name,LIVE_PARTS/name)
    kept=sorted(f for f in LIVE_PARTS.glob('*.SLDPRT') if f!=BASE and f.name not in NEW_FILENAMES)
    paths=[LIVE_PARTS/name for name in NEW_FILENAMES]+kept
    assert len(paths)==30
    cad.writejson(STAGE/'part-list.json',[str(path) for path in paths])
    cad.assembly()
    cad.OWN.close_all()

def verify_and_install():
    assembly=LIVE/'TM-120-500.SLDASM'
    staged=STAGE/assembly.name
    step=LIVE/'TM-120-500.step'
    staged_step=STAGE/step.name
    prior=STAGE/'rollback'
    prior.mkdir(exist_ok=False)
    for f in (assembly,step):
        shutil.copy2(f,prior/f.name)
    try:
        shutil.copy2(staged,assembly)
        model,_=open_owned(cad.APP,cad.OWN,str(assembly),2)
        state=snapshot(model)
        assert not failing_features(state['features'])
        components=get_com_member(model,'GetComponents',True)
        paths={Path(get_com_member(c,'GetPathName')).resolve() for c in components}
        assert paths=={f.resolve() for f in LIVE_PARTS.glob('*.SLDPRT') if f!=BASE and not f.name.startswith('~$')}
        assert len(paths)==30
        cad.OWN.close_all()
        shutil.copy2(staged_step,step)
        cad.writejson(EVIDENCE/'split-base-reopen-check.json',{'rebuilt':True,'references':sorted(map(str,paths))})
        shutil.copytree(EVIDENCE,LIVE/'evidence',dirs_exist_ok=True)
        shutil.copytree(PREVIEWS,LIVE/'previews',dirs_exist_ok=True)
    except BaseException:
        cad.OWN.close_all()
        for f in (assembly,step):
            shutil.copy2(prior/f.name,f)
        raise

def correct_right_screw_clearances():
    name = SIDE_FILES[1]
    part = cad.Part.__new__(cad.Part)
    part.name, part.color, part.expected_bodies, part.n = name, '#87969e', 1, 0
    part.model, _ = open_owned(cad.APP, cad.OWN, str(LIVE_PARTS/(name+'.SLDPRT')), 1)
    for x in STATIONS:
        def clearance(model):
            manager = model.SketchManager
            previous = manager.AddToDB
            manager.AddToDB = True
            try:
                sketch_circle(model,cad.mm(x),cad.mm(-70),cad.mm(2.30))
            finally:
                manager.AddToDB = previous
        part.topcut(clearance,45,16,f'Right_M4_Through_Clearance_{x}')
    part.done()
    shutil.copy2(NEW/(name+'.SLDPRT'),LIVE_PARTS/(name+'.SLDPRT'))

def recheck_staging_assembly():
    assembly=STAGE/'TM-120-500.SLDASM'
    model,_=open_owned(cad.APP,cad.OWN,str(assembly),2)
    state=snapshot(model)
    assert not failing_features(state['features'])
    interference=get_interference_detection(model,detailed=True)
    cad.writejson(EVIDENCE/'interference.json',interference)
    assert not interference['skipped'] and interference['count']==0,interference
    cad.writejson(EVIDENCE/'assembly-state.json',state)
    assert save_document(model,str(assembly))
    step=STAGE/'TM-120-500.step'
    assert export_to_step(model,str(step))
    report,_=run_review(model,str(PREVIEWS),basename='TM-120-500',views=('isometric','front','top','right'),expected_outputs=[str(assembly),str(step)])
    assert report['evaluation']['status']!='fail'
    cad.OWN.close_all()

if __name__=='__main__':
    try:
        with no_dimension_input_dialog(cad.APP):
            {'parts':generate,'assembly':assemble,'install':verify_and_install,
             'correct-right':correct_right_screw_clearances,'recheck':recheck_staging_assembly}[sys.argv[1]]()
    finally:
        cad.OWN.close_all()
