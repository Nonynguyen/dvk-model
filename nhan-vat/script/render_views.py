"""render_views.py -- outprefix COLLECTION[,..] view[,view]  (workbench; view = name)"""
import bpy,sys,math
from mathutils import Vector
pre,cols,views=sys.argv[sys.argv.index('--')+1:]
keep={o.name for c in cols.split(',') for o in bpy.data.collections[c].objects};sc=bpy.context.scene
for c in bpy.data.collections:c.hide_render=False
for o in bpy.data.objects:
    if o.type not in('CAMERA',):o.hide_render=o.name not in keep
sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.show_cavity=True;sc.render.resolution_x=sc.render.resolution_y=900
V={'front1':((0,-.35,1.15),0,1,0),'back1':((0,-.2,1.45),180,1,0),'side1':((0,-.3,1.1),60,1,0),'front3':((0,-.3,1.05),0,3,0),'back3':((0,-.3,1.05),180,3,0),'arm':((-.36,-.28,1.42),-20,.9,0),'armb':((-.36,-.28,1.42),200,.9,0),'handL':((.68,-.4,1.2),20,.35,20)}
cam=bpy.data.objects.new('rv',bpy.data.cameras.new('rv'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.angle=math.radians(50);cam.data.clip_start=.01
for v in views.split(','):
    t,a,d,p=V[v];r=math.radians(a);q=math.radians(p);cam.location=Vector(t)+Vector((math.sin(r)*math.cos(q),-math.cos(r)*math.cos(q),math.sin(q)))*d
    cam.rotation_euler=(math.pi/2-q,0,r);sc.render.filepath=f'{pre}_{v}.png';bpy.ops.render.render(write_still=True)
