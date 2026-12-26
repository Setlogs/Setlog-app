from common import *
globals().update({k:v for k,v in np.load('out/stage1.npz').items()});nh=len(HP)
rng=np.random.default_rng(1);vol=nd.gaussian_filter(rng.standard_normal((96,96,96)).astype('f4'),.7,mode='wrap');vol/=vol.std()
def noise(Q,f):return nd.map_coordinates(vol,(Q.T*f)%96,order=1,mode='grid-wrap')
# ---------- low mesh
Z=np.load('out/low.npz');P=Z['P'].copy();P[:,1]+=.0098;P*=S;T=Z['T'];N=normals(P,T);mid=P[:,0]==0;N[mid,0]=0;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
t,b=surface(oY,oT,None,P,N);W=mix(oW,oT,t,b);LS=smoother(graph(P,T),len(P))
for _ in range(4):W=.4*W+.6*(LS@W)
J_={k:np.array(v) for k,v in jn.items()}
def split(W,b,b2,joint,d,soft):   # move weight past a joint from bone b to b2
    d=d/np.linalg.norm(d);t=np.clip(((P-joint)@d)/soft*.5+.5,0,1);t=t*t*(3-2*t);W[:,b2]=W[:,b]*t;W[:,b]*=1-t
W=np.c_[W,np.zeros((len(W),2))]
f=W[:,[11,12,13]].sum(1)
W[:,11]=f;W[:,12]=W[:,13]=0
split(W,11,12,J_['mcp']+.2*(J_['pip']-J_['mcp']),J_['pip']-J_['mcp'],1.5);split(W,12,13,J_['pip'],J_['tip']-J_['pip'],1.5);split(W,13,38,J_['dip'],J_['tip']-J_['dip'],1.5)
perm=np.r_[0:6,22:38,6:22,39,38];W[mid]=.5*(W[mid]+W[mid][:,perm])
o=np.argsort(-W,1)[:,:4]
# keep left/right pairs together on the midline
w=np.take_along_axis(W,o,1);
for i in np.where(mid)[0]:
    c=W[i,:6].copy();side=W[i,6:22]+W[i,22:38];p=np.argsort(-np.r_[c,0,0])[:2];s=side.argmax();o[i]=[p[0],p[1],6+s,22+s];w[i]=[c[p[0]],c[p[1]],side[s]/2,side[s]/2]
w/=w.sum(1,keepdims=True)
U_=np.load('out/uv.npz');vm,F,uv=U_['vm'],U_['F'],U_['uv'].astype(float);print('verts',len(vm),'tris',len(F))
# ---------- bake
pos=np.zeros((RES,RES,3),'f4');nor=np.zeros_like(pos);hit=np.zeros((RES,RES),bool)
for f in F:
    a=uv[f]*RES;x0,y0=np.maximum(np.floor(a.min(0)-1).astype(int),0);x1,y1=np.minimum(np.ceil(a.max(0)+1).astype(int),RES);Xg,Yg=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
    d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
    if abs(d)<1e-9:continue
    l0=((a[1,1]-a[2,1])*(Xg-a[2,0])+(a[2,0]-a[1,0])*(Yg-a[2,1]))/d;l1=((a[2,1]-a[0,1])*(Xg-a[2,0])+(a[0,0]-a[2,0])*(Yg-a[2,1]))/d;l2=1-l0-l1;m=(l0>=-.02)&(l1>=-.02)&(l2>=-.02)
    if m.any():
        l=np.stack([l0[m],l1[m],l2[m]],1);v=vm[f];pos[y0:y1,x0:x1][m]=l@P[v];nor[y0:y1,x0:x1][m]=l@N[v];hit[y0:y1,x0:x1][m]=1
Q=pos[hit].astype(float);NQ=nor[hit].astype(float);NQ/=np.maximum(np.linalg.norm(NQ,axis=1,keepdims=True),1e-9)
d,i=cKDTree(HP).query(Q,k=8,workers=-1);s=d+1.5*(1-(HN[i]*NQ[:,None]).sum(2));near=i[np.arange(len(Q)),s.argmin(1)];ww=1/(s+.03)**2;ww/=ww.sum(1,keepdims=True)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
at_=lambda f:(f[i]*(ww if f.ndim==1 else ww[...,None])).sum(1)
soft=np.zeros((nh,lab.max()+2),'f4');soft[np.arange(nh),lab+1]=1
HSf=smoother(graph(HP,HT),nh).astype('f4').tocsr()
for _ in range(7):soft=.4*soft+.6*(HSf@soft)
top=np.full(len(Q),-1.,'f4');sec=top.copy();lb=np.zeros(len(Q),int)
for k in range(soft.shape[1]):
    c=soft[:,k]
    if not c.any():continue
    val=(c[i]*ww).sum(1);up=val>top;sec=np.where(up,top,np.maximum(sec,val));lb[up]=k-1;top=np.where(up,val,top)
mar=top-np.maximum(sec,0);bins=np.linspace(0,.95,20);far=at_(edge);bi_=np.digitize(mar,bins);cal=np.maximum.accumulate([0]+[np.median(far[bi_==q]) if (bi_==q).sum()>50 else 0 for q in range(1,21)]);cal=np.array(cal)-cal[1]*.9
E_=np.maximum(np.where(mar<.9,np.interp(mar,np.r_[0,bins+.025],cal),far),0);CR=at_(cr);FI=at_(fine);DD=at_(D);DD/=np.maximum(np.linalg.norm(DD,axis=1,keepdims=True),1e-9);VV=at_(v_);xo=at_(X);HG=(((HP[i]-Q[:,None])*NQ[:,None]).sum(2)*ww).sum(1)
line=np.zeros(len(Q))
for s_ in np.linspace(-1.8,1.8,19):line+=noise(Q+DD*s_+7*lb[:,None],5.5)
line/=line[lb>=0].std();line2=np.zeros(len(Q))
for s_ in np.linspace(-3,3,19):line2+=noise(Q+DD*s_+11*lb[:,None],2.4)
line2/=line2[lb>=0].std();grain=noise(Q,2.2)
ms=lb>=0;gd=gi[lb]
end=np.minimum(sm(0,.10,VV),sm(0,.14,1-VV))
ink=np.full(len(Q),.93)+.012*grain
fl=.11*np.clip(line*.8+.25,0,1.6)+.05*np.clip(line2,0,1.5)
ink=np.where(ms,.98-fl*(.45+.55*end),ink)
el=.26*np.exp(-(E_/.11)**2)+.10*np.exp(-E_/.5);ink*=1-np.where(ms|(E_<.5),el,0)*(1-quiet[near])
ink*=1-.30*np.clip(CR,0,2)/2-.16*np.clip(FI,0,2)/2*(~quiet[near]);ink+=.05*np.clip(-CR,0,1.5)*0
tint=np.where(ms,np.clip(.35+.65*end,0,1)*(1-.25*np.exp(-(E_/.2)**2)),0)
gid_=np.where(ms,gd,0)
# ---------- hair, brows, shorts, eyes in the old body's coordinates
x,y,z=xo.T;ax=np.abs(x);oo=at_(own);wh=oo[:,5];whand=oo[:,11:16].sum(1);fore=oo[:,9:11].sum(1);flag=np.zeros(len(Q),int)
az=np.degrees(np.arctan2(ax,z-3.5));hl=np.interp(az,[0,25,45,62,74,86,96,120,180],[168.3,168.6,166.8,165.8,161.5,161,164.5,158,153.8]);dh=y-hl+.35*grain
hair=(wh>.5)&(dh>0)&~((ax>7.9)&(y<165.2)&(az>70)&(az<118))&(y>150);flag[hair]|=64;hs=noise(np.stack([az*.12,y*.9,z*.05],1),3.)
ink[hair]=.16+.04*hs[hair]+.32*np.exp(-np.maximum(dh[hair],0)/.6)
dH=J_['knee']-J_['hip'];lH=np.linalg.norm(dH);dH/=lH;Qa=Q.copy();Qa[:,0]=np.abs(Q[:,0]);qx,qy,qz=Qa.T;leg=np.where((qx>1)&(qy<97),(Qa-J_['hip'])@dH/lH,-1)
cut=(qy<100.5)&(leg<.27)&(qy>np.where(qx>1,70,79.5))&(qx<25)&(whand<.2)&(fore<.2);flag[cut]|=32
bA=np.degrees(np.arctan2(qx,qz+.5));brief=cut&(((bA<52)&(qy<98.5)&(qy>80)&(qx<np.interp(qy,[80,86,98],[4.,6.2,13.5])))|((qx<4)&(qy<85.5)&(np.abs(qz)<9)));flag[brief]|=128
print('face probe',Q[(wh>.9)&(NQ[:,2]>.9)][:,2].max())
np.savez('out/face.npz',HP=HP,HN=HN,HT=HT,X=X)
eyec=json.load(open('out/eye.json')) if os.path.exists('out/eye.json') else None
if eyec:
    ex,ey=eyec['c'];r=np.hypot(Q[:,0]-ex,Q[:,1]-ey);fz=(NQ[:,2]>.2)&(Q[:,2]>4)
    op=fz&(np.hypot((Q[:,0]-ex)/eyec['w'],(Q[:,1]-ey)/eyec['h'])<1);ink[op]=1.;ink[op&(r<eyec['iris'])]=.12
    bx=Q[:,0];by=eyec['brow'][0]+eyec['brow'][1]*(bx-ex)-.10*(bx-ex-.3)**2;br=fz&(np.abs(Q[:,1]-by)<.33*np.interp(bx,[1.2,1.8,4.6,5.6],[.6,1,.9,.3]))&(bx>1.2)&(bx<5.6);ink[br]=.3
gid_[~cut&(gid_==groups.index('gl'))]=0   # glutes show only as coloured cloth, never as slivers outside the shorts
band=cut&((qy>97.6)|(leg>.232)|brief)   # waistband, hems and front stay black, the rest can take a muscle colour
MK=np.zeros((RES,RES),'f4');MK[hit]=np.where(band,1.,np.where(cut,.5,0));img=np.zeros((RES,RES,3),'f4');ID=np.zeros((RES,RES),'u1')
HG=np.clip(HG,-.45,.45)*np.where(quiet[near],.6,1);img[hit]=np.stack([np.clip(ink,0,1),np.clip(tint,0,1),np.clip((HG+.45)/1.5,0,1)],1);ID[hit]=gid_|flag
dst,ii=nd.distance_transform_edt(~hit,return_indices=True);g=dst<10
for M in(img,ID,MK):M[g]=M[ii[0][g],ii[1][g]]
img[~g]=[.9,0,.3];MK=nd.gaussian_filter(MK,1.);img[...,0]=nd.gaussian_filter(img[...,0],.45);img[...,2]=nd.gaussian_filter(img[...,2],1.3)
cv2.imwrite('out/skin.webp',(img[...,::-1]*255).round().astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,86]);cv2.imwrite('out/id.png',np.stack([np.zeros_like(ID),(np.round(MK*32)*8).clip(0,255).astype('u1'),ID],-1),[cv2.IMWRITE_PNG_COMPRESSION,9])
pq=np.round(P[vm]*180).astype('<i2');uq_=np.round(uv*65535).astype('<u2');bi=o[vm].astype('u1');bw=np.round(w[vm]*255).astype('u1');bi[bw==0]=0
def planes(a):
    d=np.diff(a,axis=0,prepend=np.zeros((1,)+a.shape[1:],a.dtype)).astype(a.dtype);return d.view('u1').reshape(len(a),a.shape[1],a.itemsize).transpose(1,2,0).tobytes()
gz=gzip.compress(planes(pq)+planes(uq_)+planes(bi)+planes(bw)+bytes(len(vm))+planes(F.astype('<u2')),9);b64=lambda b:base64.b64encode(b).decode()
json.dump(dict(v=len(vm),t=len(F),scale=180,joints=jn,mesh=b64(gz),skin='data:image/webp;base64,'+b64(open('out/skin.webp','rb').read()),id='data:image/png;base64,'+b64(open('out/id.png','rb').read())),open('out/body.json','w'),separators=(',',':'))
print({f:os.path.getsize('out/'+f)//1024 for f in('skin.webp','id.png','body.json')},'mesh',len(gz)//1024)
