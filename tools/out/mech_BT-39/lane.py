# 랏빠 길(덮개 출구 X=30 → 나팔 입구) 밑면 높이 지도. 바인더 좌표. off = 출구 Y가 바인더에 대해 옮겨진 양
import numpy as np,math
from numpy import cos,sin
rad=math.pi/180;w=np.linspace(0,30,121)
def prof(an,th):
    from horn import SEC
    s=SEC[-1];H=th+2;al,be=s[1]*rad,s[2]*rad;L=H-.6
    sd=np.clip(w-10,0,L);tp=np.clip(w-10-L,0,None);un=np.minimum(w-10,0)
    return .45+un+sd*cos(al)+tp*cos(be),.5+sd*sin(al)+tp*sin(be)      # 밑자락 가운데 높이 .5(테이블 면 위)
def surf(off,th=10,xe=30.,m=81,k=1.05):
    n,z=prof(70,th);r=12.5-n;H0=np.c_[19-r*cos(70*rad),2-r*sin(70*rad),z]
    a=math.radians(70);T0=np.tile([sin(a),-cos(a),0],(len(w),1))     # 입구에서 거꾸로(출구 쪽) 나가는 방향
    E=np.c_[np.full_like(w,xe),-35+w+off,np.full_like(w,.5)];ln=np.linalg.norm(E-H0,axis=1)[:,None];T1=np.tile([1.,0,0],(len(w),1))
    u=np.linspace(0,1,m)[:,None,None];return (2*u**3-3*u**2+1)*H0+(u**3-2*u**2+u)*T0*ln*k+(-2*u**3+3*u**2)*E+(u**3-u**2)*T1*ln*k
def zmap(P,X,Y):
    Z=np.full((len(Y),len(X)),np.inf);dx=X[1]-X[0]
    i=np.round((P[...,0]-X[0])/dx).astype(int);j=np.round((P[...,1]-Y[0])/dx).astype(int);ok=(i>=0)&(i<len(X))&(j>=0)&(j<len(Y))
    np.minimum.at(Z,(j[ok],i[ok]),P[...,2][ok]-.5);return Z
if __name__=='__main__':
    X=np.arange(10,31,1.);Y=np.arange(-36,3,1.5);
    X=np.arange(10,31,1.);Y=np.arange(-36,6,1.)
    for off in(0,4,8.5,12):
        P=surf(off);l=np.linalg.norm(np.diff(P,axis=0),axis=2).sum(0);print('출구 옮김',off,'폭별 길이',l[[0,40,60,85,100,120]].round(1),'차',(l.max()-l.min()).round(1))
    for off in(0,8.5,12):
        Z=zmap(surf(off,m=241),X,Y);print('off',off,'밑면 Z (행 Y, 열 X)');print('      '+' '.join(f'{x:4.0f}' for x in X))
        for j in range(len(Y)-1,17,-1):print(f'{Y[j]:5.0f} '+' '.join('   .' if not np.isfinite(v) else f'{v:4.1f}' for v in Z[j]))
