import bpy,pickle,math,os
K='/home/claude/kit/art/soldier-kit/';bpy.ops.wm.open_mainfile(filepath=K+'source/soldier-kit.blend');S=bpy.context.scene;P=pickle.load(open('parts.pkl','rb'));Hair,Wood=bpy.data.materials['Hair'],bpy.data.materials['Wood']
attr=bpy.data.objects['Hair • Braid'].data.color_attributes[0];print('colour attribute',attr.name,attr.domain,attr.data_type,'| hair material nodes',[n.type for n in Hair.node_tree.nodes]);ref=[x for d in attr.data for x in d.color][:4000];print('range',min(ref),max(ref))
pale=Wood.copy();pale.name='Wood • headband';pale['role']='headband';n=0
for q in pale.node_tree.nodes:
    for i in q.inputs:
        if i.type=='RGBA' and not i.is_linked and abs(i.default_value[1]-.404)<.02: i.default_value=(1,.62,.30,1);n+=1
assert n
TITLE={'hair/swept-back-top':'Hair • Swept-back top','hair/swept-back-lower':'Hair • Swept-back lower','hair/swept-back-bun':'Hair • Swept-back bun','hair/curly-top':'Hair • Curly top','hair/curly-lower':'Hair • Curly lower','hair/topknot-cap':'Hair • Topknot cap','hair/topknot-knot':'Hair • Topknot knot','headgear/headband':'Headgear • Headband'};O={}
for k,B in P.items():
    V=[];F=[];M=[]
    for i,(v,f) in enumerate(B): F+=[[a+len(V) for a in t] for t in f.tolist()];V+=[(x/1000,-z/1000,y/1000) for x,y,z in v.tolist()];M+=[i]*len(f)
    me=bpy.data.meshes.new(TITLE[k]);me.from_pydata(V,[],F);me.materials.append(pale if 'band' in k else Hair)
    if len(B)>1: me.materials.append(Wood);me.polygons.foreach_set('material_index',M)
    uv=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        a=max(range(3),key=lambda j:abs(p.normal[j]))
        for l in p.loop_indices: c=me.vertices[me.loops[l].vertex_index].co*55;uv.data[l].uv=(c.x,c.z) if a==1 else (c.y,c.z) if a==0 else (c.x,c.y)
    ca=me.color_attributes.new(name=attr.name,type='FLOAT_COLOR',domain='CORNER');me.color_attributes.active_color=ca;me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(32));c=bpy.data.collections.new(TITLE[k]);S.collection.children.link(c);o=bpy.data.objects.new(TITLE[k],me);c.objects.link(o);O[k]=o
# soft contact shade in the grooves, kept in the vertex colours as on the other parts
S.render.engine='CYCLES';S.cycles.samples=48;S.render.bake.target='VERTEX_COLORS';W=S.world or bpy.data.worlds.new('w');S.world=W;W.light_settings.distance=.004
fam=lambda k:k.split('/')[1].split('-')[0]
hid=[c for c in bpy.data.collections if c.hide_render]
for k,o in O.items():
    for j,q in O.items(): q.hide_render=not(q is o or (fam(j)==fam(k) and not(('bun' in j or 'knot' in j.split('-')[-1]))))
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='AO');d=o.data.color_attributes[0].data;v=[x.color[0] for x in d];print(k,'shade',round(min(v),2),round(sum(v)/len(v),2))
    d.foreach_set('color',[t for x in v for t in ((.42+.58*min(1,x*1.08),)*3+(1.,))])
for o in O.values(): o.hide_render=False
os.makedirs(K+'headgear',exist_ok=True)
for k,o in O.items():
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True)
    if 'band' in k: Wood.name='W0';pale.name='Wood'
    bpy.ops.export_scene.gltf(filepath=K+k+'.glb',use_selection=True,export_format='GLB',export_yup=True,export_extras=True,export_animations=False,export_tangents=True,export_vertex_color='MATERIAL')
    if 'band' in k: pale.name='Wood • headband';Wood.name='Wood'
for k in O: c=bpy.data.collections[TITLE[k]];c.hide_render=c.hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=K+'source/soldier-kit.blend',compress=True)
