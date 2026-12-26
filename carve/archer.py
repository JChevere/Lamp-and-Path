# The Reed-Crest Archer, carved from Jorge's ten-angle sheet (art/reed-crest-archer). Every part is modelled in the round, then all are joined into one closed solid.
#   pip install manifold3d   then   python3 carve/archer.py   writes archer.js
import sys;sys.path.insert(0,'carve')
import json,numpy as np,trimesh,manifold3d as mf
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from pawn import inside,shade,solid,lathe,arc,both,mir,PX
from pawnpack import b,jpg
HONEY,TEAL,TOP,REED,INK=0,1,2,3,4
W=CubicSpline(np.radians([-180,-135,-90,-55,-20,10,50,90,135,180]),[128,152,188,158,125,131,168,195,166,128],bc_type='periodic');w=lambda a:float(W((a+np.pi)%(2*np.pi)-np.pi))
P=[]
def add(name,mat,rnd,VF): V,F=VF;m=trimesh.Trimesh(V,F,process=True);m.invert() if m.volume<0 else 0;P.append((name,mat,rnd,mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32))).as_original()));assert P[-1][3].num_tri()>0,name
def wf(a,r,y): t=w(a);return {-1:t-5,-2:t-1.2,-3:t}.get(y,y if y<12 else 11+(t-16)*.5)
add('foot',HONEY,1,lathe([(119,0),(127,1.2),(131,5),(132.5,11),(132.5,50),(132.5,-1),(131.5,-2),(128.5,-3),(100,-3)],80,wf))
add('band',TEAL,1,lathe([(100,-9),(128,-9),(129,-1),(129.5,.06),(127.5,.25),(122.5,.5),(114.5,.75),(105,.95),(101,1),(80,1)],80,lambda a,r,y:w(a)-16 if y==-9 else w(a)+1 if y==-1 else w(a)+1+(246-w(a)-1)*y))
add('ring',TEAL,1,lathe(arc(261.5,107,20,70),64));add('ring',TEAL,1,lathe(arc(299,98,19,66),64))
add('neck',HONEY,1,lathe([(60,300),(71.5,300),(71,340),(70,400),(60,430)],64))
# the back of the skull is a ball; the face is cut from broad flats and set against it
t=np.linspace(-np.pi/2+.35,np.pi/2,14);V,F=lathe([(np.cos(q)*109,452+np.sin(q)*88) for q in t],56);V[:,2]=V[:,2]*.76-34/PX;add('skull',HONEY,1,(V,F))
face=both([(45,446,108),(33,336,114),(27,325,104),(34,322,72),(97,490,62),(96,512,34),(78,512,66),(46,512,94),(38,494,102),(90,428,-6),(73,374,-4),(60,348,34),(88,512,-20),(84,425,-20),(66,390,-10)])
add('face',HONEY,0,solid([face],tris=900))
nose=both([(16,500,104),(18,498,96),(14,508,60),(19,414,148),(20,409,145),(25,407,112),(25,407,80),(22,500,84)])
add('nose',HONEY,0,solid([nose],tris=400))
ear=lambda s:[(s*x,y,z) for x in(84,) for y,z in((486,16),(486,-44),(424,-40),(405,-20),(405,-2),(420,14))]+[(s*x,y,z) for x in(112,) for y,z in((484,12),(484,-40),(426,-36),(410,-18),(410,-4),(422,10))]
add('ears',HONEY,0,solid([ear(1),ear(-1)],tris=560))
# the helmet sits tilted back by sixteen degrees
T=np.radians(16);dome=[(np.cos(q)**.94*125,8+np.sin(q)*127) for q in np.linspace(0,np.pi/2-.02,16)];V,F=lathe([(100,-1),(117,-1),(123,1),(125,5)]+dome,72);V*=PX;y,z=V[:,1].copy(),V[:,2].copy()*.985;V[:,1]=470+y*np.cos(T)+z*np.sin(T);V[:,2]=-8-y*np.sin(T)+z*np.cos(T);add('helmet',TEAL,1,(V/PX,F))
def reed(a,c,w0,w1,d0=19,d1=22): # from root to tip: a tapering, square-cut blade
    a,c=np.array(a,float),np.array(c,float);u=(c-a)/np.linalg.norm(c-a);s=np.cross(u,[0,0,1]);s/=np.linalg.norm(s);f=np.cross(s,u);return [e+i*wd*s+j*dp*f for e,wd,dp in((a,w0,d0),(c,w1,d1)) for i in(-1,1) for j in(-1,1)]
for s in([(0,548,38),(0,709,50),17,31],[(37,535,28),(91,684,24),15,26],[(-37,535,28),(-91,684,24),15,26],[(74,528,2),(147,632,-8),15,26],[(-74,528,2),(-147,632,-8),15,26]): add('reed',REED,0,solid([reed(*s)],tris=260))
whole=mf.Manifold.batch_boolean([p[3] for p in P],mf.OpType.Add)
cut=lambda pts:mf.Manifold.hull_points(np.array(pts,np.float32)/PX).as_original();cuts=[]
for s in(1,-1): cuts.append(cut([(s*x,y,130) for x,y in((23,491),(86,487),(39,455))]+[(s*x,y,zz) for x,y,zz in((24,490,84),(76,487,58),(39,462,86))])) # eyes: three-cornered pockets, deepest under the brow
cuts.append(cut([(x,y,zz) for x in(-31,31) for y,zz in((380,130),(370,130),(378,99),(372,99))]))
cuts.append(cut([(x,y,zz) for x,y in((58,129),(71,129),(9,35),(-4,35)) for zz in(150,96)]))
slash=cuts.pop();ring=mf.Manifold.cylinder(1,124/PX,124/PX,96).rotate([-90,0,0]);ring=ring.translate([0,-.2,0]);slash=(slash-ring).as_original();cuts.append(slash)
whole=whole-mf.Manifold.batch_boolean(cuts,mf.OpType.Add)
me=whole.to_mesh();V=np.array(me.vert_properties[:,:3],float);F=np.array(me.tri_verts,int);info={p[3].original_id():(p[1],p[2]) for p in P};src=np.zeros((len(F),2),int)
for k,i in enumerate(me.run_original_id): src[me.run_index[k]//3:me.run_index[k+1]//3]=info.get(i,(INK,0))
V[:,1]-=V[:,1].min();V*=1.6/V[:,1].max();M,K=src.T
m=trimesh.Trimesh(V,F,process=False);print('one piece',m.body_count,'closed',m.is_watertight,'faces',len(F),'size',m.extents.round(3))
lo=np.array([-.5,-.06,-.5]);h=.0085;n=np.array([119,205,125]);G=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*h for i in range(3)],indexing='ij'),-1).reshape(-1,3);k=((G>m.bounds[0])&(G<m.bounds[1])).all(1);o=np.zeros(len(G),bool);o[np.where(k)[0]]=inside(m,G[k]);O=o.reshape(n).astype(np.float32);g1,g2=gaussian_filter(O,.018/h),gaussian_filter(O,.06/h);q=lambda g,X:map_coordinates(g,((X-lo)/h).T,order=1)
for _ in range(3): # finer skin where the stain changes quickly; the surface itself does not move
    N=trimesh.Trimesh(V,F,process=False).vertex_normals;S=shade(q,g1,g2,V,N);E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);U,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.ravel();mid=(V[U[:,0]]+V[U[:,1]])/2;mn=N[U[:,0]]+N[U[:,1]];mn/=np.linalg.norm(mn,axis=1)[:,None]+1e-9
    c=(np.abs(shade(q,g1,g2,mid,mn)-(S[U[:,0]]+S[U[:,1]])/2)>.12)&(np.linalg.norm(V[U[:,0]]-V[U[:,1]],axis=1)>.05)
    if not c.any(): break
    ix=np.full(len(U),-1);ix[c]=len(V)+np.arange(c.sum());V=np.vstack([V,mid[c]]);e=ix[inv].reshape(3,-1).T;out=[];mm=[]
    for (A,B,C),(x,y,z),t in zip(F.tolist(),e.tolist(),src.tolist()):
        c=int(x>=0)+int(y>=0)+int(z>=0)
        if c==0: R=[(A,B,C)]
        elif c==3: R=[(A,x,z),(x,B,y),(z,y,C),(x,y,z)]
        else:
            while x<0 or (c==2 and y<0): A,B,C,x,y,z=B,C,A,y,z,x
            R=[(A,x,C),(x,B,C)] if c==1 else [(x,B,y),(A,x,y),(A,y,C)]
        out+=R;mm+=[t]*len(R)
    F=np.array(out);src=np.array(mm)
m=trimesh.Trimesh(V,F,process=False);S=shade(q,g1,g2,V,m.vertex_normals);M,K=src.T;print('after staining: closed',m.is_watertight,'faces',len(F),'points',len(V))
def crack(shape,seed,edge,cells): # edge: distance in touch-widths to where the paint wears
    H,Wd=shape;r=np.random.default_rng(seed);N=lambda sx,sy:(lambda z:z/z.std())(gaussian_filter(r.normal(size=shape),(sy,sx),mode='wrap'));Q=r.random((cells,2))*[Wd,H];Q=np.concatenate([Q+[i*Wd,0] for i in(-1,0,1)]);x,y=np.meshgrid(np.arange(Wd),np.arange(H));D,ii=cKDTree(Q).query(np.c_[(x+N(5,5)*2).ravel(),(y+N(5,5)*2).ravel()],k=2);v=np.clip(1-(D[:,1]-D[:,0]).reshape(shape)/2.4,0,1)*np.clip(.6+N(30,30)*.4,0,1);tone=r.normal(size=cells)[ii[:,0].reshape(shape)%cells]
    im=np.array((47,92,101))[None,None]*(1+0.055*tone+.04*N(5,30))[...,None];im=im*(1-v[...,None]*.42)+np.array((108,132,118))*v[...,None]*.42
    f=N(12,4)*.6+N(2.4,1.6)*.45+N(40,20)*.55;k=np.clip((f+.5-edge*3.1)/.8,0,1);s=np.clip((N(26,.9)*.6+N(1.2,1.2)*.5+N(40,30)*.8-3)/.5,0,1)*.7;k=np.maximum(k,s)[...,None]*.8;im=im*(1-k)+np.array((168,98,52))*k
    return np.clip(im,0,255).astype(np.uint8),np.clip(138+tone*5-v*44-k[...,0]*30,0,255).astype(np.uint8)
Y0,Y1,WIDE=100/PX,625/PX,.8;H,Wd=1024,1536;Y=(1-(np.arange(H)+.5)/H)*525+100;a=((np.arange(Wd)+.5)/Wd*2-1)*np.pi;A,Y=np.meshgrid(a,Y);e=np.minimum(np.abs(Y-W(A)-3),np.minimum(np.abs(Y-261.5)*1.3,np.minimum(np.abs(Y-299)*1.3,np.abs(Y-476-.287*124*np.cos(A)))))
side=crack((H,Wd),31,np.clip(e/14,0,1),2600);top=crack((768,768),32,np.ones((768,768)),1500)
D=dict(v=b(np.rint((V+1)*20000).astype('<u2')),s=b(np.rint(S*200).astype('u1')),i=b(F.astype('<u2')),m=b(M.astype('u1')),k=b(K.astype('u1')),r=[],flat=.93,fit=dict(m=1,top=2,y0=Y0,h=Y1-Y0,wide=WIDE))
open('archer.js','w').write('''// The Reed-Crest Archer: the Philistine archer in every set. One solid piece, carved from Jorge's ten-angle sheet. Made by carve/archer.py; change it there.
const Archer = (() => {
  const T = THREE, D = '''+json.dumps(dict(pawn=D,woods=[dict(map=jpg(c,82),bump=jpg(u,70)) for c,u in(side,top)]))+''', me = { on: true, ready: false }; let M = null, first = null;
  me.load = async () => { const p = await Pawns.woods(D.woods, 1.5), honey = KingDavid.wood()[0]; M = [honey, p[0], p[1], honey.clone(), p[2]]; D.woods = null; me.ready = true; };
  me.pawn = () => { if (!first) { first = Pawns.solid(D.pawn, M); first.traverse(o => { if (o.geometry) o.geometry.dispose = () => {}; }); } return first.clone(); };
  me.piece = foot => { const g = new T.Group(), b = me.pawn(); b.scale.setScalar(1.1); b.position.y = foot.top; g.add(foot.g, b); return g; };
  return me;
})();
''')
