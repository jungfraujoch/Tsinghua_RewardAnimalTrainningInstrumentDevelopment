from model import *
import ctypes
def resources():
 h=ctypes.windll.kernel32.OpenProcess(1024,False,g(app,'GetProcessID'))
 print('GDI',ctypes.windll.user32.GetGuiResources(h,0))
 ctypes.windll.kernel32.CloseHandle(h)
def preload():
 loaded={i['path'].lower() for i in open_document_report(app)}
 app.DocumentVisible(False,1)
 try:
  for p in root.glob('TB_*.SLDPRT'):
   if str(p).lower() in loaded or p.stem[3:] in ['2525x378','2525x563','4847A动片','4847A定片','M6沉头简化']:continue
   d,w=open_owned(app,own,p,1)
   assert Path(g(d,'GetPathName'))==p
 finally:app.DocumentVisible(True,1)
 resources()
if __name__=='__main__':resources()
