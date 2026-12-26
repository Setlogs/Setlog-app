import sys,os,pickle;sys.path.insert(0,'mhbody');os.environ['MAKEHUMAN']='mh'
import muscles as m
pickle.dump(dict(P=m.P,T=m.T,PT=m.patches()),open('out/patches.pkl','wb'));print(m.P.shape,m.P.min(0),m.P.max(0),len(m.M))
