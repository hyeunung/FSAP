import numpy as np,sys
from sec import load;from lane import surf,zmap
def top(V,X,Y):                       # 판 윗면 높이(나팔 제외: 3.05 이하 면만)
    Z=np.full((len(Y),len(X)),-1.);gx,gy=np.meshgrid(X,Y)
    for t in V:
        if t[:,2].max()>3.05:continue
        a,b,c=t;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9:continue
        u=((gx-a[0])*(c[1]-a[1])-(c[0]-a[0])*(gy-a[1]))/d;v=((b[0]-a[0])*(gy-a[1])-(gx-a[0])*(b[1]-a[1]))/d
        m=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6);z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);Z=np.where(m,np.maximum(Z,z),Z)
    return Z
X=np.arange(8.25,30,.25);Y=np.arange(-46,3,.25)
for t,th in(("T06",6),("T10",10),("T16",16)):
    for w in("old","new"):
        Z=top(load(f'{w}_{t}.stl'),X,Y)
        for off in(0,4,8.5,12):
            q=zmap(surf(off,th,m=401),X,Y);ok=np.isfinite(q)&(Z>0);d=(Z-q)[ok];g=np.where(ok,Z-q,-9);j,i=np.unravel_index(g.argmax(),g.shape)
            print(t,w,'옮김',off,'가장 많이 막는 높이',d.max().round(2),'자리',X[i],Y[j],'| 0.85 넘게 막는 넓이 mm²',round((d>.85).sum()*.0625,1),'| 앞변(X29.5~30) 문턱',Z[:, -2:][(Y>-35)&(Y<3)].max().round(2))
P=surf(0);print('밑자락 가장자리',[(P[k,0,0].round(1),P[k,0,1].round(1)) for k in range(0,81,8)])
