from common import *
# ---------- high mesh, left half
Z=np.load('out/highcm.npz');HP,HT=Z['P'],Z['T'];HN=normals(HP,HT);m=(HP[HT][:,:,0]>-1.).all(1);HT=HT[m];uq=np.unique(HT);ix=np.zeros(len(HP),int);ix[uq]=range(len(uq));HP,HN,HT=HP[uq],HN[uq],ix[HT];nh=len(HP)
HE=graph(HP,HT);HS=smoother(HE,nh);print('high',nh)
t,b=surface(oY,oT,None,HP,HN);X=mix(oP,oT,t,b)   # old-body coordinates of each point
own=mix(oW,oT,t,b)
# curvature, positive in creases
def crease(it,fine):
    Q=HP.copy();
    for _ in range(it):Q=HS@Q
    c=((Q-HP)*HN).sum(1)
    for _ in range(fine):c=HS@c
    return c
cr=crease(14,2);cr/=np.percentile(np.abs(cr),90);fine=crease(3,1);fine/=np.percentile(np.abs(fine),95)
# ---------- muscle patches in old space -> labels
K=pickle.load(open('out/patches.pkl','rb'));PT=K['PT'];np_=len(PT)
AX=X.copy();AX[:,0]=np.abs(AX[:,0])
best=np.full(nh,-1);U=np.zeros(nh);Vv=np.zeros(nh);ed=np.zeros(nh);wd=np.ones(nh);grids=[]
for k,(g,GG,h,width,length,both) in enumerate(PT):
    ZZ=np.stack([nd.zoom(GG[...,c],(4,4),order=1) for c in range(3)],-1);NV,NU=ZZ.shape[:2];d,i=cKDTree(ZZ.reshape(-1,3)).query(AX,workers=12,distance_upper_bound=1.7);i=np.where(np.isfinite(d),i,0)
    grids.append(ZZ);v=(i//NU)/(NV-1);uu=(i%NU)/(NU-1);wv=np.interp(v,np.linspace(0,1,GG.shape[0]),width);e=np.minimum(uu,1-uu)*wv
    ins=(d<1.6)&(uu>.004)&(uu<.996)&(v>.004)&(v<.996);best[ins]=k;U[ins]=uu[ins];Vv[ins]=v[ins];ed[ins]=e[ins];wd[ins]=wv[ins]
rel=ed/np.maximum(wd,.1)*2
xk=[k for k in range(np_) if PT[k][0]=='x']
hand=own[:,[11,12,13,14,15]].sum(1);foot=own[:,[20,21]].sum(1);head=own[:,5]
quiet=(hand>.5)|(foot>.5)|(head>.6)
seed=(best>=0)&(rel>.42)&(Vv>.05)&(Vv<.95)&(cr<.6)&~quiet
far=(best<0)&(cKDTree(HP[best>=0]).query(HP,workers=12)[0]>2.2)&~quiet
src=np.where(seed|far)[0];L=np.linalg.norm(HP[HE[:,0]]-HP[HE[:,1]],axis=1);cc=np.maximum(cr[HE[:,0]],cr[HE[:,1]]);cost=L*(1+7*np.clip(cc,0,2.5)**1.3)
A=csr_matrix((cost,(HE[:,0],HE[:,1])),shape=(nh,nh))
_,_,sr=dijkstra(A,directed=False,indices=src,min_only=True,return_predecessors=True)
lab=np.where(sr>=0,best[np.maximum(sr,0)],-1);lab[quiet]=-1
HSf=HS.astype('f4').tocsr()
def major(lab,it):
    for _ in range(it):
        one=np.zeros((nh,np_+1),'f4');one[np.arange(nh),lab+1]=1;s=(HSf@one)+one*.5;lab=s.argmax(1)-1
    return lab
lab=major(lab,14);lab[quiet]=-1
from scipy.sparse.csgraph import connected_components
same=lab[HE[:,0]]==lab[HE[:,1]];_,comp=connected_components(csr_matrix((np.ones(same.sum()),(HE[same,0],HE[same,1])),shape=(nh,nh)),directed=False)
size=np.bincount(comp);bigc={k:np.bincount(comp[lab==k]).argmax() for k in range(np_) if (lab==k).any()}
for k,c in bigc.items():lab[(lab==k)&(comp!=c)]=-1
gi=np.array([groups.index(p[0]) for p in PT]+[0]);gid=gi[lab]
bd=np.zeros(nh,bool);q=lab[HE[:,0]]!=lab[HE[:,1]];bd[HE[q].ravel()]=1
edge=cKDTree(HP[bd]).query(HP,workers=12)[0]
# ---------- fibre directions (old patch direction pushed onto the new body)
D=np.zeros((nh,3));v_=np.full(nh,.5)
warp=cKDTree(AX)
for k in range(np_):
    m=lab==k
    if not m.any():continue
    ZZ=grids[k];NV,NU=ZZ.shape[:2];s=ZZ[::5,::5].reshape(-1,3);d,i=warp.query(s,k=4,workers=12);w=1/(d+.1);w/=w.sum(1,keepdims=True);NW=(HP[i]*w[...,None]).sum(1).reshape(ZZ[::5,::5].shape)
    dv=np.gradient(NW,axis=0);dv/=np.maximum(np.linalg.norm(dv,axis=2,keepdims=True),1e-9);dv=nd.gaussian_filter(dv,(2,2,0));_,j=cKDTree(NW.reshape(-1,3)).query(HP[m],workers=12);D[m]=dv.reshape(-1,3)[j];v_[m]=(j//NW.shape[1])/(NW.shape[0]-1)
for _ in range(15):D=np.where((lab>=0)[:,None],.5*D+.5*(HS@D),0)
D-=HN*(D*HN).sum(1,keepdims=True);D/=np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1e-9)
gi=np.array([groups.index(p[0]) for p in PT]+[0])
np.savez('out/stage1.npz',HP=HP,HN=HN,HT=HT,X=X,own=own,cr=cr,fine=fine,lab=lab,gi=gi,gid=gid,bd=bd,edge=edge,D=D,v_=v_,quiet=quiet)
col=np.array([[.85,.85,.85],[.9,.4,.6],[.4,.85,.4],[.95,.35,.3],[.3,.5,.95],[.9,.7,.4],[.9,.8,.3],[.9,.3,.3],[.3,.6,.9],[.9,.5,.2],[.6,.4,.9],[.3,.8,.5],[.9,.6,.4],[.5,.9,.4],[.3,.8,.8],[.4,.5,.9]])
C=col[gid];C[bd&(lab>=0)]*=.45
render(HP,HT,C,[(0,0,38,90,0,92),(180,0,38,90,0,92),(90,0,20,90,0,92),(-60,0,20,90,0,92)],'render/labels.png',560,1100,HN)
