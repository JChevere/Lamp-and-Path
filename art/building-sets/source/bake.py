# One finished soldier: joins the kit parts, paints soft shadow, worn edges and dry grain into a single texture, and writes the model for the game.
import bpy,sys,math,json,numpy as np,base64,time
OUT=sys.argv[1];RES=int(sys.argv[2]);PARTS=json.loads(sys.argv[3]);TEAMC=json.loads(sys.argv[4]);SMP=int(sys.argv[5])
src=open('show4.py').read();src=src[:src.index('W=bpy.data.worlds.new')].replace("jobs,yaws,samples,res,out=json.loads(sys.argv[1]),json.loads(sys.argv[2]),int(sys.argv[3]),json.loads(sys.argv[4]),sys.argv[5];zoom=float(sys.argv[6]) if len(sys.argv)>6 else 1;cy=float(sys.argv[7]) if len(sys.argv)>7 else .024","samples,res=16,[64,64]")
exec(src)
TONE=dict(**{'Arc'+k:(1.,1.,1.) for k in 'Skin Leath Boot Trim Dark Green Cream Gold Band Hair Brow Bow String Iron Quiv Mark Base'.split()},BeastHair=(1.06,1.02,.96),BeastHairL=(1.06,1.02,.96),**{n+'Cut':(1.06,1.02,.96) for n in('BeastTan','BeastTanD','BeastBear','BeastBearD','BeastAss','BeastAssD','BeastAssP','BeastPale','BeastMane','BeastDark','BeastManeL')},PalTrunkCut=(1.6,1.45,1.3),BeastTan=(1.06, 1.02, 0.96), BeastTanD=(1.06, 1.02, 0.96), BeastPale=(1.06, 1.02, 0.96), BeastMane=(1.3, 1.2, 1.12), BeastManeL=(1.3, 1.2, 1.12), BeastNose=(1.3, 1.2, 1.12), BeastEye=(1.06, 1.02, 0.96), BeastBear=(1.06, 1.02, 0.96), BeastBearD=(1.06, 1.02, 0.96), BeastAss=(1.06, 1.02, 0.96), BeastAssD=(1.06, 1.02, 0.96), BeastAssP=(1.06, 1.02, 0.96), BeastDark=(1.3, 1.2, 1.12), BeastRed=(1.06, 1.02, 0.96), BeastCream=(1.06, 1.02, 0.96), BeastBlue=(1.06, 1.02, 0.96), BeastLeath=(1.06, 1.02, 0.96), BeastRope=(1.06, 1.02, 0.96), BeastSack=(1.06, 1.02, 0.96),LeafWool=(1.06,1.02,.96),ClothFace=(1.06,1.02,.96),**{'Rok'+k+'Cut':(1.0,.98,.88) for k in('Fox','Umber','Deer','Flag','Plast','Reed','Ring','Fruit','Lapis','Wool','Bread','Paper','Leaf','Ear','Bark','Sand','Poppy','Flint','Fern','Rug','Linen','Leather','Iron','Bronze','Ash','Terra')},PalOldCut=(1.25,1.15,1.02),PalThornCut=(1.7,1.6,1.5),PalGoatCut=(1.6,1.5,1.4),PalFleeceCut=(1.08,1.02,.94),**{'Rok'+k+'Cut':(1.0,.98,.88) for k in('Crag','Field','Dirt','Grass','Bush','White','Yellow','Violet')},PalWoodCut=(1.35,1.2,1.05),PalPlankCut=(1.3,1.15,1.0),PalRopeCut=(1.1,1.02,.92),**{'Rok'+k+'Cut':(1.0,.98,.86) for k in('Stone','Pave','Joint','Hill','Red','Cream','Gold','Black')},PotJar=(1.18,.98,.74),PotJug=(1.16,.98,.62),PotBlack=(1.15,1.12,1.1),PotSoot=(1.1,1.08,1.05),PotKrater=(1.18,.98,.58),PotBowl=(1.18,.98,.76),JarCut=(1.2,1.1,1.0),JugCut=(1.12,1.04,.95),JugletCut=(1.6,1.45,1.3),SootCut=(1.5,1.35,1.2),KraterCut=(1.12,1.04,.92),BowlCut=(1.2,1.1,1.0),PlasterRCut=(1.05,1.0,.94),WallStCut=(1.12,1.04,.95),HangBCut=(1.3,1.25,1.15),HangRCut=(1.25,1.15,1.1),CreamCut=(1.08,1.02,.94),LyreCut=(1.3,1.15,1.0),StringCut=(1,1,1),PalmCut=(1.25,1.1,1.0),PalmLCut=(1.15,1.05,.95),LeafPACut=(1.2,1.15,1.05),LeafPBCut=(1.2,1.15,1.05),DateCut=(1.2,1.1,.95),FoldCut=(1.12,1.04,.95),LeafACut=(1.2,1.15,1.05),LeafBCut=(1.2,1.15,1.05),LeafCCut=(1.2,1.15,1.05),TrunkCut=(1.4,1.25,1.1),TrunkOCut=(1.3,1.2,1.1),RockCut=(1.15,1.05,.95),ClothCut=(1.35,1.2,1.15),ClothLCut=(1.3,1.15,1.1),StripeCut=(1.15,1.05,.95),RopeCut=(1.1,1.02,.92),KnobCut=(1.25,1.1,.95),DarkCut=(1,1,1),PlasterCut=(1.1,1.02,.92),PlasterLCut=(1.1,1.02,.92),RoofCut=(1.3,1.2,1.1),BeamCut=(1.4,1.25,1.1),StoneCut=(1.15,1.08,1.0),BrickCut=(1.2,1.08,.95),DoorCut=(1.4,1.25,1.1),FaceSoft=(1.18,.98,.80),MicRobe=(1,1,1),Poppy=(1.2,1.1,1.05),Leaf=(1.2,1.2,1.05),Veil=(1.08,1.04,1.02),WhiteSoft=(1.15,1.12,1.08),SamRobe=(1,1,1),WhiteCut=(1.15,1.12,1.08),SaulCape=(1.4,1.3,1.4),GreyCut=(1.25,1.2,1.2),Wine=(1.45,1.3,1.2),Stone=(1.2,1.12,1.05),ZRobe=(1,1,1),ZTrim=(1,1,1),ZCloak=(1,1,1),ZCap=(1,1,1),SkinLeg=(1.18,.98,.80),BootLeg=(1.4,1.3,1.2),ChocLeg=(1.5,1.35,1.2),RobeA=(1.45,1.3,1.15),RobeB=(1.5,1.35,1.2),RobeC=(1.5,1.35,1.2),BronzeIron=(1.1,1.1,1.12),BrowCut=(1.1,1.,1.),SkinV=(1.18,.98,.80),SkinVCut=(1.18,.98,.80),Lilac=(1.2,1.05,1.1),Flame=(1.6,1.3,1.),BronzeRuby=(1.5,1.2,1.2),BronzeEmerald=(1.2,1.5,1.3),BronzeSapphire=(1.2,1.4,1.5),Leather=(1.1,.9,.6),Wool=(1.4,1.25,1.05),Cream=(1.25,1.12,.98),Fleece=(1.1,1.02,.95),Crown=(1.3,1.12,.9),Stripe=(1.15,1.05,.95),Clay=(1.7,1.5,1.25),Rust=(1.75,1.6,1.3),Crest=(1.45,1.25,1.2),CrestCut=(1.45,1.25,1.2),Boot=(1.4,1.3,1.2),HairB=(1.35,1.2,1.05),HairBCut=(1.35,1.2,1.05),BronzeArmCut=(1.18,.80,.44),PlankCut=(2.3,1.55,.75),PoleCut=(2.0,1.5,.8),Hide=(.80,.62,.38),Aged=(1.3,1.2,1.05),HairCut=(1.25,1.12,1.02),SkinCut=(1.18,.98,.80),BronzeArm=(1.18,.80,.44),BronzeBlade=(1.05,1.05,1.05),Choc=(1.5,1.35,1.2),Ink=(1,1,1),Gold=(1.5,1.35,1.15),Ash=(1.5,1.35,1.2),Bronzed=(1.5,1.4,1.25),Oxblood=(1.5,1.3,1.2),Linen=(1,.95,.85),Dark=(1.5,1.4,1.4),Wood=(1.18,.98,.80),Umber=(1.75,1.62,1.35),Hair=(1.25,1.12,1.02),Paint=(1.45,1.25,1.2),Bronze=(1.25,1.2,1.05));PANTS=(1.25,1.15,1.05)
for i in pm: i.default_value=(*TEAMC,1)
for o in br: bpy.data.objects.remove(o)
import bmesh
def headonly(obs):
    for o in obs:
        w=[i for i,s in enumerate(o.material_slots) if s.material.name.startswith('Wood')];b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index not in w],context='FACES');b.to_mesh(o.data);b.free()
if any(n.startswith('full') for n in PARTS): headonly(base)
an=base[0].data.color_attributes[0].name
WHOLE=any(n.startswith('whole') for n in PARTS)
obs=[] if WHOLE else list(base)
for n in PARTS: obs+=helm(n) if n in HP else load(K+n+'.glb')
import os
if os.environ.get('SHARE')=='kit': # zones that the game will colour are painted blank
    for z,c in(('ZRobe',(.39,.085,.022)),('ZTrim',(.02,.36,.33)),('ZCloak',(.02,.36,.33)),('ZCap',(.50,.235,.052))):
        for nd in MT[z].node_tree.nodes:
            for i in nd.inputs:
                if i.type=='RGBA' and not i.is_linked and abs(i.default_value[0]-c[0])<1e-3 and abs(i.default_value[1]-c[1])<1e-3: i.default_value=(.45,0,0,1);print('blank rror' if 0 else 'blank kept',z)
occ=[o for n in json.loads(os.environ.get('OCC','[]')) for o in helm(n)] # parts of the same figure that are painted elsewhere: they only cast their soft shadow
if WHOLE:
    for o in list(base): bpy.data.objects.remove(o)
for o in bpy.context.selected_objects: o.select_set(False)
print('in the scene',[o.name for o in bpy.data.objects if o.type=='MESH' and o not in obs])
for o in obs:
    m=o.data
    for a in list(m.color_attributes): 
        if a.name!=an: m.color_attributes.remove(a)
    for k,u in enumerate(list(m.uv_layers)): u.name='G' if k==0 else u.name
    o.select_set(True)
bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();ob=bpy.context.object;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);me=ob.data
print('joined',len(me.polygons),[m.name for m in me.materials],[u.name for u in me.uv_layers],flush=True)
S.world=bpy.data.worlds.new('w')
# leave out faces that nobody can ever see
S.cycles.samples=48;S.render.bake.target='VERTEX_COLORS';S.world.light_settings.distance=.05
ca=me.color_attributes.new(name='hid',type='FLOAT_COLOR',domain='CORNER');me.color_attributes.active_color=ca;bpy.ops.object.bake(type='AO')
v=np.empty(len(me.loops)*4);me.color_attributes['hid'].data.foreach_get('color',v);v=v[::4];ls=np.empty(len(me.polygons),int);me.polygons.foreach_get('loop_start',ls);hid=np.array([v[a:a+3].max()<.004 for a in ls]);co=[me.vertices[i].co for i in range(len(me.vertices))];hid&=np.array([max((co[f.vertices[i]]-co[f.vertices[i-1]]).length for i in range(3))<.0034 or co[f.vertices[0]].z<.0005 for f in me.polygons])
for _ in range(2): # keep a margin of two rings, so that no crack opens where two parts meet
    seen=np.zeros(len(me.vertices),bool);[seen.__setitem__(list(f.vertices),True) for f in me.polygons if not hid[f.index]];hid&=np.array([not seen[list(f.vertices)].any() for f in me.polygons])
print('hidden faces',hid.sum(),flush=True)
import bmesh
bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.where(hid)[0]],context='FACES')
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=3e-6);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=2e-6)
os.environ.get('NODISS') or bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(3.),use_dissolve_boundaries=False,verts=bm.verts,edges=bm.edges,delimit={'MATERIAL'})
bmesh.ops.triangulate(bm,faces=bm.faces,quad_method='BEAUTY',ngon_method='BEAUTY')
bm.to_mesh(me);bm.free();
if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
me.color_attributes.remove(me.color_attributes['hid']);me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(30))
for p_ in me.polygons:
    if me.materials[p_.material_index].name.endswith('Cut'): p_.use_smooth=False
print('faces kept',len(me.polygons))
def UVFIX(): # the sole and other undersides need hardly any detail
    bm=bmesh.from_edit_mesh(me);L=bm.loops.layers.uv['A'];k=0
    for f in bm.faces:
        if f.normal.z<-.93: 
            k+=1
            for l in f.loops: l[L].uv=l[L].uv*.22
        f.select=True
    bmesh.update_edit_mesh(me);print('underside faces',k);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(margin=.0016,rotate=True,shape_method='CONCAVE')
uv=me.uv_layers.new(name='A');me.uv_layers.active=uv
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0012,area_weight=.6);UVFIX();bpy.ops.object.mode_set(mode='OBJECT')
me.uv_layers['G'].active_render=True
img=bpy.data.images.new('col',RES,RES);nim=bpy.data.images.new('nor',RES,RES);nim.colorspace_settings.name='Non-Color'
for mt in {m.name:m for m in me.materials}.values():
    nt=mt.node_tree;N=nt.nodes;L=nt.links;B=[n for n in N if n.type=='BSDF_PRINCIPLED'][0];out=[n for n in N if n.type=='OUTPUT_MATERIAL'][0]
    for n in N:
        if n.type=='UVMAP': n.uv_map='G'
        if n.type=='TEX_IMAGE' and not n.inputs[0].is_linked: u=N.new('ShaderNodeUVMap');u.uv_map='G';L.new(u.outputs[0],n.inputs[0])
        if n.type=='NORMAL_MAP': n.uv_map='G'
    new=lambda t,**k:(lambda n:[setattr(n,a,b) for a,b in k.items()] and n or n)(N.new(t))
    def math_(op,a,b=None,c=False):
        n=N.new('ShaderNodeMath');n.operation=op;n.use_clamp=c
        for i,x in enumerate((a,b)):
            if x is None: continue
            if hasattr(x,'links'): L.new(x,n.inputs[i])
            else: n.inputs[i].default_value=x
        return n.outputs[0]
    def mix(f,a,b,mode='MIX'):
        n=N.new('ShaderNodeMix');n.data_type='RGBA';n.blend_type=mode;I=[i for i in n.inputs if i.type=='RGBA'];F=n.inputs[0]
        L.new(f,F) if hasattr(f,'links') else setattr(F,'default_value',f)
        for i,x in zip(I,(a,b)): L.new(x,i) if hasattr(x,'links') else setattr(i,'default_value',x)
        return [o for o in n.outputs if o.type=='RGBA'][0]
    def ramp(x,lo,hi,a=0.,b=1.): n=N.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';L.new(x,n.inputs[0]);n.inputs[1].default_value,n.inputs[2].default_value,n.inputs[3].default_value,n.inputs[4].default_value=lo,hi,a,b;return n.outputs[0]
    co=N.new('ShaderNodeTexCoord').outputs['Object']
    def noise(scale,sx=1,sy=1,sz=1,det=3,rough=.55,dist=0.): 
        m=N.new('ShaderNodeMapping');L.new(co,m.inputs[0]);m.inputs['Scale'].default_value=(scale*sx,scale*sy,scale*sz);n=N.new('ShaderNodeTexNoise');L.new(m.outputs[0],n.inputs['Vector']);n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=rough;n.inputs['Distortion'].default_value=dist;return n.outputs[0]
    fine=mt.name.startswith(('FaceSoft','Arc'));aged=mt.name.startswith(('Aged','BronzeArm'));clay=mt.name.startswith(('Pot','Rok'));metal=mt.name.startswith('Bronze') and not aged
    src_=B.inputs['Base Color'];col=src_.links[0].from_socket if src_.is_linked else None
    # fine dry fibres: thin contour lines of a warped noise, like short carved scratches
    f1=noise(1900,1,1,.62,2,.5,1.6);line=ramp(math_('ABSOLUTE',math_('SUBTRACT',f1,.5)),.0,.045,1.,0.);f2=noise(3400,1,1,.8,2,.5,1.2);line2=ramp(math_('ABSOLUTE',math_('SUBTRACT',f2,.5)),.0,.05,1.,0.);grain=noise(900,1,1,.10,4,.6,.4);big=noise(170,1,1,.5,2)
    fib=math_('ADD',math_('MULTIPLY',line,.65),math_('MULTIPLY',line2,.35))
    # worn edges: where a rounded edge normal leaves the flat one, and the surface is convex
    bev=N.new('ShaderNodeBevel');bev.samples=10;bev.inputs[0].default_value=.00046;geo=N.new('ShaderNodeNewGeometry');dt=N.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L.new(bev.outputs[0],dt.inputs[0]);L.new(geo.outputs['True Normal'],dt.inputs[1]);edge=ramp(dt.outputs['Value'],.988,.935)
    ao1=N.new('ShaderNodeAmbientOcclusion');ao1.samples=10;ao1.inputs['Distance'].default_value=.0011;ao2=N.new('ShaderNodeAmbientOcclusion');ao2.samples=12;ao2.inputs['Distance'].default_value=.0065
    convex=ramp(ao1.outputs['AO'],.72,.93);wear=math_('MULTIPLY',math_('MULTIPLY',edge,convex),ramp(noise(700,1,1,1,3),.30,.62,.25,1.));wear=math_('MULTIPLY',wear,.12 if mt.name.startswith('Arc') else .0 if metal else 1. if aged else .30 if clay else .85)
    c=col if col is not None else B.inputs['Base Color'].default_value
    tn=PANTS if mt.get('role')=='pants' else TONE[mt.name.split('.')[0]]
    c=mix(1.,c if hasattr(c,'links') else tuple(c),(*tn,1),'MULTIPLY')
    hsv=N.new('ShaderNodeHueSaturation');L.new(c,hsv.inputs['Color']) if hasattr(c,'links') else None;hsv.inputs['Saturation'].default_value=1.0;hsv.inputs['Value'].default_value=1.9
    lite=mix(.45,hsv.outputs[0],(1.,.60,.17,1) if aged else (.95,.46,.16,1))
    c=mix(math_('MULTIPLY',ramp(big,.35,.68),.0 if metal or clay else .45 if aged else .08 if fine else .20),c,mix(1.,c,(.55,.50,.48,1),'MULTIPLY'))
    c=mix(math_('MULTIPLY',ramp(grain,.52,.74),.0 if metal or clay else .16 if aged else .12 if fine else .30),c,mix(1.,c,(.50,.46,.44,1),'MULTIPLY'))
    c=mix(math_('MULTIPLY',fib,.0 if clay else .05 if metal else .13 if aged else .08 if fine else .26),c,lite)
    c=mix(wear,c,lite)
    sh=math_('MULTIPLY',ramp(ao1.outputs['AO'],.15,.92,.46,1.),ramp(ao2.outputs['AO'],.05,.85,.50,1.))
    cs=N.new('ShaderNodeCombineColor');L.new(math_('POWER',sh,.88),cs.inputs[0]);L.new(sh,cs.inputs[1]);L.new(math_('POWER',sh,1.08),cs.inputs[2]);c=mix(1.,c,cs.outputs[0],'MULTIPLY')
    em=N.new('ShaderNodeEmission');L.new(c,em.inputs[0]);mt['em']=1
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.25 if metal else .5 if aged else .25 if fine else .85;bp.inputs['Distance'].default_value=.00006;h=math_('ADD',math_('MULTIPLY',fib,-.75),math_('MULTIPLY',grain,.8));L.new(h,bp.inputs['Height']);L.new(bev.outputs[0],bp.inputs['Normal'])
    if clay: bp=N['CLAYBUMP'];L.new(bev.outputs[0],bp.inputs['Normal'])
    for l in list(B.inputs['Normal'].links): L.remove(l)
    L.new(bp.outputs[0],B.inputs['Normal']);mt['x']=1;globals().setdefault('EM',{})[mt.name]=(nt,em,B,out)
    t=N.new('ShaderNodeTexImage');t.name='BAKE';N.active=t
me.uv_layers.active=me.uv_layers['A'];S.render.bake.target='IMAGE_TEXTURES';S.render.bake.margin=6;S.render.bake.use_clear=True;S.cycles.samples=SMP;S.cycles.use_denoising=False
def run(im,typ):
    for nt,em,B,out in EM.values():
        nt.nodes['BAKE'].image=im;nt.nodes.active=nt.nodes['BAKE']
        for l in list(out.inputs[0].links): nt.links.remove(l)
        nt.links.new((em if typ=='EMIT' else B).outputs[0],out.inputs[0])
    t=time.time();bpy.ops.object.bake(type=typ);print(typ,'baked',round(time.time()-t),'s',flush=True)
run(img,'EMIT');img.filepath_raw=OUT+'_col.png';img.file_format='PNG';img.save()
run(nim,'NORMAL');nim.filepath_raw=OUT+'_nor.png';nim.file_format='PNG';nim.save()
# geometry for the game, y up, in millimetres
me.calc_loop_triangles();n=len(me.loops);P=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3)*1000;vi=np.empty(n,int);me.loops.foreach_get('vertex_index',vi)
nn=np.empty(n*3);me.corner_normals.foreach_get('vector',nn);nn=nn.reshape(-1,3);u=np.empty(n*2);me.uv_layers['A'].data.foreach_get('uv',u);u=u.reshape(-1,2);mi=np.empty(len(me.polygons),int);me.polygons.foreach_get('material_index',mi);tri=np.array([t.loops for t in me.loop_triangles]);tm=mi[[t.polygon_index for t in me.loop_triangles]]
met=np.array([m.name.startswith('Bronze') for m in me.materials])
sw=lambda a:np.c_[a[:,0],a[:,2],-a[:,1]]
kit=dict(ZRobe=1,ZTrim=2,ZCloak=3,ZCap=4);kind=(lambda n:1 if n.startswith('Leaf') else 2 if n.startswith('Cloth') else 0) if os.environ.get('SHARE')=='land' else lambda n:kit.get(n.split('.')[0],5 if n.startswith('Hair') else 0) if os.environ.get('SHARE')=='kit' else 1 if n.startswith('Paint') else 2 if n.startswith('Skin') or n.startswith('Wood') else 3 if n.startswith('Hair') else 4 if n.startswith('Cream') else 0
cls=np.empty(n,int);km=np.array([kind(m.name) for m in me.materials])
for f in me.polygons: cls[f.loop_start:f.loop_start+f.loop_total]=km[f.material_index]
print('materials',[(m.name,int(k)) for m,k in zip(me.materials,km)])
key=np.c_[np.round(sw(P)[vi]*1000),np.round(sw(nn)*127),np.round(u*65535),cls if os.environ.get('SHARE') else cls*0].astype(int)
U,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();T=inv[tri];lg=np.array([m.name.split('.')[0].endswith('Leg') for m in me.materials])[tm];T=np.r_[T[~met[tm]&~lg],T[lg],T[met[tm]]];print('vertices',len(U),'triangles',len(T))
np.savez(OUT+'.npz',p=U[:,:3]/1000.,n=U[:,3:6]/127.,u=U[:,6:8]/65535.,t=T,m=U[:,8].astype('u1'),leg=int(lg.sum()),wood=int((~met[tm]).sum()))
