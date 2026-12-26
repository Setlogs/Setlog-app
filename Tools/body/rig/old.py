import json,re,gzip,base64,numpy as np,io
from PIL import Image
t=open('old.html').read()
d=json.loads(re.search(r'<script id="bodyData"[^>]*>(.*?)</script>',t,re.S)[1]);raw=gzip.decompress(base64.b64decode(d['mesh']));at=0
def rd(n,w,dt):
    global at
    s=np.dtype(dt).itemsize;b=np.frombuffer(raw,'u1',n*w*s,at).reshape(w,s,n).transpose(2,0,1).copy();at+=n*w*s
    return np.cumsum(b.reshape(n,-1).view(dt).reshape(n,w),axis=0,dtype=dt)
v=d['v'];P=rd(v,3,'<i2')/d['scale'];uv=rd(v,2,'<u2')/65535;bi=rd(v,4,'u1');bw=rd(v,4,'u1');eye=np.frombuffer(raw,'u1',v,at);at+=v;T=rd(d['t'],3,'<u2').astype(int)
for k in('skin','id'):
    b=base64.b64decode(d[k].split(',')[1]);im=Image.open(io.BytesIO(b));print(k,im.size,im.mode,len(b)//1024,'KB');im.save(f'out/old_{k}.png')
print('mesh KB',len(d['mesh'])//1024);print(json.dumps(d['joints']));print(P.min(0),P.max(0))
np.savez('out/old.npz',P=P,uv=uv,bi=bi,bw=bw,eye=eye,T=T);json.dump(d['joints'],open('out/old_joints.json','w'))
