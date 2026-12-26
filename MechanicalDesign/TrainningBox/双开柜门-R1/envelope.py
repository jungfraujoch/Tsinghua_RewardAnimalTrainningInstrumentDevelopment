"""Left/right symmetric conservative central gap, independent of the angle of the other door, in mm."""
from math import hypot,degrees,atan2
from pathlib import Path
import json
# x is measured from left jamb. Outward projection z positive
bounds={'硬框与端盖':(434,-25),'护角':(436,-7),'角板及螺钉':(430.5,-30.5),'拉手':(430.5,0),'开启的搭扣':(428.5,0),'左门插销':(346.5,-41)}
checks={}
for n,(x,z) in bounds.items():
 reach=hypot(x-3,5.8-z)
 checks[n]=dict(x=x,z=z,maxReach=reach,angle=degrees(atan2(5.8-z,x-3)),gap=869-2*reach)
print(checks)
Path('中缝包络.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),'utf8')
