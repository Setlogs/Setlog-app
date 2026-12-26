import numpy as np,json,re,collections,os
R=os.environ['MAKEHUMAN'].rstrip('/')+'/makehuman/data/'
def load():
    V=[];UV=[];G=collections.defaultdict(list);g=None
    for l in open(R+'3dobjs/base.obj'):
        p=l.split()
        if not p:continue
        if p[0]=='v':V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt':UV.append([float(x) for x in p[1:3]])
        elif p[0]=='g':g=p[1]
        elif p[0]=='f':
            G[g].append([tuple(int(x) if x else 0 for x in (q.split('/')+['0'])[:2]) for q in p[1:]])
    V=np.array(V);UV=np.array(UV)
    def target(f,w=1):
        for l in open(R+'targets/macrodetails/'+f):
            p=l.split()
            if len(p)==4 and p[0][0]!='#':V[int(p[0])]+=w*np.array([float(x) for x in p[1:]])
    target('caucasian-male-young.target',.5);target('african-male-young.target',.5)
    target('universal-male-young-maxmuscle-averageweight.target',1)
    import os
    f='proportions/male-young-maxmuscle-averageweight-idealproportions.target'
    if os.path.exists(R+'targets/macrodetails/'+f):target(f,.8)
    return V,UV,G
if __name__=='__main__':
    V,UV,G=load();print(V.shape,UV.shape,{k:len(v) for k,v in G.items() if not k.startswith('joint')})
    S=json.load(open(R+'rigs/default.mhskel'));print(S.keys());B=S['bones'];print(len(B),list(B)[:200])
    def J(n):return V[S['joints'][n]].mean(0)
    for b in ['spine05','spine04','spine03','spine02','spine01','neck01','head','clavicle.L','shoulder01.L','upperarm01.L','upperarm02.L','lowerarm01.L','lowerarm02.L','wrist.L','finger2-1.L','finger2-2.L','finger1-1.L','upperleg01.L','upperleg02.L','lowerleg01.L','lowerleg02.L','foot.L','toe1-1.L']:
        print(b,B[b]['parent'],J(B[b]['head']).round(2),J(B[b]['tail']).round(2))
    W=json.load(open(R+'rigs/default_weights.mhw'));print(W.keys(),len(W['weights']))
    f=np.array([i for q in G['body'] for i in [c[0]-1 for c in q]]);print('body verts',len(set(f)),f.min(),f.max(),V[f].min(0),V[f].max(0))
