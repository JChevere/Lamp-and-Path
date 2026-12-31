import numpy as np,trimesh
K='/home/claude/game/sk/art/soldier-kit/'
def wood():
    s=trimesh.load(K+'base.glb');V=[];F=[];n=0
    for g in s.geometry.values():
        if g.visual.material.name=='Wood': V.append(g.vertices*1000);F.append(g.faces+n);n+=len(g.vertices)
    m=trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False);m.merge_vertices(merge_tex=True,merge_norm=True);return m
