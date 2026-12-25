import numpy as np,sys
def load(p):
    b=open(p,'rb').read();n=int.from_bytes(b[80:84],'little');a=np.frombuffer(b[84:84+50*n],np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]));return a['v'].astype(float)
def loops(V,z,ax=2):
    seg=[]
    for t in V:
        d=t[:,ax]-z
        if (d>0).all() or (d<0).all():continue
        p=[]
        for i in range(3):
            j=(i+1)%3
            if (d[i]>0)!=(d[j]>0):p.append(t[i]+(t[j]-t[i])*d[i]/(d[i]-d[j]))
        if len(p)==2:seg.append(p)
    if not seg:return []
    S=np.array(seg);o=[i for i in range(3) if i!=ax];S=S[:,:,o].round(3);out=[];S=[tuple(map(tuple,s)) for s in S if tuple(s[0])!=tuple(s[1])]
    from collections import defaultdict
    m=defaultdict(list)
    for i,(a,b) in enumerate(S):m[a].append(i);m[b].append(i)
    us=set()
    for i in range(len(S)):
        if i in us:continue
        us.add(i);l=[*S[i]]
        while True:
            c=[k for k in m[l[-1]] if k not in us]
            if not c:break
            us.add(c[0]);a,b=S[c[0]];l.append(b if a==l[-1] else a)
        out.append(l)
    return out
def simp(l):
    r=[l[0]]
    for i in range(1,len(l)-1):
        a,b,c=map(np.array,(r[-1],l[i],l[i+1]));
        if abs(np.cross(b-a,c-b))>1e-3*np.linalg.norm(c-a):r.append(l[i])
    return r+[l[-1]]
if __name__=='__main__':
    V=load('../film/BINDER.stl');print(len(V),V.reshape(-1,3).min(0),V.reshape(-1,3).max(0))
    for z in(.3,.8,1.45,1.55,2.9,3.1,5):
        print('Z',z)
        for l in loops(V,z):
            q=simp(l);print('  ',len(q),[(round(float(a),2),round(float(b),2)) for a,b in q])
