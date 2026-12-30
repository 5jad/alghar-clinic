import sys; from scene2 import *
s=reset(600,720,40); s.render.use_persistent_data=True; lights()
p=bpy.data.objects.new('p',None); q=bpy.data.objects.new('q',None)
for o in(p,q): bpy.context.collection.objects.link(o)
q.parent=p; p.rotation_euler=(math.radians(6),math.radians(-8),0); mesh('molar',toothmat(),q); cam((0,-10.5,2.4),(0,0,-.42),92)
for i in range(36):
    q.rotation_euler[2]=math.radians(25+i*10); shot(os.path.join(P,f'g_{i:02d}.png'))
