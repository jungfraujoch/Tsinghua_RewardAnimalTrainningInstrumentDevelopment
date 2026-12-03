"""Integrate the approved M08 enclosure into the single treadmill project."""
import os
import shutil
import sys
from pathlib import Path

os.environ['TM_CAD_STAGE'] = '.nano-integration-work'
sys.path.insert(0,str(Path(__file__).resolve().parent))
import raise_crossbeams as work
from sw_assembly import add_component, add_mate_coincident,get_interference_detection
from sw_connect import get_com_member,save_document
from sw_documents import open_owned
from sw_export import export_to_step
from sw_inspect import snapshot,failing_features
from sw_part import sketch_circle,sketch_corner_rectangle
from sw_review import run_review,save_preview
from sw_runtime import no_dimension_input_dialog,place_component
from win32com.client import VARIANT
import pythoncom

cad=work.cad
FRAME='01_SideFrame_Left.SLDPRT'
ADD=('08_Nano_USB_C.SLDPRT','08_Service_Lid.SLDPRT','08_Encoder_Cable_Clip.SLDPRT')
X0,X1=-220,-155
Z0,Z1=-120,-90
Y0,Y1=18,34

def front_rect(part,x0,y0,x1,y1,z,depth,label):
    def profile(m):
        manager=m.SketchManager
        prior=manager.AddToDB
        manager.AddToDB=True
        try:sketch_corner_rectangle(m,cad.mm(x0),cad.mm(y0),cad.mm(x1),cad.mm(y1))
        finally:manager.AddToDB=prior
    part.frontcut(profile,z,depth,label)

def side_open(part,z0,y0,z1,y1,x,depth,label):
    def profile(m):
        sketch_corner_rectangle(m,cad.mm(-z1),cad.mm(y0),cad.mm(-z0),cad.mm(y1))
    part.op('Right Plane',profile,label,x,depth,True,cut_direction=True)

def frame():
    part=cad.Part.__new__(cad.Part)
    part.name,part.color,part.expected_bodies,part.n=Path(FRAME).stem,'#87969e',1,0
    part.model,_=open_owned(cad.APP,cad.OWN,str(work.PARTS/FRAME),1)
    part.box(X0,X1,Y0,Y1+1,Z0,Z1,'M08_Integral_65x30x16_Enclosure')
    front_rect(part,-218.7,19.4,-156.3,32.6,-120.2,2.4,'M08_Side_Service_Rebate')
    front_rect(part,-217.5,20,-157.5,32,-118.2,26.2,'M08_Side_Access_Pcb_Cavity')
    side_open(part,-110.3,23.1,-99.7,27.3,-220.2,3.2,'M08_USB_C_Opening_MinusX')
    side_open(part,-107.3,23.3,-102.7,28.7,-158.2,3.4,'M08_Encoder_Wire_Inlet')
    for x in (-212,-177):
        part.box(x-2,x+2,19.8,22,-114,-96,f'M08_PCB_Support_{x}')
    for x in (-213,-162):
        part.cyl(x,29.7,2.4,-118,-91.7,f'M08_Lid_Screw_Boss_{x}')
        def bore(m):sketch_circle(m,cad.mm(x),cad.mm(29.7),cad.mm(.8))
        part.frontcut(bore,-118.1,5.2,f'M08_M2_Pilot_{x}')
    part.done()

def board():
    part=cad.Part(Path(ADD[0]).stem,'#579b8d',bodies=2)
    part.box(-217,-172,22,23.6,-114,-96,'Headerless_Nano_45x18')
    part.box(-220,-213,23.6,26.6,-109.5,-100.5,'Board_USB_C_Receptacle_Envelope')
    part.box(-207,-199,23.6,26.6,-108,-102,'MCU_Component_Envelope')
    # The connector and PCB merge. Keep the electronic approximation as one solid.
    part.expected_bodies=1
    part.done()

def lid():
    part=cad.Part(Path(ADD[1]).stem,'#7497a9')
    part.box(-218.5,-156.5,19.6,32.4,-120,-118.05,'M08_Removable_Outboard_Lid')
    for x in (-213,-162):
        def hole(m):sketch_circle(m,cad.mm(x),cad.mm(29.7),cad.mm(1.15))
        part.frontcut(hole,-120.1,2.2,f'M2_Clearance_{x}')
    part.done()

def clip():
    part=cad.Part(Path(ADD[2]).stem,'#5a899d')
    part.box(-157.65,-154.95,23.5,28.5,-107.0,-103.0,'Strain_Relief_Clip_Envelope')
    part.box(-158.55,-157.5,22.8,29.2,-107.9,-102.1,'Inboard_Retaining_Flange')
    part.box(-155.0,-154.0,22.8,29.2,-107.9,-102.1,'Outboard_Retaining_Flange')
    def hole(m):sketch_circle(m,cad.mm(105),cad.mm(26),cad.mm(1.6))
    part.op('Right Plane',hole,'Nominal_Cable_Seat',-159,6,True,cut_direction=True)
    side_open(part,-105.55,26,-104.45,30,-159,6,'Clip_Snap_Slot')
    part.done()

def build():
    for name,action in zip((FRAME,*ADD),(frame,board,lid,clip)):
        if not (work.NEW/name).exists():action()

def install():
    asm=work.ROOT/'TM-120-500.SLDASM'
    step=work.ROOT/'TM-120-500.step'
    backup=work.STAGE/'rollback'
    backup.mkdir(exist_ok=False)
    for f in (asm,step,work.PARTS/FRAME):shutil.copy2(f,backup/f.name)
    try:
        for n in (FRAME,*ADD):shutil.copy2(work.NEW/n,work.PARTS/n)
        m,_=open_owned(cad.APP,cad.OWN,str(asm),2)
        first=[c for c in get_com_member(m,'GetComponents',True) if bool(get_com_member(c,'IsFixed'))]
        assert len(first)==1
        datum=first[0]
        for n in ADD:
            p,_=open_owned(cad.APP,cad.OWN,str(work.PARTS/n),1)
            err=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
            assert cad.APP.ActivateDoc3(get_com_member(m,'GetTitle'),False,0,err) is not None
            component=add_component(m,str(work.PARTS/n))
            assert component is not None and place_component(cad.APP,component,(0,0,0)) is not False
            for plane in ('前视基准面','上视基准面','右视基准面'):
                left=f'{plane}@{datum.Name2}@{asm.stem}'
                right=f'{plane}@{component.Name2}@{asm.stem}'
                add_mate_coincident(m,left,'PLANE',right,'PLANE',alignment=0)
            assert get_com_member(m,'EditRebuild3')
            cad.OWN.close(p)
        state=snapshot(m)
        assert not failing_features(state['features'])
        interference=get_interference_detection(m,detailed=True)
        cad.writejson(work.EVID/'interference.json',interference)
        assert not interference['skipped'] and not interference['count'],interference
        assert export_to_step(m,str(work.STAGE/step.name))
        report,_=run_review(m,str(work.PREV),basename='TM-120-500',views=('isometric','front','top','right'),expected_outputs=[str(asm)])
        assert report['evaluation']['status']!='fail'
        save_preview(m,work.PREV/'TM-120-500_nano_side.bmp','back')
        assert save_document(m,str(asm))
        cad.OWN.close_all()
        m,_=open_owned(cad.APP,cad.OWN,str(asm),2)
        assert not failing_features(snapshot(m)['features'])
        refs={Path(get_com_member(c,'GetPathName')).resolve() for c in get_com_member(m,'GetComponents',True)}
        assert len(refs)==33 and refs=={p.resolve() for p in work.PARTS.glob('*.SLDPRT') if not p.name.startswith('~$')}
        cad.OWN.close_all()
        cad.writejson(work.EVID/'nano-reopen.json',{'rebuilt':True,'references':sorted(map(str,refs))})
        cad.writejson(work.EVID/'assembly-state.json',state)
        shutil.copy2(work.STAGE/step.name,step)
        shutil.copytree(work.EVID,work.ROOT/'evidence',dirs_exist_ok=True)
        shutil.copytree(work.PREV,work.ROOT/'previews',dirs_exist_ok=True)
    except BaseException:
        cad.OWN.close_all()
        for f in (asm,step,work.PARTS/FRAME):shutil.copy2(backup/f.name,f)
        for name in ADD:(work.PARTS/name).unlink(missing_ok=True)
        raise

def access_check():
    asm=work.ROOT/'TM-120-500.SLDASM'
    step=work.ROOT/'TM-120-500.step'
    clip_name=ADD[2]
    backup=work.STAGE/'rollback-clip'
    backup.mkdir(exist_ok=False)
    for f in (asm,step,work.PARTS/clip_name):shutil.copy2(f,backup/f.name)
    try:
        updated=work.NEW/clip_name
        updated.unlink(missing_ok=True)
        clip()
        shutil.copy2(updated,work.PARTS/clip_name)
        m,_=open_owned(cad.APP,cad.OWN,str(asm),2)
        assert get_com_member(m,'ForceRebuild3',False)
        interference=get_interference_detection(m,detailed=True)
        assert not interference['skipped'] and not interference['count'],interference
        assert export_to_step(m,str(work.STAGE/step.name))
        for view in ('isometric','front','top','right'):
            save_preview(m,work.PREV/f'TM-120-500_{view}.bmp',view)
        save_preview(m,work.PREV/'TM-120-500_nano_side.bmp','back')
        assert save_document(m,str(asm))
        cad.OWN.close_all()
        probe=cad.Part('Nano_Service_Clearance_Probe','#dca96a',bodies=2)
        probe.box(-260,-220,20.5,30.5,-112,-98,'USB_Plug_40x14x10_Insertion_Corridor')
        probe.box(-218.5,-156.5,19.6,32.4,-140,-120,'Lid_Outboard_20mm_Travel')
        path=probe.done()
        scratch=work.STAGE/'Nano_Access_Check.SLDASM'
        shutil.copy2(asm,scratch)
        m,_=open_owned(cad.APP,cad.OWN,str(scratch),2)
        p,_=open_owned(cad.APP,cad.OWN,str(path),1)
        err=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
        assert cad.APP.ActivateDoc3(get_com_member(m,'GetTitle'),False,0,err) is not None
        component=add_component(m,str(path))
        assert component is not None and place_component(cad.APP,component,(0,0,0)) is not False
        assert get_com_member(m,'ForceRebuild3',False)
        clear=get_interference_detection(m,detailed=True)
        assert not clear['skipped'] and not clear['count'],clear
        cad.OWN.close_all()
        m,_=open_owned(cad.APP,cad.OWN,str(asm),2)
        assert not failing_features(snapshot(m)['features'])
        refs={Path(get_com_member(c,'GetPathName')).resolve() for c in get_com_member(m,'GetComponents',True)}
        assert len(refs)==33 and refs=={f.resolve() for f in work.PARTS.glob('*.SLDPRT') if not f.name.startswith('~$')}
        cad.OWN.close_all()
        cad.writejson(work.ROOT/'evidence/nano-service-check.json',{
            'modeled_enclosure_outer_mm':[65,30,16],'USB_port_direction':'-X',
            'usb_rectangular_probe_lwh_mm':[40,14,10],'usb_probe_x_mm':[-260,-220],
            'lid_removal_direction':'-Z','lid_withdrawal_mm':20,
            'candidate_probe_static_interferences':clear['count'],'components':len(refs),
            'scope':'Straight plug-body corridor and lid withdrawal envelope. Actual connector dimensions, screw-drive tool, cable bend, release and PCB extraction require physical validation.'})
        cad.writejson(work.ROOT/'evidence/nano-reopen.json',{'rebuilt':True,'references':sorted(map(str,refs))})
        shutil.copy2(work.STAGE/step.name,step)
        shutil.copy2(work.EVID/(Path(clip_name).stem+'.json'),work.ROOT/'evidence'/ (Path(clip_name).stem+'.json'))
        shutil.copytree(work.PREV,work.ROOT/'previews',dirs_exist_ok=True)
    except BaseException:
        cad.OWN.close_all()
        for f in (asm,step,work.PARTS/clip_name):shutil.copy2(backup/f.name,f)
        raise

if __name__=='__main__':
    try:
        with no_dimension_input_dialog(cad.APP):
            {'parts':build,'install':install,'access':access_check}[sys.argv[1]]()
    finally:
        cad.OWN.close_all()
