import sys; from scene2 import *
which=sys.argv[-1]; big=(800,900,40)
def E(rx=0,ry=0,rz=0):
    e=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(e); e.rotation_euler=[math.radians(a) for a in(rx,ry,rz)]; return e
reset(*big); lights()
if which=='molar':
    e=E(6,-8,25); mesh('molar',toothmat(),e); cam((0,-10.5,2.4),(0,0,-.42))
if which=='cut':
    e=E(0,0,-16); mesh('enamel',mat('en',(.90,.90,.87),.15,.4,.8),e); mesh('dentin',mat('de',(.74,.53,.31),.42,.3,.1),e); mesh('pulp',mat('pu',(.62,.17,.19),.3,.4,.5,rad=(1,.2,.2)),e); cam((0,-10.5,1.3),(0,0,-.42))
if which=='implant':
    e=E(0,10,0); ti=mat('ti',(.62,.63,.64),.24,0,0,1); au=mat('au',(.80,.62,.36),.22,0,0,1)
    c=mesh('crown',mat('c',(.90,.88,.82),.17,.35,.8),e); c.location=(0,0,1.0); c.scale=(.72,)*3
    a=mesh('abutment',au,e); a.location=(0,0,-.02); f=mesh('fixture',ti,e); f.location=(0,0,-.42); f.scale=(.95,.95,.8); a.scale=(.95,)*3
    cam((0,-10.5,1.6),(0,0,-.12))
if which=='veneer':
    e=E(0,-7,-58); mesh('prep',toothmat(),e); v=mesh('veneer',mat('v',(.93,.92,.90),.10,.35,1),e); v.location=(-.12,-.50,.10); cam((0,-10.5,1.2),(0,0,-.05))
if which=='white':
    e=E(0,6,18); mesh('incisor',toothmat(),e); cam((0,-10.5,1.4),(0,0,-.03))
if which=='ortho':
    e=E(0,0,-14); st=mat('st',(.70,.71,.73),.2,0,0,1); T=toothmat()
    for x in(-1.42,0,1.42):
        o=mesh('incisor',T,e); o.location=(x,.10*x*x*.5,-.06*abs(x)); o.scale=(.88,)*3; yy=-.30+.05*x*x
        for sx in(-.13,.13):
            bpy.ops.mesh.primitive_cube_add(size=1); b=bpy.context.object; b.parent=e; b.scale=(.11,.15,.36); b.location=(x+sx,yy,.80); b.data.materials.append(st); m=b.modifiers.new('b','BEVEL'); m.width=.03; m.segments=3
        bpy.ops.mesh.primitive_cube_add(size=1); b=bpy.context.object; b.parent=e; b.scale=(.40,.07,.40); b.location=(x,yy+.06,.80); b.data.materials.append(st); m=b.modifiers.new('b','BEVEL'); m.width=.03; m.segments=3
    cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.028; sp=cu.splines.new('POLY'); sp.points.add(40)
    for k in range(41): X=-2.05+k*4.1/40; sp.points[k].co=(X,-.40+.05*X*X,.80,1)
    w=bpy.data.objects.new('w',cu); bpy.context.collection.objects.link(w); w.parent=e; cu.materials.append(st)
    cam((0,-13,1.8),(0,0,.0),70)
shot(os.path.join(P,f'k_{which}.png'))
