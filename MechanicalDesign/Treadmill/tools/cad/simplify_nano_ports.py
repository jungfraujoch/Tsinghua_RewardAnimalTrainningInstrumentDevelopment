"""Remove the M08 clip and solid USB placeholder, and finish the live openings."""
import shutil
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import reorient_nano as layout
from sw_assembly import get_interference_detection
from sw_connect import get_com_member,save_document
from sw_documents import open_owned
from sw_export import export_to_step
from sw_inspect import failing_features,snapshot
from sw_part import sketch_circle
from sw_review import save_preview
from sw_runtime import no_dimension_input_dialog
from win32com.client import VARIANT
import pythoncom

work,cad=layout.work,layout.cad
FRAME,BOARD,CLIP=layout.FRAME,layout.ADD[0],layout.ADD[-1]

def open_part(name,color):
    p=cad.Part.__new__(cad.Part)
    p.name,p.color,p.expected_bodies,p.n=Path(name).stem,color,1,0
    p.model,_=open_owned(cad.APP,cad.OWN,str(work.PARTS/name),1)
    return p

def suppress(model,name):
    feature=model.FeatureByName(name)
    assert feature is not None and feature.SetSuppression2(0,2,None),name
    assert get_com_member(model,'EditRebuild3')

def build():
    if not (work.NEW/FRAME).exists():
        p=open_part(FRAME,'#87969e')
        suppress(p.model,'M08_NegX_Encoder_Inlet')
        def hole(m):
            e=sketch_circle(m,cad.mm(89),cad.mm(18.2),cad.mm(1.6))
            assert e is not None
        p.op('Right Plane',hole,'M08_Round_Encoder_Wire_Hole_D3p2',-220.3,3.1,True,cut_direction=True)
        def is_usb_rim(a,b):
            return (a[0]==b[0]==-155 and all(12.8<=q[1]<=23.2 and -91.7<=q[2]<=-86.3 for q in (a,b))
                    and ((a[1]==b[1] and a[1] in (12.8,23.2)) or
                         (a[2]==b[2] and a[2] in (-91.7,-86.3))))
        edges=cad.straight_edges(p.model,is_usb_rim)
        assert len(edges)==4,len(edges)
        cad.apply_edge_finish(p,edges,'M08_USB_C_External_Rim_C0p5',0.5)
        p.done()
    if not (work.NEW/BOARD).exists():
        p=open_part(BOARD,'#579b8d')
        suppress(p.model,'Board_USB_C_Envelopes_PosX')
        p.done()

def install():
    asm=work.ROOT/'TM-120-500.SLDASM'
    step=work.ROOT/'TM-120-500.step'
    backups=work.STAGE/'rollback'
    backups.mkdir(exist_ok=True)
    originals=(asm,step,work.PARTS/FRAME,work.PARTS/BOARD)
    for f in originals:shutil.copy2(f,backups/f.name)
    try:
        for name in (FRAME,BOARD):shutil.copy2(work.NEW/name,work.PARTS/name)
        m,_=open_owned(cad.APP,cad.OWN,str(asm),2)
        target=[c for c in get_com_member(m,'GetComponents',True)
                if Path(get_com_member(c,'GetPathName')).name==CLIP]
        assert len(target)==1
        m.ClearSelection2(True)
        assert m.Extension.SelectByID2(target[0].Name2+'@'+asm.stem,'COMPONENT',
            0,0,0,False,0,VARIANT(pythoncom.VT_DISPATCH,None),0)
        assert m.Extension.DeleteSelection2(3)
        assert get_com_member(m,'ForceRebuild3',False)
        state=snapshot(m)
        assert not failing_features(state['features'])
        res=get_interference_detection(m,detailed=True)
        assert not res['skipped'] and not res['count'],res
        assert export_to_step(m,str(work.STAGE/step.name))
        for view in ('isometric','front','top','right'):
            save_preview(m,work.PREV/f'TM-120-500_{view}.bmp',view)
        save_preview(m,work.PREV/'TM-120-500_nano_side.bmp','back')
        assert save_document(m,str(asm))
        cad.OWN.close_all()
        m,_=open_owned(cad.APP,cad.OWN,str(asm),2)
        assert not failing_features(snapshot(m)['features'])
        paths={Path(get_com_member(c,'GetPathName')).resolve() for c in get_com_member(m,'GetComponents',True)}
        assert len(paths)==32 and paths=={p.resolve() for p in work.PARTS.glob('*.SLDPRT') if p.name!=CLIP and not p.name.startswith('~$')}
        cad.OWN.close_all()
        cad.writejson(work.EVID/'nano-ports-reopen.json',{'rebuilt':True,'references':sorted(map(str,paths))})
        cad.writejson(work.EVID/'assembly-state.json',state)
        cad.writejson(work.EVID/'interference.json',res)
        shutil.copy2(work.STAGE/step.name,step)
        shutil.copytree(work.EVID,work.ROOT/'evidence',dirs_exist_ok=True)
        shutil.copytree(work.PREV,work.ROOT/'previews',dirs_exist_ok=True)
    except BaseException:
        cad.OWN.close_all()
        for f in originals:shutil.copy2(backups/f.name,f)
        raise

if __name__=='__main__':
    try:
        with no_dimension_input_dialog(cad.APP):
            {'parts':build,'install':install}[sys.argv[1]]()
    finally:
        cad.OWN.close_all()
