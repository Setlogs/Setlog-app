from prep import *
import gzip,base64,os
Z=np.load('mesh.npz');P2=Z['P2'];half=Z['half'];uvn=Z['uvn'];isEye=Z['isEye']
L='.L'
def s(*n):return sum((bw[b] for b in n if b in bw),np.zeros(len(P)))
fing=lambda i,j:f'finger{i}-{j}'
def side(L):
    return [s('clavicle'+L,'shoulder01'+L),s('upperarm01'+L),s('upperarm02'+L),s('lowerarm01'+L),s('lowerarm02'+L),
     s('wrist'+L,*[f'metacarpal{i}'+L for i in range(1,5)]),s(*[fing(i,1)+L for i in range(2,6)]),s(*[fing(i,j)+L for i in range(2,6) for j in (2,3)]),s(fing(1,1)+L),s(fing(1,2)+L,fing(1,3)+L),
     s('pelvis'+L)*.5+s('upperleg01'+L),s('upperleg02'+L),s('lowerleg01'+L),s('lowerleg02'+L),s('foot'+L),s(*[f'toe{i}-{j}'+L for i in range(1,6) for j in (1,2,3)])]
mid=[s('root')+s('pelvis.L','pelvis.R')*.5,s('spine05','spine04'),s('spine03','spine02'),s('spine01','breast.L','breast.R'),s('neck01','neck02'),0]
A=mid+side('.L')+side('.R')
tot=sum(A);A[5]=np.clip(1-tot,0,None)
W_=np.stack(A,1);W_/=W_.sum(1,keepdims=True)
W_[P[:,1]>157]*=np.eye(38)[5];z=W_.sum(1)==0;W_[z,5]=1
o=np.argsort(-W_,1)[:,:4];w=np.take_along_axis(W_,o,1);w/=w.sum(1,keepdims=True)
corner={};verts=[];tris=[]
for q,uv in zip(F[half],uvn):
    ids=[]
    for v,t in zip(q,uv):
        k=(int(v),round(float(t[0]),6),round(float(t[1]),6))
        if k not in corner:corner[k]=len(verts);verts.append(k)
        ids.append(corner[k])
    tris+=[ids[0],ids[1],ids[2],ids[0],ids[2],ids[3]]
vi=np.array([k[0] for k in verts]);uv=np.array([k[1:] for k in verts])
eyeV=np.zeros(len(P),'u1');ev=np.unique(F[eye0:].ravel());eyeV[ev]=1
for sg in (1,-1):
    q=ev[P[ev][:,0]*sg>0];c=P[q].mean(0);pole=P[q][:,2].max();d=np.hypot(P[q][:,0]-c[0],P[q][:,1]-c[1]);print('iris',np.sort(d)[:12].round(2));eyeV[q[(d<.62)&(P[q][:,2]>c[2])]]=2
pos=np.round(P2[vi]*180).astype('<i2');uvq=np.round(uv*65535).astype('<u2');bi=o[vi].astype('u1');bwq=np.round(w[vi]*255).astype('u1')
bi[bwq==0]=0
def planes(a):  # delta + byte planes for better gzip
    d=np.diff(a,axis=0,prepend=np.zeros((1,)+a.shape[1:],a.dtype)).astype(a.dtype);b=d.view('u1').reshape(len(a),a.shape[1],a.itemsize);return b.transpose(1,2,0).tobytes()
T_=np.array(tris,'<u2').reshape(-1,3)
blob=planes(pos)+planes(uvq)+planes(bi)+planes(bwq)+eyeV[vi].astype('u1').tobytes()+planes(T_)
gz=gzip.compress(blob,9);print(len(verts),len(T_),len(blob)//1024,len(gz)//1024)
b64=lambda b:base64.b64encode(b).decode()
J_={k:v.round(2).tolist() for k,v in joint.items()}
out=dict(v=len(verts),t=len(T_),scale=180,joints=J_,mesh=b64(gz),skin='data:image/webp;base64,'+b64(open('skin.webp','rb').read()),id='data:image/png;base64,'+b64(open('id.png','rb').read()))
open('body.json','w').write(json.dumps(out,separators=(',',':')));print('json KB',os.path.getsize('body.json')//1024)
