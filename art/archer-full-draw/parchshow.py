# Blender Cycles renders of the real parts on the unchanged master GLB.
import bpy,sys,json,pickle,math,mathutils
K='/home/claude/kit/art/soldier-kit/';jobs,yaws,samples,res,out=json.loads(sys.argv[1]),json.loads(sys.argv[2]),int(sys.argv[3]),json.loads(sys.argv[4]),sys.argv[5];zoom=float(sys.argv[6]) if len(sys.argv)>6 else 1;cy=float(sys.argv[7]) if len(sys.argv)>7 else .024
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=samples;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=res;S.view_settings.view_transform='Standard'
def load(f): b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);return [o for o in bpy.data.objects if o not in b and o.type=='MESH']
base=load(K+'base.glb');BASE=base;br=load(K+'hair/braid.glb');HM=[m for o in br for m in o.data.materials if m.name.startswith('Hair')][0]
for o in br: o.hide_render=True
WM=[m for o in base for m in o.data.materials if m.name.startswith('Wood')][0]
parts={};beards={}
def tint(m,name,col,rough=None):
    q=m.copy();q.name=name
    for nd in q.node_tree.nodes:
        for i in nd.inputs:
            if i.type=='RGBA' and not i.is_linked and nd.type=='MIX' and tuple(i.default_value[:3])!=(1,1,1) and max(i.default_value[:3])>.02: i.default_value=(*col,1)
    return q
MT={'Bronze':[m for o in base for m in o.data.materials if m.name.startswith('Bronze')][0],'Paint':[m for o in base for m in o.data.materials if m.name.startswith('Paint') and m.get('role')=='shirt'][0],'Leather':tint(WM,'Leather',(.34,.13,.05)),'Linen':tint(WM,'Linen',(1,.62,.30)),'Dark':tint(WM,'Dark',(.050,.045,.046))}
MT.update(PlankCut=tint(WM,'PlankCut',(.27,.068,.024)),PoleCut=tint(WM,'PoleCut',(.34,.14,.052)),Hide=tint(WM,'Hide',(.33,.125,.042)),BronzeArmCut=tint(MT['Bronze'],'BronzeArmCut',(.80,.42,.115)),Aged=tint(WM,'Aged',(.36,.135,.026)),BronzeArm=tint(MT['Bronze'],'BronzeArm',(.80,.42,.115)),BronzeBlade=tint(MT['Bronze'],'BronzeBlade',(.50,.36,.22)),Hair=HM,HairCut=tint(HM,'HairCut',(0,0,0)) if 0 else (lambda q:(setattr(q,'name','HairCut'),q)[1])(HM.copy()),SkinCut=(lambda q:(setattr(q,'name','SkinCut'),q)[1])(WM.copy()),Ink=tint(WM,'Ink',(.021,.012,.009)),Choc=tint(WM,'Choc',(.085,.036,.017)),Gold=tint(WM,'Gold',(.50,.235,.052)),Ash=tint(WM,'Ash',(.22,.085,.030)),Skin=WM,Bronzed=tint(WM,'Bronzed',(.30,.175,.08)),Umber=tint(WM,'Umber',(.27,.115,.034)),Chestnut=tint(WM,'Chestnut',(.25,.066,.024)),Olive=tint(WM,'Olive',(.095,.125,.055)),Ivory=tint(WM,'Ivory',(1,.70,.42)),Oxblood=tint(WM,'Oxblood',(.15,.030,.022)),Patina=tint(MT['Bronze'],'Patina',(.085,.115,.055)),Ochre=tint(WM,'Ochre',(.86,.40,.07)),Indigo=tint(WM,'Indigo',(.045,.052,.085)),Copper=tint(MT['Bronze'],'Copper',(.62,.20,.06)))
MT.update(Rust=tint(WM,'Rust',(.30,.075,.022)),Crest=tint(WM,'Crest',(.33,.032,.014)),CrestCut=tint(WM,'CrestCut',(.33,.032,.014)),Boot=tint(WM,'Boot',(.15,.055,.022)),HairB=(lambda q:(setattr(q,'name','HairB'),q)[1])(HM.copy()),HairBCut=(lambda q:(setattr(q,'name','HairBCut'),q)[1])(HM.copy()))
MT.update(Wool=tint(WM,'Wool',(.62,.40,.20)),Cream=tint(WM,'Cream',(.80,.56,.32)),Fleece=tint(WM,'Fleece',(.95,.80,.60)),Crown=tint(WM,'Crown',(.80,.40,.045)),Stripe=tint(WM,'Stripe',(.90,.70,.44)),Clay=tint(WM,'Clay',(.42,.10,.035)))
MT.update(BronzeRuby=tint(MT['Bronze'],'BronzeRuby',(.50,.006,.012)),BronzeEmerald=tint(MT['Bronze'],'BronzeEmerald',(.006,.24,.075)),BronzeSapphire=tint(MT['Bronze'],'BronzeSapphire',(.010,.055,.50)))
MT.update(BrowCut=tint(WM,'BrowCut',(.075,.036,.028)),SkinV=tint(WM,'SkinV',(.46,.19,.075)),SkinVCut=tint(WM,'SkinVCut',(.46,.19,.075)))
MT.update(BronzeIron=tint(MT['Bronze'],'BronzeIron',(.20,.21,.24)))
MT.update(RobeA=tint(WM,'RobeA',(.39,.085,.022)),RobeB=tint(WM,'RobeB',(.30,.150,.040)),RobeC=tint(WM,'RobeC',(.155,.050,.026)))
MT.update(SkinLeg=(lambda q:(setattr(q,'name','SkinLeg'),q)[1])(WM.copy()),BootLeg=tint(WM,'BootLeg',(.15,.055,.022)),ChocLeg=tint(WM,'ChocLeg',(.085,.036,.017)))
MT.update({z:tint(WM,z,c) for z,c in(('ZRobe',(.39,.085,.022)),('ZTrim',(.02,.36,.33)),('ZCloak',(.02,.36,.33)),('ZCap',(.50,.235,.052)))})
MT.update(SaulCape=tint(WM,'SaulCape',(.075,.017,.21)),GreyCut=tint(WM,'GreyCut',(.36,.33,.33)),Wine=tint(WM,'Wine',(.27,.022,.030)),Stone=tint(WM,'Stone',(.62,.46,.32)))
MT.update(WhiteCut=tint(WM,'WhiteCut',(.70,.66,.60)))
MT.update(SamRobe=tint(WM,'SamRobe',(.80,.67,.46)))
MT.update(WhiteSoft=tint(WM,'WhiteSoft',(.70,.66,.60)))
MT.update(Lilac=tint(WM,'Lilac',(.52,.36,.62)),Flame=tint(WM,'Flame',(1.,.26,.005)))
MT.update(MicRobe=tint(WM,'MicRobe',(.60,.060,.165)),Poppy=tint(WM,'Poppy',(.66,.030,.022)),Leaf=tint(WM,'Leaf',(.085,.19,.040)),Veil=tint(WM,'Veil',(.93,.76,.60)),FaceSoft=(lambda q:(setattr(q,'name','FaceSoft'),q)[1])(WM.copy()))
MT.update({n:tint(WM,n,c) for n,c in dict(LeafACut=(.27,.30,.115),LeafBCut=(.205,.235,.050),LeafCCut=(.34,.345,.075),TrunkCut=(.25,.085,.035),TrunkOCut=(.29,.165,.100),RockCut=(.66,.37,.175),ClothCut=(.185,.050,.034),ClothLCut=(.34,.105,.062),StripeCut=(.72,.42,.20),RopeCut=(.78,.50,.24),KnobCut=(.60,.27,.075),DarkCut=(.035,.016,.012),PlasterCut=(.80,.40,.150),PlasterLCut=(.88,.46,.175),RoofCut=(.27,.13,.090),BeamCut=(.31,.105,.036),StoneCut=(.55,.39,.29),BrickCut=(.70,.285,.080),DoorCut=(.19,.055,.022)).items()})
MT.update({n:tint(WM,n,c) for n,c in dict(JarCut=(.60,.185,.062),JugCut=(.73,.40,.150),JugletCut=(.095,.066,.052),SootCut=(.075,.052,.042),KraterCut=(.70,.34,.085),BowlCut=(.58,.20,.085),PlasterRCut=(.80,.62,.42),WallStCut=(.76,.53,.27),HangBCut=(.075,.115,.235),HangRCut=(.36,.034,.040),CreamCut=(.80,.62,.40),LyreCut=(.42,.150,.040),StringCut=(.88,.74,.50)).items()})
def soften(q,c,f=.60):
    T_=q.node_tree;B=[n for n in T_.nodes if n.type=='BSDF_PRINCIPLED'][0];s=B.inputs['Base Color']
    if s.is_linked:
        a=s.links[0].from_socket;n=T_.nodes.new('ShaderNodeMix');n.data_type='RGBA';I=[i for i in n.inputs if i.type=='RGBA'];n.inputs[0].default_value=f;T_.links.new(a,I[0]);I[1].default_value=(*c,1);T_.links.new([o for o in n.outputs if o.type=='RGBA'][0],s)
    if q.name.endswith('Cut') and s.is_linked: # the knife's edges catch the light
        a=s.links[0].from_socket;bv=T_.nodes.new('ShaderNodeBevel');bv.samples=6;bv.inputs['Radius'].default_value=float(__import__('os').environ.get('BEV','.00030'));ge=T_.nodes.new('ShaderNodeNewGeometry');d=T_.nodes.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';T_.links.new(bv.outputs[0],d.inputs[0]);T_.links.new(ge.outputs['True Normal'],d.inputs[1])
        r=T_.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.9995;r.inputs[2].default_value=.975;r.inputs[3].default_value=0;r.inputs[4].default_value=.12 if 'Tan' in q.name or 'Pale' in q.name or 'AssP' in q.name else .2;T_.links.new(d.outputs['Value'],r.inputs[0]);n=T_.nodes.new('ShaderNodeMix');n.data_type='RGBA';I=[i for i in n.inputs if i.type=='RGBA'];T_.links.new(r.outputs[0],n.inputs[0]);T_.links.new(a,I[0]);I[1].default_value=(*[min(1,x*1.75+.02) for x in c],1);T_.links.new([o for o in n.outputs if o.type=='RGBA'][0],s)
    return q
MT.update({n:soften(tint(WM,n,c),c) for n,c in {'BeastTan': (0.76, 0.34, 0.088), 'BeastTanD': (0.66, 0.265, 0.060), 'BeastPale': (0.88, 0.58, 0.29), 'BeastMane': (0.155, 0.046, 0.02), 'BeastManeL': (0.27, 0.088, 0.036), 'BeastNose': (0.06, 0.024, 0.017), 'BeastEye': (0.52, 0.2, 0.03), 'BeastBear': (0.34, 0.135, 0.042), 'BeastBearD': (0.285, 0.108, 0.033), 'BeastAss': (0.265, 0.175, 0.118), 'BeastAssD': (0.225, 0.146, 0.098), 'BeastAssP': (0.62, 0.45, 0.29), 'BeastDark': (0.07, 0.045, 0.034), 'BeastRed': (0.44, 0.055, 0.035), 'BeastCream': (0.8, 0.6, 0.38), 'BeastBlue': (0.055, 0.095, 0.155), 'BeastLeath': (0.22, 0.075, 0.028), 'BeastRope': (0.7, 0.44, 0.17), 'BeastSack': (0.62, 0.44, 0.25), 'LeafWool': (0.82, 0.68, 0.47), 'ClothFace': (0.82, 0.68, 0.47)}.items()})
MT.update({n+'Cut':soften(tint(WM,n+'Cut',c),c) for n,c in {'BeastTan': (0.76, 0.34, 0.088), 'BeastTanD': (0.66, 0.265, 0.060), 'BeastPale': (0.88, 0.58, 0.29), 'BeastMane': (0.155, 0.046, 0.02), 'BeastManeL': (0.27, 0.088, 0.036), 'BeastNose': (0.06, 0.024, 0.017), 'BeastEye': (0.52, 0.2, 0.03), 'BeastBear': (0.34, 0.135, 0.042), 'BeastBearD': (0.285, 0.108, 0.033), 'BeastAss': (0.265, 0.175, 0.118), 'BeastAssD': (0.225, 0.146, 0.098), 'BeastAssP': (0.62, 0.45, 0.29), 'BeastDark': (0.07, 0.045, 0.034), 'BeastRed': (0.44, 0.055, 0.035), 'BeastCream': (0.8, 0.6, 0.38), 'BeastBlue': (0.055, 0.095, 0.155), 'BeastLeath': (0.22, 0.075, 0.028), 'BeastRope': (0.7, 0.44, 0.17), 'BeastSack': (0.62, 0.44, 0.25), 'LeafWool': (0.82, 0.68, 0.47), 'ClothFace': (0.82, 0.68, 0.47)}.items()})
MT.update({n:tint(WM,n,c) for n,c in dict(PalmCut=(.42,.165,.062),PalmLCut=(.62,.285,.105),LeafPACut=(.255,.315,.050),LeafPBCut=(.165,.215,.036),DateCut=(.82,.36,.030),FoldCut=(.74,.46,.225)).items()})
for n_,c_ in dict(BeastTan=(.74,.31,.085),BeastTanD=(.52,.20,.05),BeastPale=(.90,.56,.27),BeastBear=(.33,.125,.040),BeastAss=(.27,.17,.11),BeastAssP=(.66,.45,.27),BeastHair=(.15,.045,.019),BeastHairL=(.215,.068,.028)).items(): MT[n_]=soften(tint(WM,n_,c_),c_,.22)
ARC=dict(ArcSkin=(.76,.270,.062),ArcLeath=(.150,.036,.010),ArcBoot=(.185,.044,.012),ArcTrim=(.120,.030,.010),ArcDark=(.050,.018,.010),ArcGreen=(.008,.135,.082),ArcCream=(.86,.575,.32),ArcGold=(.66,.215,.014),ArcBand=(.46,.14,.016),ArcHair=(.034,.012,.007),ArcBrow=(.028,.014,.011),ArcBow=(.42,.100,.012),ArcString=(.60,.21,.030),ArcIron=(.105,.066,.060),ArcQuiv=(.235,.058,.013),ArcMark=(.60,.205,.040),ArcBase=(.092,.024,.010))
def arcw(n_,c):
    q=soften(tint(WM,n_+'Cut',c),c,.5);q.name=n_;T_=q.node_tree;B=[n for n in T_.nodes if n.type=='BSDF_PRINCIPLED'][0];s=B.inputs['Base Color']
    for n in T_.nodes:
        if n.type=='BEVEL': n.inputs['Radius'].default_value=.00034
        if n.type=='MAP_RANGE': n.inputs[4].default_value=.30 if n_ in('ArcSkin','ArcGold','ArcGreen','ArcCream') else .85;n.inputs[1].default_value=.998;n.inputs[2].default_value=.93
        if n.type=='MIX' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type=='MAP_RANGE':
            for i in n.inputs:
                if i.type=='RGBA' and not i.is_linked: i.default_value=(min(1,c[0]*2.0+.05),min(1,c[1]*2.1+.02),min(1,c[2]*1.8+.006),1)
    a=s.links[0].from_socket;ao=T_.nodes.new('ShaderNodeAmbientOcclusion');ao.samples=8;ao.inputs['Distance'].default_value=.0016;m=T_.nodes.new('ShaderNodeMix');m.data_type='RGBA';I=[i for i in m.inputs if i.type=='RGBA'];r=T_.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.25;r.inputs[2].default_value=.85;T_.links.new(ao.outputs['AO'],r.inputs[0]);T_.links.new(r.outputs[0],m.inputs[0]);I[0].default_value=(c[0]*.22,c[1]*.18,c[2]*.18,1);T_.links.new(a,I[1]);T_.links.new([o for o in m.outputs if o.type=='RGBA'][0],s);B.inputs['Roughness'].default_value=.50;B.inputs['Specular IOR Level'].default_value=.28;return q
for n_,c_ in ARC.items(): MT[n_]=arcw(n_,c_)
sys.path.insert(0,'/home/claude/game/hair');from clay import clays;MT.update(clays());MT.update({n:tint(WM,n,c) for n,c in dict(PalWoodCut=(.36,.112,.036),PalPlankCut=(.44,.150,.048),PalRopeCut=(.78,.50,.24),PalOldCut=(.46,.235,.105),PalThornCut=(.155,.070,.040),PalGoatCut=(.100,.055,.038),PalFleeceCut=(.70,.50,.30),PalTrunkCut=(.20,.095,.050)).items()})
import os
TEAM=json.loads(os.environ.get('TEAM','[]'));pm=[i for nd in MT['Paint'].node_tree.nodes if nd.type=='MIX' for i in nd.inputs if i.type=='RGBA' and not i.is_linked and i.default_value[0]<.9]
for o in base:
    for sl in o.material_slots:
        if sl.material.get('role')=='shirt': sl.material=MT['Paint']
HP=pickle.load(open('/home/claude/game/hair/helm4.pkl','rb'))
def helm(n):
    R=[]
    for V,F,t in HP[n]:
        me=bpy.data.meshes.new(n+t);me.from_pydata([(x/1000,-z/1000,y/1000) for x,y,z in V.tolist()],[],F.tolist());me.materials.append(MT[t]);uv=me.uv_layers.new()
        for p in me.polygons:
            a=max(range(3),key=lambda k:abs(p.normal[k]))
            for l in p.loop_indices: c=me.vertices[me.loops[l].vertex_index].co*55;uv.data[l].uv=(c.x,c.z) if a==1 else (c.y,c.z) if a==0 else (c.x,c.y)
        ca=me.color_attributes.new(name=base[0].data.color_attributes[0].name,type='FLOAT_COLOR',domain='CORNER');ca.data.foreach_set('color',[1.0]*(4*len(me.loops)));me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(17 if t in('BeastTan','BeastBear','BeastAss') else 20 if n in('hood',) else 28));(me.shade_flat() if t.startswith('Beast') and t.endswith('Cut') else 0);o=bpy.data.objects.new(n+t,me);S.collection.objects.link(o);R.append(o)
    return R
import bmesh
def headonly(obs):
    for o in obs:
        w=[i for i,s in enumerate(o.material_slots) if s.material.name.startswith('Wood')];b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index not in w],context='FACES');b.to_mesh(o.data);b.free()
if 'full' in jobs[0]: headonly(base)
if jobs[0][0].startswith('whole'):
    for o in base: o.hide_render=True

W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(1,.93,.86,1);W.node_tree.nodes['Background'].inputs[1].default_value=.42
def light(p,e,s,c=(1,.95,.88)):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.size=s;d.color=c;o=bpy.data.objects.new('l',d);S.collection.objects.link(o);o.location=p;o.rotation_euler=(mathutils.Vector((0,0,.025))-o.location).to_track_quat('-Z','Y').to_euler()
light((-.07,-.10,.10),.165,.045,(1,.92,.80));light((.10,-.08,.05),.05,.08,(1,.93,.82));light((.04,.09,.10),.12,.05,(1,.90,.75))
bpy.ops.mesh.primitive_plane_add(size=2);g=bpy.context.object;m=bpy.data.materials.new('g');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.95,.86,.77,1);g.data.materials.append(m);g.is_shadow_catcher=True;S.render.film_transparent=True;print('ATTR',[a.name for a in base[0].data.color_attributes],[(n.type,getattr(n,'layer_name',None)) for n in HM.node_tree.nodes])
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=.056/zoom*max(1,res[0]/res[1]);C=bpy.data.objects.new('c',cam);S.collection.objects.link(C);S.camera=C;cam.clip_start=.001
for ji,job in enumerate(jobs):
    vis=[]
    if ji<len(TEAM):
        for i in pm: i.default_value=(*TEAM[ji],1)
    for n in job:
        beards.setdefault(n,None)
        beards[n]=beards[n] or (helm(n) if n in HP else load(K+n+'.glb'));vis+=beards[n]
    for o in [o for L in list(parts.values())+[b for b in beards.values() if b] for o in L]: o.hide_render=o not in vis
    for i,(y,e) in enumerate(yaws):
        a,b=math.radians(y),math.radians(e);d=mathutils.Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)));t=mathutils.Vector((0,0,cy));C.location=t+d*.3;C.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();g.hide_render=e<0 or e>80
        S.render.filepath=f'{out}_{ji}_{i}.png';bpy.ops.render.render(write_still=True)
