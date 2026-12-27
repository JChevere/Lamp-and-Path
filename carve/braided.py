# The Braided Pawn: ChatGPT's own model (art/braided-pawn/game/Braided-Pawn-v2.glb, 47,000 facets and 4 MB) made light enough for a phone.
# The shape is kept; only facets too small to see are joined, and the head is left whole. It is given the wood of the other pawns.
#   pip install fast-simplification   then   python3 carve/braided.py   writes braided.js
import sys;sys.path.insert(0,'carve')
import json,numpy as np,trimesh,fast_simplification as fs
from scipy.ndimage import gaussian_filter,map_coordinates
from pawn import inside,shade
from pawnpack import b
HONEY,WALNUT,CHEST,BRONZE,INK=range(5)
# part: material, round (grain wraps round it) or not, facets to keep
PLAN=dict(BronzeFoot=(BRONZE,1,900),HoneywoodBase=(HONEY,1,1300),ChestnutMantle=(CHEST,1,1500),BronzeRing=(BRONZE,1,800),RoundedCollar=(CHEST,1,1600),Neck=(HONEY,1,600),CarvedHead=(HONEY,0,9999),CarvedHead_1=(INK,0,999),WedgeNose=(HONEY,0,480),WalnutBraid=(WALNUT,0,5200),WalnutTassel=(WALNUT,0,800),BronzeTie=(BRONZE,0,500))
g=trimesh.load('art/braided-pawn/game/Braided-Pawn-v2.glb');SC=.6/.02;P=[]
head=[]
for n,(mat,rnd,keep) in PLAN.items():
    m=g.geometry[n];V,i=np.unique(np.round(m.vertices*SC,5),axis=0,return_inverse=True);F=i.ravel()[m.faces];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])];w=trimesh.Trimesh(V,F,process=False);full=len(F)
    if len(F)>keep: V,F=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_count=keep,agg=2);V,F=V.astype(float),F.astype(int)
    d=trimesh.Trimesh(V,F,process=False);gap=np.abs(d.bounds-w.bounds).max();print(n.ljust(16),full,'->',len(F),'closed' if d.is_watertight else 'open','edge moved',gap.round(4));P.append((V,F,mat,rnd,w))
lo=np.array([-.5,-.06,-.5]);h=.0085;N=np.array([119,175,119]);G=np.stack(np.meshgrid(*[lo[i]+np.arange(N[i])*h for i in range(3)],indexing='ij'),-1).reshape(-1,3);o=np.zeros(len(G),bool)
for *_,w in P:
    if len(w.faces)<200: continue
    k=np.where(((G>w.bounds[0])&(G<w.bounds[1])).all(1))[0];o[k[inside(w,G[k])]]=True
O=o.reshape(N).astype(np.float32);g1,g2=gaussian_filter(O,.018/h),gaussian_filter(O,.06/h);q=lambda a,X:map_coordinates(a,((X-lo)/h).T,order=1)
Vs=[];Fs=[];S=[];M=[];K=[];c=0
for V,F,mat,rnd,_ in P:
    Vs.append(V);Fs.append(F+c);S.append(np.ones(len(V)) if mat==INK else shade(q,g1,g2,V,trimesh.Trimesh(V,F,process=False).vertex_normals));M+=[mat]*len(F);K+=[rnd]*len(F);c+=len(V)
V=np.vstack(Vs);F=np.vstack(Fs);print('facets',len(F),'size',np.ptp(V,0).round(3))
D=dict(v=b(np.rint((V+1)*20000).astype('<u2')),s=b(np.rint(np.concatenate(S)*200).astype('u1')),i=b(F.astype('<u2')),m=b(np.array(M,'u1')),k=b(np.array(K,'u1')),r=[],flat=.8,fit=dict(m=-1,top=-1,y0=0,h=1,wide=1))
open('braided.js','w').write('''// The Braided Pawn: the violet guard, who turns round every step, in both armies and every set. From ChatGPT's model. Made by carve/braided.py; change it there.
const Braided = (() => {
  const T = THREE, D = '''+json.dumps(D)+''', me = { on: true, ready: false }; let M = null, first = null;
  me.load = async () => { const [honey, walnut] = KingDavid.wood(), braid = walnut.clone(), chestnut = walnut.clone(); braid.color.setRGB(1.0, .92, .88); chestnut.color.setRGB(1.5, 1.22, 1.15); M = [honey, braid, chestnut, new T.MeshStandardMaterial({ color: '#c08a3c', roughness: .36, metalness: .5, vertexColors: true, envMapIntensity: 1.1 }), new T.MeshStandardMaterial({ color: '#3a1f12', roughness: .8 })]; me.ready = true; };
  me.pawn = () => { if (!first) { first = Pawns.solid(D, M); first.traverse(o => { if (o.geometry) o.geometry.dispose = () => {}; }); } return first.clone(); };
  me.piece = foot => { const g = new T.Group(), b = me.pawn(); b.scale.setScalar(1.18); b.position.y = foot.top; g.add(foot.g, b); return g; };
  return me;
})();
''')
