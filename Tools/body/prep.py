import numpy as np,json
from load import load,R
SC=9.7
V,UV,G=load()
S=json.load(open(R+'rigs/default.mhskel'));B=S['bones']
def J(n):return V[S['joints'][n]].mean(0)
head=lambda b:J(B[b]['head']);tail=lambda b:J(B[b]['tail'])
W=json.load(open(R+'rigs/default_weights.mhw'))['weights']
quads=[q for q in G['body']]+[q for q in G['helper-l-eye']]+[q for q in G['helper-r-eye']]
eye0=len(G['body'])
used=sorted({c[0]-1 for q in quads for c in q});idx={v:i for i,v in enumerate(used)}
Y0=V[used][:,1].min()
def norm(p):
    p=np.array(p,float).copy();p[...,1]-=Y0;return p*SC
P=norm(V[used]);F=np.array([[idx[c[0]-1] for c in q] for q in quads]);FT=np.array([[c[1]-1 for c in q] for q in quads])
T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
def normals(P):
    n=np.zeros_like(P);f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for k in range(3):np.add.at(n,T[:,k],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
N=normals(P)
WM=np.zeros((len(used),0));names=[]
bw={}
for b,l in W.items():
    a=np.zeros(len(used))
    for i,w in l:
        if i in idx:a[idx[i]]=w
    bw[b]=a
joint={k:norm(v) for k,v in dict(hip=head('upperleg01.L'),knee=head('lowerleg01.L'),ankle=head('foot.L'),toe=head('toe1-1.L'),shoulder=head('upperarm01.L'),elbow=head('lowerarm01.L'),wrist=head('wrist.L'),clav=head('clavicle.L'),neck=head('neck01'),skull=head('head'),top=tail('head'),spine=head('spine05'),mid=head('spine03'),chest=head('spine01'),mcp=np.mean([head(f'finger{i}-1.L') for i in (2,3,4,5)],0),pip=np.mean([head(f'finger{i}-2.L') for i in (2,3,4,5)],0),tip=np.mean([tail(f'finger{i}-3.L') for i in (2,3,4,5)],0),thumb=head('finger1-1.L'),thumb2=head('finger1-2.L'),index=head('finger2-1.L'),pinky=head('finger5-1.L')).items()}
if __name__=='__main__':
    for k,v in joint.items():print(k,v.round(1))
    print(len(used),len(F))
