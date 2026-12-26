import sys;sys.path.insert(0,'scripts')
from view import *
Z=np.load('out/high.npz');S=48.3;P=Z['P'].copy();P[:,1]+=.0098;P*=S;T=Z['T']
np.savez('out/highcm.npz',P=P,T=T)
f=(P[T].mean(1)[:,0]>50);T=T[f];u=np.unique(T);ix=np.zeros(len(P),int);ix[u]=range(len(u));Q=P[u];T=ix[T]
print('hand',Q.min(0),Q.max(0));c=(Q.min(0)+Q.max(0))/2
# principal axes
pc=np.linalg.svd(Q-Q.mean(0),full_matrices=False)[2];print(pc.round(3))
# colour grid every 2cm in x (red) and z (blue)
C=np.full((len(Q),3),.85);C[(np.floor(Q[:,0]/2)%2)==0]*=[1,.75,.75];C[(np.floor(Q[:,2]/2)%2)==0]*=[.75,.8,1]
render(Q,T,C,[(90-30,40,*c,14),(-120,-40,*c,14),(0,0,*c,14)],'render/hand.png',700,700)
