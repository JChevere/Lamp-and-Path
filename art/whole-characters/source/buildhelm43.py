import bpy,pickle,math,os,json,struct
K='/home/claude/game/kitprep/art/soldier-kit/';bpy.ops.wm.open_mainfile(filepath=K+'source/soldier-kit.blend');S=bpy.context.scene;P=pickle.load(open('helm2.pkl','rb'));M=bpy.data.materials;Wood=M['Wood']
attr=bpy.data.objects['Hair • Braid'].data.color_attributes[0]
def tint(name,role,col):
    q=Wood.copy();q.name=name;q['role']=role;n=0
    for nd in q.node_tree.nodes:
        for i in nd.inputs:
            if i.type=='RGBA' and not i.is_linked and abs(i.default_value[1]-.404)<.02: i.default_value=(*col,1);n+=1
    assert n;return q
paint=[m for m in M if m.name.startswith('Paint') and m.get('role')=='shirt'];print('paint',[m.name for m in paint],[m.name for m in M]);bz=[m for m in M if m.name.startswith('Bronze')]
MT={'Dark':tint('Wood • dark','dark-wood',(.050,.045,.046)),'Linen':tint('Wood • linen','linen',(1,.62,.30)),'Paint':paint[0],'Bronze':bz[0]}
G=dict(v1=('headgear/veiled-helmet','Headgear • Veiled helmet',13),strapped=('headgear/strapped-cap','Headgear • Strapped cap',28),cheeks=('headgear/cheek-guard-helmet','Headgear • Cheek-guard helmet',28));O={}
for k,(f_,T,ang) in G.items():
    V=[];F=[];I=[];mats=[]
    for v,f,t in P[k]:
        if t not in mats: mats.append(t)
        F+=[[a+len(V) for a in q] for q in f.tolist()];V+=[(x/1000,-z/1000,y/1000) for x,y,z in v.tolist()];I+=[mats.index(t)]*len(f)
    me=bpy.data.meshes.new(T);me.from_pydata(V,[],F)
    for t in mats: me.materials.append(MT[t])
    me.polygons.foreach_set('material_index',I);uv=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        a=max(range(3),key=lambda j:abs(p.normal[j]))
        for l in p.loop_indices: c=me.vertices[me.loops[l].vertex_index].co*55;uv.data[l].uv=(c.x,c.z) if a==1 else (c.y,c.z) if a==0 else (c.x,c.y)
    ca=me.color_attributes.new(name=attr.name,type='FLOAT_COLOR',domain='CORNER');me.color_attributes.active_color=ca;me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(ang));c=bpy.data.collections.new(T);S.collection.children.link(c);o=bpy.data.objects.new(T,me);c.objects.link(o);O[k]=o
S.render.engine='CYCLES';S.cycles.samples=64;S.render.bake.target='VERTEX_COLORS';W=S.world or bpy.data.worlds.new('w');S.world=W;W.light_settings.distance=.004
for k,o in O.items():
    for q in O.values(): q.hide_render=q is not o
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='AO');d=o.data.color_attributes[0].data;v=[x.color[0] for x in d];print(k,'shade',round(min(v),2),round(sum(v)/len(v),2))
    d.foreach_set('color',[t for x in v for t in ((.42+.58*min(1,x*1.08),)*3+(1.,))])
for o in O.values(): o.hide_render=False
for k,o in O.items():
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True);f=K+G[k][0]+'.glb'
    bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_format='GLB',export_yup=True,export_extras=True,export_animations=False,export_tangents=True,export_vertex_color='MATERIAL')
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);rest=b[20+n:]
    for m in j['materials']: m['name']=m['name'].split(' ')[0].split('.')[0]
    q=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();q+=b' '*(-len(q)%4);open(f,'wb').write(b[:8]+struct.pack('<I',20+len(q)+len(rest))+struct.pack('<I',len(q))+b[16:20]+q+rest)
    print(k,os.path.getsize(f)//1024,'KB',[(m['name'],m.get('extras')) for m in j['materials']],j['nodes'],[(i.get('mimeType')) for i in j.get('images',[])])
for k in O: c=bpy.data.collections[G[k][1]];c.hide_render=c.hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=K+'source/soldier-kit.blend',compress=True)
