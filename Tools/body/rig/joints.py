import sys,json;sys.path.insert(0,'scripts')
from view import *
Z=np.load('out/highcm.npz');P=Z['P'];T=Z['T'];S=48.3
R=lambda f,l,u:np.array([l*S,(u+.0098)*S,f*S])   # rig coords (front,left,up)
H=P[P[:,0]>49.6];c=(H.min(0)+H.max(0))/2;e,r,u=axes(60,40)
def pick(x,y):
    q=c+r*(x-350)*.04+u*(350-y)*.04;d=P-q;m=(np.abs(d@r)<.35)&(np.abs(d@u)<.35)&(P[:,0]>40);t=(d@e)[m];return q+e*(t.min()+t.max())/2
j={}
j['wrist']=pick(380,300);j['thumb']=pick(318,355);j['thumb2']=pick(262,428)
mc=[pick(*a) for a in((340,500),(393,490),(442,495),(490,505))];pi=[pick(*a) for a in((337,612),(407,612),(462,607),(517,602))]
j['mcp']=np.mean(mc,0);j['pip']=np.mean(pi,0);j['index']=mc[0];j['pinky']=mc[3]
hd=(j['pip']-j['mcp']);hd/=np.linalg.norm(hd)
tips=[]
for p,m in zip(pi,mc):
    f=(p-m)/np.linalg.norm(p-m);d=P-p;a=d@f;rad=np.linalg.norm(d-a[:,None]*f,axis=1);k=(a>0)&(rad<1.3)&(a<9);tips.append(p+f*a[k].max())
j['tip']=np.mean(tips,0)
elbow=R(-.207,.812,2.561);sh=R(-.161,.394,2.93)
def sect(p,d,rad=9):
    d=d/np.linalg.norm(d);q=P-p;a=q@d;w=np.linalg.norm(q-a[:,None]*d,axis=1);k=(np.abs(a)<.4)&(w<rad);s=P[k];lo,hi=s.min(0),s.max(0);return (lo+hi)/2-0*d,hi-lo
for n,p,d,rad in(('elbow',elbow,j['wrist']-sh,8),('knee',R(-.009,.33,1.078),np.array([0,1,0]),12),('ankle',R(-.193,.368,.165),np.array([0,1,0]),7),('hip',R(0,.21,1.93),np.array([0,1,0]),30)):
    m,ext=sect(p,d,rad);print(n,'rig',p.round(1),'section mid',m.round(1),'ext',ext.round(1))
j.update(elbow=elbow,shoulder=sh)
for n,y in(('pelvis',1.93),('waist',2.35),('chest',2.75),('neck',3.12),('head',3.4)):
    k=(np.abs(P[:,1]-(y+.0098)*S)<.4)&(np.abs(P[:,0])<4);s=P[k];print(n,'y',round(y*S,1),'z',s[:,2].min().round(1),s[:,2].max().round(1))
k=P[:,1]<3;s=P[k&(P[:,0]>0)];print('foot x',s[:,0].min(),s[:,0].max(),'z',s[:,2].min(),s[:,2].max(),'top',P[:,1].max())
json.dump({k:list(v) for k,v in j.items()},open('out/hand_joints.json','w'))
for k,v in j.items():print(k,np.round(v,1))
