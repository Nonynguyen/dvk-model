"""Vat lieu thanh trong Blender (EEVEE), cung cong thuc voi UE. Xem models/moi-truong/fbx/Castle/READY.txt"""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import bpy, os
ROOT=DVK;TX=os.path.join(ROOT,'models/moi-truong/textures/Castle');TI=os.path.join(ROOT,'models/moi-truong/textures/Island')
class G:
    def __init__(s,m): m.use_nodes=True;s.t=m.node_tree;s.t.nodes.clear();s.l=s.t.links.new
    def n(s,k,**p): x=s.t.nodes.new('ShaderNode'+k);[setattr(x,a,b) for a,b in p.items()];return x
    def m(s,op,*a,clamp=False):
        x=s.n('Math',operation=op,use_clamp=clamp)
        for i,v in enumerate(a): s.put(x.inputs[i],v)
        return x.outputs[0]
    def put(s,i,v):
        if hasattr(v,'is_output') or isinstance(v,bpy.types.NodeSocket): s.l(v,i)
        else: i.default_value=v
    def img(s,f,uv,srgb=True):
        x=s.n('TexImage');x.image=bpy.data.images.load(os.path.join(TI if f.startswith(('T_Moss_','T_Rock_')) else TX,f),check_existing=True);x.image.colorspace_settings.name='sRGB' if srgb else 'Non-Color';x.interpolation='Cubic' if False else 'Linear'
        if uv is not None: s.l(uv,x.inputs[0])
        return x
    def sep(s,c): x=s.n('SeparateColor');s.l(c,x.inputs[0]);return x.outputs
    def ss(s,a,b,x): r=s.n('MapRange',interpolation_type='SMOOTHSTEP');s.put(r.inputs[1],a);s.put(r.inputs[2],b);s.put(r.inputs[0],x);return r.outputs[0]
    def mix(s,f,a,b,kind='MIX'): x=s.n('Mix',data_type='RGBA',blend_type=kind);s.put(x.inputs[0],f);s.put(x.inputs[6],a);s.put(x.inputs[7],b);return x.outputs[2]
    def fmix(s,f,a,b): x=s.n('Mix',data_type='FLOAT');s.put(x.inputs[0],f);s.put(x.inputs[2],a);s.put(x.inputs[3],b);return x.outputs[0]
def surf(name,tex,moss=1.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name);g=G(m);uv=g.n('UVMap',uv_map='UVMap').outputs[0];sc=g.n('VectorMath',operation='SCALE');g.l(uv,sc.inputs[0]);sc.inputs[3].default_value=3.0;uvm=sc.outputs[0]
    bc=g.img(tex+'_BC.png',uv).outputs[0];orm=g.sep(g.img(tex+'_ORM.png',uv,False).outputs[0]);nm=g.img(tex+'_N.png',uv,False).outputs[0];col=g.n('VertexColor',layer_name='Col');v=g.sep(col.outputs[0]);wet=col.outputs[1]
    geo=g.n('NewGeometry');wp=geo.outputs['Position'];nx=g.n('SeparateXYZ');g.l(geo.outputs['Normal'],nx.inputs[0]);nn=g.n('TexNoise');nn.inputs['Scale'].default_value=1.6;nn.inputs['Detail'].default_value=4;g.l(wp,nn.inputs['Vector']);nf=g.m('SUBTRACT',nn.outputs[0],.5)
    big=g.n('TexNoise');big.inputs['Scale'].default_value=.16;big.inputs['Detail'].default_value=2;g.l(wp,big.inputs['Vector']);bg=g.m('SUBTRACT',big.outputs[0],.5)
    n2=g.n('TexNoise');n2.inputs['Scale'].default_value=6;n2.inputs['Detail'].default_value=6;n2.inputs['Roughness'].default_value=.7;g.l(wp,n2.inputs['Vector']);nf2=g.m('SUBTRACT',n2.outputs[0],.5)
    # 1 bien thien 2 ban 3 reu 4 uot
    k=g.m('ADD',g.fmix(v[2],.70,1.22),g.m('MULTIPLY',bg,.45));bc=g.mix(1.0,bc,g.n('CombineColor').outputs[0],'MULTIPLY') if False else g.mix(1.0,bc,_grey(g,k),'MULTIPLY')
    gr=g.ss(.12,.95,g.m('ADD',v[1],g.m('ADD',g.m('MULTIPLY',nf,.35),g.m('MULTIPLY',g.m('SUBTRACT',1.0,orm[0]),.22))));bc=g.mix(g.m('MULTIPLY',gr,.72),bc,g.mix(1.0,bc,(.30,.27,.22,1),'MULTIPLY'))
    mo=g.img('T_Moss_BC.png',uvm);morm=g.sep(g.img('T_Moss_ORM.png',uvm,False).outputs[0]);mn=g.img('T_Moss_N.png',uvm,False).outputs[0]
    north=g.m('ADD',1.0,g.m('MULTIPLY',nx.outputs[0],.25));mk=g.m('ADD',g.m('MULTIPLY',g.m('MULTIPLY',v[0],moss),north),g.m('ADD',g.m('MULTIPLY',g.m('SUBTRACT',1.0,orm[0]),.50),g.m('ADD',g.m('ADD',g.m('MULTIPLY',nf,.55),g.m('ADD',g.m('MULTIPLY',nf2,1.0),g.m('MULTIPLY',bg,.55))),g.m('MULTIPLY',g.m('SUBTRACT',morm[0],.49),.25))));mk=g.ss(.29,.72,mk)
    mc=g.mix(g.ss(-.12,.16,bg),mo.outputs[0],g.mix(1.0,mo.outputs[0],(1.75,1.40,.85,1),'MULTIPLY'));mc=g.mix(1.0,mc,_grey(g,g.fmix(v[1],1.1,.6)),'MULTIPLY');bc=g.mix(g.m('MULTIPLY',mk,.92),bc,mc)
    we=g.ss(.25,.95,g.m('ADD',wet,g.m('MULTIPLY',nf,.4)));bc=g.mix(g.m('MULTIPLY',we,.42),bc,g.mix(1.0,bc,(.5,.5,.5,1),'MULTIPLY'));ro=g.fmix(mk,g.m('MULTIPLY',orm[1],g.fmix(we,1.0,.62)),.93)
    bc=g.mix(1.0,bc,_grey(g,g.fmix(orm[0],.55,1.0)),'MULTIPLY')
    nmx=g.mix(g.m('MULTIPLY',mk,.75),nm,mn);sp=g.sep(nmx);cb=g.n('CombineColor');g.l(sp[0],cb.inputs[0]);g.l(g.m('SUBTRACT',1.0,sp[1]),cb.inputs[1]);g.l(sp[2],cb.inputs[2]);N=g.n('NormalMap');N.uv_map='UVMap';g.l(cb.outputs[0],N.inputs[1]);N.inputs[0].default_value=1.0
    b=g.n('BsdfPrincipled');g.l(bc,b.inputs['Base Color']);g.l(ro,b.inputs['Roughness']);g.l(N.outputs[0],b.inputs['Normal']);o=g.n('OutputMaterial');g.l(b.outputs[0],o.inputs[0]);return m
def _grey(g,v): c=g.n('CombineColor');[g.l(v,c.inputs[i]) for i in range(3)];return c.outputs[0]
def ivy():
    m=bpy.data.materials.get('M_Ivy') or bpy.data.materials.new('M_Ivy');g=G(m);p=os.path.join(TX,'T_Ivy_BC.png')
    if not os.path.exists(p): return m
    uv=g.n('UVMap',uv_map='UVMap').outputs[0];t=g.img('T_Ivy_BC.png',uv);col=g.n('VertexColor',layer_name='Col');v=g.sep(col.outputs[0]);b=g.n('BsdfPrincipled');g.l(g.mix(1.0,t.outputs[0],_grey(g,g.fmix(v[2],.55,1.35)),'MULTIPLY'),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.82;b.inputs['Specular IOR Level'].default_value=.25;g.l(g.m('GREATER_THAN',t.outputs[1],.4),b.inputs['Alpha']);o=g.n('OutputMaterial');g.l(b.outputs[0],o.inputs[0]);return m
def materials(): return {'M_Masonry':surf('M_Masonry','T_Masonry'),'M_CastleTrim':surf('M_CastleTrim','T_CastleTrim'),'M_Rock':surf('M_Rock','T_Rock'),'M_Ivy':ivy()}
