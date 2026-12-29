# Blender Cycles renders of the real parts on the unchanged master GLB.
import bpy,sys,json,pickle,math,mathutils
K='/home/claude/game/sk/art/soldier-kit/';jobs,yaws,samples,res,out=json.loads(sys.argv[1]),json.loads(sys.argv[2]),int(sys.argv[3]),json.loads(sys.argv[4]),sys.argv[5];zoom=float(sys.argv[6]) if len(sys.argv)>6 else 1;cy=float(sys.argv[7]) if len(sys.argv)>7 else .024
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=samples;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=res;S.view_settings.view_transform='Standard'
def load(f): b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);return [o for o in bpy.data.objects if o not in b and o.type=='MESH']
base=load(K+'base.glb');br=load(K+'hair/braid.glb');HM=[m for o in br for m in o.data.materials if m.name.startswith('Hair')][0]
for o in br: o.hide_render=True
WM=[m for o in base for m in o.data.materials if m.name.startswith('Wood')][0]
LM=WM.copy()
for n in LM.node_tree.nodes:
    for i in n.inputs:
        if i.type=='RGBA' and not i.is_linked and abs(i.default_value[1]-.404)<.01: i.default_value=(1,.62,.30,1)
P=pickle.load(open('parts.pkl','rb'))
def part(n):
    R=[]
    for i,(V,F) in enumerate(P[n]):
        me=bpy.data.meshes.new(n+str(i));me.from_pydata([(x/1000,-z/1000,y/1000) for x,y,z in V.tolist()],[],F.tolist());me.materials.append(LM if n=='band' else WM if i==1 else HM);uv=me.uv_layers.new()
        for p in me.polygons:
            a=max(range(3),key=lambda k:abs(p.normal[k]))
            for l in p.loop_indices: c=me.vertices[me.loops[l].vertex_index].co*55;uv.data[l].uv=(c.x,c.z) if a==1 else (c.y,c.z) if a==0 else (c.x,c.y)
        ca=me.color_attributes.new(name=(base[0].data.color_attributes[0].name if base[0].data.color_attributes else 'Color'),type='FLOAT_COLOR',domain='CORNER');ca.data.foreach_set('color',[1.0]*(4*len(me.loops)));me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(32));o=bpy.data.objects.new(n+str(i),me);S.collection.objects.link(o);o.hide_render=True;R.append(o)
    return R
parts={n:part(n) for n in P};beards={}
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(1,.93,.86,1);W.node_tree.nodes['Background'].inputs[1].default_value=.55
def light(p,e,s,c=(1,.95,.88)):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.size=s;d.color=c;o=bpy.data.objects.new('l',d);S.collection.objects.link(o);o.location=p;o.rotation_euler=(mathutils.Vector((0,0,.025))-o.location).to_track_quat('-Z','Y').to_euler()
light((-.06,-.10,.11),.14,.05);light((.10,-.07,.05),.045,.08);light((.05,.09,.09),.08,.05)
bpy.ops.mesh.primitive_plane_add(size=2);g=bpy.context.object;m=bpy.data.materials.new('g');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.95,.86,.77,1);g.data.materials.append(m);g.is_shadow_catcher=True;S.render.film_transparent=True;print('ATTR',[a.name for a in base[0].data.color_attributes],[(n.type,getattr(n,'layer_name',None)) for n in HM.node_tree.nodes])
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=.056/zoom*max(1,res[0]/res[1]);C=bpy.data.objects.new('c',cam);S.collection.objects.link(C);S.camera=C;cam.clip_start=.001
for ji,job in enumerate(jobs):
    vis=[o for n in job if not n.startswith('beard') for o in parts[n]]
    for n in job:
        if n.startswith('beard'): beards.setdefault(n,None);beards[n]=beards[n] or load(K+n+'.glb');vis+=beards[n]
    for o in [o for L in list(parts.values())+[b for b in beards.values() if b] for o in L]: o.hide_render=o not in vis
    for i,(y,e) in enumerate(yaws):
        a,b=math.radians(y),math.radians(e);d=mathutils.Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)));t=mathutils.Vector((0,0,cy));C.location=t+d*.3;C.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();g.hide_render=e<0 or e>80
        S.render.filepath=f'{out}_{ji}_{i}.png';bpy.ops.render.render(write_still=True)
