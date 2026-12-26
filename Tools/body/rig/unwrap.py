import bpy,numpy as np,math
Z=np.load('out/low.npz');P,T=Z['P'],Z['T']
m=bpy.data.meshes.new('l');m.from_pydata(P.tolist(),[],T.tolist());o=bpy.data.objects.new('l',m);bpy.context.scene.collection.objects.link(o)
for x in bpy.context.view_layer.objects:x.select_set(False)
bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.004,area_weight=.6,correct_aspect=True,scale_to_bounds=False)
bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True,margin=.0035,shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
uv=np.empty(len(m.loops)*2,'f4');m.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,3,2);F=np.array([p.vertices[:] for p in m.polygons])
key={};vm=[];uo=[];G=[]
for f,u in zip(F,uv):
    r=[]
    for v,q in zip(f,u):
        k=(int(v),round(float(q[0]),5),round(float(q[1]),5))
        if k not in key:key[k]=len(vm);vm.append(int(v));uo.append(q)
        r.append(key[k])
    G.append(r)
uo=np.array(uo);a=uo[np.array(G)];ar=np.abs(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]) if False else (a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0])).sum()/2
print('verts',len(vm),'tris',len(G),'use',ar,uo.min(0),uo.max(0));np.savez('out/uv.npz',vm=vm,F=G,uv=uo)
