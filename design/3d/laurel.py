import sys; from scene2 import *
import random; random.seed(4)
reset(1400,1400,40); lights()
def leafmat():
    m=mat('leaf',(.115,.165,.035),.46,.12,.08,rad=(.4,.6,.1)); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new
    a=N('ShaderNodeVertexColor'); a.layer_name='t'; r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(.36,.40,.12,1); e[1].color=(.095,.15,.035,1); e[1].position=.25
    L(a.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color']); return m
LM=leafmat(); BM=mat('berry',(.035,.012,.045),.18,.1,.8); SM=mat('stem',(.17,.13,.05),.5,0,0)
def leaf(p,d,up,L,W):
    d=Vector(d).normalized(); s=d.cross(Vector(up)).normalized(); n=s.cross(d).normalized(); nu,nv=28,13; V=[];C=[]
    for i in range(nu+1):
        u=i/nu; w=W*(math.sin(math.pi*min(1,u*1.0)**.85))**.8*(1-.25*u)
        for j in range(nv):
            v=j/(nv-1)*2-1
            z=.30*L*(u*(1-u))*1.2-.35*L*u*u*.5 + .22*w*abs(v)**1.2
            V.append(Vector(p)+d*(L*u)+s*(w*v)+n*z); C.append(min(1,abs(v)*1.8))
    F=[(i*nv+j,i*nv+j+1,(i+1)*nv+j+1,(i+1)*nv+j) for i in range(nu) for j in range(nv-1)]
    me=bpy.data.meshes.new('l'); me.from_pydata(V,[],F); me.update(); c=me.color_attributes.new('t','FLOAT_COLOR','POINT')
    for k,x in enumerate(C): c.data[k].color=(x,x,x,1)
    for q in me.polygons: q.use_smooth=True
    o=bpy.data.objects.new('l',me); bpy.context.collection.objects.link(o); me.materials.append(LM); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.012
R=2.05
for sg in(-1,1):
    pts=[]
    for i in range(60):
        a=math.radians(-86+i*2.35); pts.append(Vector((sg*R*math.cos(a),.18*math.sin(i*.12)*sg,R*math.sin(a))))
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.028; sp=cu.splines.new('POLY'); sp.points.add(59)
    for k,p in enumerate(pts): sp.points[k].co=(*p,1); sp.points[k].radius=1.2-k/70
    o=bpy.data.objects.new('c',cu); bpy.context.collection.objects.link(o); cu.materials.append(SM)
    for i in range(3,59,3):
        t=(pts[min(i+1,59)]-pts[i-1]).normalized(); out=Vector((pts[i].x,0,pts[i].z)).normalized(); g=1-.38*(i/59)
        for side in(1,-1):
            d=t*1.0+out*side*random.uniform(.55,.8)+Vector((0,random.uniform(-.35,.15),0))
            leaf(pts[i],d,(random.uniform(-.25,.25),-1,random.uniform(-.2,.3)),random.uniform(.78,.95)*g,random.uniform(.17,.2)*g)
        if i%6==3 and i<52:
            for q in range(3):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=.075*g*1.1,location=pts[i]+out*random.uniform(-.2,.22)+t*random.uniform(-.1,.15)+Vector((0,-.22,0))); b=bpy.context.object; b.scale=(1,1,1.2); b.data.materials.append(BM); bpy.ops.object.shade_smooth()
    leaf(pts[-1],(pts[-1]-pts[-3]),(0,-1,0),.6,.12)
cam((0,-14,.6),(0,0,0),82); shot(os.path.join(P,'laurel.png'))
