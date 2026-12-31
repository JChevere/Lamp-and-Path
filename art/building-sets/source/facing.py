# facing.py: does every animal turn its outside outward? Counts rays that meet the back of a face first.
import numpy as np,trimesh,sys
sys.argv=['x']
import beasts4 as b
for n,q in b.parts8():
    M=trimesh.util.concatenate([trimesh.Trimesh(m.vertices,m.faces,process=False) for m,_ in q]);T=np.concatenate([[i]*len(m.faces) for i,(m,_) in enumerate(q)])
    c=M.bounds.mean(0);g=np.random.default_rng(0);d=g.normal(size=(2500,3));d/=np.linalg.norm(d,axis=1)[:,None];d[:,1]=abs(d[:,1])
    o=c+d*80;tg=c+g.uniform(-.45,.45,(2500,3))*M.extents;r=tg-o;r/=np.linalg.norm(r,axis=1)[:,None]
    i=M.ray.intersects_first(o,r);h=i>=0;bk=(M.face_normals[i[h]]*r[h]).sum(1)>0
    u,k=np.unique(T[i[h][bk]],return_counts=True);print(n,h.sum(),'back',bk.sum(),[(q[a][1],int(b_)) for a,b_ in zip(u,k)])
