"""check.py [names|all] [-v]: collisions, feet, joints, grip and smoothness in 17 phases, measured on the skinned mesh"""
import os,sys,json,base64,gzip,numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial import cKDTree
from playwright.sync_api import sync_playwright
NT=17
def body():
    d=json.load(open('out/body.json'));raw=gzip.decompress(base64.b64decode(d['mesh']));at=0
    def rd(n,w,dt):
        nonlocal at
        s=np.dtype(dt).itemsize;b=np.frombuffer(raw,'u1',n*w*s,at).reshape(w,s,n).transpose(2,0,1).copy();at+=n*w*s;return np.cumsum(b.reshape(n,-1).view(dt).reshape(n,w),axis=0,dtype=dt)
    v=d['v'];P=rd(v,3,'<i2')/180;rd(v,2,'<u2');bi=rd(v,4,'u1').astype(int);bw=rd(v,4,'u1')/255.;at+=v;T=rd(d['t'],3,'<u2').astype(int)
    mir=lambda b:np.where(b<6,b,np.where(b<22,b+16,np.where(b<38,b-16,77-b)))
    M=P*[-1,1,1];return np.r_[P,M],np.r_[T,T[:,[0,2,1]]+v],np.r_[bi,mir(bi)],np.r_[bw,bw]
P,T,BI,BW=body();W=np.zeros((len(P),40))
for k in range(4):np.add.at(W,(np.arange(len(P)),BI[:,k]),BW[:,k])
W/=W.sum(1,keepdims=True)
Z={'torso':[0,1,2,3],'head':[4,5]}
for s,o,d in(('V',6,38),('H',22,39)):Z.update({s+'arm':[o+1,o+2],s+'fore':[o+3,o+4],s+'hand':[o+5,o+6,o+7,o+8,o+9,d],s+'thigh':[o+10,o+11],s+'shin':[o+12,o+13],s+'foot':[o+14,o+15]})
names=list(Z);part=np.stack([W[:,b].sum(1) for b in Z.values()],1);PID=part.argmax(1);PURE=part.max(1)>.93
LIM={'arm':2.5,'thigh':3.}
def skip(a,b):
    a,b=sorted((a,b));q={(a,b)}
    if a[0]==b[0] and a[0] in 'VH':
        ch=['arm','fore','hand'],['thigh','shin','foot']
        for c in ch:
            if a[1:] in c and b[1:] in c and abs(c.index(a[1:])-c.index(b[1:]))==1:return True
    return {a,b}<={'torso','head'}
# The twist angle has no fixed zero with the arm straight up; these were judged from the pictures.
OVERHEAD='overheadExtension dumbbellOverhead chinUp sideAbduction sideAdduction'.split()
FLAT='pushUp inclinePushUp benchDip climber birdDog'.split();STEPS='walk bandWalk adductor abductor climber'.split()
def pose(B):
    M=np.array(B).reshape(40,4,4).transpose(0,2,1);A=np.einsum('vb,bij->vij',W,M);return np.einsum('vij,vj->vi',A[:,:3,:3],P)+A[:,:3,3]
def nrm(X):
    n=np.zeros_like(X);f=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]])
    for k in range(3):np.add.at(n,T[:,k],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def inside(it,X):
    m,p,y,x,s=it[:5];p,y,x=map(np.array,(p,y,x));z=np.cross(x,y);q=X-p;a,b,c=q@y,q@x,q@z
    if m=='tube':return np.minimum(np.minimum(a,s[0]-a),s[1]-np.hypot(b,c))
    if m=='cube':return np.minimum(np.minimum(s[0]-abs(a),s[1]-abs(b)),s[2]-abs(c))
    return s[0]-np.linalg.norm(q,axis=1)
def u(v):v=np.array(v,float);return v/max(np.linalg.norm(v),1e-9)
RN=nrm(P);PALM={}
for i,(sd,h) in enumerate((('V',11),('H',27))):
    pd=np.array([-.73*(1-2*i),-.66,.14]);PALM[sd]=((W[:,h]>.9)&(RN@pd>.75),W[:,38+i]>.6,W[:,h]>.9)
def run(a):
    name,fr=a;R={}
    def hit(k,v,t,lim,extra=''):
        if v>lim and v>R.get(k,(0,))[0]:R[k]=(round(float(v),1),round(t/(NT-1),2),extra)
    feet=[[],[]];traj=[];leg_ok=[]
    for t,f in enumerate(fr):
        X=pose(f['bones']);N=nrm(X)
        for sd,(pm,tp,hd) in PALM.items():
            c=(X[tp].mean(0)-X[hd].mean(0))@u(N[pm].mean(0))
            if c<-.3 and name not in FLAT:hit('FINGRAR BÖJDA BAKÅT',-c,t,0,sd)
        traj.append(np.array(f['pts']))
        hit('golv',-X[:,1].min(),t,.6,names[PID[X[:,1].argmin()]])
        for j,it in enumerate(f['items']):
            d=inside(it,X);col=it[5];pad=col==[.13,.13,.14] or col==[.2,.2,.22] or col==[.2,.2,.21];soft=3.4 if pad else 1.2 if it[0]=='tube' and it[4][1]<.8 else .6
            for z,n in enumerate(names):
                m=(PID==z)
                if n.endswith('hand'):lim=max(soft,2.05)
                else:lim=soft
                v=d[m].max();hit(f"{n}~{it[0]}{j}{'(dyna)' if pad else ''}",v,t,lim)
        for i,n in enumerate(names):
            for k,o in enumerate(names):
                if i==k or skip(n,o) or not n[1:] in('arm','fore','hand','thigh','shin','foot'):continue
                A=np.where((PID==i)&PURE)[0];B=np.where((PID==k)&PURE)[0]
                lo,hi=X[B].min(0),X[B].max(0);A=A[((X[A]>lo)&(X[A]<hi)).all(1)]
                if o=='torso' and n[1:] in('arm','thigh'):   # skin folds in the armpit and groin are not collisions
                    side='HV'.index(n[0]);c=np.array(f['arms'][side]['shoulder'] if n[1:]=='arm' else f['legs'][side]['socket']);rr=13 if n[1:]=='arm' else 20
                    A=A[np.linalg.norm(X[A]-c,axis=1)>rr];B=B[np.linalg.norm(X[B]-c,axis=1)>rr]
                if not len(A) or not len(B):continue
                KT=cKDTree(X[B]);d,q=KT.query(X[A],k=3);dep=np.stack([-((X[A]-X[B[q[:,c]]])*N[B[q[:,c]]]).sum(1) for c in range(3)],1).min(1);dep=np.where(d[:,0]<9,np.minimum(dep,d[:,0]+.5),0)
                hit(f'{n}×{o}',np.sort(dep)[-3:].min() if len(dep)>2 else 0,t,LIM.get(n[1:],1.5)+(1 if o in('torso',) and n[1:] in('arm','thigh') else 0))
        for s,l in enumerate(f['legs']):
            foot=names.index('VH'[1-s]+'foot');q=X[PID==foot];low=q[:,1].min();toe=u(l['toe']);sf=u(l['shinFront'])
            if toe@sf<-.05:hit('FOT BAKÅT',1-toe@sf,t,0,'VH'[1-s])
            th=np.array(l['knee'])-l['socket'];h=np.array([th[0],0,th[2]]);tf=np.array([toe[0],0,toe[2]])
            if np.linalg.norm(h)>18 and np.linalg.norm(tf)>.5 and low<1.2 and name!='sidePlank' and q[:,1].max()<16 and th[1]>-38:hit('fot-knä-vinkel',np.degrees(np.arccos(np.clip(u(h)@u(tf),-1,1))),t,32,'VH'[1-s])
            feet[s].append((low,l['joint'],q[:,1].max()))
            a1=u(np.array(l['knee'])-l['socket']);a2=u(np.array(l['ankle'])-l['knee']);fl=np.degrees(np.arccos(np.clip(a1@a2,-1,1)));hit('knäböjning',fl,t,150);hit('lårvridning',abs(l['turn']),t,60,'VH'[1-s])
            sh=u(np.array(l['ankle'])-l['knee']);hit('fotled',abs(np.degrees(np.arcsin(np.clip(toe@sh,-1,1)))) if toe@sh<0 else 0,t,46);hit('fotled sträckt',np.degrees(np.arcsin(np.clip(toe@sh,-1,1))),t,90 if low<3 else 68)
        for s,r in enumerate(f['arms']):
            a1=u(np.array(r['elbow'])-r['shoulder']);a2=u(np.array(r['hand'])-r['elbow']);fl=np.degrees(np.arccos(np.clip(a1@a2,-1,1)));hit('armbåge',fl,t,150)
            hit('handled',np.degrees(np.arccos(np.clip(a2@u(r['f']),-1,1))),t,95 if name in FLAT else 60,'VH'[1-s]);hit('underarmsvridning',abs(r['turns'][1]) if fl>25 else 0,t,120,'VH'[1-s]);hit('överarmsvridning',abs(r['turns'][0]) if fl>20 and name not in OVERHEAD else 0,t,120,'VH'[1-s])
    for s in(0,1):
        lo=np.array([q[0] for q in feet[s]]);jt=np.array([q[1] for q in feet[s]])
        if (lo<1.2).all() and name not in STEPS:
            sl=np.linalg.norm((jt-jt[0])[:,[0,2]],axis=1).max()
            if sl>.7:R['fotglid '+'HV'[s]]=(round(float(sl),1),'','')
    J=np.array(traj);v=np.linalg.norm(np.diff(J,axis=0),axis=2);jump=np.linalg.norm(np.diff(J,2,axis=0),axis=2)
    rng=np.linalg.norm(J.max(0)-J.min(0),axis=1).max()
    if jump.max()>max(2.6,.04*rng):R['hopp']=(round(float(jump.max()),1),round(float((np.unravel_index(jump.argmax(),jump.shape)[0]+1)/(NT-1)),2),['armbågeH','handH','armbågeV','handV','knäH','ankelH','knäV','ankelV','höft','bröst'][np.unravel_index(jump.argmax(),jump.shape)[1]])
    return name,R
JS='''async([names,n])=>{await loadFilm();const o={};for(const k of names){const m=moves.motions[k];moves.build(m);o[k]=Array.from({length:n},(_,i)=>{const s=moves.partsAt(m,(x=>x*x*(3-2*x))(i/(n-1))),J=s.J;return {bones:[...s.bones],items:s.items,legs:J.legs.map(l=>({toe:l.toe,shinFront:l.shinFront,knee:l.knee,socket:l.socket,ankle:l.ankle,joint:l.joint,turn:l.turn})),arms:J.arms.map(a=>({elbow:a.elbow,shoulder:a.shoulder,hand:a.hand,f:a.f,turns:a.turns})),pts:[...J.arms.flatMap(a=>[a.elbow,a.hand]),...J.legs.flatMap(l=>[l.knee,l.ankle]),J.hip,J.chest]}})}return o}'''
def fetch(names):
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page();g.goto('file://'+os.path.abspath('dev/index.html')+'')
        if names==['all']:names=g.evaluate("[...new Set(moves.list.map(m=>Object.keys(moves.motions).find(k=>moves.motions[k]===m.motion)))]")
        r=g.evaluate(JS,[names,NT]);b.close();return r
def listing():
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page();g.goto('file://'+os.path.abspath('dev/index.html')+'');r=g.evaluate("[...new Set(moves.list.map(m=>Object.keys(moves.motions).find(k=>moves.motions[k]===m.motion)))]");b.close();return r
def both(n):return [run(x) for x in fetch(n).items()]
if __name__=='__main__':
    n=[a for a in sys.argv[1:] if a[0]!='-'][0].split(',')
    if n==['all']:n=listing()
    with ProcessPoolExecutor(12) as ex:out=dict(x for part in ex.map(both,[n[i::12] for i in range(12) if n[i::12]]) for x in part)
    json.dump(out,open('out/check.json','w'),ensure_ascii=False)
    bad={k:v for k,v in out.items() if v};print(len(out)-len(bad),'av',len(out),'utan anmärkning')
    for k,v in bad.items():print(k,'; '.join(f"{a} {b[0]}@{b[1]}{b[2] and ' '+str(b[2])}" for a,b in v.items()))
