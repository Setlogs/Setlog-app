from prep import *
u=lambda v:v/np.linalg.norm(v)
def s(*n):return sum(bw[b] for b in n if b in bw)
L='.L'
arm=s('upperarm01.L','upperarm02.L','shoulder01.L');fore=s('lowerarm01.L','lowerarm02.L');hand=s('wrist.L',*[f'metacarpal{i}.L' for i in range(1,5)],*[f'finger{i}-{j}.L' for i in range(1,6) for j in (1,2,3)])
thigh=s('upperleg01.L','upperleg02.L','pelvis.L');shin=s('lowerleg01.L','lowerleg02.L');foot=s('foot.L',*[f'toe{i}-{j}.L' for i in range(1,6) for j in (1,2,3)])
skull=s('head',*[b for b in bw if any(k in b for k in ('neck02','neck03','jaw','oculi','oris','levator','temporalis','risorius','orbicularis','special','tongue','eye'))])
def polar(A,C,front):
    d=C-A;ln=np.linalg.norm(d);d=d/ln;f=u(front-d*np.dot(front,d));o=np.cross(d,f)  # d down, f front -> side
    if o[0]<0:o=-o
    q=P-A;t=q@d/ln;return t,np.degrees(np.arctan2(q@o,q@f))%360
j=joint
bendf=u(np.cross(np.cross(j['elbow']-j['shoulder'],j['wrist']-j['elbow']),j['elbow']-j['shoulder']))
aT,aA=polar(j['shoulder'],j['elbow'],bendf)
fT,fA=polar(j['elbow'],j['wrist'],-u(j['elbow']-j['shoulder'])*-1*-1)
tT,tA=polar(j['hip'],j['knee'],np.array([0,0,1.]))
sT,sA=polar(j['knee'],j['ankle'],np.array([0,0,1.]))
ys=np.linspace(0,180,60)
core=(arm+fore+hand+s('upperarm01.R','upperarm02.R','shoulder01.R','lowerarm01.R','lowerarm02.R')<.4)
zc=np.interp(P[:,1],[85,100,115,130,145,155],[0,-.5,-1,-1.5,-1.5,-1])
bA=np.degrees(np.arctan2(np.abs(P[:,0]),P[:,2]-zc));bY=P[:,1]
part=np.argmax(np.stack([np.full(len(P),.34)+0*arm,arm,fore,hand,thigh,shin,foot,skull]),0)
if __name__=='__main__':
    from view import render
    C=np.full((len(P),3),.85)
    def grid(m,t,a,dt,da):
        g=((np.floor(t/dt)+np.floor(a/da))%2)[m];C[m]=np.where(g[:,None]>0,[.95,.75,.6],[.65,.8,.95])
        z=m&(a<da);C[z]=[.9,.3,.3]
    for k,(t,a,dt) in enumerate([(bY,bA,10),(aT,aA,.2),(fT,fA,.2),None or (0,0,0),(tT,tA,.2),(sT,sA,.2)]):
        if k==3:continue
        grid(part==k,t,a,dt,30)
    C[part==3]=[.7,.9,.7];C[part==6]=[.7,.9,.7];C[part==7]=[.9,.8,.9]
    render(P,N,T,C,[(0,0,90,0,95),(180,0,90,0,95),(90,0,90,0,95),(40,0,90,0,95)],'grid.png',520,900)
    print(bendf)
