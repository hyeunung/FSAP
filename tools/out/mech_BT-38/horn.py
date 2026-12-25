# BT-38 나팔 턱: 홈 바닥 원(중심 19,0 R12.5)을 매트가 앞뒤 2 흔들려도 피하는 원(중심 19,2)을 따라간다. n=+ 는 홈 빈 곳 쪽
import math,json
CX,CY,R0=19.,2.,12.5
SEC=[(28,90,180,3.6),(36,90,180,6.),(47,76,152,6.),(58,62,124,6.),(70,48,96,6.)]   # 각도, 옆면 각, 윗면 각, 입술 길이
D1,D2=1.0,2.2
def sec(an,al,be,c,th):
    H=th+2.;a,b=math.radians(al),math.radians(be)
    P0=(.5+.8*math.cos(a),-.5+.8*math.sin(a)) if al<89 else (.5,.3)
    P1=(.5+H*math.cos(a),-.5+H*math.sin(a));P2=(P1[0]+c*math.cos(b),P1[1]+c*math.sin(b))
    n1=(math.sin(a),-math.cos(a));n2=(math.sin(b),-math.cos(b));k=1/(1+n1[0]*n2[0]+n1[1]*n2[1]);m=((n1[0]+n2[0])*k,(n1[1]+n2[1])*k)
    o=lambda P,n,d:(P[0]+d*n[0],P[1]+d*n[1])
    return [o(P0,n1,D1),o(P1,m,D1),o(P2,n2,D1),o(P2,n2,D2),o(P1,m,D2),o(P0,n1,D2)]
def W(an,n,z):
    t=math.radians(an);r=R0-n;return(CX-r*math.cos(t),CY-r*math.sin(t),z)
if __name__=='__main__':
    # 자리 검사: 노루발(X<=3.5, Y>=-8), 매트(홈 바닥 원이 앞뒤 ±2 흔들림, Z 0~10 + 랏빠 1)
    g=[];f=[]
    for i in range(len(SEC)-1):
        A,B=sec(*SEC[i],10),sec(*SEC[i+1],10)
        for u in [k/20 for k in range(21)]:
            PA=[W(SEC[i][0],*p) for p in A];PB=[W(SEC[i+1][0],*p) for p in B];Q=[tuple(a+(b-a)*u for a,b in zip(p,q)) for p,q in zip(PA,PB)]
            for j in range(6):
                for v in [k/20 for k in range(20)]:
                    x,y,z=(a+(b-a)*v for a,b in zip(Q[j],Q[(j+1)%6]))
                    if 0<=z<=10: g.append((min(12.5-math.hypot(x-19,y-s) for s in(-2,-1,0,1,2)),x,y,z))
                    if x<=3.5 and y>=-8: f.append((x,y,z))
    print('옆벽-매트 최소 틈',[round(v,2) for v in min(g)],'노루발 밑 점',len(f)); 
    P=[W(s[0],*p) for s in SEC for p in sec(*s,10)];print('범위',[ (round(min(p[i] for p in P),1),round(max(p[i] for p in P),1)) for i in range(3)])
