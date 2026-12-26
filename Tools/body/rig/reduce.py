# exports the full sculpt and a decimated left half (app axes: x=left, y=up, z=front)
import bpy,bmesh,numpy as np,sys
target=int(sys.argv[sys.argv.index('--')+1])
o=bpy.data.objects['MaleBASE']
for m in list(o.modifiers):o.modifiers.remove(m)
me=o.data;n=len(me.vertices);co=np.empty(n*3,'f8');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
M=np.array(o.matrix_world);w=co@M[:3,:3].T+M[:3,3]
A=np.stack([w[:,1],w[:,2],w[:,0]],1)   # rig faces +X, left is +Y
me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3)
bm=bmesh.new();bm.from_mesh(me);print('open edges',sum(e.is_boundary for e in bm.edges),'nonmanifold',sum(not e.is_manifold for e in bm.edges))
np.savez('out/high.npz',P=A,T=t)
bm.free()
nm=bpy.data.meshes.new('h');nm.from_pydata(A.tolist(),[],t.tolist());ob=bpy.data.objects.new('h',nm);bpy.context.scene.collection.objects.link(ob)
bm=bmesh.new();bm.from_mesh(nm)
bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-5,plane_co=(0,0,0),plane_no=(1,0,0),clear_inner=True)
bm.to_mesh(nm);bm.free()
vg=ob.vertex_groups.new(name='keep')
bpy.context.view_layer.objects.active=ob
d=ob.modifiers.new('d','DECIMATE');d.ratio=target/len(nm.polygons);d.use_collapse_triangulate=True
e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
P=np.array([v.co[:] for v in e.vertices]);e.calc_loop_triangles();T=np.array([x.vertices[:] for x in e.loop_triangles])
P[np.abs(P[:,0])<2e-3,0]=0
print('low',P.shape,T.shape,P.min(0),P.max(0));np.savez(f'out/low.npz',P=P,T=T)
