"""A01: open source (read-only use), Save As a working copy with image paths preserved, render front/back/hero."""
import bpy, sys, os, json, math
from mathutils import Vector
dst, rep = [os.path.abspath(a) for a in sys.argv[sys.argv.index('--')+1:]]
if os.path.exists(dst): raise SystemExit('refusing to overwrite '+dst)
before={i.name:os.path.normpath(bpy.path.abspath(i.filepath)) for i in bpy.data.images if i.source=='FILE'}
vis={o.name:(o.hide_render,o.visible_get()) for o in bpy.data.objects}
bpy.ops.wm.save_as_mainfile(filepath=dst, relative_remap=True, check_existing=False)
after={i.name:os.path.normpath(bpy.path.abspath(i.filepath)) for i in bpy.data.images if i.source=='FILE'}
info={'paths_unchanged':before==after,'images':{k:{'path':v,'exists':os.path.isfile(v),'size':list(bpy.data.images[k].size)} for k,v in after.items()},
 'layer_collections':[(c.name,c.exclude,c.hide_viewport,c.collection.hide_render) for c in bpy.context.view_layer.layer_collection.children],
 'visible_mesh':sum(1 for o in bpy.data.objects if o.type=='MESH' and vis[o.name][1]),
 'modifiers':{o.name:[m.type for m in o.modifiers] for o in bpy.data.collections['Collection'].objects if o.modifiers},
 'odd':{}}
for n in ('mong_tay','giap_canh_tay_02','body_low1'):
    o=bpy.data.objects[n]; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    bb=[o.matrix_world@Vector(c) for c in e.bound_box]
    info['odd'][n]={'loc':list(o.location),'scale':list(o.scale),'parent':o.parent.name if o.parent else None,
      'min':[round(min(v[i] for v in bb),3) for i in range(3)],'max':[round(max(v[i] for v in bb),3) for i in range(3)]}
json.dump(info,open(os.path.join(rep,'workcopy.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
print('INFO',json.dumps({k:v for k,v in info.items() if k!='images'},ensure_ascii=False))
sc=bpy.context.scene
keep=set(bpy.data.collections['Collection'].objects)
for o in bpy.data.objects:
    if o.type in('MESH','CURVE'): o.hide_render = o not in keep
sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'; sc.display.shading.show_cavity=True
sc.render.resolution_x,sc.render.resolution_y=900,1200; sc.render.resolution_percentage=100
cam=bpy.data.objects.new('a01cam',bpy.data.cameras.new('a01cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=2.3
for n,a in(('front',0),('back',180),('side',90)):
    r=math.radians(a); cam.location=(6*math.sin(r),-6*math.cos(r),1.0); cam.rotation_euler=(math.pi/2,0,r)
    sc.render.filepath=os.path.join(rep,'body_'+n+'.png'); bpy.ops.render.render(write_still=True)
