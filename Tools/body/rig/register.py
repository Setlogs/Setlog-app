import sys,json,pickle;sys.path.insert(0,'scripts')
from view import *
from scipy.spatial import cKDTree
import scipy.sparse as sp
from scipy.sparse.linalg import splu
O=np.load('out/old.npz');jo={k:np.array(v) for k,v in json.load(open('out/old_joints.json')).items()}
jn={k:np.array(v) for k,v in json.load(open('out/hand_joints.json')).items()}
jn.update(hip=[10.1,93.4,-.5],knee=[13.4,52.3,-1.2],ankle=[17.8,8.2,-8.6],shoulder=[20.5,140.5,-5.8],elbow=[40,125.4,-8.8],clav=[2.3,143.2,-1],neck=[0,149.5,-6.5],skull=[0,160,-2.5],top=[0,177.8,-2.5],spine=[0,94,-1],mid=[0,110,-1.5],chest=[0,131,-4.5])
# ball of the foot: old proportions along the foot
jn['toe']=[19.9,3.4,3.6];jn={k:np.array(v,float) for k,v in jn.items()};jn['dip']=jn['pip']+.54*(jn['tip']-jn['pip'])
json.dump({k:[round(float(x),2) for x in v] for k,v in jn.items()},open('out/new_joints.json','w'))
u=lambda v:v/np.linalg.norm(v)
def fr(a,f):
    a=u(a);f=u(f-a*np.dot(a,f));return np.stack([a,f,np.cross(a,f)],1)
F=np.array([0,0,1.])
def seg(p,q,front_o=F,front_n=F,lat=1):
    A=fr(jo[q]-jo[p],front_o);B=fr(jn[q]-jn[p],front_n);s=np.linalg.norm(jn[q]-jn[p])/np.linalg.norm(jo[q]-jo[p]);M=B@np.diag([s,lat,lat])@A.T;return M,jn[p]-M@jo[p]
def torso(p,q,l):
    s=(jn[q][1]-jn[p][1])/(jo[q][1]-jo[p][1]);M=np.diag([l,s,l]);return M,jn[p]-M@jo[p]
hf=lambda j:u(j['index']-j['pinky'])
af=lambda j:j['wrist']-j['elbow']
B=[None]*38
B[0]=torso('spine','mid',1.05);B[1]=torso('spine','mid',1.05);B[2]=torso('mid','chest',1.05);B[3]=torso('chest','neck',1.05);B[4]=torso('neck','skull',1.);B[5]=torso('skull','top',1.)
B[6]=seg('clav','shoulder');B[7]=B[8]=seg('shoulder','elbow',F,F)
B[9]=seg('elbow','wrist',hf(jo),hf(jn));B[10]=B[9];B[11]=seg('wrist','mcp',hf(jo),hf(jn));B[12]=seg('mcp','pip',hf(jo),hf(jn));B[13]=seg('pip','tip',hf(jo),hf(jn));B[14]=B[15]=seg('thumb','thumb2',hf(jo),hf(jn))
B[16]=B[17]=seg('hip','knee');B[18]=B[19]=seg('knee','ankle');B[20]=B[21]=seg('ankle','toe',np.array([0,1.,0]),np.array([0,1.,0]))
P,idx=np.unique(O['P'].round(4),axis=0,return_inverse=True);first=np.zeros(len(P),int);first[idx]=np.arange(len(idx));T=idx[O['T']];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])];eye=O['eye'][first]
W=np.zeros((len(P),38));
for k in range(4):np.add.at(W,(np.arange(len(P)),O['bi'][first][:,k].astype(int)),O['bw'][first][:,k]/255.)
for b in range(22,38):W[:,b-16]+=W[:,b];W[:,b]=0
W/=W.sum(1,keepdims=True)
X=sum(W[:,[b]]*(P@B[b][0].T+B[b][1]) for b in range(22));X[P[:,0]==0,0]=0
Z=np.load('out/highcm.npz');HP,HT=Z['P'],Z['T'];HN=normals(HP,HT)
# drop inner faces/eyes: eyes keep out of matching
tree=cKDTree(HP)
E=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0);n=len(P)
D=sp.csr_matrix((np.r_[np.ones(len(E)),-np.ones(len(E))],(np.r_[range(len(E)),range(len(E))],np.r_[E[:,0],E[:,1]])),shape=(len(E),n));L=(D.T@D).tocsc()
ok0=eye==0;Y=X.copy()
# anatomical landmarks: (old x, old y, side) -> (new x, new y)
LM=[((2,121),(2,128.4),1),((9,119.5),(9,127.6),1),((15,121),(16,129.8),1),((1,136),(1,139),1),((8,141),(8,144),1),
 ((1,118.5),(1,125.4),1),((6.5,118.5),(6.5,123),1),((1,112.8),(1,116.4),1),((6.5,112.8),(6.5,116.4),1),((1,106.3),(1,108.4),1),((6,106.3),(6,108.4),1),((1,99.5),(1,103),1),((1,86),(1,86.5),1),
 ((.5,113.5),(.5,118),-1),((9.5,125),(9.5,130.5),-1),((9,136),(9,141),-1),((3.5,99.5),(3.5,110.5),-1),((8,101),(10.5,109),-1),((3,99.5),(3,102.5),-1),((9,79.3),(9,82),-1),((4,115),(4,117),-1)]
Pn=normals(P,T);li=[];lt=[]
for (ax,ay),(bx,by),sd in LM:
    c=np.where((Pn[:,2]*sd>.1)&(eye==0)&(W[:,9:16].sum(1)<.1))[0];li.append(c[np.hypot(P[c,0]-ax,P[c,1]-ay).argmin()])
    c=np.where((HN[:,2]*sd>.1)&(HP[:,0]>=0))[0];lt.append(HP[c[np.hypot(HP[c,0]-bx,HP[c,1]-by).argmin()]])
li=np.array(li);lt=np.array(lt)
for stiff in (60,30,15,8,4,2,1,.6,.3,.3):
    N=normals(Y,T);d,i=tree.query(Y,k=12);c=(HN[i]*N[:,None]).sum(2);s=d+4*(1-c);b=s.argmin(1);q=i[np.arange(n),b];dd=d[np.arange(n),b]
    # move along point-to-plane mostly
    tgt=Y+HN[q]*((HP[q]-Y)*HN[q]).sum(1,keepdims=True)*1.0+.3*((HP[q]-Y)-HN[q]*((HP[q]-Y)*HN[q]).sum(1,keepdims=True))
    w=((c[np.arange(n),b]>.5)&ok0).astype(float)*np.exp(-(dd/8)**2)
    if stiff>=.6:tgt[li]=lt;w[li]=40
    lu=splu((sp.diags(w+1e-4)+stiff*L).tocsc())
    dY=np.stack([lu.solve((w+1e-4)*(tgt-Y)[:,k]+0*n) for k in range(3)],1);Y=Y+dY;Y[P[:,0]==0,0]=0
    print(stiff,'mean dist',tree.query(Y[ok0])[0].mean().round(3),'p95',np.percentile(tree.query(Y[ok0])[0],95).round(3))
np.savez('out/reg.npz',P=P,T=T,X=X,Y=Y,W=W[:,:22],eye=eye,first=first,uv=O['uv'][first])
np.savez('out/regcheck.npz',Y=Y,T=T)
sys.exit()
v=[(0,0,40,90,0,95),(90,0,20,90,0,95),(180,0,40,90,0,95)]
def fig(PP,TT,C,out):render(PP,TT,C,v,out,620,900)
c=np.array([[.9,.5,.4],[.4,.6,.9],[.5,.8,.5],[.9,.8,.4],[.7,.5,.9],[.5,.8,.8],[.9,.6,.8],[.7,.7,.7]])
col=(W[:,:22]@c[np.arange(22)%8])
from concurrent.futures import ThreadPoolExecutor
import subprocess
J=np.array(list(jn.values()));bv,bt=balls(J,1.)
hx=HP[:,0]<-1e9
fig(np.r_[X,bv],np.r_[T,bt+n],np.r_[col,np.tile([0,0,0],(len(bv),1))],'render/reg0.png');fig(Y,T,col,'render/reg1.png')
m=HP[HT].mean(1)[:,0]>0
fig(HP,HT[m],np.full((len(HP),3),.8),'render/reg2.png')
subprocess.run('montage render/reg0.png render/reg1.png render/reg2.png -tile 1x3 -geometry 1400x+0+0 render/reg.png',shell=True)
