# Fired clay for the pots: matte, clouded by the kiln, thin rings left by the potter's fingers, grit in the clay. No fibres.
import bpy
def claymat(name,col,cloud=(.52,.50,.52),pale=(1.32,1.42,1.62),k=1.):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;B=N['Principled BSDF'];B.inputs['Roughness'].default_value=.86
    if 'Specular IOR Level' in B.inputs: B.inputs['Specular IOR Level'].default_value=.22
    co=N.new('ShaderNodeTexCoord').outputs['Object']
    def noise(sx,sy,sz,det=2,rough=.5,dist=0.):
        p=N.new('ShaderNodeMapping');L.new(co,p.inputs[0]);p.inputs['Scale'].default_value=(sx,sy,sz);n=N.new('ShaderNodeTexNoise');L.new(p.outputs[0],n.inputs['Vector']);n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=rough;n.inputs['Distortion'].default_value=dist;return n.outputs[0]
    def ramp(x,lo,hi,a=0.,b=1.): n=N.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';L.new(x,n.inputs[0]);[setattr(n.inputs[i+1],'default_value',v) for i,v in enumerate((lo,hi,a,b))];return n.outputs[0]
    def mth(op,a,b):
        n=N.new('ShaderNodeMath');n.operation=op
        for i,x in enumerate((a,b)): L.new(x,n.inputs[i]) if hasattr(x,'links') else setattr(n.inputs[i],'default_value',x)
        return n.outputs[0]
    def mix(f,a,b):
        n=N.new('ShaderNodeMix');n.data_type='RGBA';I=[i for i in n.inputs if i.type=='RGBA'];L.new(f,n.inputs[0])
        for i,x in zip(I,(a,b)): L.new(x,i) if hasattr(x,'links') else setattr(i,'default_value',(*x,1))
        return [o for o in n.outputs if o.type=='RGBA'][0]
    C=lambda t:tuple(min(1,a*b) for a,b in zip(col,t))
    fire=noise(95,95,70,3,.55,.6);dust=noise(210,210,150,3,.6);wide=noise(14,14,620,1,.4);fine=noise(25,25,1700,2,.5);grit=noise(4300,4300,4300,1,.4);grit2=noise(3300,3300,3300,1,.4)
    c=mix(ramp(fire,.44,.66,0,.80),col,C(cloud));c=mix(ramp(dust,.46,.70,0,.60),c,C(pale))
    c=mix(ramp(wide,.50,.66,0,.34*k),c,C(cloud));c=mix(ramp(wide,.48,.34,0,.30*k),c,C(pale));c=mix(ramp(fine,.54,.66,0,.26*k),c,C(cloud))
    c=mix(ramp(grit,.69,.76,0,.45),c,C((.42,.40,.42)));c=mix(ramp(grit2,.71,.78,0,.40),c,C((1.7,1.95,2.3)))
    L.new(c,B.inputs['Base Color'])
    h=mth('ADD',mth('MULTIPLY',wide,1.5*k),mth('MULTIPLY',fine,.55*k));h=mth('ADD',h,mth('MULTIPLY',grit,.35));p=N.new('ShaderNodeBump');p.name='CLAYBUMP';p.inputs['Strength'].default_value=.8;p.inputs['Distance'].default_value=.00032;L.new(h,p.inputs['Height']);L.new(p.outputs[0],B.inputs['Normal']);return m
def clays(): return dict(PotJar=claymat('PotJar',(.50,.180,.085)),PotJug=claymat('PotJug',(.62,.385,.205)),PotBlack=claymat('PotBlack',(.085,.070,.064),(.6,.6,.62),(1.7,1.7,1.7),.8),PotSoot=claymat('PotSoot',(.075,.058,.050),(.55,.55,.55),(1.8,1.6,1.5),.6),PotKrater=claymat('PotKrater',(.57,.325,.150)),PotBowl=claymat('PotBowl',(.46,.180,.092)))
# Cut stone and painted plaster: no grain in any direction. Mottled, pitted, with pale chisel flakes.
def stonemat(name,col,vein=.55,cloud=(.66,.60,.52),pale=(1.22,1.30,1.45),bump=.00034):
    m=claymat(name,col,cloud,pale,0.);nt=m.node_tree;N=nt.nodes;L=nt.links;B=N['Principled BSDF'];co=N.new('ShaderNodeTexCoord').outputs['Object']
    def noise(s,det=2,rough=.5,dist=0.):
        p=N.new('ShaderNodeMapping');L.new(co,p.inputs[0]);p.inputs['Scale'].default_value=(s,)*3;n=N.new('ShaderNodeTexNoise');L.new(p.outputs[0],n.inputs['Vector']);n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=rough;n.inputs['Distortion'].default_value=dist;return n.outputs[0]
    def mth(op,a,b=None):
        n=N.new('ShaderNodeMath');n.operation=op
        for i,x in enumerate((a,b)):
            if x is not None: L.new(x,n.inputs[i]) if hasattr(x,'links') else setattr(n.inputs[i],'default_value',x)
        return n.outputs[0]
    def ramp(x,lo,hi,a=0.,b=1.): n=N.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';L.new(x,n.inputs[0]);[setattr(n.inputs[i+1],'default_value',v) for i,v in enumerate((lo,hi,a,b))];return n.outputs[0]
    flake=noise(330,1,.45,.9);line=ramp(mth('ABSOLUTE',mth('SUBTRACT',flake,.5)),.0,.030,1.,0.);patch=ramp(noise(260,2,.5,.5),.46,.60);src=B.inputs['Base Color'].links[0].from_socket
    def mix(f,a,b):
        n=N.new('ShaderNodeMix');n.data_type='RGBA';I=[i for i in n.inputs if i.type=='RGBA'];L.new(f,n.inputs[0])
        for i,x in zip(I,(a,b)): L.new(x,i) if hasattr(x,'links') else setattr(i,'default_value',(*x,1))
        return [o for o in n.outputs if o.type=='RGBA'][0]
    C=lambda t:tuple(min(1,a*b) for a,b in zip(col,t));c=mix(mth('MULTIPLY',patch,.45*vein/.55),src,C((.80,.70,.56)));c=mix(mth('MULTIPLY',line,vein),c,C((1.28,1.42,1.75)));L.new(c,B.inputs['Base Color'])
    p=N['CLAYBUMP'];h=mth('ADD',mth('MULTIPLY',ramp(flake,.40,.60),.9),mth('MULTIPLY',noise(1500,2),.5));L.new(h,p.inputs['Height']);p.inputs['Distance'].default_value=bump;return m
_c=clays
def clays(): return {**_c(),**dict(RokStoneCut=stonemat('RokStoneCut',(.74,.475,.205),.40),RokPaveCut=stonemat('RokPaveCut',(.76,.52,.265),.30),RokJointCut=stonemat('RokJointCut',(.36,.20,.085),.1),RokHillCut=stonemat('RokHillCut',(.68,.42,.18),.34),RokRedCut=stonemat('RokRedCut',(.330,.030,.022),.10,(.70,.62,.6),(1.25,1.5,1.6),.00015),RokCreamCut=stonemat('RokCreamCut',(.84,.64,.38),.12,bump=.00012),RokGoldCut=stonemat('RokGoldCut',(.82,.42,.055),.10,bump=.00012),RokBlackCut=stonemat('RokBlackCut',(.060,.050,.050),.15,bump=.00015))}

_d=clays
def clays(): return {**_d(),**dict(RokCragCut=stonemat('RokCragCut',(.70,.475,.245),.42,(.62,.54,.46)),RokFieldCut=stonemat('RokFieldCut',(.64,.43,.22),.34),RokDirtCut=stonemat('RokDirtCut',(.64,.42,.215),.12,(.74,.68,.6),(1.2,1.25,1.3),.0002),RokGrassCut=stonemat('RokGrassCut',(.50,.47,.20),.10,(.55,.58,.5),(1.35,1.3,1.2),.00012),RokBushCut=stonemat('RokBushCut',(.40,.42,.15),.12,(.5,.55,.5),(1.4,1.35,1.2),.00012),RokWhiteCut=stonemat('RokWhiteCut',(.86,.78,.66),.0,bump=.0001),RokYellowCut=stonemat('RokYellowCut',(.86,.52,.035),.0,bump=.0001),RokVioletCut=stonemat('RokVioletCut',(.42,.17,.50),.0,bump=.0001))}

_e=clays
def clays(): return {**_e(),**dict(RokSandCut=stonemat('RokSandCut',(0.8, 0.47, 0.17),0.06,bump=0.00022),RokPoppyCut=stonemat('RokPoppyCut',(0.74, 0.075, 0.018),0,bump=0.0001),RokFlintCut=stonemat('RokFlintCut',(0.3, 0.29, 0.28),0.12,bump=0.0001),RokFernCut=stonemat('RokFernCut',(0.36, 0.44, 0.13),0.1,bump=0.0001),RokRugCut=stonemat('RokRugCut',(0.36, 0.085, 0.04),0.05,bump=0.0002),RokLinenCut=stonemat('RokLinenCut',(0.74, 0.6, 0.42),0.04,bump=0.00012),RokLeatherCut=stonemat('RokLeatherCut',(0.4, 0.14, 0.05),0.14,bump=0.0002),RokIronCut=stonemat('RokIronCut',(0.34, 0.32, 0.29),0.12,bump=0.0001),RokBronzeCut=stonemat('RokBronzeCut',(0.56, 0.3, 0.085),0.14,bump=0.00015),RokAshCut=stonemat('RokAshCut',(0.16, 0.15, 0.145),0.2,bump=0.0002),RokTerraCut=stonemat('RokTerraCut',(0.52, 0.19, 0.085),0.05,bump=0.0001),RokLeafCut=stonemat('RokLeafCut',(.60,.63,.50),.08,bump=.0001),RokEarCut=stonemat('RokEarCut',(.78,.56,.24),.08,bump=.0001),RokBarkCut=stonemat('RokBarkCut',(.42,.29,.185),.22,bump=.0004),RokFlagCut=stonemat('RokFlagCut',(0.6, 0.47, 0.31),0.05,bump=0.00022),RokPlastCut=stonemat('RokPlastCut',(0.62, 0.485, 0.325),0.04,bump=0.00026),RokReedCut=stonemat('RokReedCut',(0.6, 0.4, 0.175),0.14,bump=0.0002),RokRingCut=stonemat('RokRingCut',(0.7, 0.47, 0.25),0.12,bump=0.00012),RokFruitCut=stonemat('RokFruitCut',(0.6, 0.56, 0.56),0.05,bump=6e-05),RokLapisCut=stonemat('RokLapisCut',(0.055, 0.1, 0.36),0.06,bump=0.0001),RokWoolCut=stonemat('RokWoolCut',(0.78, 0.7, 0.57),0.05,bump=0.0002),RokBreadCut=stonemat('RokBreadCut',(0.64, 0.405, 0.18),0.06,bump=0.0002),RokFoxCut=stonemat('RokFoxCut',(.62,.21,.05),.06,bump=.00016),RokUmberCut=stonemat('RokUmberCut',(.29,.135,.06),.10,bump=.0002),RokDeerCut=stonemat('RokDeerCut',(.56,.29,.105),.06,bump=.00016),RokPaperCut=stonemat('RokPaperCut',(0.72, 0.575, 0.365),0.05,bump=0.00012))}
