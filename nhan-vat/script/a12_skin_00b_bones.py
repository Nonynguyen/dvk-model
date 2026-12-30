import bpy,json,sys
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];print('ARM',a.name,a.matrix_world.translation)
json.dump({b.name:[list(a.matrix_world@b.head_local),list(a.matrix_world@b.tail_local)] for b in a.data.bones},open(sys.argv[-1],'w'))
for b in a.data.bones:print(b.name,[round(x,3) for x in a.matrix_world@b.head_local],end='; ')
o=bpy.data.objects.get('body_low1') or bpy.data.objects['SK_NuHiepSi'];c=[o.matrix_world@v.co for v in o.data.vertices];print('\nBB',o.name,[min(x[i] for x in c) for i in range(3)],[max(x[i] for x in c) for i in range(3)])
