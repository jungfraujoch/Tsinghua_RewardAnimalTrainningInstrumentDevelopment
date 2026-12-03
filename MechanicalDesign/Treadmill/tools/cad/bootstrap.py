import os, sys, runpy
from pathlib import Path
root = Path(__file__).resolve().parents[2]
dep = root / '.cad-python'
sys.path[:0] = [str(dep), str(dep/'win32'), str(dep/'win32/lib'), str(dep/'Pythonwin')]
os.add_dll_directory(str(dep/'pywin32_system32'))
sys.path.insert(0, r'C:/Users/hello/.codex/skills/solidworks/scripts')
if __name__ == '__main__':
    target = sys.argv[1]
    sys.argv = sys.argv[1:]
    runpy.run_path(target, run_name='__main__')
