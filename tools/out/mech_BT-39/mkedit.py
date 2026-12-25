import json
from gen39 import *
L=[C("motion.play",study="REST",step=0,quiet=True)]
for j in("J_U7_KIT_T06","J_U7_KIT_T16"): L.append(C("joint.drive",joint=j,value=0,quiet=True))
B={"T06":"STEP대기_BINDER_30_T06","T10":"STEP대기_BINDER_30_RX14","T16":"STEP대기_BINDER_30_T16"}
for t in B: L+=[C("component.activate",component="U7_BIND_"+t)]+flat(B[t],t)
L+=[C("component.activate",component=0),C("inspect.measure",bodies=list(B.values())),C("motion.play",study="REST",step=0,quiet=True),C("document.inspect",measure=False,sketches=False,bodies=False,joints=False,timeline="summary"),C("inspect.measure",names_only=True),C("file.export_stl",path="full_T10.stl",bodies=[B["T10"]]),C("file.export_stl",path="BINDER.stl",bodies=[B["T10"]],quality="fine")]
json.dump(L,open('edit.json','w'),ensure_ascii=False)
