from charts import *
from scipy.spatial import cKDTree
bones_main=dict(T=(bA,bY,part==0,1/3.5,1),A=(aA,aT,(arm>.35)&(P[:,0]>0),1/11,28),F=(fA,fT,(fore+hand>.3)&(P[:,0]>0),1/13,29),H=(tA,tT,(thigh>.3)&(P[:,0]>0),1/7,41),S=(sA,sT,(shin>.3)&(P[:,0]>0),1/10,45))
side=P[:,0]>-.3
def pick(k,a,t):
    ang,tt,m,ka,kt=bones_main[k];m=m&side
    da=np.abs((ang[m]-a+180)%360-180)*ka;dt=(tt[m]-t)*kt
    d=np.hypot(da,dt);i=np.argsort(d)[:5];w=1/(d[i]+.15)**2;return (P[m][i]*w[:,None]).sum(0)/w.sum()
def T_(a,y):return pick('T',a,y)
def A(t,a):return pick('A',a,t)
def Fo(t,a):return pick('F',a,t)
def H(t,a):return pick('H',a,t)
def S_(t,a):return pick('S',a,t)
def proj(x,y,sgn):
    m=(N[:,2]*sgn>.05)&(np.abs(P[:,0])<24)&(P[:,1]>70)&(fore+hand<.3)
    d=np.hypot(P[m][:,0]-x,P[m][:,1]-y);i=np.argsort(d)[:5];w=1/(d[i]+.15)**2;q=(P[m][i]*w[:,None]).sum(0)/w.sum();q[0]=.5*q[0]+.5*x;q[1]=.5*q[1]+.5*y;return q
def B(x,y):return proj(x,y,-1)
def Fr(x,y):return proj(x,y,1)
M=[]
def mus(g,L,R,h=1.,stripe=1.,both=0):M.append((g,L,R,h,stripe,both))
# --- order = priority (later wins)
mus('abs',[T_(50,120),T_(40,111),T_(35,102),T_(30,93)],[T_(108,112),T_(100,106),T_(85,101),T_(48,95)],.5)
for i in range(4):mus('x',[T_(84-3*i,130-5*i),T_(60-3*i,127.5-5*i)],[T_(88-2*i,126-5*i),T_(60-3*i,123.5-5*i)],.35)
w=[7.6,7.4,7,6.2,4.2];ys_=[119.5,112.8,106.3,99.5,86]
for i in range(4):mus('abs',[Fr(.5,ys_[i]),Fr(.5,(ys_[i]+ys_[i+1])/2),Fr(.5,ys_[i+1])],[Fr(w[i],ys_[i]),Fr((w[i]+w[i+1])/2+.4,(ys_[i]+ys_[i+1])/2),Fr(w[i+1],ys_[i+1])],.7,1,1)
mus('low',[B(.7,116),B(.7,106),B(.8,96)],[B(3.4,115),B(4.2,106),B(4.4,96)],.7)
mus('lat',[B(1.6,118),B(8,120.5),B(14,122.5),T_(108,125),A(.1,250)],[B(5,98.5),B(11.5,105),T_(108,113),T_(93,122),A(.16,268)],1.3)
mus('lat',[B(9.5,124.5),B(14,127),B(18,130.5)],[B(11,120.5),B(15.5,123.5),B(19,128)],.7)
mus('tr',[B(8.5,135.8),B(13,136),B(18,135.5)],[B(9,125),B(13.5,127.8),B(18,131.5)],.7)
mus('tr',[B(.5,135),B(6,136.5),B(11,138),B(15,138.8)],[B(.5,113.5),B(3.4,121),B(7,129),B(10.5,136.5)],.7)
mus('tr',[B(.5,146),B(6,143.8),B(12,141),B(17,140)],[B(.5,135),B(6,136.5),B(11,138),B(16,138.8)],.6)
mus('tr',[B(1,157),B(5,150.5),T_(95,145),T_(75,143)],[B(.5,146),B(6,143.8),B(12,141),B(17,141.5)],.7)
mus('ch',[T_(3,136.5),T_(26,134.5),A(.12,322),A(.3,335)],[T_(4,121),T_(27,118.6),T_(50,122.5),A(.24,312)],1.2)
mus('ch',[T_(8,141),T_(33,140.6),A(.06,340),A(.32,350)],[T_(3,136.5),T_(26,134.5),A(.12,322),A(.3,335)],.9)
mus('hip',[T_(66,101),T_(76,95),H(.1,78),H(.2,85)],[B(7.5,102),B(12,98),H(.05,108),H(.18,102)],.6)
mus('gl',[B(2,99.5),B(8,98),B(13,92),H(.22,108)],[B(1,82.5),B(6,79),B(11,79.5),H(.32,130)],1.2)
mus('inner',[H(.06,350),H(.25,338),H(.45,322),H(.72,292)],[H(.08,285),H(.25,262),H(.5,252),H(.8,262)],.6)
mus('ham',[H(.26,182),H(.5,181),H(.75,190),H(1.02,232)],[H(.26,228),H(.5,238),H(.75,244),H(1.04,258)],.9)
mus('ham',[H(.28,180),H(.5,179),H(.75,168),H(1.02,128)],[H(.3,136),H(.5,124),H(.75,118),H(1.02,104)],.9)
mus('q',[H(.2,55),H(.4,34),H(.65,27),H(.9,12)],[H(.18,104),H(.4,112),H(.65,102),H(.95,62)],1.)
mus('q',[H(.42,336),H(.62,342),H(.82,346),H(.96,352)],[H(.45,318),H(.65,304),H(.84,298),H(1.0,316)],1.)
mus('q',[H(.08,352),H(.35,342),H(.65,343),H(.9,354)],[H(.08,38),H(.35,34),H(.65,27),H(.9,10)],1.)
mus('hip',[T_(50,99),H(.05,36),H(.22,58)],[T_(68,101),H(.05,74),H(.24,80)],.5)
mus('x',[T_(46,98),H(.1,2),H(.35,336),H(.65,300),H(1.0,268)],[T_(52,98),H(.1,16),H(.35,347),H(.65,312),H(1.02,282)],.3)
mus('calf',[S_(.28,108),S_(.5,122),S_(.75,162)],[S_(.25,90),S_(.5,96),S_(.75,135)],.4)
mus('calf',[S_(.28,252),S_(.5,238),S_(.75,198)],[S_(.25,275),S_(.5,264),S_(.75,225)],.4)
mus('calf',[S_(-.03,168),S_(.15,179),S_(.3,180),S_(.43,174)],[S_(.01,122),S_(.15,106),S_(.3,112),S_(.43,148)],1.)
mus('calf',[S_(-.03,192),S_(.15,181),S_(.3,182),S_(.49,188)],[S_(.0,242),S_(.15,256),S_(.3,250),S_(.49,216)],1.1)
mus('x',[S_(.05,18),S_(.4,10),S_(.8,350)],[S_(.06,52),S_(.4,46),S_(.8,15)],.4)
mus('x',[S_(.08,58),S_(.5,60),S_(.88,82)],[S_(.1,86),S_(.5,90),S_(.88,104)],.35)
mus('bi',[A(.5,48),A(.8,46),A(1.02,28)],[A(.46,74),A(.8,74),A(.98,58)],.4)
mus('tri',[A(.3,84),A(.55,88),A(.76,105),A(.9,158)],[A(.12,168),A(.4,172),A(.65,174),A(.88,180)],.9)
mus('tri',[A(.12,170),A(.4,174),A(.65,176),A(.88,182)],[A(.1,240),A(.4,266),A(.7,256),A(.9,206)],1.)
mus('bi',[A(.22,334),A(.5,316),A(.75,322),A(1.03,350)],[A(.24,22),A(.5,46),A(.75,42),A(1.03,10)],1.2)
mus('fo',[Fo(.0,232),Fo(.3,224),Fo(.6,244),Fo(.92,280)],[Fo(.02,292),Fo(.3,282),Fo(.6,304),Fo(.92,328)],.5)
mus('fo',[Fo(.02,294),Fo(.3,284),Fo(.6,306),Fo(.92,330)],[Fo(.08,350),Fo(.3,8),Fo(.6,18),Fo(.92,12)],.6)
mus('fo',[Fo(.0,128),Fo(.3,132),Fo(.6,128),Fo(.92,122)],[Fo(.0,205),Fo(.3,218),Fo(.6,206),Fo(.92,182)],.5)
mus('fo',[Fo(.0,78),Fo(.3,72),Fo(.6,72),Fo(.92,78)],[Fo(.0,126),Fo(.3,130),Fo(.6,126),Fo(.92,120)],.6)
mus('fo',[A(.74,62),Fo(.1,18),Fo(.35,18),Fo(.72,42)],[A(.78,88),Fo(.1,72),Fo(.35,68),Fo(.74,60)],.8)
mus('sh',[B(9,138.8),B(17,139),A(.12,168),A(.32,130),A(.5,92)],[B(10,136),B(18,134.5),A(.2,198),A(.36,150),A(.52,98)],.9)
mus('sh',[A(-.14,20),A(.1,38),A(.3,48),A(.5,66)],[A(-.1,150),A(.1,160),A(.32,128),A(.5,90)],1.2)
mus('sh',[T_(34,142.6),A(.03,343),A(.25,6),A(.5,54)],[A(-.14,22),A(.1,40),A(.3,50),A(.5,67)],1.)
def catmull(K,n):
    K=np.array(K);K=np.vstack([2*K[0]-K[1],K,2*K[-1]-K[-2]]);out=[]
    m=len(K)-3
    for s in np.linspace(0,m-1e-6,n):
        i=int(s);t=s-i;a,b,c,d=K[i:i+4]
        out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(out)
rng=np.random.default_rng(1)
a_=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)
ti=rng.choice(len(T),260000,p=a_/a_.sum());r1=np.sqrt(rng.random((260000,1)));r2=rng.random((260000,1))
cloud=(1-r1)*P[T[ti,0]]+r1*(1-r2)*P[T[ti,1]]+r1*r2*P[T[ti,2]]
ctree=cKDTree(cloud)
def patches(nv=44,nu=30):
    out=[]
    for g,L,R,h,stripe,both in M:
        l=catmull(L,nv);r=catmull(R,nv);us=np.linspace(0,1,nu)[None,:,None]
        G=l[:,None]*(1-us)+r[:,None]*us
        # arc: iterate projection
        for _ in range(3):
            d,i=ctree.query(G.reshape(-1,3),k=6);G=cloud[i].mean(1).reshape(G.shape)
            G[1:-1]=.5*G[1:-1]+.25*(G[2:]+G[:-2]);G[:,1:-1]=.5*G[:,1:-1]+.25*(G[:,2:]+G[:,:-2])
        width=np.linalg.norm(np.diff(G,axis=1),axis=2).sum(1);length=np.linalg.norm(np.diff(G,axis=0),axis=2).sum(0).mean()
        out.append((g,G,h,width,length,both))
    return out
def lookup(X,NX,PT):
    """per point: muscle index,u,v,edge distance"""
    n=len(X);best=np.full(n,-1);U=np.zeros(n);Vv=np.zeros(n);ed=np.full(n,9.);W_=np.ones(n)
    for k,(g,G,h,width,length,both) in enumerate(PT):
        nv,nu=G.shape[:2]
        # upsample
        import scipy.ndimage as nd
        GG=np.stack([nd.zoom(G[...,c],(6,6),order=1,grid_mode=False) for c in range(3)],-1);NV,NU=GG.shape[:2]
        tr=cKDTree(GG.reshape(-1,3));d,i=tr.query(X,distance_upper_bound=1.6,workers=-1)
        ok=np.isfinite(d);i=np.where(ok,i,0);v=(i//NU)/(NV-1);uu=(i%NU)/(NU-1)
        wv=np.interp(v,np.linspace(0,1,nv),width)
        e=np.minimum(uu,1-uu)*wv
        inside=ok&(uu>.004)&(uu<.996)&(v>.004)&(v<.996)
        best[inside]=k;U[inside]=uu[inside];Vv[inside]=v[inside];ed[inside]=e[inside];W_[inside]=wv[inside]
    return best,U,Vv,ed,W_
if __name__=='__main__':
    from view import render
    PT=patches();X=P*np.array([1,1,1]);X=X.copy();X[:,0]=np.abs(X[:,0])
    b,U,Vv,ed,W_=lookup(X,N,PT)
    col=dict(abs=[.9,.8,.3],x=[.6,.6,.6],low=[.9,.5,.2],lat=[.3,.6,.9],tr=[.9,.3,.3],ch=[.9,.4,.6],hip=[.3,.8,.8],gl=[.6,.4,.9],inner=[.5,.9,.4],ham=[.9,.6,.4],q=[.3,.8,.5],calf=[.4,.5,.9],bi=[.95,.35,.3],tri=[.3,.5,.95],fo=[.9,.7,.4],sh=[.4,.85,.4])
    C=np.full((len(P),3),.9)
    for k,m in enumerate(PT):
        z=b==k;C[z]=np.array(col[m[0]])*(.6+.4*np.minimum(1,ed[z]/1.2))[:,None]
    render(P,N,T,C,[(0,0,90,0,95),(180,0,90,0,95),(90,0,90,0,95),(45,10,118,0,45),(-135,10,118,0,45)],'mus.png',480,900)
