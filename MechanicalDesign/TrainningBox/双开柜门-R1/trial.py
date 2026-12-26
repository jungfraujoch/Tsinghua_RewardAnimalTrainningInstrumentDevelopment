from pair import *
def trial(n):
 p=file(n,True)
 assert not p.exists()
 shutil.copyfile(src,p)
 d,w=open_owned(app,own,p,2)
 assert Path(g(d,'GetPathName'))==p
 print('opened',w,len(d.GetComponents(False)))
 orig=app.GetOpenDocumentByName(str(src))
 print('original dirty',g(orig,'GetSaveFlag') if orig else 'closed')
 cs=d.GetComponents(False)
 missing=[i.Name2 for i in cs if not g(i,'GetModelDoc2') and not g(i,'IsSuppressed')]
 print('missing',missing[:6])
 dump('载入',dict(warnings=w,missing=missing,components=len(cs),originalDirty=g(orig,'GetSaveFlag') if orig else None))
 assert not missing
 baseline=detect(d,'原有干涉')
 doors=fit(d)
 g(d,'ViewZoomtofit2')
 assert save_document(d)
 scan(d,doors,n)
def scan(d,doors,n):
 out=[]
 for l,r in [(0,0),(0,1),(0,3),(0,4.088),(0,5),(0,10),(0,15),(0,30),(0,45),(0,60),(0,75),(0,90),(1,90),(3,90),(5,90),(10,90),(15,90),(30,90),(45,90),(60,90),(75,90),(90,90),(45,45),(15,15),(5,5),(3,3),(1.693,1.693),(1,1),(90,0),(0,0)]:
  move(d,doors,l,r)
  rec=get_interference_detection(d,detailed=True)
  hits=[]
  for z in rec['interferences']:
   names=[i['name'] for i in z['components']]
   if any('TB_' in v for v in names):hits.append([names,round(z['volume_m3']*1e9,6)])
  print(l,r,rec['count'],len(hits),[v for v in hits if not any('滑块' in w or 'T母' in w for w in v[0])][:2])
  out.append(dict(L=l,R=r,total=rec['count'],door=hits,poses=[component_transform(c) for c in doors]))
  dump('开合记录',out)
  if (l,r) in [(90,90),(45,45),(0,90)]:save_preview(d,root/('整机_%d_%d.bmp'%(l,r)),'isometric')
 from sw_inspect import mass_properties
 st=dict(rebuild=g(d,'EditRebuild3'),mass=mass_properties(d),count=len(d.GetComponents(False)))
 assert st['rebuild']
 dump(n,st)
 review(d,n)
 assert save_document(d)
 assert sha(src)==json.loads(Path('基准.json').read_text('utf8'))['sha']
if __name__=='__main__':
 app.CommandInProgress=True
 try:trial(sys.argv[1])
 finally:app.CommandInProgress=False
