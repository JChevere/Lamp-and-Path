# master.py: the full archer, every carved point, every part separate and named, in all three poses -> GLB
import parch,trimesh,numpy as np
ARC=dict(ArcSkin=(.76,.270,.062),ArcLeath=(.150,.036,.010),ArcBoot=(.185,.044,.012),ArcTrim=(.120,.030,.010),ArcDark=(.050,.018,.010),ArcGreen=(.008,.135,.082),ArcCream=(.86,.575,.32),ArcGold=(.66,.215,.014),ArcBand=(.46,.14,.016),ArcHair=(.034,.012,.007),ArcBrow=(.028,.014,.011),ArcBow=(.42,.100,.012),ArcString=(.60,.21,.030),ArcIron=(.105,.066,.060),ArcQuiv=(.235,.058,.013),ArcMark=(.60,.205,.040),ArcBase=(.092,.024,.010))
for pose in('draw','down','rest'):
    O=parch.archer(pose);log=parch.archer.log;mat={}
    S=trimesh.Scene();M={k:trimesh.visual.material.PBRMaterial(name=k,baseColorFactor=[*c,1.],roughnessFactor=.6,metallicFactor=0.) for k,c in ARC.items()}
    # which paint each piece wears: match by shape, since the log keeps the same objects
    paint=parch.archer.paint;tri=0;nn={}
    for sec,q in log:
        nn[sec]=nn.get(sec,0)+1;m=trimesh.Trimesh(np.asarray(q.vertices)+[0,5,0],q.faces,process=False);m.visual=trimesh.visual.TextureVisuals(material=M[paint[id(q)]]);S.add_geometry(m,node_name=f'{sec}_{nn[sec]:02d}',geom_name=f'{sec}_{nn[sec]:02d}');tri+=len(m.faces)
    f=f'/home/claude/game/masters/archer/archer-master-{pose}.glb';S.export(f);print(pose,'parts',len(log),'triangles',tri,sorted(nn))
    r=trimesh.load(f);assert sum(len(g.faces) for g in r.geometry.values())==tri
