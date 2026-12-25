import json,sys,math
from horn import *
def C(cmd,**p): return {"command":cmd,"params":p}
GROUPS=[range(5)]
r3=lambda v:round(v,4)
def poly(nm,pts,plane="XY"): return [C("sketch.create",plane=plane,name=nm),C("sketch.line",points=[[r3(a),r3(b)] for a,b in pts],closed=True),C("sketch.finish")]
P=lambda an,r:(CX-r*math.cos(math.radians(an)),CY-r*math.sin(math.radians(an)))
def edit(body,th,tag):
    T=[body];z1=th+6
    L=[C("solid.box",corner=[-6,-23,3],length=19,width=20,height=z1,operation="cut",targets=T,name=f"BT38_{tag}_OLDJAW")]
    L+=poly(f"SK_BT38_{tag}_CUT",[P(a,14.2) for a in range(0,101,5)]+[(CX,CY)])
    L+=[C("solid.extrude",sketch=f"SK_BT38_{tag}_CUT",distance=3,operation="cut",targets=T,name=f"BT38_{tag}_TAPE_SLOT")]
    L+=poly(f"SK_BT38_{tag}_WEB",[P(28,9.9),P(36,9.9),P(47,9.2),P(58,8.2),P(70,6.6),P(85,6.6),P(100,6.6),(23,-5),(30,-5),(30,-1),(18,1.5)])
    L+=[C("solid.extrude",sketch=f"SK_BT38_{tag}_WEB",distance=3,operation="join",targets=T,name=f"BT38_{tag}_WEB")]
    for i,s in enumerate(SEC):
        t=math.radians(s[0]);n=(math.cos(t),math.sin(t),0)
        pl={"origin":[r3(CX-R0*n[0]),r3(CY-R0*n[1]),0],"x_dir":[n[0],n[1],0],"y_dir":[0,0,1]}
        L+=poly(f"SK_BT38_{tag}_S{i}",sec(*s,th),pl)
    H=f"BT38_{tag}_H"
    q=lambda i:{"sketch":f"SK_BT38_{tag}_S{i}"}
    for k,g in enumerate(GROUPS):
        e={"operation":"new","body_name":H} if k==0 else {"operation":"join","targets":[H]}
        L.append(C("solid.loft",sections=[q(i) for i in g],name=f"BT38_{tag}_HORN_{k+1}",**e))
    L.append(C("solid.box",corner=[5,-14,-6],length=20,width=18,height=6,operation="cut",targets=[H],name=f"BT38_{tag}_TRIM_Z0"))
    L.append(C("solid.combine",target=body,tools=[H],operation="join",name=f"BT38_{tag}_JOIN"))
    return L
def base(b,z1):
    return poly("F",[[8,-9.5],[12,-9.5],[12,-4],[30,-4],[30,-45],[8,-22]])+[C("solid.extrude",sketch="F",distance=3,operation="new",body_name=b)]+[C("solid.box",corner=[8,-22,3],length=4,width=12.5,height=z1-3,operation="join",targets=[b]),C("solid.box",corner=[-3,-22,z1-1.5],length=15,width=11.5,height=1.5,operation="join",targets=[b])]
if __name__=='__main__':
    for t,th in(("T06",6),("T10",10),("T16",16)): json.dump(base("B",th+4)+edit("B",th,t)+[C("inspect.measure",bodies=["B"]),C("inspect.measure",names_only=True)],open(f"dry_{t}.json","w"),ensure_ascii=False)
