"""Remove M08 geometry and its two components from the sole live assembly."""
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
from sw_review import save_preview
from sw_runtime import no_dimension_input_dialog
from win32com.client import VARIANT
import pythoncom

work,cad=layout.work,layout.cad
FRAME=layout.FRAME
REMOVED=set(layout.ADD[:2])

def open_part(name,color):
    p=cad.Part.__new__(cad.Part)
    p.name,p.color,p.expected_bodies,p.n=Path(name).stem,color,1,0
    p.model,_=open_owned(cad.APP,cad.OWN,str(work.PARTS/name),1)
    return p

def build():
    p=open_part(FRAME,'#87969e')
    model=p.model
    features=[]
    feature=get_com_member(model,'FirstFeature')
    while feature is not None:
        if feature.Name.startswith('M08_') and not get_com_member(feature,'IsSuppressed'):
            features.append(feature)
        feature=get_com_member(feature,'GetNextFeature')
    assert features
    for feature in reversed(features):
        assert feature.SetSuppression2(0,2,None),feature.Name
    assert get_com_member(model,'EditRebuild3')
    p.done()

def install():
    asm=work.ROOT/'TM-120-500.SLDASM'
    step=work.ROOT/'TM-120-500.step'
    backups=work.STAGE/'rollback'
    backups.mkdir(exist_ok=True)
    originals=(asm,step,work.PARTS/FRAME)
    for f in originals:shutil.copy2(f,backups/f.name)
    try:
        shutil.copy2(work.NEW/FRAME,work.PARTS/FRAME)
        m,_=open_owned(cad.APP,cad.OWN,str(asm),2)
        targets=[c.Name2 for c in get_com_member(m,'GetComponents',True)
                 if Path(get_com_member(c,'GetPathName')).name in REMOVED]
        assert len(targets)==2
        for name in targets:
            m.ClearSelection2(True)
            assert m.Extension.SelectByID2(name+'@'+asm.stem,'COMPONENT',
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
        assert save_document(m,str(asm))
        cad.OWN.close_all()
        m,_=open_owned(cad.APP,cad.OWN,str(asm),2)
        assert not failing_features(snapshot(m)['features'])
        paths={Path(get_com_member(c,'GetPathName')).resolve() for c in get_com_member(m,'GetComponents',True)}
        assert len(paths)==30 and paths=={p.resolve() for p in work.PARTS.glob('*.SLDPRT') if p.name not in REMOVED and not p.name.startswith('~$')}
        cad.OWN.close_all()
        cad.writejson(work.EVID/'nano-removal-reopen.json',{'rebuilt':True,'references':sorted(map(str,paths))})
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
