"""Restore the most recent M08 design to the single TM-120-500 assembly."""
import shutil
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import reorient_nano as layout
from sw_assembly import add_component, add_mate_coincident, get_interference_detection
from sw_connect import get_com_member, save_document
from sw_documents import open_owned
from sw_export import export_to_step
from sw_inspect import snapshot, failing_features
from sw_review import run_review, save_preview
from sw_runtime import no_dimension_input_dialog,place_component
from win32com.client import VARIANT
import pythoncom

work,cad=layout.work,layout.cad
FRAME=layout.FRAME
ADD=layout.ADD[:2]
FEATURES={
 'M08_Upright_Outer_Flush_Enclosure','M08_Inboard_Open_Cavity',
 'M08_Upper_And_Lower_Lid_Rails','M08_PosX_Lid_Entry','M08_PosX_USB_C_Window',
 'M08_Round_Encoder_Wire_Hole_D3p2','M08_USB_C_External_Rim_C0p5',
}

def build():
    if not (work.NEW/FRAME).exists():
        part=cad.Part.__new__(cad.Part)
        part.name,part.color,part.expected_bodies,part.n=Path(FRAME).stem,'#87969e',1,0
        part.model,_=open_owned(cad.APP,cad.OWN,str(work.PARTS/FRAME),1)
        found=set()
        feature=get_com_member(part.model,'FirstFeature')
        while feature is not None:
            if feature.Name in FEATURES:
                assert feature.SetSuppression2(1,2,None),feature.Name
                found.add(feature.Name)
            feature=get_com_member(feature,'GetNextFeature')
        assert found==FEATURES,FEATURES-found
        assert get_com_member(part.model,'EditRebuild3')
        part.done()
    if not (work.NEW/ADD[0]).exists():
        p=cad.Part(Path(ADD[0]).stem,'#579b8d')
        p.box(-207,-162,9,27,-91.8,-90.2,'Nano_Headerless_45x18_Upright')
        p.box(-196,-188,15,21,-90.2,-87.2,'MCU_Component_Envelope')
        for x in (-202,-174):
            p.box(x-2,x+2,12,15,-93,-91.8,f'Silicone_Bond_Pad_{x}')
        p.done()
    if not (work.NEW/ADD[1]).exists():
        layout.sliding_lid()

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
        assert len(refs)==32 and refs=={p.resolve() for p in work.PARTS.glob('*.SLDPRT') if not p.name.startswith('~$')}
        cad.OWN.close_all()
        cad.writejson(work.EVID/'nano-restored-reopen.json',{'rebuilt':True,'references':sorted(map(str,refs))})
        cad.writejson(work.EVID/'assembly-state.json',state)
        shutil.copy2(work.STAGE/step.name,step)
        shutil.copytree(work.EVID,work.ROOT/'evidence',dirs_exist_ok=True)
        shutil.copytree(work.PREV,work.ROOT/'previews',dirs_exist_ok=True)
    except BaseException:
        cad.OWN.close_all()
        for f in (asm,step,work.PARTS/FRAME):shutil.copy2(backup/f.name,f)
        for name in ADD:(work.PARTS/name).unlink(missing_ok=True)
        raise


if __name__=='__main__':
    try:
        with no_dimension_input_dialog(cad.APP):
            {'parts':build,'install':install}[sys.argv[1]]()
    finally:
        cad.OWN.close_all()
