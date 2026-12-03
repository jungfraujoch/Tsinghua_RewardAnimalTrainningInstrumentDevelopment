"""Replace M08 geometry in place with the approved inboard sliding lid layout."""
import shutil
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import integrate_nano as previous
from sw_connect import get_com_member
from sw_assembly import add_component,get_interference_detection
from sw_documents import open_owned
from sw_part import sketch,sketch_circle,sketch_line
from sw_runtime import no_dimension_input_dialog,place_component
from win32com.client import VARIANT
import pythoncom

work=previous.work
cad=work.cad
FRAME=previous.FRAME
ADD=previous.ADD
rect=previous.front_rect
side=previous.side_open

def exact_rail_cut(part, x0,y0,x1,y1,z,depth,label):
    def locked_profile(plane, draw, feature_label):
        m=part.model
        with sketch(m,plane) as name:
            manager=m.SketchManager
            old=manager.AddToDB
            manager.AddToDB=True
            try:
                points=((x0,y0),(x1,y0),(x1,y1),(x0,y1))
                edges=[sketch_line(m,*map(cad.mm,(*points[i],*points[(i+1)%4]))) for i in range(4)]
            finally:
                manager.AddToDB=old
            m.ClearSelection2(True)
            data=get_com_member(m.SelectionManager,'CreateSelectData')
            assert all(edge is not None and edge.Select4(True,data) for edge in edges)
            m.SketchAddConstraints('sgFIXED')
            m.ClearSelection2(True)
            assert get_com_member(manager.ActiveSketch,'GetConstrainedStatus')==3
        return name
    part.profile=locked_profile
    try:part.frontcut(lambda m:None,z,depth,label)
    finally:del part.profile

def reorient_frame():
    part=cad.Part.__new__(cad.Part)
    part.name,part.color,part.expected_bodies,part.n=Path(FRAME).stem,'#87969e',1,0
    part.model,_=open_owned(cad.APP,cad.OWN,str(work.PARTS/FRAME),1)
    model=part.model
    features=[]
    f=get_com_member(model,'FirstFeature')
    while f is not None:
        if f.Name.startswith('M08_'):features.append(f)
        f=get_com_member(f,'GetNextFeature')
    assert len(features)>=8
    for f in reversed(features):assert f.SetSuppression2(0,2,None),f.Name
    assert get_com_member(model,'EditRebuild3')
    # 65 along X, 30 high from Y4 to Y34 and 16 deep. A 1 mm overlap with the
    # side rail is inside the existing rail; both share the -96 mm outer face.
    part.box(-220,-155,4,35,-96,-80,'M08_Upright_Outer_Flush_Enclosure')
    rect(part,-217.5,7,-157.5,31,-93,13.2,'M08_Inboard_Open_Cavity')
    exact_rail_cut(part,-217.5,5.7,-154.8,32.3,-82.15,1.75,'M08_Upper_And_Lower_Lid_Rails')
    exact_rail_cut(part,-157.55,5.7,-154.8,32.3,-82.15,2.35,'M08_PosX_Lid_Entry')
    side(part,-91.7,12.8,-86.3,23.2,-158.2,3.4,'M08_PosX_USB_C_Window')
    side(part,-91.3,15.5,-86.7,20.9,-220.2,3.25,'M08_NegX_Encoder_Inlet')
    part.done()

def upright_board():
    p=cad.Part(Path(ADD[0]).stem,'#579b8d',bodies=3)
    p.box(-207,-162,9,27,-91.8,-90.2,'Nano_Headerless_45x18_Upright')
    p.box(-166,-155,13.5,22.5,-90.2,-87.2,'Board_USB_C_Envelopes_PosX')
    p.box(-196,-188,15,21,-90.2,-87.2,'MCU_Component_Envelope')
    # The two silicone beads touch the rear of the board. They are modeled in
    # the PCB envelope as bonding geometry, not counted as hardware.
    for x in (-202,-174):
        p.box(x-2,x+2,12,15,-93,-91.8,f'Silicone_Bond_Pad_{x}')
    p.expected_bodies=1
    p.done()

def sliding_lid():
    p=cad.Part(Path(ADD[1]).stem,'#7497a9')
    p.box(-217.3,-155.2,5.9,32.1,-82,-80.6,'M08_Inboard_Sliding_Lid')
    p.done()

def wire_clip():
    p=cad.Part(Path(ADD[2]).stem,'#5a899d')
    p.box(-220.05,-216.9,15.7,20.7,-91.1,-86.9,'M08_NegX_Encoder_Cable_Clip')
    p.box(-217.5,-216.55,15,21.4,-91.8,-86.2,'Clip_Inboard_Flange')
    p.box(-221,-220,15,21.4,-91.8,-86.2,'Clip_Outboard_Flange')
    def hole(m):sketch_circle(m,cad.mm(89),cad.mm(18.2),cad.mm(1.6))
    p.op('Right Plane',hole,'Nominal_Cable_Seat',-221.2,5,True,cut_direction=True)
    side(p,-89.55,18.2,-88.45,22,-221.2,5,'Cable_Snap_Slot')
    p.done()

def build():
    for name,fn in zip((FRAME,*ADD),(reorient_frame,upright_board,sliding_lid,wire_clip)):
        if not (work.NEW/name).exists():fn()

def check_access():
    # These are candidate collision envelopes, kept out of the live assembly.
    # The cover's X span is 62.1 mm. A 64 mm translation clears the guide.
    probe=cad.Part('M08_Inboard_Access_Envelopes','#dca96a',bodies=2)
    probe.box(-155.2,-91.2,5.9,32.1,-82,-80.6,'Cover_Travel_Past_PosX_End')
    probe.box(-154.99,-115,13,23,-94.7,-82.7,'USB_Plug_PosX_40x12x10')
    path=probe.done()
    scratch=work.STAGE/'M08_Inboard_Access.SLDASM'
    shutil.copy2(work.ROOT/'TM-120-500.SLDASM',scratch)
    m,_=open_owned(cad.APP,cad.OWN,str(scratch),2)
    open_owned(cad.APP,cad.OWN,str(path),1)
    err=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
    assert cad.APP.ActivateDoc3(get_com_member(m,'GetTitle'),False,0,err) is not None
    component=add_component(m,str(path))
    assert component is not None and place_component(cad.APP,component,(0,0,0)) is not False
    assert get_com_member(m,'ForceRebuild3',False)
    result=get_interference_detection(m,detailed=True)
    assert not result['skipped'] and not result['count'],result
    cad.writejson(work.ROOT/'evidence/nano-inboard-service-check.json',{
        'covers_position':'inboard','cover_insertion':'from +X toward -X',
        'cover_withdrawal_mm':64,'USB_port_direction':'+X',
        'USB_plug_candidate_envelope_mm':[40,12,10],
        'nominal_probe_interferences':result['count'],
        'scope':'Straight assembly envelopes from the cover exit and connector end face. Actual plug radius, guide fit, cable bends and silicone require physical validation.'})
    cad.OWN.close_all()

if __name__=='__main__':
    try:
        with no_dimension_input_dialog(cad.APP):
            if sys.argv[1]=='parts':build()
            if sys.argv[1]=='install':
                work.install(expected_count=4,reopen_name='nano-inboard-reopen.json',expected_refs=33,
                             extra_views=(('nano_side','back'),))
            if sys.argv[1]=='access':check_access()
    finally:
        cad.OWN.close_all()
