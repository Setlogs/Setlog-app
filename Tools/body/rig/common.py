"""New body: weights, muscle areas and texture from the sculpt + registration -> out/body.json"""
import sys,json,pickle,gzip,base64,os;sys.path.insert(0,'scripts')
from view import *
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix,diags
from scipy.sparse.csgraph import dijkstra
import scipy.ndimage as nd,cv2
RES=1536
groups=['x','ch','sh','bi','tri','fo','abs','tr','lat','low','gl','q','ham','inner','hip','calf']
S=48.3
jo={k:np.array(v) for k,v in json.load(open('out/old_joints.json')).items()};jn=json.load(open('out/new_joints.json'))
O=np.load('out/old.npz');G=np.load('out/reg.npz');oP,oT,oY=G['P'],G['T'],G['Y'];first=G['first'];n=len(oP)
oW=np.zeros((n,38))
for k in range(4):np.add.at(oW,(np.arange(n),O['bi'][first][:,k].astype(int)),O['bw'][first][:,k]/255.)
oW/=oW.sum(1,keepdims=True)
bary_c=None
def surface(P,T,N,Q,NQ,k=10,nw=3.):
    """closest point on mesh -> triangle, barycentric (prefers matching normals)"""
    c=P[T].mean(1);fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
    d,i=cKDTree(c).query(Q,k=k,workers=12);best=np.full(len(Q),1e9);bt=np.zeros(len(Q),int);bb=np.zeros((len(Q),3))
    for j in range(k):
        t=T[i[:,j]];a,b,cc=P[t[:,0]],P[t[:,1]],P[t[:,2]];v0=b-a;v1=cc-a;v2=Q-a
        d00=(v0*v0).sum(1);d01=(v0*v1).sum(1);d11=(v1*v1).sum(1);d20=(v2*v0).sum(1);d21=(v2*v1).sum(1);de=np.maximum(d00*d11-d01*d01,1e-12)
        v=(d11*d20-d01*d21)/de;w=(d00*d21-d01*d20)/de;B=np.clip(np.stack([1-v-w,v,w],1),0,1);B/=B.sum(1,keepdims=True)
        q=a*B[:,:1]+b*B[:,1:2]+cc*B[:,2:];s=np.linalg.norm(Q-q,axis=1)+nw*(1-(fn[i[:,j]]*NQ).sum(1));m=s<best;best[m]=s[m];bt[m]=i[m,j];bb[m]=B[m]
    return bt,bb
mix=lambda A,T,t,b:(A[T[t]]*b.reshape(len(t),3,*[1]*(A.ndim-1))).sum(1)
def graph(P,T):
    E=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0);return E
def smoother(E,n):
    A=csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n));return diags(1/np.maximum(A.sum(1).A1 if hasattr(A.sum(1),'A1') else np.asarray(A.sum(1)).ravel(),1))@A
