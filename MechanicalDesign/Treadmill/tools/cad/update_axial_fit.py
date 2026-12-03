"""Update the single TM-120-500 project, validating before replacing live files."""
import json
import math
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_treadmill as cad

from sw_assembly import get_interference_detection
from sw_connect import get_com_member, save_document
from sw_documents import open_owned
from sw_export import export_to_step
from sw_inspect import failing_features, snapshot
from sw_part import sketch, sketch_circle, sketch_corner_rectangle, _ensure_sketch_selected
from sw_review import run_review
from sw_runtime import no_dimension_input_dialog
from win32com.client import VARIANT
import pythoncom

ROOT = cad.OUT
LIVE = ROOT / 'parts'
STAGE = ROOT / '.axial-update'
NEW = STAGE / 'parts'
EVIDENCE = STAGE / 'evidence'
for directory in (NEW, EVIDENCE):
    directory.mkdir(parents=True, exist_ok=True)
cad.PARTS, cad.EVID = NEW, EVIDENCE

# Retain nominal ring and groove widths. Shift groove placement to control travel.
POS_SHAFT = (90.95, 91.85)
NEG_SHAFT = (-92.30, -91.40)
POS_BORE = (90.94, 92.04)
SHAFT_RING = 0.8
BORE_RING = 1.0

def build_shaft(x):
    part = cad.Part(f'05_Shaft_{x}', '#b6bec5')
    for label, radius, start, end in (
        ('Main_D8', 4, NEG_SHAFT[1], POS_SHAFT[0]),
        ('Float_Groove_D7p6_W0p9', 3.8, *NEG_SHAFT),
        ('Locate_Groove_D7p6_W0p9', 3.8, *POS_SHAFT),
        ('Float_End_D8', 4, -100, NEG_SHAFT[0]),
        ('Locate_End_D8', 4, POS_SHAFT[1], 96),
        ('Locating_Shoulder_D10', 5, 82, 84),
    ):
        part.cyl(x, 80, radius, start, end, label)
    if x < 0:
        part.cyl(x, 80, 2.5, -109, -100, 'Encoder_Shaft_D5_Length9')
    part.done()

def build_shaft_rings():
    part = cad.Part('REF_RetainingClips', '#b6bec5', bodies=4)
    for z in (-91.4-SHAFT_RING, 91.0):
        def profile(model):
            for x in (-275, 275):
                sketch_circle(model, cad.mm(x), cad.mm(80), cad.mm(6))
                sketch_circle(model, cad.mm(x), cad.mm(80), cad.mm(3.8))
        part.op('Front Plane', profile, f'Shaft_Ring_Pair_{z}', z, SHAFT_RING)
        for x in (-275, 275):
            def slot(model):
                manager=model.SketchManager
                previous=manager.AddToDB
                manager.AddToDB=True
                try:
                    sketch_corner_rectangle(model,cad.mm(x-1),cad.mm(82),cad.mm(x+1),cad.mm(88))
                finally:
                    manager.AddToDB=previous
            part.frontcut(slot, z-.1, SHAFT_RING+.2, f'Open_C_Shaft_Ring_{x}_{z}')
    part.done()

def build_bore_ring(x, side):
    part = cad.Part(f'12_OuterRaceRetainer_{x}_{side:+d}', '#c69952')
    z = 91 if side > 0 else -92.15
    part.cyl(x,80,11.49,z,z+BORE_RING,'Installed_Bore_Ring',inner=9)
    def slot(model):
        sketch_corner_rectangle(model,cad.mm(x-1),cad.mm(88),cad.mm(x+1),cad.mm(92))
    part.frontcut(slot,z-.1,BORE_RING+.2,'Open_C_Bore_Ring')
    part.done()

def update_positioning_seat(name, x):
    part = cad.Part.__new__(cad.Part)
    part.name, part.color, part.expected_bodies, part.n = name, '#87969e', 1, 0
    part.model, _ = open_owned(cad.APP, cad.OWN, str(LIVE/(name+'.SLDPRT')), 1)
    model = part.model
    old = model.FeatureByName('OuterRace_Retainer_Groove_22_+1')
    assert old is not None
    assert old.SetSuppression2(0, 2, None), name
    assert get_com_member(model,'EditRebuild3')
    with sketch(model,'BearingCenterHeight') as profile:
        sketch_corner_rectangle(model,cad.mm(x+10.8),cad.mm(-POS_BORE[1]),cad.mm(x+11.5),cad.mm(-POS_BORE[0]))
        axis=model.SketchManager.CreateCenterLine(cad.mm(x),cad.mm(-94),0,cad.mm(x),cad.mm(-89),0)
        assert cad.fully_define_active_sketch(model,datum='Point1@原点')['status']==3
    _ensure_sketch_selected(model,profile)
    selection = get_com_member(model.SelectionManager,'CreateSelectData')
    selection.Mark = 4
    assert axis.Select4(True,selection)
    feature=model.FeatureManager.FeatureRevolve2(True,True,False,True,False,False,
        0,0,2*math.pi,0,False,False,0,0,0,0,0,True,True,True)
    assert feature is not None, name
    feature.Name='Positioning_Outer_Race_Groove'
    model.ClearSelection2(True)
    part.done()

def build():
    for x in (-275, 275):
        if not (NEW/f'05_Shaft_{x}.SLDPRT').exists():
            build_shaft(x)
        for side in (-1, 1):
            if not (NEW/f'12_OuterRaceRetainer_{x}_{side:+d}.SLDPRT').exists():
                build_bore_ring(x, side)
    if not (NEW/'REF_RetainingClips.SLDPRT').exists():
        build_shaft_rings()
    for name,x in (('01_IntegratedBase',-275),('06_ClosedSlider_87.5',275)):
        if not (NEW/(name+'.SLDPRT')).exists():
            update_positioning_seat(name,x)

def install():
    updates = sorted(NEW.glob('*.SLDPRT'))
    assert len(updates)==9
    models = ROOT/'TM-120-500.SLDASM', ROOT/'TM-120-500.step'
    backup = STAGE/'rollback'
    backup.mkdir(exist_ok=False)
    for path in (*[LIVE/f.name for f in updates], *models):
        shutil.copy2(path, backup/path.name)
    try:
        for source in updates:
            shutil.copy2(source,LIVE/source.name)
        assembly,_=open_owned(cad.APP,cad.OWN,str(models[0]),2)
        assert get_com_member(assembly,'ForceRebuild3',False)
        state=snapshot(assembly)
        assert not failing_features(state['features'])
        components=get_com_member(assembly,'GetComponents',True)
        paths={Path(get_com_member(c,'GetPathName')).resolve() for c in components}
        assert paths=={p.resolve() for p in LIVE.glob('*.SLDPRT') if not p.name.startswith('~$')} and len(paths)==25
        interference=get_interference_detection(assembly,detailed=True)
        cad.writejson(EVIDENCE/'interference.json',interference)
        assert not interference['skipped'] and interference['count']==0,interference
        assert export_to_step(assembly,str(STAGE/'TM-120-500.step'))
        report,_=run_review(assembly,str(STAGE/'previews'),basename='TM-120-500',
                            views=('isometric','front','top','right'),expected_outputs=[str(models[0])])
        assert report['evaluation']['status']!='fail'
        assert save_document(assembly,str(models[0]))
        cad.OWN.close_all()
        check,_=open_owned(cad.APP,cad.OWN,str(models[0]),2)
        assert not failing_features(snapshot(check)['features'])
        assert {Path(get_com_member(c,'GetPathName')).resolve() for c in get_com_member(check,'GetComponents',True)}==paths
        cad.OWN.close_all()
        shutil.copy2(STAGE/'TM-120-500.step',models[1])
        cad.writejson(EVIDENCE/'reopen-check.json',{'rebuilt':True,'references':sorted(map(str,paths)),
            'positioning_geometric_endplay_mm':round(POS_SHAFT[1]-91-SHAFT_RING+POS_BORE[1]-91-BORE_RING,3),
            'floating_outboard_gap_mm':round(abs(NEG_SHAFT[1])-91,3),
            'bearing_internal_endplay_mm':None})
        shutil.copytree(EVIDENCE,ROOT/'evidence',dirs_exist_ok=True)
        shutil.copytree(STAGE/'previews',ROOT/'previews',dirs_exist_ok=True)
    except BaseException:
        cad.OWN.close_all()
        for path in (*[LIVE/f.name for f in updates], *models):
            shutil.copy2(backup/path.name,path)
        raise

if __name__=='__main__':
    try:
        with no_dimension_input_dialog(cad.APP):
            if sys.argv[1]=='parts':
                build()
            elif sys.argv[1]=='install':
                install()
    finally:
        cad.OWN.close_all()
