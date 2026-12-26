from muscles import *
import cv2,gzip,base64,scipy.ndimage as nd
RES=1024
groups=['x','ch','sh','bi','tri','fo','abs','tr','lat','low','gl','q','ham','inner','hip','calf']
# half mesh corners
cen=P[F].mean(1)[:,0];half=np.where(cen>=-1e-3)[0]
UVc=UV[FT[half]]
isEye=half>=eye0
lo=UVc[~isEye].reshape(-1,2).min(0);hi=UVc[~isEye].reshape(-1,2).max(0);print('uv',lo,hi,len(half))
# repack islands at even density
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
fuv=FT[half];mx=fuv.max()+1;ee=np.concatenate([fuv[:,[0,1]],fuv[:,[1,2]],fuv[:,[2,3]]])
_,lab=connected_components(coo_matrix((np.ones(len(ee)),(ee[:,0],ee[:,1])),shape=(mx,mx)),directed=False)
flab=lab[fuv[:,0]];isl=[]
for L_ in np.unique(flab[~isEye]):
    q=(flab==L_)&~isEye;a3=a2=0
    p3=P[F[half][q]];p2=UVc[q]
    a3=np.linalg.norm(np.cross(p3[:,2]-p3[:,0],p3[:,3]-p3[:,1]),axis=1).sum()/2
    d1=p2[:,2]-p2[:,0];d2=p2[:,3]-p2[:,1];a2=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]).sum()/2
    isl.append([q,np.sqrt(a3/max(a2,1e-9)),a3])
RES=1280
def pack(den):
    boxes=[];out=np.zeros_like(UVc)
    for q,k,a in isl:
        u_=UVc[q]*k*den;m0=u_.reshape(-1,2).min(0);m1=u_.reshape(-1,2).max(0);boxes.append((m1-m0+8,q,u_-m0+4))
    boxes.sort(key=lambda b:-b[0][1]);x=yy=rowh=0
    # skyline: simple bottom-left on grid
    occ=np.zeros((RES//4,RES//4),bool)
    for (w_,h_),q,u_ in boxes:
        gw,gh=int(np.ceil(w_/4)),int(np.ceil(h_/4))
        m=np.zeros((gh,gw),'u1')
        for poly in u_:cv2.fillPoly(m,[np.round(poly/4).astype('i4')],1)
        m=cv2.dilate(m,np.ones((3,3),'u1'))>0
        I=nd.uniform_filter(np.zeros(1));best_=None
        c=cv2.filter2D(occ.astype('f4'),-1,m.astype('f4'),anchor=(0,0),borderType=cv2.BORDER_CONSTANT) if gw<RES//4 and gh<RES//4 else None
        if c is None:return None
        ok=c[:RES//4-gh,:RES//4-gw]<.5
        if not ok.any():return None
        yi,xi=np.where(ok);k=np.argmin(yi+xi*.6);yi,xi=yi[k],xi[k];occ[yi:yi+gh,xi:xi+gw]|=m;out[q]=u_+[xi*4,yi*4]
    return out
den=11.
while True:
    o=pack(den)
    if o is not None:break
    den*=.97
print('density px/cm',den,'islands',len(isl))
uvn=o/RES;uvn[isEye]=.0015
W_h=int(RES);H_h=int(RES)
Xt=np.zeros((H_h,W_h,3),'f4');Nt=np.zeros_like(Xt);hit=np.zeros((H_h,W_h),bool)
fp=np.zeros((H_h,W_h),'i4')-1
for qi,(f,uvq) in enumerate(zip(F[half],uvn)):
    if isEye[qi]:continue
    for tri in ((0,1,2),(0,2,3)):
        a=uvq[list(tri)]*[W_h,H_h];x0,y0=np.floor(a.min(0)-1).astype(int);x1,y1=np.ceil(a.max(0)+1).astype(int)
        x0=max(x0,0);y0=max(y0,0);x1=min(x1,W_h);y1=min(y1,H_h)
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
        d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
        if abs(d)<1e-9:continue
        l0=((a[1,1]-a[2,1])*(X-a[2,0])+(a[2,0]-a[1,0])*(Y-a[2,1]))/d;l1=((a[2,1]-a[0,1])*(X-a[2,0])+(a[0,0]-a[2,0])*(Y-a[2,1]))/d;l2=1-l0-l1
        e=-.02;m=(l0>=e)&(l1>=e)&(l2>=e)
        if not m.any():continue
        L=np.stack([l0[m],l1[m],l2[m]],1);vi=f[list(tri)]
        Xt[y0:y1,x0:x1][m]=L@P[vi];Nt[y0:y1,x0:x1][m]=L@N[vi];hit[y0:y1,x0:x1][m]=1
print('coverage',hit.mean())
ys_,xs_=np.where(hit);X=Xt[hit].astype(float);NX=Nt[hit].astype(float)
PT=patches()
best,U,Vv,ed,Ww=lookup(X,NX,PT)
nz=nd.gaussian_filter(rng.standard_normal((512,512)),(0.8,5),mode='wrap');nz/=nz.std()
nz2=nd.gaussian_filter(rng.standard_normal((512,512)),(1.6,14),mode='wrap');nz2/=nz2.std()
gz=nd.gaussian_filter(rng.standard_normal((64,64,64)),1.2,mode='wrap');gz/=gz.std()
def samp(t,a,b):return nd.map_coordinates(t,[a%512,b%512],order=1,mode='wrap')
grain=nd.map_coordinates(gz,(X.T*2.2)%64,order=1,mode='wrap')
ink=np.full(len(X),.93)+.012*grain;tint=np.zeros(len(X));hgt=np.zeros(len(X));gid=np.zeros(len(X),int)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
for k,(g,G,h,width,length,both) in enumerate(PT):
    m=best==k
    if not m.any():continue
    u,v,e,w=U[m],Vv[m],ed[m],Ww[m]
    across=u*np.maximum(width.mean(),w*.6)
    s=samp(nz,across*13+37*k,v*length*2.2+91*k);s2=samp(nz2,across*6+11*k,v*length*1.4)
    if both:end=np.minimum(sm(0,.10,v),sm(0,.10,1-v))
    else:end=np.minimum(sm(.0,min(.12,2.2/length),v),sm(.0,min(.2,4/length),1-v))
    lines=.115*np.clip(s*.8+.25,0,1.6)+.05*np.clip(s2,0,1.5)
    prof=(4*u*(1-u))**.55;b=prof*np.minimum(sm(0,.28,v),sm(0,.3,1-v))**.7
    edge=.42*np.exp(-(e/.17)**2)+.24*np.exp(-e/.8)
    if both:edge=np.maximum(edge,.4*np.exp(-(np.minimum(v,1-v)*length/.3)**2))
    ink[m]=(.97-.03*(1-b)-lines*(.35+.65*end))*(1-edge)+.015*grain[m]
    tint[m]=np.clip(end*1.05,0,1)*(1-.25*np.exp(-(e/.2)**2));hgt[m]=h*b;gid[m]=groups.index(g)
x,y,z=X.T;ax=np.abs(x)
SK=skull;vt=cKDTree(P);near=vt.query(X,k=4);wgt=1/(near[0]+.05);wgt/=wgt.sum(1,keepdims=True)
def at(f):return (f[near[1]]*wgt).sum(1)
wskull,whand,wfoot,wthigh=at(SK),at(hand),at(foot),at(thigh)
# hands, feet, head: quieter
quiet=(whand>.5)|(wfoot>.5)|(wskull>.6)
best2=quiet;gid[quiet]=0;tint[quiet]=0;hgt[quiet]*=0;ink[quiet]=.9+.015*grain[quiet]
flag=np.zeros(len(X),int)
# hair
az=np.degrees(np.arctan2(ax,z-3.5));line=np.interp(az,[0,25,45,62,74,86,96,120,180],[168.3,168.6,166.8,165.8,161.5,161,164.5,158,153.8])
ear=(ax>7.2)&(y>155)&(y<165)&(np.abs(z-3)<3.2)
dh=y-line+.35*grain;hair=(wskull>.5)&(dh>0)&~((ax>7.9)&(y<165.2)&(az>70)&(az<118))&(y>150)
flag[hair]|=64
hs=samp(nz,(az*.6+y*1.5)*6,y*6)
ink[hair]=.16+.05*hs[hair]+.32*np.exp(-np.maximum(dh[hair],0)/.6)
ev=np.unique(F[eye0:].ravel());EY=P[ev][:,1].mean();print('eye',P[ev].mean(0),P[ev].min(0),P[ev].max(0))
brow=(wskull>.6)&(z>9)&(np.abs(y-(EY+2.25+.10*(ax-3)-.09*(ax-3.4)**2))<.36*np.interp(ax,[1.3,2,4.5,5.6],[.6,1,.9,.3]))&(ax>1.3)&(ax<5.6)
ink[brow]=.3+.08*hs[brow]
# shorts
crot=z*0
dH=joint['knee']-joint['hip'];lH=np.linalg.norm(dH);dH=dH/lH;XA=X.copy();XA[:,0]=ax;leg=np.where((ax>1)&(y<98),(XA-joint['hip'])@dH/lH,-1);cut=(y<99.3+.3*np.cos(np.radians(az*2)))&((leg<.29)&(y>72))&(ax<25)&(whand<.2)&(at(fore)<.2)
flag[cut]|=32
bA_=np.degrees(np.arctan2(ax,z+.5));brief=cut&(((bA_<52)&(y<97.5)&(y>80)&(ax<np.interp(y,[80,86,97],[4.,6.2,13.5])))|((ax<4)&(y<85.5)&(np.abs(z)<8)))
flag[brief]|=128
bandy=np.abs(y-97.6)<1.7
shortInk=np.full(len(X),.93)+.03*grain-.12*samp(nz2,x*8,y*8).clip(0,2)
shortInk[cut&(np.abs(y-96)<.18)]=.55;shortInk[cut&(leg>.285)&(y<84)]=.6;shortInk[cut&(ax<.22)]=.6
MK=np.zeros((H_h,W_h),'f4');MK[hit]=np.where(brief,1.,np.where(cut,.5,0));img=np.zeros((H_h,W_h,3),'f4');ID=np.zeros((H_h,W_h),'u1');SH=np.ones((H_h,W_h),'f4')
img[hit]=np.stack([np.clip(ink,0,1),np.clip(tint,0,1),np.clip(hgt/1.3,0,1)],1);ID[hit]=gid|flag
SH[hit]=np.clip(shortInk,0,1)
# in shorts area pack nothing: shorts shading derived in shader from height=0
di,ii=nd.distance_transform_edt(~hit,return_indices=True)
g=di<10;img[g]=img[ii[0][g],ii[1][g]];ID[g]=ID[ii[0][g],ii[1][g]];MK[g]=MK[ii[0][g],ii[1][g]];MK=nd.gaussian_filter(MK,1.)
img[~g]=[.9,0,0]
I0=img[...,0];dark=(I0<.62)&((ID&(32|64))==0);ln,cc,st_,_=cv2.connectedComponentsWithStats(dark.astype('u1'),connectivity=8);small=np.isin(cc,np.where(st_[:,4]<26)[0])&dark;med=cv2.medianBlur((I0*255).astype('u1'),9)/255.;I0[small]=np.maximum(med[small],.75);img[...,0]=nd.gaussian_filter(I0,.55)
cv2.imwrite('skin.png',(img[...,::-1]*255).astype('u1'));cv2.imwrite('id.png',np.stack([np.zeros_like(ID),(np.round(MK*32)*8).clip(0,255).astype('u1'),ID],-1),[cv2.IMWRITE_PNG_COMPRESSION,9])
cv2.imwrite('skin.webp',(img[...,::-1]*255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,88])
# vertices: displacement
AX=P.copy();AX[:,0]=np.abs(AX[:,0])
b,u,v,e,w=lookup(AX,N,PT);H_=np.zeros(len(P))
for k,(g_,G,h,width,length,both) in enumerate(PT):
    m=b==k
    if m.any():H_[m]=h*((4*u[m]*(1-u[m]))**.55*np.minimum(sm(0,.25,v[m]),sm(0,.28,1-v[m]))**.7)
quietv=(hand+foot>.4)|(skull>.6);H_[quietv]=0
nb=[[] for _ in P]
E_=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]);E_=np.unique(np.sort(E_,1),axis=0)
deg=np.bincount(E_.ravel(),minlength=len(P))
def lap(a,it=1,k=.5):
    for _ in range(it):
        s=np.zeros_like(a);np.add.at(s,E_[:,0],a[E_[:,1]]);np.add.at(s,E_[:,1],a[E_[:,0]]);a=a*(1-k)+k*(s/deg.reshape(-1,*[1]*(a.ndim-1)))
    return a
H_=lap(H_,1,.35)
P2=P+N*(H_*1.15)[:,None]
np.savez('mesh.npz',P=P,P2=P2,half=half,uvn=uvn,isEye=isEye)
import os;print({f:os.path.getsize(f)//1024 for f in ('skin.webp','id.png')})
