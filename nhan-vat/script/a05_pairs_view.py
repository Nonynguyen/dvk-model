"""Same-camera views for the chain reduction. Args: tag outdir"""
import bpy,sys,math
from mathutils import Vector
tag,out=sys.argv[sys.argv.index('--')+1:];sc=bpy.context.scene
keep=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.startswith('chain') or o.name in('body_low1','giap_body','armor_dress','vong_co','vien_ngoc','Ornament','vong_tay_da'))]
if tag=='sau':keep=[o for o in keep if not o.name.startswith('chain') or o.name in {x.name for x in bpy.data.collections['LOW'].all_objects}]
else:keep=[o for o in keep if not(o.name.endswith('_low') and o.name.startswith('chain'))]
def show(lc):
    lc.exclude=False;lc.hide_viewport=False
    for c in lc.children:show(c)
show(bpy.context.view_layer.layer_collection)
for c in bpy.data.collections:c.hide_render=False
for o in bpy.data.objects:o.hide_render=o not in keep
g=bpy.data.materials.new('g');g.use_nodes=True;b=g.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.45,.45,.47,1);b.inputs['Roughness'].default_value=.6
m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.75,.75,.8,1);b.inputs['Metallic'].default_value=.9;b.inputs['Roughness'].default_value=.3
for o in keep:
    if o.animation_data:o.animation_data_clear()
    o.data.materials.clear();o.data.materials.append(m if o.name.startswith('chain') else g)
print('TRIS',tag,sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in keep if o.name.startswith('chain')),sum(o.name.startswith('chain') for o in keep))
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.36,.4,1)
d=bpy.data.lights.new('l','SUN');d.energy=3;l=bpy.data.objects.new('l',d);l.rotation_euler=(.8,0,.6);sc.collection.objects.link(l)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(c);sc.camera=c;c.data.lens=50;c.data.clip_start=.01;sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=16;sc.view_settings.view_transform='Standard'
for v,p,a,dist in(('nghieng_1m',(.1,-.3,1.15),90,1),('truoc_3m',(0,-.3,1.1),0,3),('sau_3m',(0,-.3,1.1),180,3),('nghieng_3m',(0,-.3,1.1),90,3)):
    a=math.radians(a);e=Vector((math.sin(a),-math.cos(a),0));c.location=Vector(p)+e*(dist+.2);c.rotation_euler=(-e).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x=700;sc.render.resolution_y=700;sc.render.filepath=f'{out}/{tag}_{v}.png';bpy.ops.render.render(write_still=True)
