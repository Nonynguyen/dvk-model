import bpy,math,sys
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
sc=bpy.context.scene
for l in [o for o in bpy.data.objects if o.type=='LIGHT']:l.hide_render=True
for n,r,e in(('k',(50,0,35),3.5),('f',(60,0,-60),1.8),('b',(50,0,180),2.5)):
    d=bpy.data.lights.new(n,'SUN');d.energy=e;o=bpy.data.objects.new(n,d);o.rotation_euler=[math.radians(x) for x in r];sc.collection.objects.link(o)
cam=bpy.data.objects.new('cv',bpy.data.cameras.new('cv'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=.48
sc.world=sc.world or bpy.data.worlds.new('w');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.35,.36,.38,1);bg.inputs[1].default_value=.8
for c in ('hair card 2','tool','hair new'):bpy.data.collections[c].hide_render=True
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=24;sc.render.resolution_x=sc.render.resolution_y=800;sc.view_settings.view_transform='Standard'
C=Vector((0,0,1.80))
for n,a in(('front',0),('side',90),('back',180),('q',40)):
    a=math.radians(a);d=Vector((math.sin(a),-math.cos(a),.05));cam.location=C+d*2;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{out}_{n}.png';bpy.ops.render.render(write_still=True)
print('CNT',{c.name:len(c.objects) for c in bpy.data.collections if 'hair' in c.name})
