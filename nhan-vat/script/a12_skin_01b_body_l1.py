"""a12_skin_01b_body_l1.py -- Body_under.blend out.npz : xuất lưới thân cuối (body_low1_fix, Subsurf 1, da dưới giáp ép vào) để đổi normal sang đúng tangent của nó."""
import bpy,sys,numpy as np
src,out=sys.argv[sys.argv.index('--')+1:]
with bpy.data.libraries.load(src) as(a,b):b.objects=['body_low1_fix']
o=b.objects[0];me=o.data;assert max(len(p.vertices) for p in me.polygons)<=4;me.calc_tangents(uvmap='map1');me.calc_loop_triangles();n=len(me.loops);g=lambda c,k,w,t='f4':(lambda a:(c.foreach_get(k,a),a.reshape(-1,w) if w>1 else a)[1])(np.empty(len(c)*w,t))
L=me.loops;R=dict(co=g(me.vertices,'co',3),vi=g(L,'vertex_index',1,'i4'),n=g(L,'normal',3),t=g(L,'tangent',3),s=g(L,'bitangent_sign',1),uv=g(me.uv_layers['map1'].data,'uv',2),tri=g(me.loop_triangles,'loops',3,'i4'),mi=g(me.loop_triangles,'material_index',1,'i4'))
np.savez(out,**R);print('OK',[m.name for m in me.materials],{k:v.shape for k,v in R.items()},'matrix',np.array(o.matrix_world).tolist())
