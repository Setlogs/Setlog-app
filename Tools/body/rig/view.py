# small mesh viewer: render(P,T,C,views) ; view=(yaw,pitch,cx,cy,cz,half)
import numpy as np,base64
from playwright.sync_api import sync_playwright
HTML='''<body style="margin:0;background:#fff"><canvas id=c></canvas><script>
function init(w,h){const c=document.getElementById('c');c.width=w;c.height=h;window.gl=c.getContext('webgl2',{preserveDrawingBuffer:true,antialias:true});const g=gl;
const sh=(t,s)=>{const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))console.log(g.getShaderInfoLog(x));return x};
const p=g.createProgram();g.attachShader(p,sh(g.VERTEX_SHADER,`#version 300 es
in vec3 a,n,col;uniform mat4 m;out vec3 N,C;void main(){N=n;C=col;gl_Position=m*vec4(a,1.);}`));g.attachShader(p,sh(g.FRAGMENT_SHADER,`#version 300 es
precision highp float;in vec3 N,C;uniform vec3 e;out vec4 o;void main(){vec3 n=normalize(N);float f=max(dot(n,normalize(e+vec3(.2,.5,.2))),0.);o=vec4(C*(.3+.7*f),1.);}`));g.linkProgram(p);g.useProgram(p);window.pr=p;g.enable(g.DEPTH_TEST);g.clearColor(1,1,1,1);g.clear(16640)}
function put(name,b64){const d=new Float32Array(Uint8Array.from(atob(b64),c=>c.charCodeAt(0)).buffer);const b=gl.createBuffer();gl.bindBuffer(34962,b);gl.bufferData(34962,d,35044);const l=gl.getAttribLocation(pr,name);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,3,5126,false,0,0);window.cnt=d.length/3}
function draw(x,y,w,h,m,e){gl.viewport(x,y,w,h);gl.uniformMatrix4fv(gl.getUniformLocation(pr,'m'),false,m);gl.uniform3fv(gl.getUniformLocation(pr,'e'),e);gl.drawArrays(4,0,cnt)}
</script></body>'''
def normals(P,T):
    n=np.zeros_like(P);f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for k in range(3):np.add.at(n,T[:,k],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def axes(yaw,pitch=0):
    a,b=np.radians([yaw,pitch]);e=np.array([np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b)]);r=np.array([np.cos(a),0,-np.sin(a)]);return e,r,np.cross(e,r)
def balls(pts,r=.8):
    V=[];F=[]
    o=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1.]]);f=[[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]]
    for p in pts:F.append(np.array(f)+6*len(V));V.append(np.array(p)+o*r)
    return np.concatenate(V),np.concatenate(F)
def render(P,T,C,views,out,w=500,h=900,N=None):
    N=normals(P,T) if N is None else N
    f=lambda A:base64.b64encode(A[T].astype('f4').tobytes()).decode()
    with sync_playwright() as p:
        b=p.chromium.launch();pg=b.new_page(viewport={'width':w*len(views),'height':h});pg.on('console',lambda m:print(m.text[:300]) if 'Driver' not in m.text else 0);pg.set_content(HTML)
        pg.evaluate('([w,h])=>init(w,h)',[w*len(views),h])
        for n,A in(('a',P),('n',N),('col',C)):pg.evaluate('([n,b])=>put(n,b)',[n,f(A)])
        for i,(yaw,pitch,cx,cy,cz,half) in enumerate(views):
            e,r,u=axes(yaw,pitch);M=np.eye(4);M[0,:3]=r/half/(w/h);M[1,:3]=u/half;M[2,:3]=-e/400;M[:3,3]=-M[:3,:3]@np.array([cx,cy,cz])
            pg.evaluate('([x,y,w,h,m,e])=>draw(x,y,w,h,m,e)',[i*w,0,w,h,M.T.flatten().tolist(),e.tolist()])
        pg.locator('#c').screenshot(path=out);b.close()
