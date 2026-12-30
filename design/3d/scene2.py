import bpy,numpy as np,sys,math,os
from mathutils import Vector
P=os.path.dirname(os.path.abspath(__file__))
def reset(w,h,spp,alpha=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=8; c.use_adaptive_sampling=True
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=alpha
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.34,.32,.36,1); b.inputs[1].default_value=.35
    return s
def mesh(name,mat,parent=None):
    d=np.load(f'{P}/{name}.npz'); me=bpy.data.meshes.new(name); v,t=d['v'],d['t']
    me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',t.ravel())
    me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,len(t)*3,3)); me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(mat); o.parent=parent; return o
def mat(name,col,rough=.2,sss=.3,coat=.6,metal=0,rad=(.9,.6,.4),scale=.12):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; i=b.inputs
    i['Base Color'].default_value=(*col,1); i['Roughness'].default_value=rough; i['Metallic'].default_value=metal
    i['Subsurface Weight'].default_value=sss; i['Subsurface Radius'].default_value=rad; i['Subsurface Scale'].default_value=scale
    i['Coat Weight'].default_value=coat; i['Coat Roughness'].default_value=.06; return m
ENA=(.86,.83,.76); DEN=(.66,.44,.23); PUL=(.62,.20,.20)
def toothmat():
    m=mat('tooth',ENA,.24,.35,.75); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sx.inputs[0])
    # scalloped CEJ: z + .12*cos(2theta)
    at=N('ShaderNodeMath'); at.operation='ARCTAN2'; L(sx.outputs[1],at.inputs[0]); L(sx.outputs[0],at.inputs[1])
    m2=N('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=2; L(at.outputs[0],m2.inputs[0])
    co=N('ShaderNodeMath'); co.operation='COSINE'; L(m2.outputs[0],co.inputs[0])
    ma=N('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=.10; L(co.outputs[0],ma.inputs[0]); L(sx.outputs[2],ma.inputs[2])
    mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=-2; mr.inputs[2].default_value=1.25; L(ma.outputs[0],mr.inputs[0])
    r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.50,.32,.17,1); e[1].position=1; e[1].color=(.90,.90,.87,1)
    for p,c in((.565,(.70,.52,.33)),(.59,(.80,.71,.57)),(.72,(.87,.84,.77))): q=e.new(p); q.color=(*c,1)
    L(mr.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    rr=N('ShaderNodeMapRange'); rr.inputs[1].default_value=.55; rr.inputs[2].default_value=.62; rr.inputs[3].default_value=.42; rr.inputs[4].default_value=.17; L(mr.outputs[0],rr.inputs[0]); L(rr.outputs[0],b.inputs['Roughness'])
    cw=N('ShaderNodeMapRange'); cw.inputs[1].default_value=.55; cw.inputs[2].default_value=.62; cw.inputs[3].default_value=.1; cw.inputs[4].default_value=.8; L(mr.outputs[0],cw.inputs[0]); L(cw.outputs[0],b.inputs['Coat Weight'])
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=7; bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.05; L(tc.outputs['Object'],n.inputs[0]); L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return m
def area(loc,tgt,size,e,col,sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.color=col; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def lights():
    area((4.5,-4,5),(0,0,0),3,420,(1,.95,.86)); area((-5,-2.5,1.5),(0,0,0),1.2,190,(.86,.90,1),5)
    area((-2,5,3),(0,0,.3),2.5,520,(1,.90,.74)); area((3.5,3.5,-1.5),(0,0,-.5),2,160,(.80,.95,.62)); area((0,-6,-1),(0,0,-.5),4,60,(1,1,1))
def cam(loc,tgt,lens=85):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o
def shot(path): bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
