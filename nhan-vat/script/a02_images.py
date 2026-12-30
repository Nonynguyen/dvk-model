"""A02: map every image to material/node/channel/users, fix data colour spaces, pack, save v002."""
import bpy,sys,os,csv,json
from collections import defaultdict
dst,rep=[os.path.abspath(a) for a in sys.argv[sys.argv.index('--')+1:]]
if os.path.exists(dst): raise SystemExit('exists '+dst)
def sinks(node,seen=()):
    out=[]
    for o in node.outputs:
        for l in o.links:
            n=l.to_node
            if n.type in('BSDF_PRINCIPLED','OUTPUT_MATERIAL','EMISSION','BSDF_TRANSPARENT','MIX_SHADER','GROUP_OUTPUT'): out.append(l.to_socket.name)
            elif n not in seen: out+=[f'{n.bl_idname[10:]}>{s}' for s in sinks(n,seen+(node,))]
    return out
mu=defaultdict(list)
for o in bpy.data.objects:
    for s in getattr(o,'material_slots',[]):
        if s.material: mu[s.material.name].append(o)
rows=[]
for im in sorted((i for i in bpy.data.images if i.source=='FILE'),key=lambda i:i.name.lower()):
    use=[]
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image==im: use.append((m.name,n.name,sorted(set(sinks(n)))))
    before=im.colorspace_settings.name
    colour=any(k in im.name.lower() for k in('color','albedo'))
    want='sRGB' if colour else 'Non-Color'
    if before!=want: im.colorspace_settings.name=want
    w,h=im.size; path=os.path.normpath(bpy.path.abspath(im.filepath)); im.pack()
    knight=[m for m,_,_ in use if any('Collection' in [c.name for c in o.users_collection] for o in mu[m])]
    linked=[u for u in use if u[2]]
    act=('Giữ, đã nhúng' if linked else 'Không nối vào shader, giữ để đối chiếu')
    rows.append([im.name,'; '.join(f'{m}/{n}' for m,n,_ in use),'; '.join(sorted({c for u in use for c in u[2]})) or 'không nối','packed' if im.packed_file else 'NOT PACKED',f'{w}x{h}',act+(f'. Đổi {before} sang {want}' if before!=want else '')+('. Thân/giáp' if knight else '. Tóc hoặc ngoài Collection'),path])
with open(os.path.join(rep,'images.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow('name,material_node,channel,state,resolution,action,evidence'.split(','));w.writerows(rows)
for r in rows:print('IMG',' | '.join(r[:6]))
for m in bpy.data.materials:
    os_=mu[m.name];print('MAT',m.name,len(os_),'obj',[o.name for o in os_ if 'Collection' in [c.name for c in o.users_collection]][:4])
bpy.ops.wm.save_as_mainfile(filepath=dst,check_existing=False)
