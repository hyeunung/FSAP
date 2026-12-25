import json
from gen38 import *
L=[C("motion.play",study="REST",step=0,quiet=True)]
for j in("J_U7_KIT_T06","J_U7_KIT_T16"): L.append(C("joint.drive",joint=j,value=0,quiet=True))
B={"T06":"STEP대기_BINDER_30_T06","T10":"STEP대기_BINDER_30_RX14","T16":"STEP대기_BINDER_30_T16"}
for t,th in(("T06",6),("T10",10),("T16",16)): L+=[C("component.activate",component="U7_BIND_"+t)]+edit(B[t],th,t)
L+=[C("component.activate",component=0),C("material.assign",bodies=list(B.values()),material="Steel"),C("inspect.measure",bodies=list(B.values())),C("motion.play",study="REST",step=0,quiet=True),C("document.inspect",measure=False,sketches=False,bodies=False,joints=False,timeline="summary"),C("inspect.measure",names_only=True)]
json.dump(L,open('edit.json','w'),ensure_ascii=False)
