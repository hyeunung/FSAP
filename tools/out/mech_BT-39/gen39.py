# BT-39 바인더 바닥판: 랏빠 지나는 면을 0.8로 낮추고 덮개 쪽 앞변을 경사로
import json,sys,math
import gen38
from gen38 import C,poly,P
T_FLOOR,T_RIM,NOSE,XR=.8,1.5,.2,26.
RIM=[(7,-20.5),(8,-20.5),(12,-24.3),(16,-28.3),(20,-32.3),(23,-35.2),(25,-36.3),(31,-36.3)]      # 랏빠 밑자락 가장자리(출구 Y -35)보다 바깥
def flat(body,tag):
    T=[body];arc=[P(a,13.) for a in(58,64,70,76,82,88,94)]+[(20.,-10.9)]
    L=poly(f"SK_BT39_{tag}_A",[(7,-9),*arc,(20,-5.6),(22,-5.6),(22,3),(31,3),(31,-47),(7,-47)],{"origin":[0,0,T_RIM],"x_dir":[1,0,0],"y_dir":[0,1,0]})
    L+=[C("solid.extrude",sketch=f"SK_BT39_{tag}_A",distance=3-T_RIM+.1,operation="cut",targets=T,name=f"BT39_{tag}_TO_1_5")]
    L+=poly(f"SK_BT39_{tag}_B",[(7,-9),*arc,(20,-6),(22,-6),(24,-6),(24,3),(31,3),*RIM[::-1]],{"origin":[0,0,T_FLOOR],"x_dir":[1,0,0],"y_dir":[0,1,0]})
    L+=[C("solid.extrude",sketch=f"SK_BT39_{tag}_B",distance=T_RIM-T_FLOOR+.1,operation="cut",targets=T,name=f"BT39_{tag}_TO_0_8")]
    L+=poly(f"SK_BT39_{tag}_R",[(XR,T_FLOOR),(30.5,NOSE-(T_FLOOR-NOSE)*.5/(30-XR)),(30.5,1.2),(XR,1.2)],{"origin":[0,3,0],"x_dir":[1,0,0],"y_dir":[0,0,1]})   # 법선 -Y
    L+=[C("solid.extrude",sketch=f"SK_BT39_{tag}_R",distance=39.3,operation="cut",targets=T,name=f"BT39_{tag}_RAMP")]
    return L
if __name__=='__main__':
    for t,th in(("T06",6),("T10",10),("T16",16)):
        b=gen38.base("B",th+4)+[C("solid.box",corner=[30,-46,0],length=32,width=8,height=1.5,operation="join",targets=["B"])]+gen38.edit("B",th,t)
        m=C("inspect.measure",bodies=["B"])
        json.dump(b+[m,C("file.export_stl",path=f"old_{t}.stl",bodies=["B"])]+flat("B",t)+[m,C("file.export_stl",path=f"new_{t}.stl",bodies=["B"]),C("inspect.measure",names_only=True)],open(f"dry_{t}.json","w"),ensure_ascii=False)
